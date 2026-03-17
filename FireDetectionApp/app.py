import os
import time
import cv2
import numpy as np
import requests
from io import BytesIO
from flask import Flask, render_template, request, send_file, Response, jsonify
from ultralytics import YOLO
from dotenv import load_dotenv

# ── LOAD ENV ─────────────────────────────────────────
load_dotenv()

BOT_TOKEN = "8211948938:AAE1ykcmKpCt3GS8NIgOfUmrZQ6lO0BU6-M"
CHAT_ID = "6970423787"

# ── TELEGRAM ALERT ───────────────────────────────────
last_alert_time = 0
ALERT_INTERVAL = 10  # seconds

def send_telegram_alert(message):
    global last_alert_time

    if not BOT_TOKEN or not CHAT_ID:
        print("❌ Telegram not configured")
        return

    if time.time() - last_alert_time < ALERT_INTERVAL:
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    try:
        res = requests.post(url, json={
            "chat_id": CHAT_ID,
            "text": message
        }, timeout=5)

        print("Telegram:", res.text)

        if res.status_code == 200:
            last_alert_time = time.time()

    except Exception as e:
        print("Telegram error:", e)


# ── DISABLE GPU ──────────────────────────────────────
os.environ['CUDA_VISIBLE_DEVICES'] = ''

# ── PATHS ────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')
MODEL_PATH = os.path.join(BASE_DIR, 'weights', 'best.pt')

# ── CLASS MAP ────────────────────────────────────────
CLASS_MAP = {
    0: 'Smoke',
    1: 'Fire'
}

COLORS = {
    'Fire': (0, 0, 255),
    'Smoke': (0, 255, 255)
}

# ── APP ──────────────────────────────────────────────
app = Flask(__name__)
model = YOLO(MODEL_PATH)
model.to('cpu')


@app.route('/')
def index():
    return render_template('index.html')


# ── IMAGE DETECTION ──────────────────────────────────
@app.route('/upload_image', methods=['POST'])
def upload_image():
    file = request.files.get('file')
    if not file:
        return "No file", 400

    img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return "Decode error", 400

    results = model(img)[0]

    fire_detected = False

    for det in results.boxes:
        cls_id = int(det.cls[0])
        cls_name = CLASS_MAP.get(cls_id)

        if cls_name == "Fire":
            fire_detected = True

        x1, y1, x2, y2 = map(int, det.xyxy[0])
        conf = float(det.conf[0])

        cv2.rectangle(img, (x1, y1), (x2, y2), COLORS[cls_name], 2)
        cv2.putText(img, f"{cls_name} {conf:.2f}", (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLORS[cls_name], 2)

    if fire_detected:
        send_telegram_alert("🔥 Fire detected in image!")

    _, buf = cv2.imencode('.jpg', img)
    return send_file(BytesIO(buf.tobytes()), mimetype='image/jpeg')


# ── VIDEO UPLOAD ─────────────────────────────────────
@app.route('/upload_video', methods=['POST'])
def upload_video():
    file = request.files['file']
    path = os.path.join(UPLOAD_DIR, "video.mp4")
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file.save(path)

    app.config['VIDEO'] = path
    return jsonify({"stream_url": "/video_feed"})


# ── VIDEO STREAM ─────────────────────────────────────
def gen_frames(path):
    cap = cv2.VideoCapture(path)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame)[0]
        fire_detected = False

        for det in results.boxes:
            cls_id = int(det.cls[0])
            cls_name = CLASS_MAP.get(cls_id)

            if cls_name == "Fire":
                fire_detected = True

            x1, y1, x2, y2 = map(int, det.xyxy[0])
            conf = float(det.conf[0])

            cv2.rectangle(frame, (x1, y1), (x2, y2), COLORS[cls_name], 2)
            cv2.putText(frame, f"{cls_name} {conf:.2f}", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, COLORS[cls_name], 2)

        if fire_detected:
            send_telegram_alert("🔥 Fire detected in video!")

        _, buffer = cv2.imencode('.jpg', frame)

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' +
               buffer.tobytes() + b'\r\n')


@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(app.config.get('VIDEO')),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


# ── RUN ──────────────────────────────────────────────
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)