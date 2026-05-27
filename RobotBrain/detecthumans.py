import cv2
import numpy as np

# ==============================
# Laptop Camera (Webcam)
# ==============================
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Cannot open webcam")
    exit()
else:
    print("📸 Webcam connected successfully")

# ==============================
# YOLO files
# ==============================
YOLO_CFG = "yolov3.cfg"      # make sure this file is in the same folder
YOLO_WEIGHTS = "yolov3.weights"  # same for this file

# ==============================
# COCO class names (embedded, no coco.names file needed)
# ==============================
classes = [
    "person", "bicycle", "car", "motorbike", "aeroplane", "bus", "train",
    "truck", "boat", "traffic light", "fire hydrant", "stop sign",
    "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep",
    "cow", "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella",
    "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard",
    "sports ball", "kite", "baseball bat", "baseball glove", "skateboard",
    "surfboard", "tennis racket", "bottle", "wine glass", "cup", "fork",
    "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
    "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair",
    "sofa", "pottedplant", "bed", "diningtable", "toilet", "tvmonitor",
    "laptop", "mouse", "remote", "keyboard", "cell phone", "microwave",
    "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase",
    "scissors", "teddy bear", "hair drier", "toothbrush"
]

# We only care about these:
TARGET_CLASSES = {"person", "cat", "dog"}

COLORS = {
    "person": (0, 255, 0),   # green
    "cat":    (255, 0, 0),   # blue
    "dog":    (0, 0, 255)    # red
}

# ==============================
# Load YOLO network
# ==============================
try:
    net = cv2.dnn.readNetFromDarknet(YOLO_CFG, YOLO_WEIGHTS)
except cv2.error as e:
    print("❌ Error loading YOLO files.")
    print("   Make sure 'yolov3.cfg' and 'yolov3.weights' are in the same folder as this script.")
    raise e

net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)

layer_names = net.getLayerNames()
output_layers = [layer_names[i - 1] for i in net.getUnconnectedOutLayers().flatten()]

print("🚀 YOLO Loaded — Press Q to Quit")

# ==============================
# Detection Loop
# ==============================
while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Frame not received from webcam")
        break

    height, width = frame.shape[:2]

    # Create blob
    blob = cv2.dnn.blobFromImage(frame, 1/255.0, (416, 416), swapRB=True, crop=False)
    net.setInput(blob)
    layer_outputs = net.forward(output_layers)

    boxes = []
    confidences = []
    class_ids = []

    # Parse YOLO detections
    for output in layer_outputs:
        for det in output:
            scores = det[5:]
            class_id = np.argmax(scores)
            conf = scores[class_id]

            if conf > 0.5:
                class_name = classes[class_id]

                # Only detect humans, cats, and dogs
                if class_name not in TARGET_CLASSES:
                    continue

                center_x = int(det[0] * width)
                center_y = int(det[1] * height)
                w = int(det[2] * width)
                h = int(det[3] * height)

                x = int(center_x - w / 2)
                y = int(center_y - h / 2)

                boxes.append([x, y, w, h])
                confidences.append(float(conf))
                class_ids.append(class_id)

    # Non-max suppression to filter boxes
    idxs = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)

    if len(idxs) > 0:
        for i in idxs.flatten():
            x, y, w, h = boxes[i]
            class_name = classes[class_ids[i]]
            color = COLORS.get(class_name, (255, 255, 255))
            label = f"{class_name}: {confidences[i]:.2f}"

            # Draw bounding box and label
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            cv2.putText(frame, label, (x, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)

    cv2.imshow("Webcam Human/Cat/Dog Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
