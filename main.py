import cv2
import numpy as np
import sqlite3
from ultralytics import YOLO

model = YOLO('yolo11n_openvino_model', task='detect') 
class_names = model.names  

lane1_poly = np.array([[490,222], [724, 228], [734, 599], [269, 555]], np.int32)
lane2_poly = np.array([[784, 290], [993, 282], [1136, 590], [816, 607]], np.int32)


entered_lane1 = set()
entered_lane2 = set()

track_history = {}
CONFIRMATION_THRESHOLD = 8 



def init_database():
    conn = sqlite3.connect('traffic_management.db')
    conn.execute("DROP TABLE IF EXISTS traffic_logs") 
    
    conn.execute('''CREATE TABLE IF NOT EXISTS traffic_logs 
                 (timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, 
                  lane_id TEXT, 
                  vehicle_type TEXT, 
                  vehicle_count INTEGER, 
                  allocated_time INTEGER)''')
    conn.close()

def log_to_db(lane_id, v_type, count, timing):
    conn = sqlite3.connect('traffic_management.db')
    conn.execute("INSERT INTO traffic_logs (lane_id, vehicle_type, vehicle_count, allocated_time) VALUES (?, ?, ?, ?)", 
                 (lane_id, v_type, count, timing))
    conn.commit()
    conn.close()

def calculate_timing(counts, total_cycle=120, t_min=15, t_max=60):
    total = sum(counts.values())
    timings = {}
    for lane, count in counts.items():
        if total > 0:
            ratio = count / total
            calc = t_min + (ratio * (total_cycle - 2 * t_min))
            timings[lane] = int(min(max(calc, t_min), t_max))
        else:
            timings[lane] = t_min
    return timings

init_database()
cap = cv2.VideoCapture(r"E:\professional lab\Traffic management system\traffic demo video.mp4")
frame_count = 0
current_counts = {"Lane 1": 0, "Lane 2": 0}
current_timings = {"Lane 1": 20, "Lane 2": 20}



while cap.isOpened():
    success, frame = cap.read()
    if not success: break
    frame_count += 1

    results = model.track(frame, persist=True, tracker="bytetrack.yaml", classes=[2, 3, 5, 7], imgsz=640, conf=0.35, iou=0.5)
    
    if results[0].boxes.id is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy()
        ids = results[0].boxes.id.int().cpu().numpy()
        clss = results[0].boxes.cls.int().cpu().numpy()

        for box, obj_id, cls_id in zip(boxes, ids, clss):
            cx, cy = int((box[0] + box[2]) / 2), int((box[1] + box[3]) / 2)
            v_label = class_names[cls_id]

            # Logic: Confirm vehicle is real before counting
            track_history[obj_id] = track_history.get(obj_id, 0) + 1

            if track_history[obj_id] >= CONFIRMATION_THRESHOLD:
                # Lane 1 Detection
                if cv2.pointPolygonTest(lane1_poly, (cx, cy), False) >= 0:
                    if obj_id not in entered_lane1:
                        entered_lane1.add(obj_id)
                        current_counts["Lane 1"] = len(entered_lane1)
                        log_to_db("Lane 1", v_label, 1, current_timings["Lane 1"])
                        cv2.circle(frame, (cx, cy), 6, (0, 255, 0), -1)
                
                # Lane 2 Detection
                elif cv2.pointPolygonTest(lane2_poly, (cx, cy), False) >= 0:
                    if obj_id not in entered_lane2:
                        entered_lane2.add(obj_id)
                        current_counts["Lane 2"] = len(entered_lane2)
                        log_to_db("Lane 2", v_label, 1, current_timings["Lane 2"])
                        cv2.circle(frame, (cx, cy), 6, (0, 0, 255), -1)
            else:
                # Not yet confirmed (white dot)
                cv2.circle(frame, (cx, cy), 3, (255, 255, 255), -1)

    current_timings = calculate_timing(current_counts)

    # Simple HUD
    cv2.polylines(frame, [lane1_poly], True, (0, 255, 0), 2)
    cv2.polylines(frame, [lane2_poly], True, (0, 0, 255), 2)
    cv2.rectangle(frame, (20, 20), (450, 110), (0, 0, 0), -1) 
    cv2.putText(frame, f"L1 COUNT: {len(entered_lane1)}", (30, 55), 0, 0.7, (0, 255, 0), 2)
    cv2.putText(frame, f"L2 COUNT: {len(entered_lane2)}", (30, 95), 0, 0.7, (0, 0, 255), 2)

    cv2.imshow("UrbanFlow | Vehicle Counting System", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()




# run krne ke liye (for my cute team members)
                #  1st - cd "Traffic management system"
                #  2nd - python main.py
                #  3rd - dashboard.py
                #  4th - streamlit run dashboard.py