"""Rebuild the summary from site measurements and reported paired counts."""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(path):
    with open(path, encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def flags(data, threshold):
    ids = set()
    vv, vh = set(), set()
    for row in data:
        site = row["site"].strip()
        if not site or site in ids:
            raise ValueError("Missing or duplicate site")
        ids.add(site)
        for key, hits in (("vv", vv), ("vh", vh)):
            value = float(row[key])
            if not math.isfinite(value):
                raise ValueError("Missing observation at " + site)
            if abs(value) >= threshold:
                hits.add(site)
    if not ids:
        raise ValueError("No sites")
    return vv, vh, ids


def exact(a, b):
    n = a + b
    return min(1., 2 * sum(math.comb(n, k) for k in range(min(a, b)+1)) / 2**n)


def summarize():
    data = rows(ROOT / "data/points.csv")
    lines = ["# Hualien screening results", "", "## Single image pair · point sampling",
             "", "| Threshold | VV | VH | Either | Flagged sites |",
             "|---|---:|---:|---:|---|"]
    for t in (1, 2, 3):
        v, h, ids = flags(data, t)
        hits = v | h
        names = ", ".join(sorted(hits)) or "None"
        lines.append(f"| {t} dB | {len(v)} | {len(h)} | {len(hits)}/{len(ids)} ({len(hits)/len(ids):.1%}) | {names} |")
    pair, = rows(ROOT / "data/paired.csv")
    both, a, d, neither = [int(pair[k]) for k in
                           ("both", "ascending_only", "descending_only", "neither")]
    n = both + a + d + neither
    if min(a, d, both, neither) < 0 or not n:
        raise ValueError("Invalid contingency table")
    lines.extend(["", "## Two image pairs · reported point counts at 2 dB", "",
                  "| | Descending + | Descending − |", "|---|---:|---:|",
                  f"| Ascending + | {both} | {a} |", f"| Ascending − | {d} | {neither} |", "",
                  f"Ascending {both+a}/{n}, descending {both+d}/{n}, either orbit {both+a+d}/{n} ({(both+a+d)/n:.1%}).",
                  f"Descending minus ascending = {100*(d-a)/n:.1f} percentage points.",
                  f"Exact two-sided McNemar p = {exact(a,d):.4f} ({a+d} discordant sites).",
                  "", "A flag means a change in at least one polarization. Damage status remains unverified."])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.md").write_text(summarize(), encoding="utf-8")
