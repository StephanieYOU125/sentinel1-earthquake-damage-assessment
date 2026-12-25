# Sensitivity of Hualien SAR screening

[Evidence](evidence.md) · [Input](building_sar_sampling.csv) · [Rebuild script](validate.py)

Run `python3 validate.py > validation.md` from all18. Each building counts once. Compute the absolute pixel change, take the within-zone median per channel, then the maximum across both orbits and polarizations. Use unrounded values ≥ the threshold. The mean variant replaces the within-zone median only.

## Flagged buildings by sampling method

| Zone | Statistic | 1 dB | 2 dB | 3 dB |
|---|---|---|---|---|
| point | Median | 17 | 11 | 4 |
| point | Mean | 17 | 11 | 4 |
| buffer_10m | Median | 17 | 10 | 3 |
| buffer_10m | Mean | 18 | 9 | 2 |
| buffer_20m | Median | 18 | 8 | 1 |
| buffer_20m | Mean | 18 | 8 | 1 |
| footprint | Median | 18 | 8 | 3 |
| footprint | Mean | 18 | 8 | 3 |

## Footprint exclusions

Low support means fewer than three valid footprint pixels in any channel (B05, B11, B14). The partial-orbit scenario keeps B03 ascending only. Other rows retain both orbits.

| Scenario | N | 1 dB | 2 dB | 3 dB | 2 dB rate |
|---|---|---|---|---|---|
| All | 18 | 18 | 8 | 3 | 44.4% |
| Remove B01 entirely and only the descending channel pair at B03 | 17 | 17 | 6 | 2 | 35.3% |
| Remove B01 and B03 | 16 | 16 | 6 | 2 | 37.5% |
| Remove low support | 15 | 15 | 8 | 3 | 53.3% |
| Both exclusions | 13 | 13 | 6 | 2 | 46.2% |

## Site audit at 2 dB

| ID | Median score | Mean score | Median flag | Mean flag | Provisional reference |
|---|---|---|---|---|---|
| B01 | 3.681 | 3.542 | 1 | 1 | Excluded |
| B02 | 1.147 | 1.480 | 0 | 0 | Damage |
| B03 | 2.659 | 2.529 | 1 | 1 | Excluded |
| B04 | 2.100 | 2.032 | 1 | 1 | Damage |
| B05 | 1.383 | 1.383 | 0 | 0 | Excluded |
| B06 | 3.229 | 3.026 | 1 | 1 | Damage |
| B07 | 2.438 | 1.908 | 1 | 0 | Excluded |
| B08 | 2.650 | 2.657 | 1 | 1 | Excluded |
| B09 | 2.187 | 2.156 | 1 | 1 | Excluded |
| B10 | 1.412 | 1.454 | 0 | 0 | Excluded |
| B11 | 1.023 | 1.023 | 0 | 0 | Excluded |
| B12 | 1.935 | 1.964 | 0 | 0 | Damage |
| B13 | 1.808 | 1.732 | 0 | 0 | Excluded |
| B14 | 1.356 | 1.356 | 0 | 0 | Excluded |
| B15 | 4.247 | 3.288 | 1 | 1 | No apparent damage |
| B16 | 1.775 | 2.184 | 0 | 1 | No apparent damage |
| B17 | 1.201 | 1.448 | 0 | 0 | No apparent damage |
| B18 | 1.114 | 1.218 | 0 | 0 | Excluded |

## Exploratory comparison with field reports

Use documented column or structural damage versus no reported or obvious damage. Exclude B01/B03 for demolition, B05/B07/B08/B09/B10/B11/B18 for uncertain timing, evidence or block identity, and B13/B14 for minor damage. B02 refers to initial damage only. These assignments need acquisition-date and polygon checks. They were made after examining the data. This selected subset cannot estimate citywide performance.

Fisher's exact test compares the two reference groups using the two-sided fixed-margin test. NA means a zero denominator. Thresholds are descriptive alternatives, with no adjustment for multiple tests.

| Statistic | dB | TP | FN | FP | TN | Precision | Recall | F1 | Fisher p |
|---|---|---|---|---|---|---|---|---|---|
| Median | 1 | 4 | 0 | 3 | 0 | 57.1% | 100.0% | 72.7% | 1.0000 |
| Median | 2 | 2 | 2 | 1 | 2 | 66.7% | 50.0% | 57.1% | 1.0000 |
| Median | 3 | 1 | 3 | 1 | 2 | 50.0% | 25.0% | 33.3% | 1.0000 |
| Mean | 1 | 4 | 0 | 3 | 0 | 57.1% | 100.0% | 72.7% | 1.0000 |
| Mean | 2 | 2 | 2 | 2 | 1 | 50.0% | 50.0% | 50.0% | 1.0000 |
| Mean | 3 | 1 | 3 | 1 | 2 | 50.0% | 25.0% | 33.3% | 1.0000 |

