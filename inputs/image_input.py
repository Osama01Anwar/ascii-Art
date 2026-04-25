# inputs/image_input.py
"""
Image Input Handler
Supports: JPEG, PNG, BMP, TIFF, WebP, GIF (first frame)
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Optional

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".webp", ".gif"}


class ImageInput:
    def __init__(self, path: str):
        p = Path(path).expanduser().resolve()
        if not p.exists():
            raise FileNotFoundError(f"Image not found: {p}")
        if p.suffix.lower() not in SUPPORTED_EXTS:
            raise ValueError(f"Unsupported format: {p.suffix}")
        self.path  = p
        self._data: Optional[np.ndarray] = None

    def load(self) -> np.ndarray:
        """Returns BGR numpy array."""
        frame = cv2.imread(str(self.path), cv2.IMREAD_COLOR)
        if frame is None:
            raise IOError(f"OpenCV could not read: {self.path}")
        self._data = frame
        return frame

    @property
    def shape(self):
        if self._data is None:
            self.load()
        return self._data.shape      # (H, W, 3)

    def close(self):
        self._data = None