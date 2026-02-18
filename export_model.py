from ultralytics import YOLO

# Load the standard model you've been using
model = YOLO('yolo11n.pt') 

# Export the model to OpenVINO format
# This converts the PyTorch weights into Intel-optimized blobs
model.export(format='openvino', imgsz=640, half=True)