"""Open an OpenCV camera for the batch 16 detector."""

from collections.abc import Iterator
from contextlib import contextmanager

from vision_interface.cubevision_adapter import CubevisionSource
from vision_interface.scene import Mission


@contextmanager
def open_camera(index: int = 0, *, buffered_frames: int, mission: Mission | str | None = None) -> Iterator[CubevisionSource]:
    """Drain the measured driver queue before each read. Batch 16 used 1280 × 720."""
    import cv2

    if buffered_frames < 0:
        raise ValueError("buffered_frames must be non-negative")
    cap = cv2.VideoCapture(index)
    try:
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open camera {index}")
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        def grab_frame():
            for _ in range(buffered_frames):
                if not cap.grab():
                    raise RuntimeError(f"Cannot grab a frame from camera {index}")
            ok, frame = cap.read()
            if not ok or frame is None:
                raise RuntimeError(f"Cannot read a frame from camera {index}")
            return frame

        yield CubevisionSource(grab_frame, mission=mission)
    finally:
        cap.release()
