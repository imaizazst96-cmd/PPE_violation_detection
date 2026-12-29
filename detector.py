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
        self.people = YOLO("yolov8n-pose.pt")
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
            for idx, box in enumerate(people.boxes.xyxy.tolist()):
                left, top, right, bottom = map(int, box)
                crop = frame[max(0, top):min(height, bottom+1),
                             max(0, left):min(width, right+1)]
                if crop.size == 0:
                    continue
                result = self.model.predict(crop, device="cpu", imgsz=640,
                                            conf=threshold, verbose=False)[0]
                labels = {result.names[int(i)] for i in result.boxes.cls.tolist()}
                # Pose landmarks indicate when an inconclusive item merits review.
                # Explicit PPE evidence remains available even for partial poses.
                scores = people.keypoints.conf
                if scores is not None:
                    conf = scores[idx].tolist()
                    for item, points in {"helmet": (0, 1, 2, 3, 4), "goggles": (1, 2),
                                         "glove": (9, 10), "shoes": (15, 16)}.items():
                        if any(conf[j] >= 0.65 for j in points):
                            labels.add("review_" + item)
                    # Recheck unresolved items at a larger apparent scale.
                    # Only accept the target category near its own landmark.
                    xy = people.keypoints.xy[idx].tolist()
                    span = max(right - left, bottom - top)
                    for item, points in {"helmet": (0, 1, 2), "goggles": (1, 2),
                                         "glove": (9, 10), "shoes": (15, 16)}.items():
                        if item in labels or "no_" + item in labels:
                            continue
                        radius = max(32, round(span * 0.18))
                        for j in points:
                            if conf[j] < 0.65:
                                continue
                            x, y = map(int, xy[j])
                            x0, y0 = max(0, x-radius), max(0, y-radius)
                            region = frame[y0:min(height,y+radius), x0:min(width,x+radius)]
                            if not region.size:
                                continue
                            detail = self.model.predict(region, device="cpu", imgsz=640,
                                                        conf=threshold, verbose=False)[0]
                            for hit in detail.boxes:
                                name = detail.names[int(hit.cls.item())]
                                bx, by = hit.xywh[0][:2].tolist()
                                if name in (item, "no_" + item) and max(
                                        abs(x0+bx-x), abs(y0+by-y)) <= radius * 0.75:
                                    labels.add(name)
                            if item in labels or "no_" + item in labels:
                                break
                observations.append(labels)
            return observations
