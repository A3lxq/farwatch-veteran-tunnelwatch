#!/bin/bash
set -e
: "${CTF_SECRET:?CTF_SECRET must be set}"
export CTF_SECRET
exec python3 /app/app.py
