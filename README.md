<h1 align="center">🦉 OCymulate</h1>

<p align="center"><b>C2 Beacon Breach & Attack Simulation Engine</b><br/>
safe purple-team BAS · HTTP / DNS beacons · recon · obfuscation · MITRE ATT&CK coverage</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-OAttack-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Deps-stdlib%20(optional%20requests)-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OCymulate/releases/tag/v1.0"><b>⬇️ Download v1.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Run simulations only against systems you own or are explicitly authorised to test. Targets are limited to private / loopback addresses unless you deliberately allow external ones. Unauthorised use is illegal.

---

## 📌 Overview

> 🔓 **OCymulate is fully open source.** The complete source code is published in this
> repository under the GNU GPL-3.0. Nothing is hidden: read it, build it, audit it.

OCymulate is a **safe** breach-and-attack-simulation engine for purple-team
detection testing. It mimics adversary-like behaviour — C2-style HTTP and DNS
beacons, recon, and obfuscation — in a benign, controlled way, then reports MITRE
ATT&CK coverage so you can check that your detections actually fire.

Safety is the default, not an afterthought: targets are restricted to loopback /
private ranges unless you explicitly pass `--unsafe-external` (and type a
confirmation), and `--dry-run` simulates everything with no traffic on the wire
(the session report is still saved).

---

## 💭 Why I built this

Buying a commercial BAS platform to answer "does my SIEM actually catch a DNS beacon?"
felt absurd for the small, repeatable checks I run during a purple-team exercise. I
wanted something I could hand to a blue teamer that would generate exactly the kind of
telemetry they're supposed to alert on — and nothing dangerous. So OCymulate is built
safety-first: it refuses non-private targets unless you really mean it, and `--dry-run`
lets you rehearse the whole chain with zero packets while still producing the ATT&CK
coverage report. The MITRE export is the deliverable I actually care about — it's what
turns "I ran some attacks" into "here are the techniques we exercised and which ones
your detections saw." I keep it deliberately separate from OChain so nobody confuses a
detection-testing beacon simulator with a tool that actually moves across hosts.

---

## ✨ Features

- **Simulation modules** — `recon`, `http`, `dns`, `obfuscation`, and a `full` chain.
- **Safe by default** — private/loopback targets only; external requires an explicit
  flag plus typed confirmation.
- **Dry-run** — simulate with no network traffic (the session report is still saved).
- **MITRE ATT&CK mapping** — per-event technique tagging and a coverage export
  (JSON + CSV).
- **Risk scoring** and a clean session summary.
- **Reports** — JSON and CSV (optional Markdown), saved next to the tool.
- **Interactive TUI** plus a non-interactive CLI for automation / CI.

---

## ⚙️ Requirements

- **Linux**
- Prebuilt binary: no Python needed
- From source: Python 3.8+ (standard library only)
- Optional: [requests](https://pypi.org/project/requests/) for the live HTTP-beacon engine (`pip install ".[http]"`); `--dry-run` works without it

---

## 📥 Install / Download

**Prebuilt Linux x86-64 binary** — download `OCymulate` from the
[v1.0 release](https://github.com/owlsecx/OCymulate/releases/tag/v1.0):

```bash
chmod +x OCymulate
./OCymulate --help
```

**From source:**

```bash
git clone https://github.com/owlsecx/OCymulate.git
cd OCymulate
python3 -m ocymulate --help        # run in place
pip install .                  # or install the `ocymulate` command
```

---

## 🚀 Usage

```bash
OCymulate                                                  # interactive menu
OCymulate --module recon --target 127.0.0.1 --dry-run --yes
OCymulate --module http --url http://10.0.0.5:8080/ --count 5 --yes
OCymulate --module dns --dns-domain lab.internal --yes
OCymulate --module full --dry-run --yes --save-md
OCymulate --mitre-export coverage.json                     # MITRE coverage JSON (+CSV)
OCymulate --version
```

Non-interactive modules require `--yes` to affirm authorised testing. External targets
need `--unsafe-external` plus a typed confirmation.

`--help` lists every option.

---

## 🗂️ Project layout

A Python package (`ocymulate/`):

```
LICENSE
README.md
pyproject.toml
.gitignore
OCymulate.desktop
ocymulate/
ocymulate/__init__.py
ocymulate/__main__.py
ocymulate/banner.py
ocymulate/cli.py
ocymulate/colors.py
ocymulate/constants.py
ocymulate/engine.py
ocymulate/event_logging.py
ocymulate/help.py
ocymulate/helpers.py
ocymulate/main_menu.py
ocymulate/optional_deps.py
ocymulate/risk_scoring.py
ocymulate/severity_colors.py
ocymulate/utilities.py
```

---

## 🔍 Transparency

OCymulate is fully open source: the complete code is in this repository, so you can read
exactly what it does. **No telemetry, no analytics, no licence check-in.** The core uses only the Python standard library; requests is optional (HTTP beacons).
Verify it yourself — read the source.

Release signing, GPL compliance and vulnerability reporting:
[**TRUST.md**](https://github.com/owlsecx/owl-os/blob/main/TRUST.md)

---

## 🤝 Feedback

Found a bug or have an idea? Open an
[issue](https://github.com/owlsecx/OCymulate/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

OCymulate is part of the **OwlSec Toolkit**: 275+ original security and privacy tools,
shipped in [Owl OS](https://github.com/owlsecx/owl-os).

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0](LICENSE).
