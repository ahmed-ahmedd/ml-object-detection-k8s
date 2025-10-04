FROM python:3.9-slim

WORKDIR /app

# Install system deps for YOLO (OpenCV, etc.)
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/src/ ./src/

EXPOSE 5000

CMD ["python", "src/app.py"]
