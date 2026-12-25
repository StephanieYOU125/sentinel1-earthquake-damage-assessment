#!/usr/bin/env python3
"""Plot descriptive results from hualien_spatial_sampling.py (no new raster sampling)."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--csv',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    args=p.parse_args()
    d=pd.read_csv(args.csv)
    keys=['Building_ID','Orbit','Polarization','Method']
    if d.duplicated(keys).any(): raise ValueError('Duplicate sampling records')
    d['Channel']=d.Orbit+' '+d.Polarization
    channels=['ASC VV','ASC VH','DSC VV','DSC VH']
    methods=['point','buffer_10m','buffer_20m','footprint']
    bids=sorted(d.Building_ID.unique())
    f=d[d.Method=='footprint']
    if f.empty: raise ValueError('No footprint rows')
    args.out.mkdir(parents=True,exist_ok=True)
    # Each building/orbit is a candidate, not a validated label.
    def matrix(data, col):
        return data.pivot(index='Building_ID',columns='Channel',values=col).reindex(index=bids,columns=channels).to_numpy(float)
    def heat(ax, a, title, vmax=None, fmt='.2f', cmap='YlOrRd'):
        im=ax.imshow(np.ma.masked_invalid(a),vmin=0,vmax=vmax,cmap=cmap,aspect='auto')
        ax.set(xticks=range(4),xticklabels=channels,yticks=range(len(bids)),yticklabels=bids,title=title)
        ax.tick_params(axis='x',labelrotation=25)
        for i,b in enumerate(bids):
            for j,ch in enumerate(channels):
                val=a[i,j]; conf=(b=='B01' or (b=='B03' and ch.startswith('DSC')))
                label=(format(val,fmt)+('*' if conf else '')) if np.isfinite(val) else 'NA'
                ax.text(j,i,label,ha='center',va='center',fontsize=8,color='white' if np.isfinite(val) and val>0.70*im.norm.vmax else '#172033')
        return im
    def save(fig,name):
        fig.savefig(args.out/name,dpi=220,bbox_inches='tight',facecolor='white');plt.close(fig)
    title_note='* Demolition-confounded candidate; all labels require reference verification.'
    fig,ax=plt.subplots(figsize=(7, max(4,len(bids)*.38+2)),layout='constrained')
    im=heat(ax,matrix(f,'Mean_abs_delta_dB'),'Footprint: mean absolute backscatter change (dB)')
    fig.colorbar(im,ax=ax,label='dB');fig.supxlabel(title_note,fontsize=8);save(fig,'01_footprint_change.png')
    fig,axes=plt.subplots(1,3,figsize=(13,max(4,len(bids)*.38+2)),layout='constrained')
    for ax,t in zip(axes,[1,2,3]):
        im=heat(ax,matrix(f,f'Fraction_ge_{t}dB')*100,f'|Δ| ≥ {t} dB (%)',100,'.0f','Blues')
    fig.colorbar(im,ax=axes,label='Percent of valid pixels');fig.supxlabel(title_note+' Percent is not damaged area.',fontsize=8)
    save(fig,'02_threshold_sensitivity.png')
    fig,axes=plt.subplots(2,2,figsize=(12,max(7,len(bids)*.5+3)),layout='constrained',sharex=True,sharey=True)
    colors=['#999999','#36a18b','#1b7468','#3058a1']
    for ax,ch in zip(axes.flat,channels):
        a=d[d.Channel==ch].pivot(index='Building_ID',columns='Method',values='Mean_abs_delta_dB').reindex(index=bids,columns=methods)
        x=np.arange(len(bids))
        for k,m in enumerate(methods):ax.bar(x+(k-1.5)*.19,a[m],width=.18,label=m,color=colors[k])
        ax.set(title=ch,xticks=x,xticklabels=bids,ylabel='Mean |Δ| (dB)');ax.tick_params(axis='x',labelrotation=35);ax.grid(axis='y',alpha=.2)
    axes[0,0].legend(fontsize=8);fig.suptitle('Sampling-method comparison (descriptive; B01 both / B03 DSC potentially confounded)')
    save(fig,'03_sampling_methods.png')
    fig,ax=plt.subplots(figsize=(7,max(4,len(bids)*.38+2)),layout='constrained')
    im=heat(ax,matrix(f,'Valid_pixel_count'),'Footprint: valid pixel counts',None,'.0f','Blues')
    fig.colorbar(im,ax=ax,label='Count');fig.supxlabel(title_note,fontsize=8);save(fig,'04_valid_pixels.png')
    print(f'Plotted {len(bids)} buildings, {len(d)} rows -> {args.out}')
if __name__=='__main__':main()
