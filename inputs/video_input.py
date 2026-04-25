# inputs/video_input.py
"""
Video Input Handler
Supports any format OpenCV can decode (mp4, avi, mkv, mov, etc.)
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Iterator, Tuple, Optional


class VideoInput:
    def __init__(self, path: str):
        p = Path(path).expanduser().resolve()
        if not p.exists():
            raise FileNotFoundError(f"Video not found: {p}")
        self.path  = p
        self._cap: Optional[cv2.VideoCapture] = None

    def open(self):
        self._cap = cv2.VideoCapture(str(self.path))
        if not self._cap.isOpened():
            raise IOError(f"Cannot open video: {self.path}")

    def close(self):
        if self._cap and self._cap.isOpened():
            self._cap.release()
        self._cap = None

    # ─── Metadata ─────────────────────────────────────────────────────────────

    @property
    def fps(self) -> float:
        self._require_open()
        return self._cap.get(cv2.CAP_PROP_FPS) or 25.0

    @property
    def total_frames(self) -> int:
        self._require_open()
        return int(self._cap.get(cv2.CAP_PROP_FRAME_COUNT))

    @property
    def width(self) -> int:
        self._require_open()
        return int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))

    @property
    def height(self) -> int:
        self._require_open()
        return int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    # ─── Iteration ────────────────────────────────────────────────────────────

    def frames(self) -> Iterator[Tuple[int, np.ndarray]]:
        """Yields (frame_index, bgr_frame)."""
        self._require_open()
        idx = 0
        while True:
            ok, frame = self._cap.read()
            if not ok:
                break
            yield idx, frame
            idx += 1

    def seek(self, frame_no: int):
        self._require_open()
        self._cap.set(cv2.CAP_PROP_POS_FRAMES, frame_no)

    def _require_open(self):
        if self._cap is None or not self._cap.isOpened():
            self.open()

    # ─── Context manager ──────────────────────────────────────────────────────

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, *_):
        self.close()