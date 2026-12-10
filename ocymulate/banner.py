from __future__ import annotations

from .colors import C, color
from .constants import VERSION

def banner():
    print(color(r"""
  ██████╗  ██████╗██╗   ██╗███╗   ███╗██╗   ██╗██╗      █████╗ ████████╗███████╗
 ██╔═══██╗██╔════╝╚██╗ ██╔╝████╗ ████║██║   ██║██║     ██╔══██╗╚══██╔══╝██╔════╝
 ██║   ██║██║      ╚████╔╝ ██╔████╔██║██║   ██║██║     ███████║   ██║   █████╗
 ██║   ██║██║       ╚██╔╝  ██║╚██╔╝██║██║   ██║██║     ██╔══██║   ██║   ██╔══╝
 ╚██████╔╝╚██████╗   ██║   ██║ ╚═╝ ██║╚██████╔╝███████╗██║  ██║   ██║   ███████╗
  ╚═════╝  ╚═════╝   ╚═╝   ╚═╝     ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝   ╚═╝   ╚══════╝
""", C.CYAN))
    print(color(f"      C2 Beacon BAS Engine  {VERSION}  (HTTP/DNS/Recon)", C.MAGENTA))
    print(color("  Purple-team C2 beacon BAS — distinct from OChain host-propagation", C.WHITE))
    print()
    print(color("  Developer : ", C.DIM + C.WHITE) + color("khaled.s.haddad", C.CYAN) +
          color("   |   Website : ", C.DIM + C.WHITE) + color("owlsec.org", C.CYAN))
    print(color("─" * 62, C.CYAN))
    print()
