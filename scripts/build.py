#!/usr/bin/env python3
"""Rebuild everything that is derived from data/prices.csv.

- data/prices.json   the same rows as JSON
- img/super98.svg    step chart of Super 98 since August 2015, peak marked
- README.md          the "latest month" lines and the yearly table between the AUTO markers

Standard library only, so the monthly GitHub Action needs no installs.
Usage: python3 scripts/build.py
"""
import csv
import json
import os
import re
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "prices.csv")
GRADES = ["super98", "special95", "eplus91", "diesel"]
LABEL = {"super98": "Super 98", "special95": "Special 95", "eplus91": "E-Plus 91", "diesel": "Diesel"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]

# Taza palette (same as the other taza-ae repos)
NAVY_TOP, NAVY_BOTTOM = "#102a52", "#094a68"
MINT, PALE, WHITE, DIM, GRID = "#7fd6c2", "#cfe8ee", "#ffffff", "#8fb3c4", "#2a5a7a"
CORAL = "#ff7a45"  # the octopus orange, used once: for the peak


def read_rows():
    with open(CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for g in GRADES:
            r[g] = float(r[g])
    return rows


def write_if_changed(path, text):
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if old != text:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote", os.path.relpath(path, ROOT))


def month_name(m):
    y, mo = m.split("-")
    return f"{MONTHS[int(mo) - 1]} {y}"


def short(m):
    y, mo = m.split("-")
    return f"{MONTHS[int(mo) - 1][:3]} {y}"


def build_json(rows):
    out = []
    for r in rows:
        d = {k: r[k] for k in r}
        for g in GRADES:
            d[g] = round(r[g], 2)
        out.append(d)
    write_if_changed(os.path.join(ROOT, "data", "prices.json"), json.dumps(out, ensure_ascii=False, indent=1) + "\n")


def build_svg(rows):
    W, H = 1200, 560
    L, R, T, B = 86, 150, 92, 70
    pw, ph = W - L - R, H - T - B
    vals = [r["super98"] for r in rows]
    lo, hi = 1.0, 5.0
    while max(vals) > hi - 0.2:
        hi += 0.5
    n = len(rows)

    def X(i):
        return L + pw * i / n

    def Y(v):
        return T + ph * (1 - (v - lo) / (hi - lo))

    # step path: each month is a flat segment from its start to the next month's start
    d = [f"M{X(0):.1f},{Y(vals[0]):.1f}"]
    for i, v in enumerate(vals):
        if i:
            d.append(f"V{Y(v):.1f}")
        d.append(f"H{X(i + 1):.1f}")
    line = "".join(d)
    area = line + f"V{Y(lo):.1f}H{X(0):.1f}Z"

    peak_i = max(range(n), key=lambda i: (vals[i], -i))
    last = rows[-1]
    s = []
    s.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
             f'role="img" aria-labelledby="t d">')
    s.append(f'<title id="t">UAE Super 98 petrol price, AED per litre, by month since August 2015</title>')
    s.append(f'<desc id="d">Step chart. Peak {vals[peak_i]:.2f} AED in {month_name(rows[peak_i]["month"])}. '
             f'Latest {vals[-1]:.2f} AED in {month_name(last["month"])}. Data: data/prices.csv. Source: Taza (https://taza.ae).</desc>')
    s.append('<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{NAVY_TOP}"/><stop offset="1" stop-color="{NAVY_BOTTOM}"/></linearGradient>'
             '<linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">'
             f'<stop offset="0" stop-color="{MINT}" stop-opacity=".30"/><stop offset="1" stop-color="{MINT}" stop-opacity="0"/>'
             '</linearGradient></defs>')
    s.append(f'<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>')
    font = 'font-family="Helvetica Neue,Helvetica,Arial,sans-serif"'
    s.append(f'<g {font}>')
    s.append(f'<text x="{L}" y="44" font-size="15" font-weight="700" fill="{MINT}" letter-spacing="1.5">TAZA  ·  UAE FUEL PRICES</text>')
    s.append(f'<text x="{L}" y="72" font-size="24" font-weight="700" fill="{WHITE}">Super 98 petrol, AED per litre, every month since deregulation</text>')
    # grid and y labels
    v = lo
    while v <= hi + 1e-9:
        y = Y(v)
        s.append(f'<line x1="{L}" y1="{y:.1f}" x2="{L + pw}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(f'<text x="{L - 12}" y="{y + 5:.1f}" font-size="14" fill="{DIM}" text-anchor="end">{v:.2f}</text>')
        v += 0.5
    # x labels: every January
    for i, r in enumerate(rows):
        if r["month"].endswith("-01"):
            x = X(i)
            s.append(f'<line x1="{x:.1f}" y1="{T + ph}" x2="{x:.1f}" y2="{T + ph + 6}" stroke="{DIM}" stroke-width="1"/>')
            s.append(f'<text x="{x:.1f}" y="{T + ph + 26}" font-size="14" fill="{DIM}" text-anchor="middle">{r["month"][:4]}</text>')
    s.append(f'<path d="{area}" fill="url(#fill)"/>')
    s.append(f'<path d="{line}" fill="none" stroke="{MINT}" stroke-width="3" stroke-linejoin="round"/>')
    # peak
    px, py = (X(peak_i) + X(peak_i + 1)) / 2, Y(vals[peak_i])
    s.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7" fill="{CORAL}" stroke="{WHITE}" stroke-width="2"/>')
    s.append(f'<text x="{px - 14:.1f}" y="{py - 8:.1f}" font-size="15" font-weight="700" fill="{WHITE}" text-anchor="end">'
             f'Peak {vals[peak_i]:.2f}</text>')
    s.append(f'<text x="{px - 14:.1f}" y="{py + 12:.1f}" font-size="13" fill="{PALE}" text-anchor="end">{short(rows[peak_i]["month"])}</text>')
    # latest
    lx, ly = X(n), Y(vals[-1])
    s.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="5" fill="{WHITE}"/>')
    s.append(f'<text x="{lx + 12:.1f}" y="{ly - 2:.1f}" font-size="20" font-weight="700" fill="{WHITE}">{vals[-1]:.2f}</text>')
    s.append(f'<text x="{lx + 12:.1f}" y="{ly + 17:.1f}" font-size="13" fill="{PALE}">{short(last["month"])}</text>')
    # low point
    low_i = min(range(n), key=lambda i: (vals[i], i))
    qx, qy = (X(low_i) + X(low_i + 1)) / 2, Y(vals[low_i])
    s.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="4" fill="{PALE}"/>')
    s.append(f'<text x="{qx + 10:.1f}" y="{qy + 26:.1f}" font-size="13" fill="{PALE}">Low {vals[low_i]:.2f} · {short(rows[low_i]["month"])}</text>')
    s.append(f'<text x="{L}" y="{H - 18}" font-size="13" fill="{DIM}">Pump prices set by the UAE Fuel Price Committee; VAT 5% included from January 2018.</text>')
    s.append(f'<text x="{W - 24}" y="{H - 18}" font-size="13" font-weight="700" fill="{MINT}" text-anchor="end">Source: Taza · taza.ae</text>')
    s.append('</g></svg>')
    write_if_changed(os.path.join(ROOT, "img", "super98.svg"), "\n".join(s) + "\n")


def fmt_change(a, b):
    d = round(a - b, 2)
    if abs(d) < 0.005:
        return "unchanged"
    return f"{'+' if d > 0 else '−'}{abs(d):.2f}"


def build_readme(rows):
    path = os.path.join(ROOT, "README.md")
    text = open(path, encoding="utf-8").read()
    last, prev = rows[-1], rows[-2]
    latest = [f"**{month_name(last['month'])}**, AED per litre, the same in every emirate:", "",
              "| Grade | Price | Change on the month before |", "|---|---|---|"]
    for g in GRADES:
        latest.append(f"| {LABEL[g]} | **{last[g]:.2f}** | {fmt_change(last[g], prev[g])} |")
    latest += ["", f"Announced by the UAE Fuel Price Committee; source: [{last['source_name']}]({last['source_url']})."]
    text = re.sub(r"(<!-- AUTO:latest -->\n)(?:.*?\n)?(<!-- /AUTO:latest -->)",
                  lambda m: m.group(1) + "\n".join(latest) + "\n" + m.group(2), text, flags=re.S)

    # yearly averages
    years = {}
    for r in rows:
        years.setdefault(r["month"][:4], []).append(r)
    tab = ["| Year | Months | Super 98 | Special 95 | E-Plus 91 | Diesel | Super 98 low – high |",
           "|---|---|---|---|---|---|---|"]
    for y, rs in years.items():
        avg = {g: sum(r[g] for r in rs) / len(rs) for g in GRADES}
        lo_, hi_ = min(r["super98"] for r in rs), max(r["super98"] for r in rs)
        tab.append(f"| {y} | {len(rs)} | {avg['super98']:.2f} | {avg['special95']:.2f} | {avg['eplus91']:.2f} | "
                   f"{avg['diesel']:.2f} | {lo_:.2f} – {hi_:.2f} |")
    text = re.sub(r"(<!-- AUTO:years -->\n)(?:.*?\n)?(<!-- /AUTO:years -->)",
                  lambda m: m.group(1) + "\n".join(tab) + "\n" + m.group(2), text, flags=re.S)
    write_if_changed(path, text)


def main():
    rows = read_rows()
    build_json(rows)
    build_svg(rows)
    build_readme(rows)


if __name__ == "__main__":
    main()
