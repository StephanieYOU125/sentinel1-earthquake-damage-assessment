# Sentinel-1 intensity change after the 2024 Hualien earthquake

At **9 of 12 candidate building locations**, at least one Sentinel-1 observation crossed the 2 dB threshold. Only one location crossed it in both viewing directions. The choice of orbit therefore changes which sites a reviewer would inspect.

[Results and site IDs](results/summary.md) · [Data provenance and workflow](METHODS.md)

## What the satellite recorded

| Relative orbit | Before 3 April (Taiwan time) | After | Channels | Flagged points at 2 dB |
|---|---|---|---|---:|
| Ascending 69 | 27 March 2024 | 8 April 2024 | VV, VH | 3/12 |
| Descending 105 | 29 March 2024 | 10 April 2024 | VV, VH | 7/12 |

Two sites appeared only in ascending observations and six only in descending observations. The exact paired test gives **p = 0.2891**. These few observations provide limited evidence for a systematic difference. The acquisition dates also differ, so the comparison cannot isolate viewing geometry.

## Reproduce the tables

Run from the repository root with Python 3.10 or later. The analysis uses the standard library.

```sh
python3 -m unittest -v
python3 analyze.py
```

The first command checks the archived results and edge cases. The second rebuilds [the summary](results/summary.md). No satellite download is needed for these steps.

| Input | What can be reproduced |
|---|---|
| [Point changes](data/points.csv) | VV, VH and combined counts at 1, 2 and 3 dB for one image pair |
| [Paired counts](data/paired.csv) | Orbit totals, overlap, paired difference and exact McNemar test from the report |

**Interpretation.** The 75% figure describes screening yield among selected sites. It cannot establish damage detection accuracy. The sample lacks independently verified unaffected controls. Demolition and other surface changes may also affect backscatter.

This release starts from exported measurements and reported counts. Raw scenes, image processing, buffer results and independent damage validation are outside the reproducible portion of this release.
