# Farwatch -- Tunnel Watch (Veteran tier)

![banner](banner.jpeg)

**Difficulty: Veteran tier.** Fourth box of **Farwatch**. Still no live
exploitation -- you're reading a DNS query log.

This box: a synthetic DNS log mixing ordinary resolution traffic with
one decoy domain that's legitimately queried very often (short,
boring labels -- a software-update checker) and one real DNS
tunnel: long, high-entropy Base32-encoded subdomain labels, all from
one internal host, that reassemble into an exfiltrated message when
decoded in order. 10 questions walk you through finding and decoding
it without flagging the noisy-but-innocent decoy.

> See [`STORY.md`](STORY.md) for the case file.

## Running it

Built and provisioned per-team by
[ctf-orchestrator](https://github.com/A3lxq/CTF-orchestrator) (Docker
backend) -- pulled in as a git submodule under
`boxes-src/farwatch-veteran-tunnelwatch/`.

```bash
docker build -t ctf-boxes/farwatch-veteran-tunnelwatch:latest -f docker/Dockerfile .
docker run -d -e CTF_SECRET=<any-string> -p 5000:5000 \
    ctf-boxes/farwatch-veteran-tunnelwatch:latest
```
Then visit `http://localhost:5000/`.

Also available as a standalone VM/OVA -- see [`vm/README.md`](vm/README.md).

## Flags

10 scoring flags, no decoys. `HLC{HMAC-SHA256(secret,
"farwatch-veteran-tunnelwatch:<n>")[:10]}`. Live orchestrator injects a
fresh per-team `CTF_SECRET`; the VM/OVA uses one fixed secret in
`organizer/release-secret.txt` (gitignored) -- check with
`organizer/verify.py`.
