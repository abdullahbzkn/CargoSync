import numpy as np
import pytest

from app.services.label_frame_selector import compute_sharpness, select_top_frames


def test_select_top_frames_prefers_sharpest():
    sharp = np.zeros((100, 100, 3), dtype=np.uint8)
    sharp[20:80, 20:80] = 255
    blurry = np.full((100, 100, 3), 128, dtype=np.uint8)

    frames = [(0, blurry), (1, sharp), (2, blurry)]
    selected = select_top_frames(frames, top_n=1)

    assert len(selected) == 1
    assert selected[0].index == 1
    assert selected[0].sharpness > compute_sharpness(blurry)
