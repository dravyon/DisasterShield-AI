"""Create lagged rainfall features for next-day prediction."""
from __future__ import annotations
import argparse, math
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',type=Path,default=ROOT/'data/raw/daily_rainfall.csv'); p.add_argument('--output',type=Path,default=ROOT/'data/processed/daily_features.csv'); a=p.parse_args()
    if not a.input.exists(): raise SystemExit(f'Missing {a.input}. Run: python -m disastershield.download_power')
    d=pd.read_csv(a.input,parse_dates=['date']); needed={'district','date','rain_mm'}
    if needed-set(d.columns): raise ValueError(f'Missing columns: {sorted(needed-set(d.columns))}')
    d['rain_mm']=pd.to_numeric(d.rain_mm,errors='coerce'); d=d.dropna(subset=['rain_mm']).query('rain_mm >= 0').drop_duplicates(['district','date']).sort_values(['district','date']); parts=[]
    for district,g in d.groupby('district'):
        g=g.set_index('date').sort_index(); g=g.reindex(pd.date_range(g.index.min(),g.index.max(),freq='D')); g.index.name='date'; g['district']=district
        for lag in (1,2,3,7,14): g[f'rain_lag_{lag}d_mm']=g.rain_mm.shift(lag)
        for n in (3,7,14): g[f'rain_prev_{n}d_mm']=g.rain_mm.shift(1).rolling(n,min_periods=n).sum()
        g['target_rain_mm']=g.rain_mm.shift(-1); g['month']=g.index.month; g['month_sin']=(2*math.pi*g.month/12).map(math.sin); g['month_cos']=(2*math.pi*g.month/12).map(math.cos); parts.append(g.reset_index())
    out=pd.concat(parts,ignore_index=True).dropna(subset=['target_rain_mm','rain_prev_14d_mm']); a.output.parent.mkdir(parents=True,exist_ok=True); out.to_csv(a.output,index=False); print(f'Saved {len(out):,} rows to {a.output}; target is next-day rain amount.')
if __name__=='__main__': main()
