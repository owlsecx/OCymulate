from __future__ import annotations

import hashlib
import os
import random
import string
import sys

def randstr(n: int = 16) -> str:
    return "".join(random.choices(string.ascii_letters + string.digits, k=n))


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def base_dir() -> str:
    return os.path.dirname(sys.executable if is_frozen() else os.path.abspath(__file__))


def abs_path(name: str) -> str:
    return os.path.join(base_dir(), name)
