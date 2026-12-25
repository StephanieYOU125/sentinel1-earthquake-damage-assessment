"""Summarize candidate locations from the four matched radar channels."""
import csv
import math
import sys
from itertools import product
from pathlib import Path

methods = ['point', 'buffer_10m', 'buffer_20m', 'footprint']
channels = list(product(['ASC', 'DSC'], ['VV', 'VH']))
ids = 'B01 B02 B03 B08 B12 B16 B17 B18'.split()


def summarize(path):
    cells = {}
    with open(path, encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            key = tuple(row[k] for k in ('Building_ID', 'Method', 'Orbit', 'Polarization'))
            value = float(row['Median_abs_delta_dB'])
            count = int(row['Valid_pixel_count'])
            if key in cells or not math.isfinite(value) or value < 0 or count < 1:
                raise ValueError(key)
            cells[key] = value, count
    if set(cells) != set(product(ids, methods, ['ASC', 'DSC'], ['VV', 'VH'])):
        raise ValueError('Incomplete or unexpected sampling grid')
    out = ['# Screening by sampling method', '',
           'Each value is the largest of four channel medians of absolute change (dB). Bold indicates ≥2 dB before rounding. A dagger marks a zone with fewer than three valid pixels in at least one channel. Each point uses one pixel.', '',
           '| Site | Centroid | 10 m | 20 m | Footprint | Footprint pixels (min) |',
           '|---|---:|---:|---:|---:|---:|']
    flags = {}
    for i in ids:
        line = [i]
        for m in methods:
            v = [cells[i,m,o,p] for o,p in channels]
            a, n = max(x for x,_ in v), min(y for _,y in v)
            flags[i,m] = a
            label = f'{a:.2f}'
            line.append((f'**{label}**' if a >= 2 else label) + (' †' if n < 3 and m != 'point' else ''))
        out.append('| ' + ' | '.join(line + [str(n)]) + ' |')
    out += ['', '## Sites meeting each threshold out of eight', '',
            '| Threshold | Centroid | 10 m | 20 m | Footprint |', '|---|---:|---:|---:|---:|']
    for t in (1,2,3):
        out.append(f'| {t} dB | ' + ' | '.join(str(sum(flags[i,m]>=t for i in ids)) for m in methods) + ' |')
    return '\n'.join(out)


if __name__ == '__main__':
    print(summarize(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('building_sar_sampling.csv')))
