# Building screening and validation

[Rebuild script](validate.py) · [All 18 outcomes](results/buildings.csv) · [Seven configurations](results/metrics.csv) · [Sensitivity](results/sensitivity.csv) · [Exact tests](results/tests.csv)

Run `python3 all18/validate.py` from the repository root. Outputs are written to all18/results. DSC denotes descending.

## From pixels to a building

For each channel, compare Fraction_ge_2dB to 0.50 inclusively. Combine channels with OR. The [earlier median experiment](../archive/README.md) flagged eight buildings. B16 explains the ninth: 3 of 6 descending VV pixels reached 2 dB while their median absolute change was 1.775 dB.

| Footprint scenario | Flagged at 2 dB |
|---|---:|
| All | 9/18 |
| Exclude B01 and B03 | 7/16 |
| At least 3 pixels | 9/15 |
| At least 5 pixels | 8/14 |
| At least 3 pixels and exclude B01 and B03 | 7/13 |

## Reference subset

Use the report author's confirmed classifications for structural damage. B08 is included as positive based on the reported complex damage. The [field notes](evidence.md) retain the block-level caveat. B13 is negative for structural damage because the observed finish cracks were minor. These two choices differ from the earlier seven-site analysis.

Exclude B01 and B03 from both directions for a common sample, even though only B03's descending pass followed demolition onset. B05, B11 and B14 have fewer than three pixels. B07, B09, B10 and B18 have uncertain reference conditions or timing.

| Combined classification | Structural damage | No structural damage or minor finish damage |
|---|---|---|
| Flagged | B04, B06, B08 | B15, B16 |
| Unflagged | B02, B12 | B13, B17 |

The two-sided exact McNemar test compares paired flagging rates for 18 sites (4 versus 4 discordant pairs, p = 1.000). Fisher's exact test assesses association in the nine-site table (two-sided p = 1.000). Neither result establishes equivalence. The sample is small and non-random.
