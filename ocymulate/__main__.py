from __future__ import annotations

import os
import signal
import sys

from .banner import banner
from .cli import export_mitre_coverage, parse_args, run_cli
from .colors import C, color
from .main_menu import main_menu


def main() -> None:
    signal.signal(signal.SIGINT,
                  lambda s, f: (
                      print(color("\n\n  [!]", C.ORANGE) +
                            color(" Interrupted — owlsec.org  🦉\n", C.YELLOW)),
                      sys.exit(0)
                  ))
    try:
        args = parse_args()
        if args.mitre_export:
            banner()
            export_mitre_coverage(args.mitre_export)
            sys.exit(0)
        if args.module:
            sys.exit(run_cli(args))
        if args.dry_run:
            os.environ["OCYMULATE_DRY_RUN"] = "1"
        main_menu()
    except KeyboardInterrupt:
        print(color("\n\n  [✔] Terminated — owlsec.org  🦉\n", C.YELLOW))
    except EOFError:
        print(color("\n\n  [✔] Goodbye! — owlsec.org  🦉\n", C.GREEN))
    except SystemExit as e:
        code = int(str(e)) if str(e).lstrip("-").isdigit() else 0
        sys.exit(code)
    except Exception as e:
        print(color(f"\n  [✘] Fatal error: {e}", C.RED))
        sys.exit(1)


if __name__ == "__main__":
    main()
