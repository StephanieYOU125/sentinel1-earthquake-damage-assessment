"""Build the standalone HTML explorer from the project CSVs."""
import csv, json
from pathlib import Path
root = Path(__file__).resolve().parent
def read(path):
    with (root/path).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
sites = read('building_geometry.csv')
data = {s['Building_ID']:[float(s['Longitude']),float(s['Latitude']),{}] for s in sites}
for r in read('building_sar_sampling.csv'):
    x = data[r['Building_ID']][2].setdefault(r['Method'],{})
    x[r['Orbit']+r['Polarization']] = [int(r['Valid_pixel_count'])]+[float(r[f'Fraction_ge_{t}dB']) for t in (1,2,3)]
for r in read('results/buildings.csv'):
    data[r['ID']].append(r['reference'])
page = (root/'template.html').read_text().replace('DATA_HERE',json.dumps(data))
(root/'index.html').write_text(page)
