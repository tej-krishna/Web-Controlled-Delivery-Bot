# ESP32 Robot Dashboard & Autonomous Navigation

A full-stack robotics project featuring a Django web dashboard, computer vision-based line tracking, QR code waypoint navigation, and AI object detection running on an ESP32-CAM module.

---

## 🌟 Features

*   **Django Control Dashboard:** A centralized web interface to monitor your robot and dispatch navigation paths.
*   **Autonomous Line Tracking:** Processes the ESP32 camera feed in real-time to track black lines on the floor and autonomously steer the motors.
*   **QR Code Navigation:** Recognizes QR code waypoints to identify its location along the path.
*   **AI Object Detection:** Includes a YOLOv3 neural network script (`detecthumans.py`) that filters and targets humans, cats, and dogs.
*   **ESP32-CAM Firmware:** Hosts a local MJPEG camera stream and HTTP control server to toggle the motor driver pins.

---

## 🏗️ Architecture Workflow

1.  **Path Setup:** A user opens the Django Web Dashboard (`home.html`) and defines a sequence of nodes (a path). This is sent to the backend and stored via `/store-latest-path/`.
2.  **ESP Bootup:** The ESP32-CAM powers on, connects to Wi-Fi, and pings the Django server (`/esp/confirm-ready/`).
3.  **Vision Activation:** The Django server receives the ping and automatically spawns the `bot_control.py` script as a background process on the host machine.
4.  **Real-Time Processing:** `bot_control.py` connects to the ESP32's camera stream (`http://<ESP_IP>:81/stream`). It uses OpenCV to calculate steering angles.
5.  **Motor Control:** When the python script decides to turn left, turn right, or go straight, it sends instant HTTP commands (`/left`, `/right`, `/forward`) back to the ESP32, driving the motor driver.

---

## 🚀 Setup & Installation

### 1. Hardware Requirements
*   ESP32-CAM Module (e.g., AI Thinker)
*   Motor Driver (e.g., L298N)
*   Chassis and DC Motors
*   Host PC/Laptop (to run the Django Server and OpenCV processing)

### 2. ESP32-CAM Firmware
1. Open the Arduino IDE.
2. Open `esp32_firmware/esp32_firmware.ino`.
3. Change the Wi-Fi credentials:
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   ```
4. Verify your motor driver pins (`IN1`, `IN2`, `IN3`, `IN4` are currently set to GPIOs 12, 13, 14, 15).
5. Flash the code to your ESP32-CAM. 
6. *Note the IP address printed in the Serial Monitor!*

### 3. Backend & Computer Vision Setup
On your host PC:

1. **Create and Activate a Virtual Environment:**
   ```bash
   python -m venv botenv
   # On Windows:
   .\botenv\Scripts\activate
   # On Mac/Linux:
   source botenv/bin/activate
   ```

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure IP Addresses:**
   * Open `RobotBrain/bot_control.py`.
   * Ensure the `url` variable points to your ESP32's IP address (e.g., `http://<ESP_IP>:81/stream`).
   * Ensure the HTTP motor commands (`requests.get(...)`) also point to your ESP32's IP address.

4. **Run the Django Server:**
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

### 4. Setting up YOLO Object Detection (Optional)
If you want to use `detecthumans.py`:
1. Download `yolov3.weights` (approx 240MB) and `yolov3.cfg` from the official Darknet repository.
2. Place both files inside the `RobotBrain/` directory.
3. Run the script: `python RobotBrain/detecthumans.py`

---

## 📂 Project Structure
```text
mydashboard/
├── dashboard/           # Django app for the web interface
├── esp32_firmware/      # Arduino C++ code for the ESP32-CAM
├── RobotBrain/          # Python Computer Vision scripts (bot_control, YOLO)
├── manage.py            # Django management file
└── requirements.txt     # Python dependencies
```
