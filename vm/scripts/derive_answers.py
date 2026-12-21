#!/usr/bin/env python3
"""Reads dns.log on stdin, derives the 10 answers the same way a real
analyst would, prints them as a JSON object keyed by question number."""
import base64
import json
import sys
from collections import Counter


def apex(qname: str) -> str:
    parts = qname.split(".")
    return ".".join(parts[-2:])


log = sys.stdin.read()
lines = [l for l in log.strip().split("\n") if l]

apex_count = Counter()
ip_for_apex = {}
label_sets = {}
for l in lines:
    parts = dict(p.split("=") for p in l.split()[1:])
    ip, q = parts["src"], parts["qname"]
    a = apex(q)
    apex_count[a] += 1
    ip_for_apex.setdefault(a, set()).add(ip)
    label = q.split(".")[0]
    label_sets.setdefault(a, []).append((l.split()[0], label))

total = len(lines)
distinct_apex = len(apex_count)
busiest = apex_count.most_common(1)[0][0]

tunnel_domain = None
for a, labs in label_sets.items():
    ips = ip_for_apex[a]
    lens = {len(x[1]) for x in labs}
    if len(ips) == 1 and len(lens) == 1 and next(iter(lens)) > 12 and a != busiest:
        tunnel_domain = a
        break

tunnel_ip = next(iter(ip_for_apex[tunnel_domain]))
tlabs = sorted(label_sets[tunnel_domain])
label_count = len(tlabs)
label_len = len(tlabs[0][1])
concatenated = "".join(l[1] for l in tlabs)
pad = (-len(concatenated)) % 8
decoded = base64.b32decode(concatenated + "=" * pad).decode().rstrip(" ")

answers = {
    1: total, 2: distinct_apex, 3: busiest, 4: tunnel_domain, 5: tunnel_ip,
    6: label_count, 7: label_len, 8: decoded, 9: busiest, 10: f"{tunnel_ip}|{tunnel_domain}",
}
print(json.dumps({str(k): str(v) for k, v in answers.items()}))
