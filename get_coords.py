import cv2

video_path = r"E:\professional lab\Traffic management system\traffic demo video.mp4"
cap = cv2.VideoCapture(video_path)
success, frame = cap.read()

def select_roi(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        print(f"[{x}, {y}],")

if success:
    cv2.imshow("Click 4 corners for Lane 1, then 4 for Lane 2", frame)
    cv2.setMouseCallback("Click 4 corners for Lane 1, then 4 for Lane 2", select_roi)
    print("Click the corners in order: Top-Left, Top-Right, Bottom-Right, Bottom-Left")
    cv2.waitKey(0)
    cv2.destroyAllWindows()
else:
    print("Error: Could not open video file. Check the path!")
cap.release()