import math
import cv2

LIMIT = 120


def inspect_video(path, detector, progress):
    cap = cv2.VideoCapture(str(path))
    checks = []
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not cap.isOpened() or not math.isfinite(fps) or fps <= 0:
            raise ValueError("Unreadable video timing. Try an H.264 MP4.")
        last = -1
        next_check = 0
        index = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            clock = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
            if not math.isfinite(clock) or clock <= last:
                clock = last + 1 / fps if index else 0
            if clock >= LIMIT:
                return checks, LIMIT
            if clock >= next_check or not checks:
                checks.append((clock, detector.inspect(frame, 0.4)))
                next_check = int(clock) + 1
                progress(int(clock))
            last = clock
            index += 1
        if not checks:
            raise ValueError("No frames could be read.")
        return checks, min(LIMIT, last + 1 / fps)
    finally:
        cap.release()
