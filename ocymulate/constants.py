from __future__ import annotations

from ipaddress import ip_network

APP_NAME    = "OCymulate"


VERSION     = "v1.1"


DEVELOPER   = "khaled.s.haddad"


WEBSITE     = "owlsec.org"


CONFIG_FILE = "ocymulate.cfg"


REPORT_DIR  = "ocymulate_reports"


PRIVATE_NETS = [
    ip_network("10.0.0.0/8"),
    ip_network("172.16.0.0/12"),
    ip_network("192.168.0.0/16"),
    ip_network("127.0.0.0/8"),
    ip_network("169.254.0.0/16"),
    ip_network("::1/128"),
    ip_network("fc00::/7"),
    ip_network("fe80::/10"),
]


USER_AGENTS = [
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
    "curl/8.1.2",
    "Wget/1.21.3 (linux-gnu)",
    "python-requests/2.x",
]


SEVERITY_SCORE = {"Low": 10, "Medium": 35, "High": 70, "Critical": 95}


MITRE_MAP = {
    "recon":       {"technique": "T1046", "tactic": "Discovery",
                    "name": "Network Service Discovery"},
    "http_beacon": {"technique": "T1071.001", "tactic": "Command and Control",
                    "name": "Web Protocols (HTTP/S Beacon Sim)"},
    "dns_beacon":  {"technique": "T1071.004", "tactic": "Command and Control",
                    "name": "DNS (Beacon Sim)"},
    "obfuscation": {"technique": "T1027", "tactic": "Defense Evasion",
                    "name": "Obfuscated Files or Information (Benign)"},
}


EXPECTED_DETECTIONS = [
    {"signal": "Internal TCP connect scan noise to many ports",
     "mitre": "T1046", "source": "NDR / IDS"},
    {"signal": "Periodic HTTP(S) beacon pattern with unique id/seq params",
     "mitre": "T1071.001", "source": "Proxy / NDR / EDR"},
    {"signal": "High-frequency DNS lookups to beacon-style subdomains",
     "mitre": "T1071.004", "source": "DNS / NDR"},
    {"signal": "Encoded/obfuscated artifact creation then cleanup",
     "mitre": "T1027", "source": "EDR / FIM"},
]
