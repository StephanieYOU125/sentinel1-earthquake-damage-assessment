# How does the sampling boundary affect a SAR flag?

[Results by building](results.md) · [Geometry](building_geometry.csv) · [128 channel measurements](building_sar_sampling.csv) · [Back to project](../README.md)

At 2 dB, B01, B03 and B08 met the threshold under all four methods. B02, B12 and B17 met it at their centroids but fell below it over their footprints. The 10 m and 20 m buffers each flagged four sites, but B02 dropped out and B16 entered at 20 m.

## Reading the comparison

- The eight candidate outlines are a separate sample. B01, B02, B03, B08 and B12 also appear in the 12-site study. B16, B17 and B18 are additional sites. Point locations here use polygon centroids instead of the earlier address coordinates. Check B12 in particular before comparing locations across studies.
- [sites.kmz](sites.kmz) contains only the eight selected outer rings and names from the project KMZ. The names indicate 9 December 2023, pending independent confirmation. No background imagery is bundled.
- The sampler constructs metric buffers in UTM 51N. Polygon sampling uses raster pixel centers. Each method uses the median of absolute post-minus-pre dB values within each channel. A site qualifies if any channel meets the threshold. Fraction_ge columns describe individual pixels and do not determine these flags.
- Each footprint contains 3–12 valid pixels per channel. The 10 m buffers at B16 and B17 contain only two per channel. The run used raster masks and finite values without separate coverage files. Demolition flags are provisional. Independent damage labels and controls are still needed to estimate classification accuracy.

## Rebuild the summary

Run inside this folder with Python 3.10 or later. The summary requires only the standard library.

```sh
python3 summarize.py > check.md
diff results.md check.md
```

## Resample from signed GeoTIFFs

The four external files are ASC069 and DESC105, each with VV and VH, named like ASC069_Delta_VV_dB_City.tif. Use one directory containing exactly one signed raster for each channel. The archived CSV retains only the file names in the Raster column.

```sh
python3 -m pip install -r requirements.txt
python3 hualien_spatial_sampling.py --kmz sites.kmz --root /path/to/Intensity_Maps --out run
python3 summarize.py run/building_sar_sampling.csv > regenerated.md
diff results.md regenerated.md
```

The sampler is configured specifically for these IDs and scene dates. Inspect the geometry and date labels before adapting it to another study.
