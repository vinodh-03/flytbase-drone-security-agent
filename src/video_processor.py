from pathlib import Path
import cv2


def extract_frames(video_path: str | Path, every_seconds: int = 3) -> list[dict]:
    """Extract one frame every N seconds and return timestamped RGB images."""
    if every_seconds < 1:
        raise ValueError("every_seconds must be at least 1")

    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise ValueError(f"Could not open video: {video_path}")

    fps = capture.get(cv2.CAP_PROP_FPS) or 25.0
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = frame_count / fps if fps else 0
    step = max(1, int(fps * every_seconds))
    extracted = []
    frame_number = 0

    try:
        while True:
            success, frame = capture.read()
            if not success:
                break
            if frame_number % step == 0:
                seconds = frame_number / fps
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                extracted.append({
                    "frame_number": frame_number,
                    "timestamp": f"{seconds:.2f}s",
                    "image": rgb,
                })
            frame_number += 1
    finally:
        capture.release()

    return extracted
