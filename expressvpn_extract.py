"""Generate every ExpressVPN .ovpn file at once, without logging in to their website.

python expressvpn_extract.py
"""
import argparse
import json
import re
import sys
import textwrap
import urllib.request
from pathlib import Path

RAW = "https://raw.githubusercontent.com/qdm12"
SERVERS = RAW + "/gluetun-servers/main/pkg/servers/expressvpn.json"
# Certificates are read at the source: they can change, and a key does not belong in this repo.
SETTINGS = RAW + "/gluetun/master/internal/provider/expressvpn/openvpnconf.go"
TEMPLATE = """client
dev tun
proto udp
remote {host} 1195
resolv-retry infinite
nobind
persist-tun
auth-user-pass
remote-cert-tls server
verify-x509-name Server name-prefix
data-ciphers AES-256-GCM:AES-256-CBC:AES-128-GCM
data-ciphers-fallback AES-256-GCM
auth SHA512
key-direction 1
fragment 1300
mssfix 1200
sndbuf 524288
rcvbuf 524288
explicit-exit-notify
verb 3
{secrets}
"""


def fetch(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read().decode()


def block(tag, label, *bodies, width=64):
    pems = [f"-----BEGIN {label}-----\n{textwrap.fill(b, width)}\n-----END {label}-----" for b in bodies]
    return "\n".join([f"<{tag}>", *pems, f"</{tag}>"])


def shared_secrets(source):
    """Extract the certificates shared by all ExpressVPN customers from gluetun's code."""
    cas = re.search(r"CAs:\s*\[\]string\{(.*?)\}", source, re.S)
    fields = {n: re.search(rf'\b{n}:\s*"([^"]+)"', source) for n in ("Cert", "RSAKey", "TLSAuth")}
    if not cas or not all(fields.values()):
        raise ValueError("certificates not found, gluetun changed its format")
    return "\n".join([
        block("ca", "CERTIFICATE", *re.findall(r'"([^"]+)"', cas[1])),
        block("cert", "CERTIFICATE", fields["Cert"][1]),
        block("key", "RSA PRIVATE KEY", fields["RSAKey"][1]),
        block("tls-auth", "OpenVPN Static key V1", fields["TLSAuth"][1], width=32),
    ])


def file_name(server):
    label = " ".join(filter(None, [server["country"], server.get("city"), server["hostname"].split(".")[0]]))
    return re.sub(r"[^\w-]+", "_", label) + ".ovpn"


def generate(servers, secrets, out):
    servers = [s for s in servers if s["vpn"] == "openvpn" and s.get("udp")]
    if not servers:
        raise ValueError("no server found, gluetun changed its format")
    for server in servers:
        if not re.fullmatch(r"[a-z0-9.-]+", server["hostname"]):
            raise ValueError(f"suspicious server name: {server['hostname']!r}")
    out.mkdir(parents=True, exist_ok=True)
    for server in servers:
        text = TEMPLATE.format(host=server["hostname"], secrets=secrets)
        (out / file_name(server)).write_text(text, encoding="utf-8", newline="\n")
    return len(servers)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=Path("configs"), help="output folder (default: configs)")
    args = parser.parse_args()
    count = generate(json.loads(fetch(SERVERS))["servers"], shared_secrets(fetch(SETTINGS)), args.out)
    print(f"{count} files in {args.out}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Error: {error}")
