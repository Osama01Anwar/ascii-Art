# utils/helpers.py
"""
Utility functions: save outputs, terminal size detection, FPS meter.
"""

import os
import time
import shutil
from pathlib import Path
from typing import Optional

from config.settings import cfg


# ─── Terminal size ────────────────────────────────────────────────────────────

def terminal_size() -> tuple[int, int]:
    """Returns (cols, rows) of the current terminal."""
    s = shutil.get_terminal_size(fallback=(120, 50))
    return s.columns, s.lines - 4   # reserve a few lines for status


# ─── Output directory ─────────────────────────────────────────────────────────

def ensure_output_dir() -> Path:
    p = Path(cfg.output_dir)
    p.mkdir(parents=True, exist_ok=True)
    return p


# ─── Save helpers ─────────────────────────────────────────────────────────────

def save_txt(lines: list[str], stem: str) -> str:
    out = ensure_output_dir() / f"{stem}.txt"
    out.write_text("\n".join(lines), encoding="utf-8")
    return str(out)

def save_html(html: str, stem: str) -> str:
    out = ensure_output_dir() / f"{stem}.html"
    out.write_text(html, encoding="utf-8")
    return str(out)


# ─── FPS counter ──────────────────────────────────────────────────────────────

class FPSMeter:
    """Rolling-window FPS counter."""

    def __init__(self, window: int = 30):
        self.window     = window
        self._stamps: list[float] = []

    def tick(self):
        now = time.perf_counter()
        self._stamps.append(now)
        if len(self._stamps) > self.window:
            self._stamps.pop(0)

    @property
    def fps(self) -> float:
        if len(self._stamps) < 2:
            return 0.0
        return (len(self._stamps) - 1) / (self._stamps[-1] - self._stamps[0])

    def label(self) -> str:
        return f"{self.fps:.1f} FPS"


# ─── Unique filename ──────────────────────────────────────────────────────────

def timestamped_stem(prefix: str) -> str:
    ts = time.strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{ts}"