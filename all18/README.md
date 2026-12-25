# December 2023 reference geometry · 18 sites

[Coordinate table](building_geometry.csv) · [Channel measurements](building_sar_sampling.csv)

WGS84 decimal degrees. Use Longitude as X and Latitude as Y to reproduce sampling. KMZ_lon and KMZ_lat preserve the hand-placed points. The acquisition date comes from the 20231209 suffix in the project KMZ and remains provisional.

The sampler discovers IDs from the dated coordinates. It uses the projected polygon centroid for 17 buildings and the original marker for B14, which has no matching polygon. Each of four channels has 18 point, 18 ten-metre, 18 twenty-metre and 17 footprint observations. All 284 rows contain valid pixels. The original 128 measurements are unchanged.

## Compare sampling methods

![Sampling comparison](03_sampling_methods.png)

B14 has no footprint bar. Compare the same 17 sites when reporting differences across all four methods. The charts use mean absolute change. The earlier eight-site summary uses medians.

![Footprint magnitude](01_footprint_change.png)
![Threshold fractions](02_threshold_sensitivity.png)
![Pixel counts](04_valid_pixels.png)

NA denotes missing geometry. B05 and B11 have only one and two valid footprint pixels per channel respectively. Treat their estimates cautiously. Flags describe backscatter changes and do not establish damage.

## Reproduce

Run from this directory with the original expanded KMZ and a directory containing one signed raster per channel. The older eight-polygon KMZ cannot reproduce the full inventory.

```sh
python3 -m pip install -r ../footprints/requirements.txt matplotlib pandas
python3 sample.py --root /path/to/Intensity_Maps --kmz /path/to/Hualien_Earthquake_2024.kmz --out run
python3 plot.py --csv run/building_sar_sampling.csv --out run/figures
```
