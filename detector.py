import cv2
import numpy as np
from ultralytics import YOLO

# 1. Load the latest YOLOv11 model
model = YOLO('yolo11n.pt') 

# 2. Define Lane Polygons (ROI)
# These coordinates are [x, y]. Adjust these based on your camera angle!
lane1_poly = np.array([[50, 400], [450, 400], [450, 600], [50, 600]], np.int32)
lane2_poly = np.array([[500, 400], [900, 400], [900, 600], [500, 600]], np.int32)

def is_inside(point, polygon):
    return cv2.pointPolygonTest(polygon, (float(point[0]), float(point[1])), False) >= 0

cap = cv2.VideoCapture("traffic_sample.mp4") # Replace with your video file

while cap.isOpened():
    success, frame = cap.read()
    if not success: break

    # 3. Detection (Classes: 2=car, 3=motorcycle, 5=bus, 7=truck)
    results = model.track(frame, persist=True, classes=[2, 3, 5, 7])
    
    counts = {"Lane 1": 0, "Lane 2": 0}
    
    if results[0].boxes.id is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy()
        for box in boxes:
            # Calculate center point of the vehicle
            cx, cy = int((box[0] + box[2]) / 2), int((box[1] + box[3]) / 2)
            
            # Check which lane the vehicle is in
            if is_inside((cx, cy), lane1_poly):
                counts["Lane 1"] += 1
            elif is_inside((cx, cy), lane2_poly):
                counts["Lane 2"] += 1

            # Visual: Draw center point
            cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)

    # 4. Visualizing Lanes and HUD
    cv2.polylines(frame, [lane1_poly], True, (255, 0, 0), 2)
    cv2.polylines(frame, [lane2_poly], True, (0, 0, 255), 2)
    cv2.putText(frame, f"Lane 1: {counts['Lane 1']}", (50, 50), 2, 1, (255, 255, 255), 2)
    cv2.putText(frame, f"Lane 2: {counts['Lane 2']}", (50, 100), 2, 1, (255, 255, 255), 2)

    cv2.imshow("Professional Traffic Manager", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()