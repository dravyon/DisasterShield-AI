"""Chronological baseline comparison; threshold is fitted on training dates only."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import joblib, numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, average_precision_score, confusion_matrix
ROOT=Path(__file__).resolve().parents[2]
FEATURES=['district','rain_lag_1d_mm','rain_lag_2d_mm','rain_lag_3d_mm','rain_lag_7d_mm','rain_lag_14d_mm','rain_prev_3d_mm','rain_prev_7d_mm','rain_prev_14d_mm','month_sin','month_cos']
def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',type=Path,default=ROOT/'data/processed/daily_features.csv'); p.add_argument('--report',type=Path,default=ROOT/'outputs/baseline_metrics.json'); p.add_argument('--model-dir',type=Path,default=ROOT/'models'); a=p.parse_args()
    if not a.input.exists(): raise SystemExit(f'Missing {a.input}. Run prepare_data first.')
    d=pd.read_csv(a.input,parse_dates=['date']); d=d.dropna(subset=FEATURES+['target_rain_mm']).sort_values('date'); dates=np.array(sorted(d.date.unique()))
    if len(dates)<100: raise SystemExit('Need at least 100 unique dates for chronological baseline splits.')
    train_end=dates[int(.70*len(dates))]; valid_end=dates[int(.85*len(dates))]; tr=d[d.date<train_end].copy(); va=d[(d.date>=train_end)&(d.date<valid_end)].copy(); te=d[d.date>=valid_end].copy()
    threshold=float(tr.target_rain_mm.quantile(.95));
    for frame in (tr,va,te): frame['is_extreme_next_day']=(frame.target_rain_mm>threshold).astype(int)
    if tr.is_extreme_next_day.nunique()<2: raise SystemExit('Training period has a single target class; revise date range or threshold definition.')
    cat=['district']; nums=[c for c in FEATURES if c not in cat]
    prep=ColumnTransformer([('district',OneHotEncoder(handle_unknown='ignore'),cat),('numeric',make_pipeline(SimpleImputer(strategy='median'),StandardScaler()),nums)])
    models={'logistic_regression':LogisticRegression(max_iter=1000,class_weight='balanced'),'random_forest':RandomForestClassifier(n_estimators=300,min_samples_leaf=5,class_weight='balanced_subsample',random_state=42,n_jobs=-1)}
    results={}; fitted={}
    for name,est in models.items():
        pipe=make_pipeline(prep,est); pipe.fit(tr[FEATURES],tr.is_extreme_next_day); pred=pipe.predict(te[FEATURES]); prob=pipe.predict_proba(te[FEATURES])[:,1]; y=te.is_extreme_next_day
        results[name]={'accuracy':float(accuracy_score(y,pred)),'precision':float(precision_score(y,pred,zero_division=0)),'recall':float(recall_score(y,pred,zero_division=0)),'f1':float(f1_score(y,pred,zero_division=0)),'average_precision':float(average_precision_score(y,prob)) if y.nunique()>1 else None,'roc_auc':float(roc_auc_score(y,prob)) if y.nunique()>1 else None,'confusion_matrix_labels_0_1':confusion_matrix(y,pred,labels=[0,1]).tolist()}; fitted[name]=pipe
    payload={'study':'Chennai, Chengalpattu, Tiruvallur, Kancheepuram district centroids','source':'NASA POWER PRECTOTCORR daily point API','target':'next-day rainfall > 95th percentile of training target rainfall','threshold_mm':threshold,'threshold_fit':'training period only','split':'chronological dates: 70% train, 15% validation window reserved, 15% final test','train_date_end_exclusive':str(pd.Timestamp(train_end).date()),'test_date_start':str(pd.Timestamp(valid_end).date()),'counts':{'train':len(tr),'validation_reserved':len(va),'test':len(te),'test_positive':int(te.is_extreme_next_day.sum())},'models':results,'limitations':['Extreme rainfall is a meteorological proxy, not an observed flood label.','NASA POWER precipitation is gridded/derived and may smooth local rainfall extremes.','Four centroid series do not support street-level claims.','Metrics are descriptive; independent spatial validation is a later phase.']}
    a.report.parent.mkdir(parents=True,exist_ok=True); a.model_dir.mkdir(parents=True,exist_ok=True); a.report.write_text(json.dumps(payload,indent=2),encoding='utf-8'); joblib.dump({'models':fitted,'features':FEATURES,'threshold_mm':threshold,'target_definition':payload['target']},a.model_dir/'baseline.joblib'); print(json.dumps(payload,indent=2))
if __name__=='__main__': main()
