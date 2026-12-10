from __future__ import annotations

from .colors import C, color

def show_help():
    print()
    print(color("╔" + "═" * 60 + "╗", C.CYAN))
    print(color("║", C.CYAN) +
          color("       OCymulate — Help & Usage                       ", C.BOLD + C.WHITE) +
          color("║", C.CYAN))
    print(color("╠" + "═" * 60 + "╣", C.CYAN))
    sections = [
        ("DESCRIPTION", [
            "OCymulate is a safe Breach & Attack Simulation (BAS)",
            "engine for purple team exercises and detection testing.",
            "All simulations are benign — no real payloads.",
        ]),
        ("SIMULATION MODULES", [
            "[1] Recon        — TCP connect scan (MITRE T1046)",
            "[2] HTTP Beacon  — C2 HTTP/HTTPS simulation (T1071.001)",
            "[3] DNS Beacon   — DNS resolution beacon (T1071.004)",
            "[4] Obfuscation  — Encoded artifact test (T1027)",
            "[5] Full Chain   — Run all modules in sequence",
        ]),
        ("SAFETY POLICY", [
            "Default: localhost and private IPs only.",
            "External targets blocked unless explicitly enabled.",
            "All artifacts are benign and auto-deleted.",
            "No credentials, payloads, or harmful content.",
        ]),
        ("RISK SCORING", [
            "Events are scored by severity:",
            "  Critical=95  High=70  Medium=35  Low=10",
            "Final risk = avg score + high/critical boost",
            "Levels: Critical ≥85  High ≥65  Medium ≥40  Low >0",
        ]),
        ("OUTPUT", [
            "JSON report   — ocymulate_<profile>_<id>_<ts>.json",
            "Markdown      — ocymulate_<profile>_<id>_<ts>.md  (optional)",
            "Saved in configurable directory (default: ocymulate_reports/)",
            "Change path via [C] Configuration in the main menu.",
        ]),
    ]
    for title, lines in sections:
        header_line = "  ┌─ " + title
        padding = 60 - len(header_line)
        print(color("║", C.CYAN) +
              color(header_line, C.YELLOW) +
              " " * max(padding, 0) +
              color("║", C.CYAN))
        for line in lines:
            padded = "  │  " + line
            pad = 60 - len(padded)
            print(color("║", C.CYAN) +
                  color(padded, C.WHITE) +
                  " " * max(pad, 0) +
                  color("║", C.CYAN))
        print(color("║", C.CYAN) + " " * 60 + color("║", C.CYAN))
    print(color("╚" + "═" * 60 + "╝", C.CYAN))
    print()
