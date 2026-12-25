[Current validation](validation.md) · [Return to portfolio](../README.md)

# December 2023 reference geometry · 18 sites

[Coordinate table](building_geometry.csv) · [Channel measurements](building_sar_sampling.csv)

WGS84 decimal degrees. Use Longitude as X and Latitude as Y to reproduce sampling. KMZ_lon and KMZ_lat preserve the hand-placed points. The acquisition date comes from the 20231209 suffix in the project KMZ and remains provisional.

The sampler discovers IDs from the dated coordinates. It uses the projected polygon centroid for all 18 buildings. Each of four channels has 18 point, 18 ten-metre, 18 twenty-metre and 18 footprint observations. All 288 rows contain valid pixels. The original 128 measurements are unchanged.

## Compare sampling methods

![Sampling comparison](03_sampling_methods.png)

The charts use mean absolute change. The earlier eight-site summary uses medians.

![Footprint magnitude](01_footprint_change.png)
![Threshold fractions](02_threshold_sensitivity.png)
![Pixel counts](04_valid_pixels.png)

B05 and B14 have one valid footprint pixel each per channel. B11 has two. Treat their estimates cautiously. Flags describe backscatter changes and do not establish damage.

## Reproduce

Run from this directory with [the bundled pre-event KMZ](sites.kmz) and a directory containing one signed raster per channel. The older eight-polygon KMZ cannot reproduce the full inventory.

```sh
python3 -m pip install -r ../footprints/requirements.txt matplotlib pandas
python3 sample.py --root /path/to/Intensity_Maps --kmz sites.kmz --out run
python3 plot.py --csv run/building_sar_sampling.csv --out run/figures
```
