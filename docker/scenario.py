"""
Deterministic scenario generator for farwatch-veteran-tunnelwatch.

A synthetic DNS query log: ordinary resolution traffic to common
domains, a decoy domain legitimately queried very often by one host
(a software-update checker -- high volume, but completely normal,
short labels), and one real DNS-tunneling channel: a single internal
host repeatedly querying long, high-entropy base32-encoded subdomain
labels under one attacker-controlled domain, encoding an exfiltrated
message chunk by chunk. Fixed seed -> identical content and ground
truth every boot; only flag VALUES differ per team.
"""
import base64
import random

random.seed(20261221)

COMMON_DOMAINS = ["example.com", "mail.example.com", "cdn.assets.io", "api.weatherapp.io", "news.example.net"]
DECOY_DOMAIN = "swvendor.io"      # legit, high query volume, short labels -- Q3/Q9
DECOY_IP = "10.2.0.15"
TUNNEL_DOMAIN = "exfil-relay.net"   # the real tunnel -- Q4/Q10
TUNNEL_IP = "10.2.0.88"                              # Q5/Q10
_RAW_MESSAGE = b"finance-q3-draft.pdf:142MB:staged-for-upload"
CHUNK_SIZE = 20  # base32 chars per subdomain label -- long enough to visibly
                 # stand out against normal short DNS labels
# base32 of N bytes (no '=' padding) is ceil(N*8/5) chars; that's an exact
# multiple of CHUNK_SIZE=20 (and needs no '=' padding at all) when N is a
# multiple of 25 -- pad with trailing spaces to the next multiple of 25.
_pad = (-len(_RAW_MESSAGE)) % 25
SECRET_MESSAGE = _RAW_MESSAGE + b" " * _pad


def _ts(off):
    h = 1 + off // 3600
    m = (off % 3600) // 60
    s = off % 60
    return f"2026-11-09T{h:02d}:{m:02d}:{s:02d}Z"


def _b32_chunks(data: bytes, size: int):
    encoded = base64.b32encode(data).decode().rstrip("=")
    return [encoded[i:i + size] for i in range(0, len(encoded), size)]


def build_log():
    rows = []  # (t, ip, qname)
    t = 0
    for _ in range(60):
        t += random.randint(5, 40)
        ip = f"10.2.0.{random.randint(20, 200)}"
        rows.append((t, ip, random.choice(COMMON_DOMAINS)))

    # decoy: one host, many queries, same domain, short/normal labels
    dt = 0
    for _ in range(50):
        dt += random.randint(3, 10)
        label = random.choice(["check", "ping", "poll", "v2"])
        rows.append((dt + 500, DECOY_IP, f"{label}.{DECOY_DOMAIN}"))

    # the real tunnel: one host, high-entropy base32 chunks as subdomains
    chunks = _b32_chunks(SECRET_MESSAGE, CHUNK_SIZE)
    tt = 2000
    for chunk in chunks:
        tt += random.randint(2, 5)
        rows.append((tt, TUNNEL_IP, f"{chunk}.{TUNNEL_DOMAIN}"))

    rows.sort(key=lambda r: r[0])
    lines = [f"{_ts(t)} src={ip} qname={qname}" for (t, ip, qname) in rows]
    log_text = "\n".join(lines) + "\n"

    def apex(qname: str) -> str:
        parts = qname.split(".")
        return ".".join(parts[-2:]) if len(parts) >= 2 else qname

    total_lines = len(lines)
    distinct_apex = len({apex(q) for (_, _, q) in rows})

    from collections import Counter
    apex_query_count = Counter(apex(q) for (_, _, q) in rows)
    busiest_apex = apex_query_count.most_common(1)[0][0]
    assert busiest_apex == DECOY_DOMAIN, "decoy domain must be the single busiest apex for Q3 to be unambiguous"

    tunnel_rows = [(t, ip, q) for (t, ip, q) in rows if apex(q) == TUNNEL_DOMAIN]
    tunnel_label_count = len(tunnel_rows)
    label_lengths = {q.split(".")[0] and len(q.split(".")[0]) for (_, _, q) in tunnel_rows}
    assert len(label_lengths) == 1, "every tunnel label must be the same fixed length for Q7 to have one answer"
    label_len = next(iter(label_lengths))

    ordered_chunks = [q.split(".")[0] for (t, ip, q) in tunnel_rows]  # already time-sorted
    padded = "".join(ordered_chunks)
    pad_len = (-len(padded)) % 8
    decoded = base64.b32decode(padded + "=" * pad_len).decode()
    assert decoded == SECRET_MESSAGE.decode(), "re-assembled/decoded tunnel payload must match the original secret"
    decoded = decoded.rstrip(" ")  # trailing pad added only to make every label CHUNK_SIZE long
    assert decoded == _RAW_MESSAGE.decode()

    answers = {
        1: str(total_lines),
        2: str(distinct_apex),
        3: busiest_apex,
        4: TUNNEL_DOMAIN,
        5: TUNNEL_IP,
        6: str(tunnel_label_count),
        7: str(label_len),
        8: decoded,
        9: busiest_apex,
        10: f"{TUNNEL_IP}|{TUNNEL_DOMAIN}",
    }
    return log_text, answers


LOG_TEXT, ANSWERS = build_log()

QUESTIONS = {
    1: "How many total log lines are in dns.log?",
    2: "How many distinct apex domains (the last two labels, e.g. example.com) appear overall?",
    3: "Which single apex domain receives the most queries overall?",
    4: "A different apex domain is queried with unusually long, high-entropy-looking subdomain labels, all from one host. "
       "Which apex domain is that?",
    5: "Which single internal source IP is issuing those queries?",
    6: "How many distinct subdomain labels (queries) were made under that domain?",
    7: "Every one of those labels is the exact same fixed length. What is that length, in characters?",
    8: "Concatenate those labels in the order they were queried and Base32-decode the result (strip/add '=' padding as needed). "
       "Submit the decoded ASCII string.",
    9: "Submit the apex domain from Q3 again here, to confirm it's high-volume but NOT a tunnel (short, non-random labels).",
    10: "Submit the tunnel as '<ip>|<domain>'.",
}
