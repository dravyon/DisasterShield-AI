"""Download district-centroid daily rainfall from NASA POWER."""
from __future__ import annotations
import argparse, json, time
from datetime import date, timedelta
from pathlib import Path
import pandas as pd
import requests
ROOT = Path(__file__).resolve().parents[2]
API = "https://power.larc.nasa.gov/api/temporal/daily/point"
def main():
    p=argparse.ArgumentParser(); p.add_argument('--config',type=Path,default=ROOT/'config/study_area.json'); p.add_argument('--output',type=Path,default=ROOT/'data/raw/daily_rainfall.csv'); a=p.parse_args()
    cfg=json.loads(a.config.read_text(encoding='utf-8-sig')); end=cfg.get('end_date') or (date.today()-timedelta(days=5)).isoformat(); rows=[]
    with requests.Session() as s:
        for name,point in cfg['districts'].items():
            params={'parameters':cfg.get('parameter','PRECTOTCORR'),'community':'AG','longitude':point['longitude'],'latitude':point['latitude'],'start':pd.Timestamp(cfg['start_date']).strftime('%Y%m%d'),'end':pd.Timestamp(end).strftime('%Y%m%d'),'format':'JSON'}
            r=s.get(API,params=params,timeout=90); r.raise_for_status(); body=r.json(); vals=body.get('properties',{}).get('parameter',{}).get(params['parameters'])
            if not vals: raise RuntimeError(f"NASA POWER returned no data for {name}: {body.get('messages',[])}")
            f=pd.Series(vals,name='rain_mm').rename_axis('date').reset_index(); f['date']=pd.to_datetime(f.date,format='%Y%m%d'); f['rain_mm']=pd.to_numeric(f.rain_mm,errors='coerce'); f['district']=name; f['latitude']=point['latitude']; f['longitude']=point['longitude']; f['source']='NASA POWER PRECTOTCORR'; rows.append(f); time.sleep(.25)
    out=pd.concat(rows,ignore_index=True).sort_values(['district','date']); a.output.parent.mkdir(parents=True,exist_ok=True); out.to_csv(a.output,index=False); print(f'Saved {len(out):,} district-days to {a.output}'); print('Precipitation is gridded/derived, not a local rain-gauge record.')
if __name__=='__main__': main()
