from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True)
class ScoredFrame:
    index: int
    frame: np.ndarray
    sharpness: float


def compute_sharpness(frame: np.ndarray) -> float:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if len(frame.shape) == 3 else frame
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def select_top_frames(
    frames: list[tuple[int, np.ndarray]],
    *,
    top_n: int,
) -> list[ScoredFrame]:
    if not frames:
        return []

    scored = [
        ScoredFrame(index=index, frame=frame, sharpness=compute_sharpness(frame))
        for index, frame in frames
    ]
    scored.sort(key=lambda item: item.sharpness, reverse=True)
    limit = max(top_n, 1)
    selected = scored[:limit]
    selected.sort(key=lambda item: item.index)
    return selected
