#!/usr/bin/env python3
"""Add the next month to data/prices.csv once it has been announced.

The UAE Fuel Price Committee announces next month's prices in the last days of each month. Two pages are read:

1. Gulf News, historical fuel rates (https://gulfnews.com/gold-forex/historical-fuel-rates): a table of recent months,
   labelled by the month the prices apply to. This says WHICH month the prices are for.
2. ADNOC Distribution, consumer fuel (https://www.adnocdistribution.ae/en/consumer-fuel): today's pump prices at the
   largest UAE retailer. From the 1st of the month it shows the new prices.

The month is added when both pages give the same four prices. If by the 3rd only one page has them, the month is
added from that page and the note asks for a check by hand. An archived copy of the source page is requested from the
Wayback Machine. Standard library only. Usage: python3 scripts/update.py [--dry-run]
       python3 scripts/update.py --late   exit 1 if it is the 3rd or later and this month is not in the table
"""
import csv
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "prices.csv")
GN = "https://gulfnews.com/gold-forex/historical-fuel-rates"
ADNOC = "https://www.adnocdistribution.ae/en/consumer-fuel"
GRADES = ["super98", "special95", "eplus91", "diesel"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
UA = "Mozilla/5.0 (compatible; uae-fuel-prices; +https://github.com/taza-ae/uae-fuel-prices)"


def log(msg):
    print(msg, flush=True)


def warn(msg):
    print(f"::warning::{msg}", flush=True)


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def next_month(m):
    y, mo = int(m[:4]), int(m[5:])
    return f"{y + mo // 12}-{mo % 12 + 1:02d}"


def fmt(v):
    return f"{float(v):.2f}"


def gulf_news():
    """{ 'YYYY-MM': {grade: 'x.xx'} } from the JSON embedded in the Gulf News page."""
    t = get(GN)
    m = re.search(r'"historicalFuelApiData":"(.*?)(?<!\\)"', t, re.S)
    if not m:
        raise ValueError("historicalFuelApiData not found")
    s = json.loads('"' + m.group(1) + '"')
    out = {}
    for row in re.finditer(r"\{([^{}]*month:[^{}]*)\}", s):
        f = dict(re.findall(r'(\w+):\s*"([^"]*)"', row.group(1)))
        name, year = f["month"].split()
        key = f"{year}-{MONTHS.index(name) + 1:02d}"
        out[key] = {g: fmt(f[g]) for g in GRADES}
    if not out:
        raise ValueError("no rows in historicalFuelApiData")
    return out


def adnoc():
    """Today's four pump prices from ADNOC Distribution, matched by their English labels."""
    t = get(ADNOC)
    labels = {"super98": "Super 98", "special95": "Special 95", "eplus91": "E-Plus 91", "diesel": "Diesel"}
    out = {}
    for m in re.finditer(r'featured-tabs-card__price[^>]*>\s*([\d.]+)\s*<', t):
        after = html.unescape(re.sub(r"<[^>]+>", " ", t[m.end():m.end() + 600]))
        after = re.sub(r"\s+", " ", after)
        for g, lab in labels.items():
            if g not in out and re.search(r"\b" + re.escape(lab) + r"\b", after[:120]):
                out[g] = fmt(m.group(1))
                break
    if len(out) != 4:
        raise ValueError(f"found {sorted(out)} on the ADNOC page")
    return out


def archive(url):
    """Ask the Wayback Machine to save the page now; return the snapshot link, or '' if it did not work."""
    try:
        req = urllib.request.Request("https://web.archive.org/save/" + url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            final = r.geturl()
        if "/web/" in final:
            return final.replace("http://", "https://", 1)
    except Exception as e:  # the archive is often slow; the availability API below may still have it
        log(f"save page now: {e}")
    time.sleep(10)
    try:
        q = "https://archive.org/wayback/available?url=" + urllib.parse.quote(url, safe="")
        snap = json.loads(get(q)).get("archived_snapshots", {}).get("closest", {})
        if snap.get("available"):
            return snap["url"].replace("http://", "https://", 1)
    except Exception as e:
        log(f"availability: {e}")
    return ""


def is_late(last_month, today):
    """True from the 3rd on when the table has no row for the current month."""
    return today.day >= 3 and last_month < today.strftime("%Y-%m")


def main():
    dry = "--dry-run" in sys.argv
    with open(CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        header = list(rows[0].keys())
    target = next_month(rows[-1]["month"])
    today = datetime.now(timezone.utc)
    if "--late" in sys.argv:
        if is_late(rows[-1]["month"], today):
            sys.exit(f"{today:%Y-%m} is not in the table: read the announcement and add the month by hand")
        return
    log(f"last month in the table: {rows[-1]['month']}; looking for {target}")

    gn = ad = None
    try:
        gn = gulf_news().get(target)
        log(f"Gulf News {target}: {gn}")
    except Exception as e:
        warn(f"Gulf News page could not be read: {e}")
    try:
        ad = adnoc()
        log(f"ADNOC Distribution today: {ad}")
    except Exception as e:
        warn(f"ADNOC Distribution page could not be read: {e}")

    this_month = today.strftime("%Y-%m")
    late = this_month == target and today.day >= 3
    row = None
    if gn and ad == gn:
        row = dict(prices=gn, source=("Gulf News, historical fuel rates", GN),
                   check=("ADNOC Distribution, fuel prices", ADNOC), note="Added automatically; both pages agree.")
    elif gn and late:
        row = dict(prices=gn, source=("Gulf News, historical fuel rates", GN), check=("", ""),
                   note="Added automatically from one page; ADNOC Distribution did not match on the 3rd. Check by hand.")
        warn(f"{target} added from Gulf News only")
    elif ad and late and any(ad[g] != fmt(rows[-1][g]) for g in GRADES):
        row = dict(prices=ad, source=("ADNOC Distribution, fuel prices", ADNOC), check=("", ""),
                   note="Added automatically from one page; Gulf News did not list the month by the 3rd. Check by hand.")
        warn(f"{target} added from ADNOC Distribution only")
    elif late:
        warn(f"{target} not found by the 3rd: check by hand")

    if not row:
        log("nothing to add")
        return
    new = {k: "" for k in header}
    new.update(month=target, vat_included="yes", source_name=row["source"][0], source_url=row["source"][1],
               check_name=row["check"][0], check_url=row["check"][1], note=row["note"], **row["prices"])
    if dry:
        log(f"would add: {new}")
        return
    new["archive_url"] = archive(row["source"][1])
    with open(CSV, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=header, lineterminator="\n").writerow(new)
    log(f"added {target}: {row['prices']}")


if __name__ == "__main__":
    main()
