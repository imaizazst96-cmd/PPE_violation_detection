from threading import Lock

from huggingface_hub import hf_hub_download
from ultralytics import YOLO

ITEMS = ("helmet", "goggles", "glove")


class Detector:
    def __init__(self):
        weights = hf_hub_download(
            "keremberke/yolov8n-protective-equipment-detection", "best.pt",
            revision="feb721107b161f6fd7f32e687222b1e313f2a788",
        )
        self.model = YOLO(weights, task="detect")
        self.lock = Lock()
        required = set(ITEMS) | {"no_" + item for item in ITEMS}
        if not required.issubset(self.model.names.values()):
            raise ValueError("Checkpoint labels do not match the configured PPE classes.")

    def inspect(self, frame, threshold):
        with self.lock:
            result = self.model.predict(frame, device="cpu", imgsz=640, conf=threshold,
                                        verbose=False)[0]
            keep = [i for i, box in enumerate(result.boxes)
                    if result.names[int(box.cls.item())].removeprefix("no_") in ITEMS]
            result = result[keep]
            labels = [result.names[int(i)] for i in result.boxes.cls.tolist()]
            flags = sorted({name[3:] for name in labels if name.startswith("no_")})
            return flags, labels, result.plot() if flags else None
