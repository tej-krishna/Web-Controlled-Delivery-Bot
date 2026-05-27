import cv2
import numpy as np
import re
import requests

# Replace with your ESP32-S3/ESP32-CAM stream URL
url = "http://10.13.43.242:81/stream"
cap = cv2.VideoCapture(url)

if not cap.isOpened():
    print("❌ Could not open camera stream. Check your ESP32 IP or port!")
    exit()

# QR Detector Init
qr_detector = cv2.QRCodeDetector()

while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Failed to grab frame.")
        continue

    frame = cv2.resize(frame, (640, 480))
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # ===================== QR CODE DETECTION ======================
    qr_data, qr_bbox, _ = qr_detector.detectAndDecode(frame)

    node_name = None
    if qr_data:
        match = re.search(r"Node:\s*(.+)", qr_data)
        node_name = match.group(1).strip() if match else qr_data
        print(f"📌 QR Code → Node: {node_name}")

        if qr_bbox is not None:
            qr_bbox = qr_bbox.astype(int)
            for i in range(len(qr_bbox[0])):
                cv2.line(frame,
                         tuple(qr_bbox[0][i]),
                         tuple(qr_bbox[0][(i + 1) % len(qr_bbox[0])]),
                         (0, 255, 0), 2)

            x, y = qr_bbox[0][0]
            cv2.putText(frame, f"Node: {node_name}", (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                        (255, 255, 0), 2)

    # ==================== PATH (BLACK LINE) DETECTION ====================
    brightness = np.mean(hsv[:, :, 2])
    upper_v = max(50, min(120, 120 - int((brightness - 60) / 2)))
    lower_black = np.array([0, 0, 0])
    upper_black = np.array([180, 255, upper_v])

    mask = cv2.inRange(hsv, lower_black, upper_black)
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    height, width = mask.shape
    roi_y1 = int(height * 0.6)
    roi_y2 = int(height * 0.8)
    roi = mask[roi_y1:roi_y2, :]

    contours, _ = cv2.findContours(roi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    left_x, right_x = None, None

    for c in contours:
        x, y, w, h = cv2.boundingRect(c)
        if w > 30 and h > 15:
            cx = x + w // 2
            cv2.line(frame, (cx, roi_y1), (cx, roi_y2), (0, 255, 255), 2)
            if cx < width // 2:
                left_x = cx
            else:
                right_x = cx

    if left_x is not None and right_x is not None:
        path_center = (left_x + right_x) // 2
        cv2.circle(frame, (path_center, (roi_y1 + roi_y2) // 2),
                   6, (0, 0, 255), -1)
    else:
        path_center = width // 2

    cv2.line(frame, (width // 2, 0), (width // 2, height), (255, 0, 0), 2)
    cv2.line(frame, (0, roi_y1), (width, roi_y1), (0, 255, 0), 1)
    cv2.line(frame, (0, roi_y2), (width, roi_y2), (0, 255, 0), 1)

    diff = path_center - (width // 2)
    if diff < -30:
        command = "Turn Left"
        color = (0, 0, 255)
        try: requests.get("http://10.13.43.242/left", timeout=0.1)
        except: pass
    elif diff > 30:
        command = "Turn Right"
        color = (0, 0, 255)
        try: requests.get("http://10.13.43.242/right", timeout=0.1)
        except: pass
    else:
        command = "Straight"
        color = (0, 255, 0)
        try: requests.get("http://10.13.43.242/forward", timeout=0.1)
        except: pass

    cv2.putText(frame, f"Command: {command}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)
    cv2.putText(frame, f"Brightness: {int(brightness)}", (420, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

    # ==================== LIVE DISPLAY ====================
    cv2.imshow("QR + Path Detection", frame)
    cv2.imshow("Black Mask", mask)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
