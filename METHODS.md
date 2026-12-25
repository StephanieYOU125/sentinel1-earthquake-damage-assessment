> Historical address-based analysis. See [current footprint methods](all18/validation.md) for the final analysis.

# Measurements and evidence

## From radar scenes to candidate sites

1. Pair scenes within each relative orbit and polarization. Apply consistent orbit corrections, thermal noise removal, radiometric calibration, speckle filtering and terrain correction in SNAP. Preserve valid-data masks.
2. Align the outputs on a common projected grid. For linear sigma nought, convert positive values once using 10 log10(sigma nought). Subtract pre-event dB from post-event dB. Exclude invalid pixels before subtraction.
3. Sample the signed change at each reference point. A channel flags a site when the magnitude is at least the selected threshold. Count a site once if either channel qualifies. For a two-orbit union, count each site once across all four channels.
4. For V4 buffer comparisons, compute the median of absolute pixel changes within 10 m and 20 m of each point. Record valid pixel counts and use the same complete sites across methods. The absolute value of a signed median can give a different answer. A buffer can include streets and adjacent buildings.

The instructions above describe the processing design. The repository does not include the SNAP graph or source rasters.

## Primary analysis

The 144 records in data/v4.csv retain seven columns from Hualien_Validation_Package_V4/03_Results/Building_SAR_Responses_V4.csv. The V4 script derives the paired counts directly from the four channels per site. It starts from sampled statistics.

## Legacy input audit

- data/points.csv retains Building_ID, VV_dB_1 and VH_dB_1 from Hualien_damage_points_VV_VH.csv as site, vv and vh. Addresses and coordinates are omitted. The export does not identify its orbit. The 2 dB count matches the ascending total, but this alone cannot establish provenance.
- data/paired.csv transcribes the Hualien group report draft, sections 3.4–3.5. Both = 1, ascending only = 2, descending only = 6. Neither is derived as 12 − 1 − 2 − 6 = 3. Site-level membership cannot be recovered from these totals.
- The paired test conditions on the eight discordant sites. Under equal marginal flag probabilities and independent site pairs, the two-sided probability is twice the lower binomial tail through two successes in eight trials with probability 0.5. Site selection and spatial dependence limit generalization.

## Before reporting damage classification performance

Obtain the four signed point changes per ID, acquisition timestamps, coordinate quality, independent damage status and demolition dates. Check status separately for 8 and 10 April. Keep uncertain cases separate. Include verified unaffected buildings selected independently of SAR response. Prespecify the sampling rule and threshold, then tabulate true positives, false positives, false negatives and true negatives on held-out sites. Report denominators and uncertainty. Precision depends on the sampling design.

Keep point flags separate from the fraction of pixels above threshold inside a building footprint. That second rule requires polygons and an explicit area cutoff.
