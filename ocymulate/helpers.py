from __future__ import annotations

import os
from datetime import datetime, timezone

from .colors import C, color

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input(color("\n  [↩] Press Enter to continue...", C.YELLOW))


def print_header(title: str):
    print()
    print(color("─" * 62, C.CYAN))
    print(color("  " + title, C.BOLD + C.CYAN))
    print(color("─" * 62, C.CYAN))


def section(title: str):
    print()
    print(color("  ┌─ " + title, C.YELLOW + C.BOLD))


def row(key: str, val, width: int = 24, val_color=None):
    vc  = val_color or C.WHITE
    pad = width - len(str(key))
    print("  " + color("│", C.YELLOW) + "  " +
          color(str(key) + ":" + " " * max(pad, 1), C.CYAN) +
          color(str(val), vc))


def ok(msg: str):
    print("  " + color("[✔]", C.GREEN) + "  " + color(msg, C.WHITE))


def err(msg: str):
    print("  " + color("[✘]", C.RED) + "  " + color(msg, C.RED))


def warn(msg: str):
    print("  " + color("[!]", C.ORANGE) + "  " + color(msg, C.YELLOW))


def nfo(msg: str):
    print("  " + color("[*]", C.CYAN) + "  " + color(msg, C.DIM + C.WHITE))


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def now_ts() -> str:
    return datetime.now().strftime("%H:%M:%S")
