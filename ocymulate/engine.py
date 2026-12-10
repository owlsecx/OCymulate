from __future__ import annotations

import configparser
import json
import os
import socket
import tempfile
from ipaddress import ip_address
from typing import Any

from .banner import banner
from .colors import C, color
from .constants import CONFIG_FILE, PRIVATE_NETS, REPORT_DIR
from .helpers import clear, err, nfo, ok, print_header, row, warn
from .utilities import abs_path

def load_config() -> dict:
    cfg_path = abs_path(CONFIG_FILE)
    defaults = {
        "report_dir": abs_path(REPORT_DIR),
    }
    if not os.path.exists(cfg_path):
        return defaults
    try:
        cp = configparser.ConfigParser()
        cp.read(cfg_path)
        if cp.has_section("ocymulate"):
            for k in defaults:
                if cp.has_option("ocymulate", k):
                    defaults[k] = cp.get("ocymulate", k)
    except Exception:
        pass
    return defaults


def save_config(cfg: dict):
    cfg_path = abs_path(CONFIG_FILE)
    cp = configparser.ConfigParser()
    cp["ocymulate"] = {k: str(v) for k, v in cfg.items()}
    try:
        with open(cfg_path, "w") as f:
            cp.write(f)
        ok(f"Config saved → {cfg_path}")
    except Exception as e:
        err(f"Could not save config: {e}")


def config_interactive():
    clear(); banner()
    print_header("Configuration")
    cfg = load_config()
    print()
    nfo("Current configuration:")
    row("report_dir", cfg.get("report_dir", abs_path(REPORT_DIR)))
    print()

    if _prompt_bool("Edit configuration?", False):
        print()
        nfo("Storage path (press Enter to keep current):")
        new_dir = _prompt("Reports output directory",
                          cfg.get("report_dir", abs_path(REPORT_DIR)))
        new_dir = os.path.expanduser(new_dir.strip())
        if new_dir:
            try:
                os.makedirs(new_dir, exist_ok=True)
                cfg["report_dir"] = os.path.abspath(new_dir)
                ok(f"Reports directory set → {cfg['report_dir']}")
            except Exception as e:
                err(f"Cannot create directory: {e} — keeping current path")
        save_config(cfg)


def atomic_write_json(path: str, data: Any):
    d = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception:
        try: os.remove(tmp)
        except Exception: pass
        raise


def atomic_write_text(path: str, text: str):
    d = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", suffix=".txt", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    except Exception:
        try: os.remove(tmp)
        except Exception: pass
        raise


def is_private_or_localhost(host: str) -> bool:
    try:
        ip = ip_address(host)
        return any(ip in n for n in PRIVATE_NETS)
    except Exception:
        try:
            for info in socket.getaddrinfo(host, None):
                if any(ip_address(info[4][0]) in n for n in PRIVATE_NETS):
                    return True
            return False
        except Exception:
            return False


def safe_guard(host: str, unsafe_external: bool):
    if is_private_or_localhost(host):
        return
    if unsafe_external:
        warn(f"UNSAFE-EXTERNAL requested for: {host}")
        nfo("Type ALLOW-EXTERNAL to proceed (authorized purple-team only).")
        try:
            ans = input(color("  [»] Confirmation: ", C.YELLOW)).strip()
        except EOFError:
            ans = ""
        if ans != "ALLOW-EXTERNAL":
            err("External target blocked — confirmation not provided.")
            raise SystemExit(1)
        warn("External target allowed after explicit confirmation.")
        return
    err(f"External target blocked by safety policy: {host}")
    nfo("Default: localhost/private only. External requires --unsafe-external + confirmation.")
    raise SystemExit(1)


from typing import Dict, List, Tuple

from .event_logging import log_event

