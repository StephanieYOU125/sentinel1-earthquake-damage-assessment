# Hualien figure guide

[Overview](../README.md) · [Site table](../results/v4.md) · [Methods](../METHODS.md)

## Citywide changes

![Signed changes](Report_Signed_Intensity_Changes.jpg)

Post-event minus pre-event backscatter in dB. The two orbits have different dates and viewing geometries.

![Change magnitudes](Report_Absolute_Intensity_Changes.jpg)

Taking the absolute value gives equal weight to increases and decreases. Large changes can have many causes, including surface activity outside buildings.

## Threshold sensitivity

![Percentage of common valid pixels exceeding each threshold](Threshold_Sensitivity.jpg)

At 2 dB, 22.6–28.0% of the 303,682 common valid pixels met the criterion across individual channels. These percentages describe pixels across the study area. Use the **Common** rows in [the source table](../data/thresholds.csv).

## Candidate sites

![Point and buffer changes](Building_Response_Heatmap.jpg)

Each cell represents a point magnitude or the median absolute change inside a buffer. At 2 dB the union across channels includes four sites at every scale (B01, B03, B05 and B12). B04 appears only at 20 m. The three sets are therefore not nested.

## Coordinate sensitivity

[Results by site](../results/offsets.csv) · [Sampling coordinates](../data/sites.csv)

The script checks all 48 center values against V4, then applies the same 2 dB union rule separately at the center and eight neighbors. The 10 m grid gives 10 m axial and approximately 14.1 m diagonal shifts. Counts describe alternative sampling positions, not independent trials or probabilities of damage.

| Site | Center | Positions flagged out of 9 | Interpretation |
|---|---|---:|---|
| B03 | Yes | 9 | Consistent over the local grid |
| B01 | Yes | 7 | Two neighboring positions fall below the threshold |
| B08 | Yes | 3 | Sensitive to point placement |
| B04 | No | 6 | Neighboring cells may include other structures |

To rerun from the repository root, install NumPy and Rasterio and supply the V4 folder containing the four signed GeoTIFFs. The rasters are external inputs.

```sh
python3 -m pip install numpy rasterio
python3 offset_check.py /path/to/01_SAR_Maps > offsets_check.csv
diff results/offsets.csv offsets_check.csv
```

## B01 · Uranus Building

The descending VV point change was +2.74 dB. The 10 m and 20 m median magnitudes were 3.68 and 3.52 dB. The ascending VV point change was +0.62 dB.

Project notes place demolition activity from 5 April, before the 8 and 10 April radar acquisitions. Historical imagery dated 9 December 2023 and 17 April 2024 brackets a wider interval. It helps locate the site but cannot establish conditions on either radar date. The field reconnaissance slide (NARLabs, p. 44) documents structural damage. Verify the original report citation and demolition record before causal interpretation. Third-party images are omitted.

Figures are web previews of the V4 project exports. City maps and the heatmap are archived outputs. The reproducible site analysis starts from the V4 CSV.
