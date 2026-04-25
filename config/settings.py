# config/settings.py
"""
ASCII Vision — Global Configuration
"""

from dataclasses import dataclass, field
from typing import List

# ─── ASCII Character Palettes ─────────────────────────────────────────────────

ASCII_PALETTES = {
    "standard":   " .:-=+*#%@",
    "detailed":   " .'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$",
    "blocks":     " ░▒▓█",
    "minimal":    " .:+#@",
    "matrix":     " .:+*#01",
    "braille":    " ⠁⠂⠃⠄⠅⠆⠇⠈⠉⠊⠋⠌⠍⠎⠏⠐⠑⠒⠓⠔⠕⠖⠗⠘⠙⠚⠛⠜⠝⠞⠟⠠⠡⠢⠣⠤⠥⠦⠧⠨⠩⠪⠫⠬⠭⠮⠯⠰⠱⠲⠳⠴⠵⠶⠷⠸⠹⠺⠻⠼⠽⠾⠿",
}

# ─── Sci-Fi Color Themes ──────────────────────────────────────────────────────

THEMES = {
    "matrix":    {"primary": "bright_green",  "accent": "green",        "dim": "dark_green"},
    "cyber":     {"primary": "bright_cyan",   "accent": "cyan",         "dim": "blue"},
    "plasma":    {"primary": "bright_magenta","accent": "magenta",      "dim": "dark_magenta"},
    "amber":     {"primary": "bright_yellow", "accent": "yellow",       "dim": "dark_yellow"},
    "ice":       {"primary": "bright_white",  "accent": "bright_blue",  "dim": "blue"},
}

# ─── App Settings ─────────────────────────────────────────────────────────────

@dataclass
class AppConfig:
    # Display
    default_width:    int   = 120
    default_height:   int   = 60
    font_ratio:       float = 0.45          # terminal char height/width ratio
    invert:           bool  = False
    colored:          bool  = True

    # Performance
    use_gpu:          bool  = True          # attempt GPU via CuPy
    use_jit:          bool  = True          # numba JIT for CPU path
    num_threads:      int   = 0             # 0 = auto-detect
    webcam_fps:       int   = 30
    video_fps:        int   = 30

    # Defaults
    palette:          str   = "detailed"
    theme:            str   = "matrix"

    # Output
    output_dir:       str   = "output"
    save_txt:         bool  = True
    save_html:        bool  = False

# ─── Singleton ────────────────────────────────────────────────────────────────

cfg = AppConfig()