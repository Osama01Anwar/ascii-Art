# ui/display.py
"""
Sci-Fi Terminal UI — Rich-powered interface with CLI prompt aesthetics.
"""

import time
from typing import Optional
from rich.console import Console
from rich.panel   import Panel
from rich.text    import Text
from rich.table   import Table
from rich.columns import Columns
from rich.rule    import Rule
from rich         import box
from rich.style   import Style

from config.settings import THEMES, cfg


# ─── Console singleton ────────────────────────────────────────────────────────

console = Console(highlight=False)

# ─── Helpers ──────────────────────────────────────────────────────────────────

def _theme():
    return THEMES.get(cfg.theme, THEMES["matrix"])

def _c(key: str) -> str:
    return _theme()[key]

# ─── Banner ───────────────────────────────────────────────────────────────────

ASCII_LOGO = r"""
 █████╗ ███████╗ ██████╗██╗██╗    ██╗   ██╗██╗███████╗██╗ ██████╗ ███╗   ██╗
██╔══██╗██╔════╝██╔════╝██║██║    ██║   ██║██║██╔════╝██║██╔═══██╗████╗  ██║
███████║███████╗██║     ██║██║    ██║   ██║██║███████╗██║██║   ██║██╔██╗ ██║
██╔══██║╚════██║██║     ██║██║    ╚██╗ ██╔╝██║╚════██║██║██║   ██║██║╚██╗██║
██║  ██║███████║╚██████╗██║██║     ╚████╔╝ ██║███████║██║╚██████╔╝██║ ╚████║
╚═╝  ╚═╝╚══════╝ ╚═════╝╚═╝╚═╝      ╚═══╝  ╚═╝╚══════╝╚═╝ ╚═════╝ ╚═╝  ╚═══╝
"""

def print_banner(backend_name: str = "NumPy (CPU)"):
    console.clear()
    console.print(ASCII_LOGO, style=_c("primary"), justify="center")
    console.print(
        f"  [dim]◈ REAL-TIME PIXEL-TO-ASCII ENGINE  ◈  BACKEND:[/dim] "
        f"[bold {_c('primary')}]{backend_name}[/bold {_c('primary')}]",
        justify="center",
    )
    console.print(Rule(style=_c("accent")))
    console.print()

# ─── Menu ─────────────────────────────────────────────────────────────────────

def print_main_menu():
    table = Table(
        box=box.MINIMAL_DOUBLE_HEAD,
        border_style=_c("accent"),
        header_style=f"bold {_c('primary')}",
        show_header=True,
        expand=False,
    )
    table.add_column("KEY", style="bold white", width=6, justify="center")
    table.add_column("MODE",          style=f"bold {_c('primary')}")
    table.add_column("DESCRIPTION",  style="dim white")

    rows = [
        ("[1]", "IMAGE  ",  "Convert a static image file  (JPG/PNG/BMP/WebP/GIF)"),
        ("[2]", "VIDEO  ",  "Convert a video file          (MP4/AVI/MKV/MOV/…)"),
        ("[3]", "WEBCAM ",  "Live ASCII stream from camera"),
        ("[4]", "SETTINGS", "Configure width, palette, theme, hardware"),
        ("[5]", "PALETTE",  "Preview all ASCII palettes"),
        ("[Q]", "QUIT   ",  "Exit ASCII Vision"),
    ]
    for k, m, d in rows:
        table.add_row(k, m, d)

    console.print(
        Panel(
            table,
            title=f"[bold {_c('primary')}]◈ MAIN MENU ◈[/bold {_c('primary')}]",
            border_style=_c("accent"),
            padding=(1, 2),
        )
    )
    console.print()

# ─── Settings panel ───────────────────────────────────────────────────────────

def print_settings(backend_name: str):
    from core.accelerator import hw
    t = Table(box=box.SIMPLE, show_header=False, expand=False, padding=(0, 2))
    t.add_column("KEY",   style=f"bold {_c('accent')}", width=22)
    t.add_column("VALUE", style="white")

    rows = [
        ("Backend",         backend_name),
        ("CPU threads",     str(hw.num_threads)),
        ("GPU enabled",     "✔ YES" if hw.gpu_ok else "✘ NO"),
        ("JIT enabled",     "✔ YES" if hw.jit_ok else "✘ NO"),
        ("Output width",    str(cfg.default_width)),
        ("Output height",   str(cfg.default_height)),
        ("Palette",         cfg.palette),
        ("Theme",           cfg.theme),
        ("Color mode",      "ON" if cfg.colored else "OFF"),
        ("Invert",          "ON" if cfg.invert  else "OFF"),
        ("Save TXT",        "ON" if cfg.save_txt else "OFF"),
        ("Save HTML",       "ON" if cfg.save_html else "OFF"),
    ]
    for k, v in rows:
        t.add_row(k, v)

    console.print(
        Panel(t,
              title=f"[bold {_c('primary')}]◈ CURRENT SETTINGS ◈[/bold {_c('primary')}]",
              border_style=_c("accent"), padding=(1, 2))
    )

# ─── Prompt helpers ───────────────────────────────────────────────────────────

def prompt(msg: str) -> str:
    console.print(f"[bold {_c('accent')}]»[/bold {_c('accent')}] {msg} ", end="")
    return input()

def info(msg: str):
    console.print(f"  [dim]{_c('accent')}::[/dim] {msg}")

def success(msg: str):
    console.print(f"  [bold green]✔[/bold green] {msg}")

def error(msg: str):
    console.print(f"  [bold red]✘[/bold red] {msg}")

def warn(msg: str):
    console.print(f"  [bold yellow]⚠[/bold yellow]  {msg}")

# ─── CLI loading progress ─────────────────────────────────────────────────────

def cli_progress(label: str, total: int, current: int, extra: str = ""):
    """Single-line overwriting progress bar with CLI aesthetics."""
    pct   = current / max(total, 1)
    width = 30
    filled = int(width * pct)
    bar    = "█" * filled + "░" * (width - filled)
    pct_s  = f"{pct*100:5.1f}%"
    console.print(
        f"\r  [bold {_c('primary')}][{bar}][/bold {_c('primary')}] "
        f"[white]{pct_s}[/white] "
        f"[dim]{current}/{total}  {extra}[/dim]",
        end="",
    )

def cli_done(label: str, elapsed: float, saved: Optional[str] = None):
    console.print()
    console.print(
        f"  [bold green]✔ DONE[/bold green] "
        f"[dim]{label} in {elapsed:.2f}s[/dim]"
        + (f"  →  [bold {_c('primary')}]{saved}[/bold {_c('primary')}]" if saved else "")
    )

# ─── Palette preview ──────────────────────────────────────────────────────────

def print_palette_preview():
    from config.settings import ASCII_PALETTES
    console.print(Rule(f"[bold {_c('primary')}]PALETTE PREVIEW[/bold {_c('primary')}]",
                       style=_c("accent")))
    for name, chars in ASCII_PALETTES.items():
        label = f"[bold {_c('primary')}]{name:12s}[/bold {_c('primary')}]"
        console.print(f"  {label} [dim]│[/dim] {chars}")
    console.print()

# ─── Section separator ────────────────────────────────────────────────────────

def section(title: str):
    console.print(Rule(f"[bold {_c('primary')}]{title}[/bold {_c('primary')}]",
                       style=_c("accent")))