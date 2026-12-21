#!/usr/bin/env bash
# remote-provision.sh — runs INSIDE the guest (invoked by provision.sh
# over SSH as ctfbuilder, with sudo). Native build: real Python3 +
# venv + Flask, no Docker anywhere -- a direct translation of this same
# box's own docker/entrypoint.sh (see docker/). No SSH foothold or
# privesc chain in this box -- it's a pure web-based analyst exercise,
# so provisioning is just "install Flask, deploy the app, run it."
#
# Flags are STATIC (same convention as every other VM-distributed
# box): derived once from a fixed release secret at provisioning time.
# Reuses the box's own real flags/generate_flags.py verbatim (scp'd in
# by provision.sh), so there's exactly one place the HMAC formula
# lives, not two.
set -euo pipefail

: "${RELEASE_SECRET:?RELEASE_SECRET must be passed in (never hardcode it here -- this script is public)}"
export CTF_SECRET="$RELEASE_SECRET"

echo "[*] Initializing Farwatch -- Veteran tier (Tunnel Watch)..."

echo "== Python venv + Flask =="
sudo python3 -m venv /opt/venv
sudo /opt/venv/bin/pip install --quiet flask==3.0.3

echo "== App source =="
sudo mkdir -p /opt/app/templates
sudo cp /tmp/app-src/app.py /opt/app/app.py
sudo cp /tmp/app-src/scenario.py /opt/app/scenario.py
sudo cp /tmp/app-src/templates/*.html /opt/app/templates/
sudo cp /tmp/generate_flags.py /opt/generate_flags.py

echo "== Web app: systemd service =="
sudo tee /etc/systemd/system/farwatch-veteran-tunnelwatch-web.service >/dev/null <<EOF
[Unit]
Description=Farwatch -- Tunnel Watch web app
After=network.target

[Service]
Environment=CTF_SECRET=$RELEASE_SECRET
ExecStart=/opt/venv/bin/python3 /opt/app/app.py
WorkingDirectory=/opt/app
Restart=always

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload
sudo systemctl enable --now farwatch-veteran-tunnelwatch-web.service

echo "Provisioning complete."
