#!/usr/bin/env python3
# main.py
"""
ASCII Vision — Entry Point
Usage:
    python main.py                     # interactive menu
    python main.py image <path>        # direct image conversion
    python main.py video <path>        # direct video conversion
    python main.py webcam [index]      # live webcam ASCII
"""

import sys
import time
import signal
import os

# ── make sure the project root is on the path ─────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

# ── imports ───────────────────────────────────────────────────────────────────
from config.settings     import cfg, ASCII_PALETTES, THEMES
from core.converter      import ASCIIConverter
from core.accelerator    import hw
from core.renderer       import TerminalRenderer
from inputs.image_input  import ImageInput
from inputs.video_input  import VideoInput
from inputs.webcam_input import WebcamInput
from utils.helpers       import (
    terminal_size, save_txt, save_html,
    FPSMeter, timestamped_stem,
)
import ui


# ─── Signal handling ──────────────────────────────────────────────────────────

_running = True

def _handle_sig(*_):
    global _running
    _running = False

signal.signal(signal.SIGINT,  _handle_sig)
signal.signal(signal.SIGTERM, _handle_sig)


# ─── Mode: Image ──────────────────────────────────────────────────────────────

def run_image(path: str):
    global _running
    _running = True

    ui.section("IMAGE MODE")

    cols, rows = terminal_size()
    ui.info(f"Terminal size detected: {cols}×{rows}")
    ui.info(f"Loading: [bold]{path}[/bold]")

    # ── Load ──
    ui.cli_progress("LOAD", 3, 0, "opening file…")
    img = ImageInput(path)
    time.sleep(0.05)
    ui.cli_progress("LOAD", 3, 1, "decoding pixels…")
    frame = img.load()
    h, w  = frame.shape[:2]
    time.sleep(0.05)
    ui.cli_progress("LOAD", 3, 2, f"source {w}×{h}")
    time.sleep(0.05)
    ui.cli_progress("LOAD", 3, 3, "ready")
    ui.cli_done("loaded", 0.15)

    # ── Convert ──
    t0    = time.perf_counter()
    conv  = ASCIIConverter(cols=cols, rows=rows)
    ui.cli_progress("CONVERT", 2, 0, "mapping pixels…")
    if cfg.colored:
        rows_data = conv.convert_colored(frame)
    else:
        lines = conv.convert(frame)
    ui.cli_progress("CONVERT", 2, 1, "rendering…")
    elapsed = time.perf_counter() - t0
    ui.cli_done("converted", elapsed)

    # ── Render ──
    renderer = TerminalRenderer(ui.console)
    ui.section("OUTPUT")
    if cfg.colored:
        renderer.render_colored(rows_data)
    else:
        renderer.render_plain(lines)

    # ── Save ──
    stem  = timestamped_stem("image")
    saved = []
    if cfg.save_txt:
        if not cfg.colored:
            p = save_txt(lines, stem)
        else:
            flat = ["".join(ch for ch, _ in r) for r in rows_data]
            p = save_txt(flat, stem)
        saved.append(p)
        ui.success(f"TXT saved → {p}")

    if cfg.save_html:
        html = conv.to_html(frame)
        p    = save_html(html, stem)
        saved.append(p)
        ui.success(f"HTML saved → {p}")

    img.close()
    ui.console.print()
    input("  Press [ENTER] to return to menu…")


# ─── Mode: Video ──────────────────────────────────────────────────────────────

def run_video(path: str):
    global _running
    _running = True

    ui.section("VIDEO MODE")
    cols, rows = terminal_size()

    with VideoInput(path) as vid:
        total  = vid.total_frames
        fps    = vid.fps
        ui.info(f"Source  : {path}")
        ui.info(f"Frames  : {total}  |  FPS: {fps:.2f}  |  "
                f"Size: {vid.width}×{vid.height}")
        ui.info(f"ASCII   : {cols}×{rows}  |  Palette: {cfg.palette}")
        ui.console.print()

        mode = ui.prompt("(P)review in terminal / (S)ave to TXT / (B)oth? [P/S/B]").strip().upper()
        preview = mode in ("P", "B")
        save    = mode in ("S", "B")

        conv     = ASCIIConverter(cols=cols, rows=rows)
        renderer = TerminalRenderer(ui.console)
        meter    = FPSMeter()
        txt_lines_all: list[str] = []

        if preview:
            renderer.clear_screen()

        t0 = time.perf_counter()
        try:
            for idx, frame in vid.frames():
                if not _running:
                    break

                if cfg.colored:
                    row_data = conv.convert_colored(frame)
                else:
                    lines = conv.convert(frame)

                if preview:
                    meter.tick()
                    if cfg.colored:
                        renderer.render_frame_live(row_data, idx, meter.label())
                    else:
                        renderer.clear_screen()
                        renderer.render_plain(lines)
                    # throttle to native video fps
                    elapsed = time.perf_counter() - t0
                    expected = idx / fps
                    if elapsed < expected:
                        time.sleep(expected - elapsed)
                else:
                    # Pure conversion — show progress bar
                    ui.cli_progress("CONVERT", total, idx + 1,
                                    f"frame {idx+1}/{total}")

                if save:
                    if cfg.colored:
                        flat = ["".join(ch for ch, _ in r) for r in row_data]
                        txt_lines_all.extend(flat)
                    else:
                        txt_lines_all.extend(lines)
                    txt_lines_all.append("")   # frame separator

        except KeyboardInterrupt:
            pass

        elapsed = time.perf_counter() - t0

        if not preview:
            ui.cli_done("video converted", elapsed)

        if save and txt_lines_all:
            stem = timestamped_stem("video")
            p    = save_txt(txt_lines_all, stem)
            ui.success(f"TXT saved → {p} ({len(txt_lines_all)} lines)")

    ui.console.print()
    input("  Press [ENTER] to return to menu…")


