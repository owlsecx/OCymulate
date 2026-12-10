from __future__ import annotations

import os
import sys

from .banner import banner
from .colors import C, color
from .engine import config_interactive
from .help import show_help
from .helpers import clear, err, nfo, now_str, pause, warn
from .engine import module_dns, module_full_chain, module_http, module_obfuscation, module_recon

def main_menu():
    # Check for --unsafe-external CLI flag
    unsafe = "--unsafe-external" in sys.argv

    while True:
        clear()
        banner()

        print(color("  " + now_str(), C.DIM))
        if unsafe:
            warn("UNSAFE-EXTERNAL MODE ACTIVE — external targets allowed.")
        else:
            nfo("Safety: localhost/private only. C2 beacon BAS (not OChain host-propagation).")
        if os.environ.get("OCYMULATE_DRY_RUN") == "1":
            nfo("DRY-RUN env active — interactive modules should prefer simulation.")
        print()

        items = [
            ("1", "Recon              ",
             "TCP connect scan  [T1046]",           C.GREEN),
            ("2", "HTTP Beacon        ",
             "C2 HTTP/HTTPS simulation  [T1071.001]",C.GREEN),
            ("3", "DNS Beacon         ",
             "DNS resolution simulation  [T1071.004]",C.GREEN),
            ("4", "Obfuscation        ",
             "Encoded artifact test  [T1027]",      C.CYAN),
            ("5", "Full Chain         ",
             "Run all modules in sequence",          C.MAGENTA),
        ]
        for num, name, desc, clr in items:
            print("  " + color(f"[{num}]", clr) + "  " +
                  color(name, C.WHITE) + " " +
                  color("─ " + desc, C.DIM))

        print()
        print(color("  [C]", C.TEAL if hasattr(C, "TEAL") else C.CYAN) +
              color("  Configuration     ", C.WHITE) +
              color("─ Report storage path", C.DIM))
        print(color("  [H]", C.YELLOW) + color("  Help              ", C.WHITE) +
              color("─ Modules, safety policy, scoring", C.DIM))
        print(color("  [0]", C.RED)    + color("  Exit", C.WHITE))
        print()
        print(color("─" * 62, C.CYAN))

        choice = input(color("\n  [»] Select option: ", C.YELLOW)).strip().upper()

        if choice == "0":
            print(color("\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN))
            sys.exit(0)
        elif choice == "H":
            clear(); banner(); show_help(); pause()
        elif choice == "C":
            config_interactive(); pause()
        elif choice == "1":
            module_recon(unsafe);       pause()
        elif choice == "2":
            module_http(unsafe);        pause()
        elif choice == "3":
            module_dns(unsafe);         pause()
        elif choice == "4":
            module_obfuscation();       pause()
        elif choice == "5":
            module_full_chain(unsafe);  pause()
        else:
            err("Invalid option. Type H for help.")
            pause()