def simulate_full_chain(
    target: str,
    ports: List[int],
    url: str,
    http_count: int,
    dns_domain: str,
    dns_count: int,
    rounds: int,
    threads: int,
    timeout: float,
    banner_grab: bool,
    keep_artifact: bool,
    jitter: Tuple[float, float],
    unsafe_external: bool,
    logs: List[Dict],
    dry_run: bool = False,
):
    simulate_recon(target, ports, logs,
                   threads=threads, timeout=timeout,
                   banner_grab=banner_grab, jitter=jitter,
                   unsafe_external=unsafe_external, dry_run=dry_run)

    simulate_http_beacon(url, http_count, logs,
                         jitter=jitter, method_mix=True,
                         unsafe_external=unsafe_external, dry_run=dry_run)

    simulate_dns_beacon(dns_domain, dns_count, logs,
                        jitter=jitter,
                        unsafe_external=unsafe_external, dry_run=dry_run)

    if dry_run:
        log_event(logs, "Obfuscation", "T1027",
                  "DRY-RUN obfuscation artifact (not written)", "Low",
                  {"dry_run": True})
    else:
        simulate_obfuscation(logs, rounds=rounds,
                             keep_artifact=keep_artifact, jitter=jitter)


import uuid

from .helpers import clear, nfo, print_header, section, warn

DEFAULT_PORTS   = [22, 80, 443, 445, 3389]


DEFAULT_JITTER  = (0.2, 1.2)


def _prompt(label: str, default: str = "") -> str:
    hint = f" [{default}]" if default else ""
    val  = input(color("  [»] ", C.YELLOW) +
                 color(f"{label}{hint}: ", C.WHITE)).strip()
    return val if val else default


def _prompt_int(label: str, default: int) -> int:
    raw = _prompt(label, str(default))
    try:    return max(1, int(raw))
    except: return default


def _prompt_bool(label: str, default: bool = False) -> bool:
    d   = "Y/n" if default else "y/N"
    raw = input(color("  [»] ", C.YELLOW) +
                color(f"{label} [{d}]: ", C.WHITE)).strip().lower()
    if not raw: return default
    return raw in ("y","yes","1","true")


def _run_header(title: str, unsafe: bool):
    print_header(title)
    if unsafe:
        warn("EXTERNAL TARGET MODE — ensure you have explicit authorization!")
    else:
        nfo("Safety policy active — localhost/private targets only.")
    print()


def module_recon(unsafe: bool = False):
    dry = os.environ.get("OCYMULATE_DRY_RUN") == "1"
    clear(); banner()
    _run_header("Recon Simulation  [T1046]", unsafe)

    target  = _prompt("Target host/IP", "127.0.0.1")
    ports_s = _prompt("Ports (space-separated)", "22 80 443 445 3389")
    threads = _prompt_int("Threads", 64)
    timeout = float(_prompt("Timeout (s)", "1.0"))
    banner_g= _prompt_bool("Banner grab")

    try:
        ports = [int(p) for p in ports_s.split() if p.isdigit()]
    except Exception:
        ports = DEFAULT_PORTS

    logs   = []
    run_id = str(uuid.uuid4())
    print()
    simulate_recon(target, ports, logs,
                   threads=threads, timeout=timeout,
                   banner_grab=banner_g, jitter=DEFAULT_JITTER,
                   unsafe_external=unsafe)

    print_summary(logs, run_id, "recon")
    print()
    if _prompt_bool("Save report?", True):
        save_md = _prompt_bool("Save Markdown too?")
        section("Saving")
        save_report(logs, run_id, "recon", save_md=save_md)


def module_http(unsafe: bool = False):
    dry = os.environ.get("OCYMULATE_DRY_RUN") == "1"
    clear(); banner()
    _run_header("HTTP Beacon Simulation  [T1071.001]", unsafe)

    url    = _prompt("Target URL", "http://127.0.0.1:8080/")
    count  = _prompt_int("Beacon count", 5)
    mix    = _prompt_bool("Mix GET/POST?", True)

    logs   = []
    run_id = str(uuid.uuid4())
    print()
    simulate_http_beacon(url, count, logs,
                         jitter=DEFAULT_JITTER,
                         method_mix=mix,
                         unsafe_external=unsafe)

    print_summary(logs, run_id, "http")
    print()
    if _prompt_bool("Save report?", True):
        save_md = _prompt_bool("Save Markdown too?")
        section("Saving")
        save_report(logs, run_id, "http", save_md=save_md)


