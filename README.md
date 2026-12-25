# Sentinel-1 earthquake screening in Hualien, Taiwan

**Wun-Sin You · Remote sensing portfolio · April 2024 earthquake**

[Interactive explorer](all18/index.html) · [Validation results](all18/validation.md) · [Sampling workflow](all18/README.md) · [Field evidence](all18/evidence.md)

Can satellite radar help prioritize post-earthquake inspections? Two viewing directions each flagged **5 of 18 buildings**, but only one building appeared in both sets. Demolition had already started at that site.

![Footprint backscatter change for 18 sites](all18/01_footprint_change.png)

*Mean absolute change in dB. The screening rule below uses pixel fractions.*

## What changed between passes?

Sentinel-1A observed Hualien before and after the 3 April earthquake. The ascending pair spans 27 March–8 April and the descending pair spans 29 March–10 April. Both include VV and VH. Each channel was evaluated separately within pre-event footprints.

A building was flagged if **at least 50% of valid pixels changed by at least 2 dB in absolute value** in any one channel.

| Ascending only | Both | Descending only | Neither |
|---|---|---|---|
| B04, B06, B07, B09 | B01 | B03, B08, B15, B16 | 9 buildings |

Removing B01 and B03 reduced the flagging rate from 9/18 to 7/16. [Demolition timing](all18/demolition_timeline.csv) complicates interpretation of the two passes.

## How well did the flags match documented damage?

Nine sites qualified for validation, of which five were flagged. This subset was selected by reference evidence, demolition timing and pixel availability. It differs from the nine flagged sites above.

| Observation | Accuracy | Precision | Recall | Specificity | F1 |
|---|---:|---:|---:|---:|---:|
| Ascending | 66.7% | 100% | 40% | 100% | 57.1% |
| Descending | 33.3% | 33.3% | 20% | 50% | 25% |
| Combined | 55.6% | 60% | 60% | 50% | 60% |

Adding descending observations recovered B08 and introduced two false positives, B15 and B16. These nine selected cases cannot establish citywide accuracy. Structural assessment still requires independent evidence.

## Run locally

From the repository root with Python 3.9+ (standard library):

```sh
python3 all18/validate.py
python3 all18/dashboard.py
```

Open **all18/index.html** locally in a browser. GitHub's file viewer shows source code. Select a site, sampling area and threshold to explore the 288 measurements. [Rebuilding from processed rasters](all18/README.md) requires additional GIS packages and external inputs.

## Project background

I developed this portfolio implementation from a University of Tokyo Remote Sensing group assignment. My focus was building-level SAR analysis, spatial sampling, and comparison with damage and demolition records. The wider citywide analysis was collaborative. This repository documents the implementation and its limitations.

[Earlier experiments and version history](archive/README.md)
