# core/renderer.py
"""
Terminal renderer — converts ASCII frames to Rich markup and prints them.
"""

import sys
from typing import List, Tuple

from rich.console import Console
from rich.text import Text


class TerminalRenderer:
    """Renders colored ASCII art rows into the terminal using Rich."""

    def __init__(self, console: Console):
        self.console = console

    # ─── Plain render ─────────────────────────────────────────────────────────

    def render_plain(self, lines: List[str], theme_color: str = "bright_green"):
        """Print plain ASCII with a single theme color."""
        text = Text()
        for line in lines:
            text.append(line + "\n", style=theme_color)
        self.console.print(text, end="")

    # ─── Colored render ───────────────────────────────────────────────────────

    def render_colored(
        self, rows: List[List[Tuple[str, Tuple[int, int, int]]]]
    ):
        """Print true-color ASCII using per-character RGB."""
        text = Text()
        for row in rows:
            for char, (r, g, b) in row:
                text.append(char, style=f"rgb({r},{g},{b})")
            text.append("\n")
        self.console.print(text, end="")

    # ─── Live frame (overwrite) ───────────────────────────────────────────────

    def render_frame_live(
        self,
        rows: List[List[Tuple[str, Tuple[int, int, int]]]],
        frame_no: int,
        fps_info: str = "",
    ):
        """
        Overwrite the terminal in place for live webcam / video preview.
        Moves cursor to top-left and reprints each line.
        """
        # ANSI: cursor to top-left
        sys.stdout.write("\033[H")
        # Status bar
        status = f"\033[90m[FRAME:{frame_no:06d}] {fps_info}\033[0m\n"
        sys.stdout.write(status)

        for row in rows:
            for char, (r, g, b) in row:
                sys.stdout.write(f"\033[38;2;{r};{g};{b}m{char}\033[0m")
            sys.stdout.write("\n")
        sys.stdout.flush()

    def clear_screen(self):
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()