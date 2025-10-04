from flask import Flask, request, jsonify
from ultralytics import YOLO
from PIL import Image
import io
import base64
import time
import requests
from prometheus_client import Counter, Histogram, generate_latest
from io import BytesIO

app = Flask(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter('ml_detection_requests_total', 'Total detection requests')
INFERENCE_TIME = Histogram('ml_inference_duration_seconds', 'Inference time')

# Load YOLOv8 model (downloads if not present)
model = YOLO('yolov8n.pt')  # Nano model for speed; use 'yolov8s.pt' for accuracy

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy"})

@app.route('/detect', methods=['POST'])
def detect_objects():
    start_time = time.time()
    REQUEST_COUNT.inc()

    try:
        # Accept image URL or base64
        data = request.json
        if 'image_url' in data:
            img_response = requests.get(data['image_url'])
            img = Image.open(BytesIO(img_response.content))
        elif 'image_base64' in data:
            img_data = base64.b64decode(data['image_base64'])
            img = Image.open(io.BytesIO(img_data))
        else:
            return jsonify({"error": "Provide 'image_url' or 'image_base64'"}), 400

        # Run inference
        results = model(img)
        detections = []
        for r in results:
            boxes = r.boxes
            if boxes is not None:
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    conf = box.conf[0].item()
                    cls = int(box.cls[0].item())
                    class_name = model.names[cls]
                    detections.append({
                        "class": class_name,
                        "confidence": conf,
                        "bbox": [x1, y1, x2, y2]
                    })

        inference_duration = time.time() - start_time
        INFERENCE_TIME.observe(inference_duration)

        return jsonify({
            "detections": detections,
            "inference_time": inference_duration
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/metrics', methods=['GET'])
def metrics():
    return generate_latest(), 200, {'Content-Type': 'text/plain'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