def module_dns(unsafe: bool = False):
    dry = os.environ.get("OCYMULATE_DRY_RUN") == "1"
    clear(); banner()
    _run_header("DNS Beacon Simulation  [T1071.004]", unsafe)

    domain = _prompt("Base domain", "localhost")
    count  = _prompt_int("Query count", 5)

    logs   = []
    run_id = str(uuid.uuid4())
    print()
    simulate_dns_beacon(domain, count, logs,
                        jitter=DEFAULT_JITTER,
                        unsafe_external=unsafe)

    print_summary(logs, run_id, "dns")
    print()
    if _prompt_bool("Save report?", True):
        save_md = _prompt_bool("Save Markdown too?")
        section("Saving")
        save_report(logs, run_id, "dns", save_md=save_md)


def module_obfuscation():
    clear(); banner()
    print_header("Obfuscation Simulation  [T1027]")
    nfo("Creates a benign encoded artifact — no executable, no payload.")
    print()

    rounds = _prompt_int("Encoding rounds (1–6)", 2)
    keep   = _prompt_bool("Keep artifact for inspection?")

    logs   = []
    run_id = str(uuid.uuid4())
    print()
    simulate_obfuscation(logs, rounds=rounds,
                         keep_artifact=keep, jitter=DEFAULT_JITTER)

    print_summary(logs, run_id, "obfuscate")
    print()
    if _prompt_bool("Save report?", True):
        save_md = _prompt_bool("Save Markdown too?")
        section("Saving")
        save_report(logs, run_id, "obfuscate", save_md=save_md)


def module_full_chain(unsafe: bool = False):
    dry = os.environ.get("OCYMULATE_DRY_RUN") == "1"
    clear(); banner()
    _run_header("Full Chain Simulation", unsafe)
    nfo("Runs: Recon → HTTP Beacon → DNS Beacon → Obfuscation")
    print()

    target     = _prompt("Recon target", "127.0.0.1")
    ports_s    = _prompt("Recon ports", "22 80 443 445 3389")
    http_url   = _prompt("HTTP beacon URL", "http://127.0.0.1:8080/")
    http_count = _prompt_int("HTTP beacon count", 3)
    dns_domain = _prompt("DNS beacon domain", "localhost")
    dns_count  = _prompt_int("DNS beacon count", 3)
    rounds     = _prompt_int("Obfuscation rounds", 2)
    threads    = _prompt_int("Recon threads", 64)

    try:
        ports = [int(p) for p in ports_s.split() if p.isdigit()]
    except Exception:
        ports = DEFAULT_PORTS

    logs   = []
    run_id = str(uuid.uuid4())
    print()

    simulate_full_chain(
        target=target, ports=ports,
        url=http_url, http_count=http_count,
        dns_domain=dns_domain, dns_count=dns_count,
        rounds=rounds, threads=threads,
        timeout=1.0, banner_grab=False,
        keep_artifact=False,
        jitter=DEFAULT_JITTER,
        unsafe_external=unsafe, logs=logs, dry_run=dry)

    print_summary(logs, run_id, "full")
    print()
    if _prompt_bool("Save report?", True):
        save_md = _prompt_bool("Save Markdown too?")
        section("Saving")
        save_report(logs, run_id, "full", save_md=save_md)


import csv
import platform
import sys
from datetime import datetime
from typing import Dict, List

from .constants import APP_NAME, EXPECTED_DETECTIONS, MITRE_MAP, REPORT_DIR, VERSION
from .helpers import now_iso, ok, print_header, row, section
from .risk_scoring import compute_risk
from .severity_colors import risk_bar, risk_color, sev_color

def host_metadata() -> Dict:
    return {
        "hostname": socket.gethostname(),
        "platform": platform.platform(),
        "python":   sys.version.split()[0],
        "user":     os.environ.get("USER") or os.environ.get("USERNAME") or "unknown",
    }


def build_report(run_id: str, profile: str, logs: List[Dict]) -> Dict:
    sev_summary: Dict[str, int] = {}
    for e in logs:
        s = e.get("severity","Medium")
        sev_summary[s] = sev_summary.get(s, 0) + 1
    risk = compute_risk(logs)
    return {
        "tool":            APP_NAME,
        "version":         VERSION,
        "run_id":          run_id,
        "generated_utc":   now_iso(),
        "profile":         profile,
        "host":            host_metadata(),
        "total_events":    len(logs),
        "severity_summary":sev_summary,
        "risk":            risk,
        "events":          logs,
    }


