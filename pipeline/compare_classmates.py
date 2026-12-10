"""Compare classmate ratings with the AI rater's training scores.
Usage: python compare_classmates.py <folder with returned .xlsx files and/or the Google Form responses .csv> [key.csv]
Each returned file = Classmate_rating_sheet.xlsx filled in (Ratings sheet, rows 4-23, cols D-F)."""
import sys, glob, itertools, numpy as np, pandas as pd
from openpyxl import load_workbook
from scipy.stats import spearmanr
P=["approachability","premiumness","excitement"]
folder=sys.argv[1]; key=pd.read_csv(sys.argv[2] if len(sys.argv)>2 else '../classmate_check/PRIVATE_ai_key.csv')
raters={}
for f in sorted(glob.glob(f'{folder}/*.xlsx')):
    ws=load_workbook(f,data_only=True)['Ratings']
    name=str(ws['B1'].value or f.split('/')[-1])
    vals=[[ws.cell(r,c).value for c in range(4,7)] for r in range(4,24)]
    df=pd.DataFrame(vals,columns=P).apply(pd.to_numeric,errors='coerce'); df.index=[ws.cell(r,1).value for r in range(4,24)]
    raters[name]=df; print(f'{name}: {int(df.notna().sum().sum())} of 80 cells filled')
# Google Form export (.csv): one row per respondent, columns like 'L01 Approachability'
import re
for f in sorted(glob.glob(f'{folder}/*.csv')):
    d=pd.read_csv(f)
    ncol=[c for c in d.columns if 'name' in c.lower()]
    for i,row in d.iterrows():
        df=pd.DataFrame(index=list(key.code),columns=P,dtype=float)
        for c in d.columns:
            m=re.match(r'^\s*(L\d\d)\s+(\w+)',c)
            if m and m.group(2).lower() in P: df.loc[m.group(1),m.group(2).lower()]=pd.to_numeric(row[c],errors='coerce')
        nm=str(row[ncol[0]]) if ncol else f'{f}#{i}'
        raters[nm]=df; print(f'{nm}: {int(df.notna().sum().sum())} of {df.size} cells filled')
n=len(raters); print('raters:',n)
H=pd.concat(raters.values()).groupby(level=0).mean().reindex(key.code)
rows=[]
for p in P:
    ai=key[f'rater_{p}'].to_numpy(float); h=H[p].to_numpy(float); ok=~np.isnan(h)
    r=np.corrcoef(ai[ok],h[ok])[0,1]; rho=spearmanr(ai[ok],h[ok])[0]
    pair=[np.corrcoef(a[p].dropna().reindex(b[p].dropna().index).dropna(),b[p].reindex(a[p].dropna().index).dropna())[0,1]
          for a,b in itertools.combinations(raters.values(),2)] if n>1 else []
    # Spearman-Brown reliability of the classmate mean
    rbar=np.mean(pair) if pair else np.nan; rel=n*rbar/(1+(n-1)*rbar) if pair else np.nan
    verdict='sound (r>=0.6)' if r>=0.6 else ('moderate (0.4-0.6)' if r>=0.4 else 'weak (<0.4)')
    rows.append(dict(parameter=p,r_AI_vs_classmate_mean=round(r,2),spearman=round(rho,2),
        mean_pairwise_r_between_classmates=round(rbar,2) if pair else None,reliability_of_mean=round(rel,2) if pair else None,
        mean_diff_AI_minus_class=round(np.mean(ai[ok]-h[ok]),2),verdict=verdict))
out=pd.DataFrame(rows); print(out.to_string(index=False))
out.to_csv('../classmate_check/classmate_vs_AI_summary.csv',index=False)
tab=key[['code','brand','industry']].copy()
for p in P: tab[f'AI_{p}']=key[f'rater_{p}']; tab[f'class_{p}']=H[p].round(2).to_numpy()
tab.to_csv('../classmate_check/classmate_vs_AI_by_logo.csv',index=False)
