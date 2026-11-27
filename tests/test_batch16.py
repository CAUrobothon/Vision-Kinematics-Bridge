from pathlib import Path
from unittest.mock import Mock

import cv2
import pytest

from vision_interface import CubevisionSource, open_camera


def test_default_source_reproduces_run_864():
    sample = Path(__file__).resolve().parents[1] / "examples" / "batch16_run864.png"
    frame = cv2.imread(str(sample))
    scene = CubevisionSource(lambda: frame).get_scene()
    assert scene.image_size_px == (1280, 720)
    assert scene.source == "cubevision:cv.hsv_ranges:batch16"
    # Saved centres and angles, rounded to the same precision as the lab run.
    assert [(c.color.value, *(round(v, 2) for v in c.center_px), round(c.image_angle_deg, 2))
            for c in scene.cubes] == [
        ("red", 39.30, 36.57, 83.66), ("blue", 628.47, 40.93, 17.82),
        ("green", 847.12, 176.44, 24.78), ("red", 795.51, 233.89, 5.19),
        ("green", 494.94, 277.27, 77.47), ("blue", 775.95, 458.29, 30.38),
    ]


def test_camera_is_released_if_buffer_drain_fails(monkeypatch):
    cap = Mock()
    cap.grab.side_effect = [True, False]
    monkeypatch.setattr(cv2, "VideoCapture", lambda index: cap)
    with pytest.raises(RuntimeError, match="Cannot grab"):
        with open_camera(buffered_frames=2) as source:
            source.get_scene()
    cap.read.assert_not_called()
    cap.release.assert_called_once()
