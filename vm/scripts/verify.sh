#!/usr/bin/env bash
# verify.sh — proves all 10 flags are reachable, run from the host but
# exercising the guest's own loopback (via SSH) for every step, so any
# NAT/port quirks of this particular qemu test rig never matter --
# what's tested is the same thing a real player would reach once this
# is exported and imported with real (bridged/host-only) networking.
#
# This box has no SSH foothold or privesc chain -- it's a pure
# web-based log-analysis exercise. verify.sh derives each answer from
# the served firewall.log itself (same as a real analyst would) and
# submits it to /answer/<n>, exactly the way a player would.
set -euo pipefail
cd "$(dirname "$0")/.."

KEY="keys/ctfbuilder_ed25519"
PORT=2243
HOST="ctfbuilder@127.0.0.1"
SSH_OPTS=(-i "$KEY" -p "$PORT" -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/dev/null -o ConnectTimeout=10)
RELEASE_SECRET=$(cat ../organizer/release-secret.txt)

SSH() { ssh "${SSH_OPTS[@]}" "$HOST" "$@"; }

check() {
    local n="$1" got="$2"
    local want
    want=$(python3 -c "
import hmac, hashlib
d = hmac.new('$RELEASE_SECRET'.encode(), f'farwatch-veteran-tunnelwatch:$n'.encode(), hashlib.sha256).hexdigest()
print(f'HLC{{{d[:10]}}}')")
    if [ "$got" = "$want" ]; then
        echo "flag $n: OK ($got)"
    else
        echo "flag $n: MISMATCH got='$got' want='$want'" >&2
        exit 1
    fi
}

echo "== Deriving answers from the served firewall.log, like a real analyst would =="
SSH "curl -s http://localhost:5000/dns.log" | python3 "$(dirname "$0")/derive_answers.py" > /tmp/farwatch-answers-farwatch-veteran-tunnelwatch.json
cat /tmp/farwatch-answers-farwatch-veteran-tunnelwatch.json

for n in $(seq 1 10); do
  ANSWER=$(python3 -c "import json; print(json.load(open('/tmp/farwatch-answers-farwatch-veteran-tunnelwatch.json'))['$n'])")
  FLAG=$(printf '%s' "$ANSWER" | SSH "ANSWER=\$(cat); curl -s -X POST --data-urlencode \"answer=\$ANSWER\" http://localhost:5000/answer/$n" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('flag','MISSING'))")
  check "$n" "$FLAG"
done

echo
echo "All 10 flags verified end-to-end."
