# inputs/webcam_input.py
"""
Webcam / Camera Input Handler
Supports USB webcams, built-in cameras, and IP camera RTSP/HTTP streams.
"""

import cv2
import numpy as np
from typing import Iterator, Tuple, Optional


class WebcamInput:
    def __init__(self, source: int | str = 0, fps: int = 30):
        """
        source: camera index (0, 1, …) or RTSP/HTTP URL string
        fps:    requested capture frame rate
        """
        self.source = source
        self.fps    = fps
        self._cap:  Optional[cv2.VideoCapture] = None

    def open(self):
        self._cap = cv2.VideoCapture(self.source)
        if not self._cap.isOpened():
            raise IOError(
                f"Cannot open camera source: {self.source}\n"
                "Check that the device is connected and not in use."
            )
        # Apply hints (may be ignored by driver)
        self._cap.set(cv2.CAP_PROP_FPS, self.fps)
        self._cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)   # minimal latency

    def close(self):
        if self._cap and self._cap.isOpened():
            self._cap.release()
        self._cap = None

    # ─── Metadata ─────────────────────────────────────────────────────────────

    @property
    def actual_fps(self) -> float:
        if self._cap:
            return self._cap.get(cv2.CAP_PROP_FPS) or float(self.fps)
        return float(self.fps)

    @property
    def width(self) -> int:
        return int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH)) if self._cap else 0

    @property
    def height(self) -> int:
        return int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) if self._cap else 0

    def list_cameras(self) -> list[int]:
        """Return indices of available cameras (up to 10)."""
        available = []
        for i in range(10):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available.append(i)
            cap.release()
        return available

    # ─── Streaming ────────────────────────────────────────────────────────────

    def frames(self) -> Iterator[Tuple[int, np.ndarray]]:
        """Yields (frame_index, bgr_frame) indefinitely until closed."""
        if self._cap is None:
            self.open()
        idx = 0
        while True:
            ok, frame = self._cap.read()
            if not ok:
                # Try to reconnect once (useful for IP cameras)
                self.open()
                ok, frame = self._cap.read()
                if not ok:
                    break
            yield idx, frame
            idx += 1

    # ─── Context manager ──────────────────────────────────────────────────────

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, *_):
        self.close()