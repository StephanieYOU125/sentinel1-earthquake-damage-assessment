"""Rebuild matched orbit comparisons from V4 zonal statistics."""
from itertools import product
from math import isfinite
from analyze import ROOT, rows, exact

sites = [f"B{i:02}" for i in range(1, 13)]
channels = list(product(["ASC069", "DESC105"], ["VV", "VH"]))


def report(data):
    values = {}
    for row in data:
        key = (row["Building_ID"], int(row["Radius_m"]), (row["Orbit"], row["Polarization"]))
        signed, magnitude = map(float, (row["Signed_median_dB"], row["Absolute_median_dB"]))
        if (key in values or int(row["Valid_pixels"]) < 1 or not isfinite(signed)
                or not isfinite(magnitude) or magnitude < 0
                or (key[1] == 0 and abs(abs(signed)-magnitude) > 1e-6)):
            raise ValueError(key)
        values[key] = signed, magnitude
    if set(values) != set(product(sites, [0, 10, 20], channels)):
        raise ValueError("Incomplete or unexpected V4 grid")
    lines = ["# V4 · 12 candidate sites", "", "Counts use at least one channel at or above the threshold.", "",
             "| Radius | dB | ASC | DESC | Both | Either |", "|---|---|---|---|---|---|"]
    for radius in [0, 10, 20]:
        for t in [1, 2, 3]:
            a, d = [{s for s in sites if any(values[s,radius,c][1] >= t for c in pair)}
                    for pair in (channels[:2], channels[2:])]
            lines.append(f"| {radius} m | {t} | {len(a)} | {len(d)} | {len(a&d)} | {len(a|d)} |")
            if radius == 0 and t == 2:
                asc, desc = a, d
    lines += ["", "## Signed point changes (dB) and 2 dB flags", "",
              "| Site | ASC VV | ASC VH | DESC VV | DESC VH | Flag |", "|---|---|---|---|---|---|"]
    for s in sites:
        flag = ("Both" if s in asc else "DESC") if s in desc else ("ASC" if s in asc else "Neither")
        numbers = " | ".join(f"{values[s,0,c][0]:+.3f}" for c in channels)
        lines.append(f"| {s} | {numbers} | {flag} |")
    lines += ["", f"Exact paired McNemar test at 2 dB (points), p = {exact(len(asc-desc),len(desc-asc)):.4f}.",
              "Flags use unrounded values. A 0 m radius denotes point sampling. Buffers use the median of absolute changes."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    (ROOT / "results/v4.md").write_text(report(rows(ROOT / "data/v4.csv")), encoding="utf-8")