def report_to_markdown(report: Dict) -> str:
    lines = [
        f"# {report['tool']} Report",
        "",
        f"- **Version:** {report['version']}",
        f"- **Run ID:** `{report['run_id']}`",
        f"- **Generated:** {report['generated_utc']}",
        f"- **Profile:** `{report['profile']}`",
        "",
        "## Risk",
        f"- **Score:** {report['risk']['risk_score']}/100",
        f"- **Level:** {report['risk']['risk_level']}",
        "",
        "## Severity Summary",
    ]
    ss = report.get("severity_summary", {})
    for k in ("Critical","High","Medium","Low"):
        if k in ss:
            lines.append(f"- **{k}:** {ss[k]}")
    lines += [
        "",
        "## Events",
        "",
        "| Time | Module | Technique | Severity | Action |",
        "|---|---|---|---|---|",
    ]
    for e in report.get("events", [])[:50]:
        lines.append(
            f"| {e['time']} | {e['module']} | {e['technique']} "
            f"| {e['severity']} | {e['action']} |"
        )
    return "\n".join(lines)


def print_summary(logs: List[Dict], run_id: str, profile: str):
    risk = compute_risk(logs)
    score = risk["risk_score"]
    level = risk["risk_level"]
    rclr  = risk_color(score)

    print_header(f"Simulation Summary — {profile}")

    section("Risk Assessment")
    print("  " + color("│", C.YELLOW) + "  " +
          color("Score  ", C.CYAN) + risk_bar(score) +
          color(f"  {score}/100", rclr) +
          color(f"  [{level}]", rclr))

    section("Severity Breakdown")
    sev_counts: Dict[str, int] = {}
    for e in logs:
        s = e.get("severity","Medium")
        sev_counts[s] = sev_counts.get(s, 0) + 1

    for sev in ("Critical","High","Medium","Low"):
        cnt  = sev_counts.get(sev, 0)
        sclr = sev_color(sev) if cnt else C.DIM
        row(sev, cnt, val_color=sclr)
    row("Total events", len(logs))

    section("Session")
    row("Run ID",  run_id[:20] + "…")
    row("Profile", profile, val_color=C.MAGENTA)


def save_report(logs: List[Dict], run_id: str, profile: str,
                save_md: bool = False, save_csv: bool = True) -> str:
    report   = build_report(run_id, profile, logs)
    # Attach MITRE coverage + expected detections (defensive reporting)
    techs = sorted({e.get("technique") for e in logs if e.get("technique")})
    report["mitre_coverage"] = [
        {"module": k, **v} for k, v in MITRE_MAP.items()
        if v["technique"] in techs or not techs
    ]
    report["expected_detections"] = EXPECTED_DETECTIONS
    report["focus"] = "C2 beacon BAS (HTTP/DNS/recon) — use OChain for host propagation"
    _cfg     = load_config()
    out_dir  = _cfg.get("report_dir", abs_path(REPORT_DIR))
    os.makedirs(out_dir, exist_ok=True)
    ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
    base     = os.path.join(out_dir, f"ocymulate_{profile}_{run_id[:8]}_{ts}")

    json_path = base + ".json"
    atomic_write_json(json_path, report)
    ok(f"JSON report  →  {json_path}")

    if save_csv:
        csv_path = base + "_events.csv"
        fields = ["time", "module", "technique", "severity", "action", "score"]
        with open(csv_path, "w", newline="", encoding="utf-8") as cf:
            w = csv.DictWriter(cf, fieldnames=fields, extrasaction="ignore")
            w.writeheader()
            w.writerows(logs)
        ok(f"CSV events   →  {csv_path}")
        mitre_csv = base + "_mitre.csv"
        with open(mitre_csv, "w", newline="", encoding="utf-8") as cf:
            rows = [{"module": k, **v} for k, v in MITRE_MAP.items()]
            w = csv.DictWriter(cf, fieldnames=["module", "technique", "tactic", "name"])
            w.writeheader()
            w.writerows(rows)
        ok(f"CSV MITRE    →  {mitre_csv}")

    if save_md:
        md_path = base + ".md"
        atomic_write_text(md_path, report_to_markdown(report))
        ok(f"Markdown     →  {md_path}")

    return json_path


