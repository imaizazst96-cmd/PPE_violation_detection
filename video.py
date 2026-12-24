import math
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import cv2

MAX_SAMPLES = 120


def samples(upload, interval):
    with TemporaryDirectory() as directory:
        path = Path(directory) / ("input" + Path(upload.name).suffix.lower())
        upload.seek(0)
        with path.open("wb") as target:
            shutil.copyfileobj(upload, target)
        cap = cv2.VideoCapture(str(path))
        try:
            fps = cap.get(cv2.CAP_PROP_FPS)
            count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            if not cap.isOpened() or not math.isfinite(fps) or fps <= 0:
                raise ValueError("Cannot read video timing. Try an H.264 MP4 export.")
            if not math.isfinite(count) or count < 1:
                raise ValueError("Frame count unavailable. Try an H.264 MP4 export.")
            for i in range(MAX_SAMPLES):
                index = round(i * interval * fps)
                if index >= count:
                    break
                if i and not cap.set(cv2.CAP_PROP_POS_FRAMES, index):
                    yield i * interval, None
                    continue
                ok, frame = cap.read()
                yield i * interval, frame if ok else None
        finally:
            cap.release()
