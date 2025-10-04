import pytest
from ultralytics import YOLO

def test_model_load():
    model = YOLO('yolov8n.pt')
    assert model is not None

if __name__ == '__main__':
    pytest.main(['-v'])
