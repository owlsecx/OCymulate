from __future__ import annotations

import argparse
import csv
import textwrap
import uuid
from pathlib import Path
from typing import Dict, List

from .banner import banner
from .engine import atomic_write_json
from .constants import APP_NAME, DEVELOPER, EXPECTED_DETECTIONS, MITRE_MAP, VERSION, WEBSITE
from .event_logging import log_event
from .engine import simulate_full_chain
from .helpers import err, nfo, now_iso, ok
from .engine import DEFAULT_JITTER, DEFAULT_PORTS
from .engine import print_summary, save_report
from .engine import simulate_dns_beacon, simulate_http_beacon, simulate_obfuscation, simulate_recon

def export_mitre_coverage(out_path: str) -> str:
    coverage = [{"module": k, **v} for k, v in MITRE_MAP.items()]
    payload = {
        "tool": APP_NAME, "version": VERSION,
        "developer": DEVELOPER, "website": WEBSITE,
        "generated_utc": now_iso(),
        "focus": "C2 beacon BAS (HTTP/DNS/recon) — distinct from OChain host BAS",
        "mitre_map": coverage,
        "expected_detections": EXPECTED_DETECTIONS,
    }
    path = Path(out_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_json(str(path), payload)
    csv_path = str(path).rsplit(".", 1)[0] + ".csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as cf:
        w = csv.DictWriter(cf, fieldnames=["module", "technique", "tactic", "name"])
        w.writeheader()
        w.writerows(coverage)
    ok(f"MITRE JSON → {path}")
    ok(f"MITRE CSV  → {csv_path}")
    return str(path)


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="OCymulate",
        description=(
            f"OCymulate {VERSION} — C2 Beacon Breach & Attack Simulation Engine\n"
            f"Developer: {DEVELOPER}   Website: {WEBSITE}\n\n"
            "Safe purple-team BAS focused on HTTP/DNS beacons and recon.\n"
            "Distinct from OChain (host propagation: SSH/privesc/shares)."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(f"""
        Examples:
          OCymulate --help
          OCymulate --module recon --target 127.0.0.1 --dry-run --yes
          OCymulate --module full --dry-run --yes
          OCymulate --mitre-export /tmp/ocymulate_mitre.json

        Modules: recon, http, dns, obfuscation, full

        {WEBSITE}  |  {DEVELOPER}
        """),
    )
    p.add_argument("--version", action="version",
                   version=f"OCymulate {VERSION} by {DEVELOPER} — {WEBSITE}")
    p.add_argument("--module", choices=["recon", "http", "dns", "obfuscation", "full"],
                   help="Run a module non-interactively")
    p.add_argument("--target", default="127.0.0.1",
                   help="Target host (private/loopback only by default)")
    p.add_argument("--ports", default="22,80,443,445,3389")
    p.add_argument("--url", default="http://127.0.0.1/")
    p.add_argument("--dns-domain", default="localhost")
    p.add_argument("--count", type=int, default=3, help="Beacon count")
    p.add_argument("--dry-run", action="store_true",
                   help="Simulate without sending network traffic or writing artifacts")
    p.add_argument("--unsafe-external", action="store_true",
                   help="Allow external targets (requires typed ALLOW-EXTERNAL)")
    p.add_argument("--yes", action="store_true",
                   help="Non-interactive affirm authorized testing")
    p.add_argument("--mitre-export", metavar="FILE",
                   help="Export MITRE coverage JSON (+CSV) and exit")
    p.add_argument("--save-md", action="store_true", help="Also write Markdown report")
    return p.parse_args()


def run_cli(args: argparse.Namespace) -> int:
    banner()
    if not args.yes:
        err("Non-interactive --module requires --yes (affirm authorized testing).")
        return 2
    ports = [int(x) for x in args.ports.split(",") if x.strip().isdigit()]
    logs: List[Dict] = []
    run_id = str(uuid.uuid4())
    dry = bool(args.dry_run)
    unsafe = bool(args.unsafe_external)
    if dry:
        nfo("DRY-RUN mode: no live probes / beacons / artifact writes.")

    if args.module == "recon":
        simulate_recon(args.target, ports or DEFAULT_PORTS, logs,
                       unsafe_external=unsafe, dry_run=dry)
    elif args.module == "http":
        simulate_http_beacon(args.url, args.count, logs,
                             unsafe_external=unsafe, dry_run=dry)
    elif args.module == "dns":
        simulate_dns_beacon(args.dns_domain, args.count, logs,
                            unsafe_external=unsafe, dry_run=dry)
    elif args.module == "obfuscation":
        if dry:
            log_event(logs, "Obfuscation", "T1027",
                      "DRY-RUN obfuscation artifact (not written)", "Low")
        else:
            simulate_obfuscation(logs, rounds=2, keep_artifact=False)
    elif args.module == "full":
        simulate_full_chain(
            args.target, ports or DEFAULT_PORTS, args.url, args.count,
            args.dns_domain, args.count, 2, 32, 1.0, False, False,
            DEFAULT_JITTER, unsafe, logs, dry_run=dry,
        )

    print_summary(logs, run_id, args.module)
    save_report(logs, run_id, args.module, save_md=args.save_md, save_csv=True)
    return 0
