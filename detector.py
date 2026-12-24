from threading import Lock

from huggingface_hub import hf_hub_download
from ultralytics import YOLO

ITEMS = ("helmet", "goggles", "glove", "shoes")


class Detector:
    def __init__(self):
        weights = hf_hub_download(
            "keremberke/yolov8n-protective-equipment-detection", "best.pt",
            revision="feb721107b161f6fd7f32e687222b1e313f2a788",
        )
        self.model = YOLO(weights, task="detect")
        self.people = YOLO("yolov8n.pt")
        self.lock = Lock()
        required = set(ITEMS) | {"no_" + item for item in ITEMS}
        if not required.issubset(self.model.names.values()):
            raise ValueError("Checkpoint labels do not match the configured PPE classes.")

    def inspect(self, frame, threshold):
        with self.lock:
            people = self.people.predict(frame, classes=[0], conf=0.35, device="cpu",
                                         imgsz=640, verbose=False)[0]
            height, width = frame.shape[:2]
            observations = []
            for box in people.boxes.xyxy.tolist():
                left, top, right, bottom = map(int, box)
                crop = frame[max(0, top):min(height, bottom+1),
                             max(0, left):min(width, right+1)]
                if crop.size == 0:
                    continue
                result = self.model.predict(crop, device="cpu", imgsz=640,
                                            conf=threshold, verbose=False)[0]
                observations.append({result.names[int(i)] for i in result.boxes.cls.tolist()})
            return observations
