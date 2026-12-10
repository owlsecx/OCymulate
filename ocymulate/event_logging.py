from __future__ import annotations

from typing import Dict, List, Optional

from .colors import C, color
from .constants import SEVERITY_SCORE
from .helpers import now_iso
from .severity_colors import sev_color

def log_event(
    logs: List[Dict],
    module: str,
    technique: str,
    action: str,
    severity: str = "Medium",
    details: Optional[Dict] = None,
) -> Dict:
    severity = severity if severity in SEVERITY_SCORE else "Medium"
    sclr     = sev_color(severity)
    evt = {
        "time":      now_iso(),
        "module":    module,
        "technique": technique,
        "action":    action,
        "severity":  severity,
        "score":     SEVERITY_SCORE[severity],
        "details":   details or {},
    }
    logs.append(evt)
    print(
        "  " + color(f"[{severity:<8}]", sclr) + "  " +
        color(module.ljust(14), C.CYAN) +
        color(technique.ljust(12), C.YELLOW) +
        color("→ ", C.DIM) +
        color(action[:55], C.WHITE)
    )
    return evt