from .optional_deps import requests

import random
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from .optional_deps import HAS_REQUESTS
from .constants import USER_AGENTS
from .helpers import err, nfo, now_iso, section
from .utilities import clamp, randstr, sha256_bytes

def simulate_recon(
    target: str,
    ports: List[int],
    logs: List[Dict],
    threads: int = 64,
    timeout: float = 1.0,
    banner_grab: bool = False,
    jitter: Tuple[float, float] = (0.02, 0.12),
    unsafe_external: bool = False,
    dry_run: bool = False,
):
    safe_guard(target, unsafe_external)
    section("Recon Simulation  [MITRE T1046]")
    nfo(f"Target: {target}  |  Ports: {len(ports)}  |  Threads: {threads}  |  "
        f"{'DRY-RUN' if dry_run else 'LIVE-SIM'}")
    print()

    ports = sorted(set(int(p) for p in ports if 1 <= int(p) <= 65535))
    if dry_run:
        for port in ports[: min(20, len(ports))]:
            log_event(logs, "Recon", "T1046",
                      f"DRY-RUN would probe {target}:{port}",
                      "Low", {"target": target, "port": port, "dry_run": True})
        return

    def probe(port: int):
        start = time.time()
        s     = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        hit   = False
        grab  = b""
        try:
            if s.connect_ex((target, port)) == 0:
                hit = True
                if banner_grab:
                    try:
                        s.settimeout(0.4)
                        grab = s.recv(64) or b""
                    except Exception:
                        pass
        except Exception:
            pass
        finally:
            try: s.close()
            except Exception: pass
        time.sleep(random.uniform(*jitter))
        return port, hit, grab, int((time.time() - start) * 1000)

    with ThreadPoolExecutor(max_workers=int(clamp(threads, 1, 512))) as ex:
        futs = [ex.submit(probe, p) for p in ports]
        for fut in as_completed(futs):
            port, hit, grab, dur_ms = fut.result()
            if hit:
                details = {"target": target, "port": port, "duration_ms": dur_ms}
                if banner_grab and grab:
                    details["banner_hex"] = grab[:64].hex()
                log_event(logs, "Recon", "T1046",
                          f"Port {port} open on {target}",
                          "High", details)


def simulate_http_beacon(
    url: str,
    count: int,
    logs: List[Dict],
    jitter: Tuple[float, float] = (0.8, 2.4),
    method_mix: bool = True,
    unsafe_external: bool = False,
    dry_run: bool = False,
):
    try:
        host = url.split("://", 1)[-1].split("/")[0].split("@")[-1].split(":")[0]
        safe_guard(host, unsafe_external)
    except SystemExit:
        raise
    except Exception:
        if not unsafe_external:
            err("Cannot validate URL host — blocked by safety policy.")
            return

    section("HTTP Beacon Simulation  [MITRE T1071.001]")
    nfo(f"URL: {url}  |  Count: {count}  |  "
        f"{'DRY-RUN' if dry_run else 'LIVE-SIM'}")
    print()

    if dry_run or not HAS_REQUESTS:
        beacon_id = randstr(12)
        for i in range(count):
            method = "POST" if (method_mix and i % 3 == 0) else "GET"
            log_event(logs, "C2", "T1071.001",
                      f"DRY-RUN beacon {i+1}/{count}  {method}  (not sent)",
                      "Medium",
                      {"url": url, "method": method, "dry_run": True,
                       "beacon_id": beacon_id})
            time.sleep(random.uniform(*jitter) * 0.2)
        if not HAS_REQUESTS and not dry_run:
            log_event(logs, "C2", "T1071.001",
                      "HTTP engine unavailable (requests not installed)", "Low")
        return

    session   = requests.Session()
    beacon_id = randstr(12)

    for i in range(count):
        ua      = random.choice(USER_AGENTS)
        headers = {"User-Agent": ua, "Accept": "*/*",
                   "Cache-Control": "no-cache", "Pragma": "no-cache"}
        params  = {"id": beacon_id, "seq": i + 1, "d": randstr(6)}
        body    = {"id": beacon_id, "seq": i + 1, "nonce": randstr(8)}

        try:
            if method_mix and random.random() < 0.35:
                r = session.post(url, params=params, json=body,
                                 headers=headers, timeout=8)
                method = "POST"
            else:
                r = session.get(url, params=params,
                                headers=headers, timeout=8)
                method = "GET"

            sev = "High" if 200 <= r.status_code < 300 else "Medium"
            log_event(logs, "C2", "T1071.001",
                      f"Beacon {i+1}/{count}  {method}  HTTP {r.status_code}",
                      sev,
                      {"url": url, "method": method,
                       "status": r.status_code, "user_agent": ua})
        except Exception as e:
            log_event(logs, "C2", "T1071.001",
                      f"Beacon {i+1}/{count}  failed",
                      "Low", {"url": url, "error": str(e)})
        time.sleep(random.uniform(*jitter))


