"""Run python3 validate.py > validation.md in all18. Standard library only."""
from itertools import product
from pathlib import Path
from math import comb, isfinite
import csv

def sites(*numbers):
    return {f'B{i:02d}' for i in numbers}

# Exploratory assignments based on evidence.md, independent of the 2 dB rule.
positive = sites(2,4,6,12)
negative = sites(15,16,17)
all_ids = sites(*range(1,19))
channels = list(product(['ASC','DSC'],['VV','VH']))
methods = ['point','buffer_10m','buffer_20m','footprint']
data = {}
with Path(__file__).with_name('building_sar_sampling.csv').open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        k = r['Building_ID'],r['Method'],(r['Orbit'],r['Polarization'])
        if k in data or int(r['Valid_pixel_count']) < 1:
            raise ValueError(k)
        for stat in ('Mean','Median'):
            v = float(r[stat+'_abs_delta_dB'])
            if not isfinite(v) or v < 0:
                raise ValueError(k)
        data[k] = r
if set(data) != set(product(all_ids,methods,channels)):
    raise ValueError('Expected 18 sites by four methods by four channels')

def score(i, method='footprint', stat='Median', omit=False):
    return max(float(data[i,method,c][stat+'_abs_delta_dB']) for c in channels
               if not (omit and i=='B03' and c[0]=='DSC'))

def flags(ids,t,**kwargs):
    return {i for i in ids if score(i,**kwargs)>=t}

def fisher(a,b,c,d):
    """Two-sided Fisher test by fixed-margin probability ordering."""
    pos,neg,hits = a+b,c+d,a+c
    def weight(x):
        return comb(pos,x)*comb(neg,hits-x)
    return sum(weight(x) for x in range(max(0,hits-neg),min(pos,hits)+1)
               if weight(x)<=weight(a))/comb(pos+neg,hits)

def pct(a,b):
    return f'{a/b:.1%}' if b else 'NA'

def names(s):
    return ', '.join(sorted(s)) or '—'

def table(cols,rows):
    print('| '+' | '.join(cols)+' |')
    print('|'+'---|'*len(cols))
    for row in rows:
        print('| '+' | '.join(map(str,row))+' |')
    print()

low = {i for i in all_ids if min(int(data[i,'footprint',c]['Valid_pixel_count']) for c in channels)<3}
paired = all_ids-sites(1,3)
print("""# Sensitivity of Hualien SAR screening

[Evidence](evidence.md) · [Input](building_sar_sampling.csv) · [Rebuild script](validate.py)

Run `python3 validate.py > validation.md` from all18. Each building counts once. Compute the absolute pixel change, take the within-zone median per channel, then the maximum across both orbits and polarizations. Use unrounded values ≥ the threshold. The mean variant replaces the within-zone median only.

## Flagged buildings by sampling method
""")
table(['Zone','Statistic','1 dB','2 dB','3 dB'],([m,s]+[len(flags(all_ids,t,method=m,stat=s)) for t in (1,2,3)] for m,s in product(methods,['Median','Mean'])))
print('## Footprint exclusions\n\nLow support means fewer than three valid footprint pixels in any channel ('+names(low)+'). The partial-orbit scenario keeps B03 ascending only. Other rows retain both orbits.\n')
scenarios=[('All',all_ids,False),('Remove B01 entirely and only the descending channel pair at B03',all_ids-sites(1),True),('Remove B01 and B03',paired,False),('Remove low support',all_ids-low,False),('Both exclusions',paired-low,False)]
table(['Scenario','N','1 dB','2 dB','3 dB','2 dB rate'],([label,len(ids)]+[len(flags(ids,t,omit=o)) for t in (1,2,3)]+[pct(len(flags(ids,2,omit=o)),len(ids))] for label,ids,o in scenarios))
print('## Site audit at 2 dB\n')
table(['ID','Median score','Mean score','Median flag','Mean flag','Provisional reference'],([i,f'{score(i):.3f}',f'{score(i,stat="Mean"):.3f}',int(score(i)>=2),int(score(i,stat='Mean')>=2),'Damage' if i in positive else 'No apparent damage' if i in negative else 'Excluded'] for i in sorted(all_ids)))
print("""## Exploratory comparison with field reports

Use documented column or structural damage versus no reported or obvious damage. Exclude B01/B03 for demolition, B05/B07/B08/B09/B10/B11/B18 for uncertain timing, evidence or block identity, and B13/B14 for minor damage. B02 refers to initial damage only. These assignments need acquisition-date and polygon checks. They were made after examining the data. This selected subset cannot estimate citywide performance.

Fisher's exact test compares the two reference groups using the two-sided fixed-margin test. NA means a zero denominator. Thresholds are descriptive alternatives, with no adjustment for multiple tests.
""")
rows=[]
for s,t in product(['Median','Mean'],[1,2,3]):
    h=flags(positive|negative,t,stat=s)
    a,b,c,d=map(len,[positive&h,positive-h,negative&h,negative-h])
    rows.append([s,t,a,b,c,d,pct(a,a+c),pct(a,a+b),pct(2*a,2*a+b+c),f'{fisher(a,b,c,d):.4f}'])
table(['Statistic','dB','TP','FN','FP','TN','Precision','Recall','F1','Fisher p'],rows)
