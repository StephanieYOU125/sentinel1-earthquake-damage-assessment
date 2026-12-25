# Sentinel-1 intensity change after the 2024 Hualien earthquake

## Expanded inventory · 18 sites\n\n[Coordinates and updated charts](all18/README.md) · [Coordinate CSV](all18/building_geometry.csv)\n\nThe expanded run covers 18 sampling points and 17 polygons. Earlier studies below retain their original samples.\n\n## Eight buildings sampled four ways

[Footprint analysis and reproducible code](footprints/README.md) · [Building-level results](footprints/results.md)

| Sampling method | Centroid | 10 m radius | 20 m radius | Building footprint |
|---|---:|---:|---:|---:|
| Sites reaching 2 dB | 6/8 | 4/8 | 4/8 | 3/8 |

The same eight outlines anchor all four methods. Only B01, B03 and B08 meet the threshold across all methods. This sample and its centroids differ from the address-based study below.

## Twelve candidate locations sampled by address

At **9 of 12 candidate building locations**, at least one Sentinel-1 observation crossed the 2 dB threshold. Only one location crossed it in both viewing directions. The choice of orbit therefore changes which sites a reviewer would inspect.

[V4 results and site IDs](results/v4.md) · [Data provenance and workflow](METHODS.md)

![Signed Sentinel-1 changes across Hualien City in four channels](figures/Report_Signed_Intensity_Changes.jpg)

*Red indicates increased backscatter and blue indicates decreased backscatter. Purple markers locate candidate sites. Nearby markers overlap at city scale.*

[All maps, threshold analysis and the B01 case](figures/README.md)

## How much does location matter?

At 2 dB, the union fell from 9/12 at points to 7/12 for 10 m buffers and 5/12 for 20 m buffers. 

![Absolute change by site, channel and sampling radius](figures/Building_Response_Heatmap.jpg)

**Moving the sampling point changed the screening result at 11 of 12 sites** for at least one of eight neighboring cells. B03 alone met the 2 dB criterion at all nine positions. [Inspect the coordinate sensitivity check](figures/README.md#coordinate-sensitivity).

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
python3 v4.py
```

The first command checks the archived results and edge cases. The second rebuilds [the summary](results/v4.md). No satellite download is needed for these steps.

| Input | What can be reproduced |
|---|---|
| [V4 site statistics](data/v4.csv) | Primary analysis across both orbits, two polarizations and three sampling scales |
| [Legacy point changes (analyze.py only)](data/points.csv) | VV, VH and combined counts at 1, 2 and 3 dB for one image pair |
| [Paired counts](data/paired.csv) | Orbit totals, overlap, paired difference and exact McNemar test from the report |

**Interpretation.** The 75% figure describes screening yield among selected sites. It cannot establish damage detection accuracy. The sample lacks independently verified unaffected controls. Demolition and other surface changes may also affect backscatter.

This release starts from exported measurements and reported counts. Raw scenes, image processing and independent damage validation are outside the reproducible portion of this release.