def simulate_dns_beacon(
    domain: str,
    count: int,
    logs: List[Dict],
    jitter: Tuple[float, float] = (0.3, 1.2),
    unsafe_external: bool = False,
    dry_run: bool = False,
):
    section("DNS Beacon Simulation  [MITRE T1071.004]")
    nfo(f"Domain: {domain}  |  Count: {count}  |  "
        f"{'DRY-RUN' if dry_run else 'LIVE-SIM'}")
    print()
    if dry_run:
        beacon_id = randstr(8)
        for i in range(count):
            sub = f"{beacon_id}-{i+1}.{domain}"
            log_event(logs, "C2", "T1071.004",
                      f"DRY-RUN DNS resolve {sub} (not queried)",
                      "Medium", {"domain": sub, "dry_run": True})
            time.sleep(random.uniform(*jitter) * 0.2)
        return

    beacon_id = randstr(10)
    for i in range(count):
        q     = f"{beacon_id}.{i+1}.{domain}".strip(".")
        start = time.time()
        try:
            socket.getaddrinfo(q, None)
            dur_ms = int((time.time() - start) * 1000)
            log_event(logs, "C2", "T1071.004",
                      f"DNS query {i+1}/{count}: {q}",
                      "Medium",
                      {"query": q, "duration_ms": dur_ms})
        except Exception as e:
            dur_ms = int((time.time() - start) * 1000)
            log_event(logs, "C2", "T1071.004",
                      f"DNS query {i+1}/{count}: failed (expected in lab)",
                      "Low",
                      {"query": q, "error": str(e), "duration_ms": dur_ms})
        time.sleep(random.uniform(*jitter))


def simulate_obfuscation(
    logs: List[Dict],
    rounds: int = 2,
    keep_artifact: bool = False,
    jitter: Tuple[float, float] = (0.1, 0.3),
):
    import base64 as b64_mod

    section("Obfuscation Simulation  [MITRE T1027]")
    nfo(f"Encoding rounds: {rounds}  |  Keep artifact: {keep_artifact}")
    print()

    tmp_dir = os.environ.get("TEMP", "/tmp")
    name    = f"ocym_{randstr(6)}.bin"
    path    = os.path.join(tmp_dir, name)

    content = f"OCYMULATE_SAFE_{now_iso()}_{randstr(8)}".encode("utf-8")
    orig_hash = sha256_bytes(content)

    data = content
    for _ in range(int(clamp(rounds, 1, 6))):
        key   = os.urandom(1)[0]
        xored = bytes([b ^ key for b in data])
        data  = b64_mod.b64encode(xored) + os.urandom(random.randint(8, 24))

    with open(path, "wb") as f:
        f.write(data)

    log_event(logs, "Obfuscation", "T1027",
              f"Encoded artifact created: {name}",
              "High",
              {"path": path, "rounds": rounds,
               "orig_sha256": orig_hash, "size": len(data)})

    time.sleep(random.uniform(*jitter))

    if keep_artifact:
        log_event(logs, "Obfuscation", "T1027",
                  f"Artifact kept for inspection: {path}",
                  "Medium", {"path": path})
    else:
        try:
            os.remove(path)
            log_event(logs, "Obfuscation", "T1027",
                      f"Artifact cleaned up: {name}",
                      "Low", {"path": path})
        except Exception as e:
            log_event(logs, "Obfuscation", "T1027",
                      "Artifact removal failed",
                      "Low", {"path": path, "error": str(e)})
