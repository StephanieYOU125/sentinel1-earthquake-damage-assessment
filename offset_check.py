"""Check nine alternative grid positions against the V4 point export."""
import sys
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import transform
from rasterio.windows import Window
from analyze import ROOT, rows
from v4 import channels


def check(folder):
    reference = {(r['Building_ID'], r['Orbit'], r['Polarization']): float(r['Signed_median_dB'])
                 for r in rows(ROOT / 'data/v4.csv') if r['Radius_m'] == '0'}
    sites = rows(ROOT / 'data/sites.csv')
    flags = np.zeros((len(sites), 3, 3), dtype=bool)
    for orbit, pol in channels:
        with rasterio.open(folder / f'{orbit}_Delta_{pol}_dB_City.tif') as src:
            if src.crs.to_epsg() != 32651 or src.res != (10, 10):
                raise ValueError('Expected UTM 51N and 10 m grid')
            for k, r in enumerate(sites):
                x, y = transform('EPSG:4326', src.crs, [float(r['lon'])], [float(r['lat'])])
                i, j = src.index(x[0], y[0])
                z = src.read(1, window=Window(j-1, i-1, 3, 3), masked=True)
                if z.shape != (3, 3) or z.mask.any() or not np.isfinite(z).all():
                    raise ValueError(r['site'])
                if abs(z[1, 1] - reference[r['site'], orbit, pol]) > 1e-5:
                    raise ValueError((r['site'], orbit, pol, z[1, 1]))
                flags[k] |= np.abs(z.data) >= 2
    print('site,center_flag,flagged_positions_of_9')
    for r, a in zip(sites, flags):
        print(f"{r['site']},{int(a[1,1])},{a.sum()}")


if __name__ == '__main__':
    check(Path(sys.argv[1]))
