"""Reproduce the Hualien building analysis from zonal summaries."""
import csv
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)

def write(name, rows):
    with (OUT / name).open('w', newline='') as f:
        csv.writer(f).writerows(rows)

with (ROOT / "building_sar_sampling.csv").open(encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))
ids = [f'B{i:02}' for i in range(1, 19)]
channels = ['ASC VV', 'ASC VH', 'DSC VV', 'DSC VH']
samples = {(r['Building_ID'], r['Method'], r['Orbit']+' '+r['Polarization']): r for r in rows}
assert len(samples) == len(rows) == 288
positive = {'B02','B04','B06','B08','B12'}
negative = {'B13','B15','B16','B17'}
demolition = {'B01','B03'}

def flags(b, method='footprint', threshold=2):
    field = f'Fraction_ge_{threshold}dB'
    return [int(float(samples[b, method, c][field]) >= .5) for c in channels]

sensitivity = [['method','threshold_dB','min_pixels','exclude_demolition','flagged','total']]
counts = {b:min(int(samples[b,'footprint',c]['Valid_pixel_count']) for c in channels) for b in ids}
for method in sorted({r['Method'] for r in rows}):
    settings = [(1,False)]
    if method == 'footprint':
        settings += [(1,True),(3,False),(5,False),(3,True)]
    for minimum, exclude in settings:
        subset = [b for b in ids if (method!='footprint' or counts[b]>=minimum)
                  and not (exclude and b in demolition)]
        for t in (1,2,3):
            n = sum(any(flags(b,method,t)) for b in subset)
            sensitivity.append([method,t,minimum,exclude,n,len(subset)])
write('sensitivity.csv', sensitivity)

names = channels + ['ASC combined','DSC combined','All combined']
table = [['ID','pixels',*names,'reference','outcome']]
scores = [Counter() for _ in names]
overlap = Counter()
for b in ids:
    f = flags(b)
    a,d = int(any(f[:2])), int(any(f[2:]))
    overlap[a,d] += 1
    f += [a,d,int(a or d)]
    ref = 'excluded'
    if b in demolition:
        outcome = 'demolition'
    elif counts[b] < 3:
        outcome = 'insufficient pixels'
    elif b not in positive | negative:
        outcome = 'uncertain reference'
    else:
        ref = 'positive' if b in positive else 'negative'
        for score, predicted in zip(scores,f):
            outcome = ('T' if predicted == (b in positive) else 'F') + ('P' if predicted else 'N')
            score[outcome] += 1
    table.append([b,counts[b],*f,ref,outcome])
write('buildings.csv',table)

def pct(n,d):
    return f'{n/d:.1%}' if d else 'NA'

metrics = [['channel','TP','FP','FN','TN','accuracy','precision','recall','specificity','F1']]
for name, score in zip(names,scores):
    a,b,c,d = [score[k] for k in ('TP','FP','FN','TN')]
    metrics.append([name,a,b,c,d,pct(a+d,a+b+c+d),pct(a,a+b),pct(a,a+c),pct(d,b+d),pct(2*a,2*a+b+c)])
write('metrics.csv',metrics)
assert overlap == {(1,0):4,(0,1):4,(1,1):1,(0,0):9}
assert metrics[-1][1:5] == [3,2,2,2]
print(metrics[-1])

# Two-sided exact tests for the report's paired and reference comparisons.
from math import comb
left, right = overlap[1,0], overlap[0,1]
n = left + right
mcnemar = min(1., 2 * sum(comb(n,k) for k in range(min(left,right)+1)) / 2**n)
def weight(k):
    return comb(a+c,k)*comb(b+d,a+b-k)
fisher = sum(weight(k) for k in range(a+b+1) if weight(k)<=weight(a))/comb(a+b+c+d,a+b)
write('tests.csv', [['test','N','two_sided_p'],['McNemar',len(ids),mcnemar],['Fisher',a+b+c+d,fisher]])
assert flags('B16')[2] == 1
assert ['footprint',2,1,True,7,16] in sensitivity
