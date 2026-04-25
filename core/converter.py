# core/converter.py
"""
ASCII Conversion Engine
Frame (BGR numpy array) → ASCII string / colored lines
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional

from config.settings import ASCII_PALETTES, cfg
from core.accelerator import hw


class ASCIIConverter:
    """Stateless converter: converts a single BGR frame to ASCII text."""

    def __init__(
        self,
        cols:    int   = None,
        rows:    int   = None,
        palette: str   = None,
        colored: bool  = None,
        invert:  bool  = None,
    ):
        self.cols    = cols    or cfg.default_width
        self.rows    = rows    or cfg.default_height
        self.palette = ASCII_PALETTES.get(palette or cfg.palette, ASCII_PALETTES["detailed"])
        self.colored = colored if colored is not None else cfg.colored
        self.invert  = invert  if invert  is not None else cfg.invert

    # ─── Main Entry ───────────────────────────────────────────────────────────

    def convert(self, frame_bgr: np.ndarray) -> List[str]:
        """
        Returns list of strings, one per row.
        Each string is a plain ASCII row (no color).
        """
        small  = hw.resize_frame(frame_bgr, self.cols, self.rows)
        gray   = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

        if self.invert:
            gray = 255 - gray

        indices = hw.pixels_to_indices(gray, len(self.palette))
        lines   = ["".join(self.palette[indices[r, c]] for c in range(self.cols))
                   for r in range(self.rows)]
        return lines

    def convert_colored(
        self, frame_bgr: np.ndarray
    ) -> List[List[Tuple[str, Tuple[int, int, int]]]]:
        """
        Returns list of rows; each row is list of (char, (r, g, b)) tuples.
        """
        small   = hw.resize_frame(frame_bgr, self.cols, self.rows)
        gray    = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        rgb     = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

        if self.invert:
            gray = 255 - gray

        indices = hw.pixels_to_indices(gray, len(self.palette))

        rows = []
        for r in range(self.rows):
            row = []
            for c in range(self.cols):
                char  = self.palette[indices[r, c]]
                color = tuple(int(x) for x in rgb[r, c])   # (R,G,B)
                row.append((char, color))
            rows.append(row)
        return rows

    def to_plain_string(self, frame_bgr: np.ndarray) -> str:
        return "\n".join(self.convert(frame_bgr))

    def to_html(self, frame_bgr: np.ndarray) -> str:
        """Produce a self-contained HTML page with colored ASCII."""
        colored_rows = self.convert_colored(frame_bgr)
        spans = []
        for row in colored_rows:
            line = ""
            for char, (r, g, b) in row:
                safe = char.replace("&", "&amp;").replace("<", "&lt;")
                line += f'<span style="color:rgb({r},{g},{b})">{safe}</span>'
            spans.append(line)

        body = "<br>".join(spans)
        return (
            "<!DOCTYPE html><html><head>"
            "<style>body{background:#000;font-family:monospace;font-size:8px;line-height:1;}</style>"
            "</head><body>" + body + "</body></html>"
        )

    # ─── Palette preview ──────────────────────────────────────────────────────

    @staticmethod
    def list_palettes() -> List[str]:
        return list(ASCII_PALETTES.keys())