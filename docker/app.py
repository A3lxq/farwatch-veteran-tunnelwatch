#!/usr/bin/env python3
"""Farwatch -- Veteran tier: Tunnel Watch. Flask app serving a synthetic
DNS query log and a 10-question analyst-triage form. Each correct
answer reveals that flag number's HLC{} value, computed from CTF_SECRET
via generate_flags.py (same HMAC scheme every other box uses)."""
import os
import sys

from flask import Flask, Response, render_template, request

sys.path.insert(0, "/opt")
from generate_flags import flag_for  # noqa: E402

import scenario  # noqa: E402

CTF_SECRET = os.environ.get("CTF_SECRET")
if not CTF_SECRET:
    print("CTF_SECRET must be set", file=sys.stderr)
    sys.exit(1)


def flag(n: int) -> str:
    return flag_for(n, CTF_SECRET)


app = Flask(__name__)


def normalize(s: str) -> str:
    return s.strip().lower()


@app.route("/")
def index():
    return render_template("index.html", questions=scenario.QUESTIONS)


@app.route("/dns.log")
def dns_log():
    return Response(scenario.LOG_TEXT, mimetype="text/plain")


@app.route("/answer/<int:n>", methods=["POST"])
def answer(n):
    if n not in scenario.ANSWERS:
        return {"error": "no such question"}, 404
    submitted = request.form.get("answer", "")
    expected = scenario.ANSWERS[n]
    if normalize(submitted) == normalize(expected):
        return {"correct": True, "flag": flag(n)}
    return {"correct": False}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
