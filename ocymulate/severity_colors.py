from __future__ import annotations

from .colors import C, color

SEV_CLR = {
    "Critical": C.RED + C.BOLD,
    "High":     C.RED,
    "Medium":   C.ORANGE,
    "Low":      C.GREEN,
}


def sev_color(sev: str) -> str:
    return SEV_CLR.get(sev, C.WHITE)


def risk_color(score: int) -> str:
    if score >= 85: return C.RED + C.BOLD
    if score >= 65: return C.RED
    if score >= 40: return C.ORANGE
    if score > 0:   return C.YELLOW
    return C.DIM


def risk_bar(score: int, width: int = 24) -> str:
    filled = int((score / 100) * width)
    empty  = width - filled
    clr    = risk_color(score)
    return color("█" * filled, clr) + color("░" * empty, C.DIM)