# ─── Mode: Webcam ─────────────────────────────────────────────────────────────

def run_webcam(source: int | str = 0):
    global _running
    _running = True

    ui.section("WEBCAM MODE")
    cols, rows = terminal_size()

    try:
        cam = WebcamInput(source, fps=cfg.webcam_fps)
    except Exception as e:
        ui.error(str(e))
        return

    ui.info(f"Source  : camera [{source}]")
    ui.info(f"ASCII   : {cols}×{rows}  |  Palette: {cfg.palette}")
    ui.info("Press  [Ctrl+C]  to stop streaming.")
    ui.console.print()
    time.sleep(1)

    conv     = ASCIIConverter(cols=cols, rows=rows)
    renderer = TerminalRenderer(ui.console)
    meter    = FPSMeter()

    renderer.clear_screen()

    try:
        with cam:
            for idx, frame in cam.frames():
                if not _running:
                    break
                meter.tick()
                if cfg.colored:
                    row_data = conv.convert_colored(frame)
                    renderer.render_frame_live(row_data, idx, meter.label())
                else:
                    lines = conv.convert(frame)
                    renderer.clear_screen()
                    renderer.render_plain(lines)
    except KeyboardInterrupt:
        pass
    finally:
        _running = True   # reset for menu

    renderer.clear_screen()
    ui.success("Webcam stream ended.")
    ui.console.print()
    input("  Press [ENTER] to return to menu…")


# ─── Settings editor ──────────────────────────────────────────────────────────

def run_settings():
    ui.section("SETTINGS")
    ui.print_settings(hw.backend_name)
    ui.console.print()
    ui.info("Available palettes  : " + ", ".join(ASCII_PALETTES.keys()))
    ui.info("Available themes    : " + ", ".join(THEMES.keys()))
    ui.console.print()

    def _ask(label, current, cast=str):
        val = ui.prompt(f"{label} [{current}] (Enter to keep)").strip()
        if val:
            try:
                return cast(val)
            except Exception:
                ui.warn(f"Invalid value, keeping '{current}'")
        return current

    cfg.default_width  = _ask("Output width  (chars)", cfg.default_width,  int)
    cfg.default_height = _ask("Output height (chars)", cfg.default_height, int)
    cfg.palette        = _ask("Palette",                cfg.palette)
    cfg.theme          = _ask("Theme",                  cfg.theme)

    col_in  = ui.prompt(f"Color mode [{'ON' if cfg.colored else 'OFF'}] (y/n)").strip().lower()
    if col_in in ("y", "n"):
        cfg.colored = col_in == "y"

    inv_in  = ui.prompt(f"Invert [{'ON' if cfg.invert else 'OFF'}] (y/n)").strip().lower()
    if inv_in in ("y", "n"):
        cfg.invert = inv_in == "y"

    gpu_in  = ui.prompt(f"Use GPU [{'ON' if cfg.use_gpu else 'OFF'}] (y/n)").strip().lower()
    if gpu_in in ("y", "n"):
        cfg.use_gpu = gpu_in == "y"

    ui.success("Settings updated.")
    time.sleep(0.8)


# ─── Interactive main menu ────────────────────────────────────────────────────

def interactive_menu():
    while True:
        ui.print_banner(hw.backend_name)
        ui.print_main_menu()

        choice = ui.prompt("SELECT MODE").strip().upper()

        if choice == "1":
            path = ui.prompt("Image path (drag & drop or type)").strip().strip('"\'')
            if path:
                try:
                    run_image(path)
                except Exception as e:
                    ui.error(str(e))
                    input("  [ENTER] to continue…")

        elif choice == "2":
            path = ui.prompt("Video path (drag & drop or type)").strip().strip('"\'')
            if path:
                try:
                    run_video(path)
                except Exception as e:
                    ui.error(str(e))
                    input("  [ENTER] to continue…")

        elif choice == "3":
            src = ui.prompt("Camera index or RTSP URL [0]").strip()
            try:
                src = int(src) if src.isdigit() else (src or 0)
                run_webcam(src)
            except Exception as e:
                ui.error(str(e))
                input("  [ENTER] to continue…")

        elif choice == "4":
            run_settings()

        elif choice == "5":
            ui.print_palette_preview()
            input("  [ENTER] to continue…")

        elif choice in ("Q", "EXIT", "QUIT"):
            ui.console.print()
            ui.console.print("  [dim]Goodbye. Signal lost.[/dim]")
            ui.console.print()
            sys.exit(0)

        else:
            ui.warn(f"Unknown command: '{choice}'")
            time.sleep(0.5)


# ─── Direct CLI entry ─────────────────────────────────────────────────────────

def main():
    args = sys.argv[1:]

    if not args:
        interactive_menu()
        return

    cmd  = args[0].lower()
    rest = args[1:]

    # Lazy init banner
    ui.print_banner(hw.backend_name)

    if cmd == "image" and rest:
        run_image(rest[0])
    elif cmd == "video" and rest:
        run_video(rest[0])
    elif cmd == "webcam":
        src = int(rest[0]) if rest and rest[0].isdigit() else 0
        run_webcam(src)
    else:
        ui.error(f"Unknown command or missing argument: {' '.join(args)}")
        ui.console.print("  Usage: python main.py [image|video|webcam] [path/index]")
        sys.exit(1)


if __name__ == "__main__":
    main()