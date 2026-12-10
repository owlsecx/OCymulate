from __future__ import annotations

from typing import Dict, List

from .utilities import clamp

def compute_risk(logs: List[Dict]) -> Dict:
    if not logs:
        return {"risk_score": 0, "risk_level": "None"}
    total     = sum(e.get("score", 0) for e in logs)
    avg       = int(total / max(1, len(logs)))
    high_cnt  = sum(1 for e in logs if e.get("severity") in ("High","Critical"))
    boost     = clamp(high_cnt * 3, 0, 20)
    score     = clamp(avg + boost, 0, 100)
    if score >= 85:   level = "Critical"
    elif score >= 65: level = "High"
    elif score >= 40: level = "Medium"
    elif score > 0:   level = "Low"
    else:             level = "None"
    return {"risk_score": score, "risk_level": level}
