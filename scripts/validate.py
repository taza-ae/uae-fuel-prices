#!/usr/bin/env python3
"""Check data/prices.csv: header, one row per month with no gaps, sane prices, sources present.
Exits with an error message on the first problem. Standard library only."""
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEADER = ["month", "super98", "special95", "eplus91", "diesel", "vat_included",
          "source_name", "source_url", "archive_url", "check_name", "check_url", "note"]


def fail(msg):
    sys.exit("prices.csv: " + msg)


def next_month(m):
    y, mo = int(m[:4]), int(m[5:])
    return f"{y + mo // 12}-{mo % 12 + 1:02d}"


with open(os.path.join(ROOT, "data", "prices.csv"), newline="", encoding="utf-8") as f:
    rd = csv.reader(f)
    head = next(rd)
    if head != HEADER:
        fail(f"header is {head}, expected {HEADER}")
    rows = [dict(zip(HEADER, r)) for r in rd]

if rows[0]["month"] != "2015-08":
    fail("must start at 2015-08")
for i, r in enumerate(rows):
    m = r["month"]
    if i and m != next_month(rows[i - 1]["month"]):
        fail(f"row {i + 2}: {m} does not follow {rows[i - 1]['month']}")
    p = {}
    for g in ("super98", "special95", "eplus91", "diesel"):
        try:
            p[g] = float(r[g])
        except ValueError:
            fail(f"{m}: {g} is not a number: {r[g]!r}")
        if not 1.0 <= p[g] <= 8.0:
            fail(f"{m}: {g} {p[g]} is out of range")
        if r[g] != f"{p[g]:.2f}":
            fail(f"{m}: {g} must have two decimals: {r[g]!r}")
    if not p["super98"] > p["special95"] > p["eplus91"]:
        fail(f"{m}: expected Super 98 > Special 95 > E-Plus 91")
    if r["vat_included"] != ("yes" if m >= "2018-01" else "no"):
        fail(f"{m}: vat_included should be {'yes' if m >= '2018-01' else 'no'}")
    if not r["source_url"].startswith("http") or not r["source_name"]:
        fail(f"{m}: source missing")
    if r["archive_url"] and not r["archive_url"].startswith("https://web.archive.org/"):
        fail(f"{m}: archive_url must be a Wayback Machine link")

print(f"ok: {len(rows)} months, {rows[0]['month']} to {rows[-1]['month']}")
