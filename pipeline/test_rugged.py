import numpy as np, pandas as pd
b=pd.read_csv('data/brands.csv'); a=pd.read_csv('data/attributes.csv'); m=pd.read_csv('data/ai_rater_scores.csv')
r=pd.read_csv('revision2/ruggedness_raw.txt',comment='#',header=None,names=['brand_id','rugged'])
df=b[b.in_study&(b.split=='train')].merge(a,on='brand_id').merge(m,on='brand_id').merge(r,on='brand_id',how='left')
print('missing rugged:',df.rugged.isna().sum(),'of',len(df))
z=lambda s:(s-s.mean())/(s.std() or 1)
rows=[]
for ind,g in df.groupby('industry'):
    sc=(-z(g.roundness)-z(g.lightness)+z(g.symmetry))/3
    rows.append((ind,len(g),round(np.corrcoef(sc,g.rugged)[0,1],2),round(g.rugged.std(),2)))
t=pd.DataFrame(rows,columns=['industry','n','r_baseline_A_rugged','sd_rating']);print(t.to_string(index=False));print('avg all 4:',t.r_baseline_A_rugged.mean().round(3))
print('avg excl auto:',t[t.industry!='Automotive'].r_baseline_A_rugged.mean().round(3))
# single drivers
for f,s in [('roundness',-1),('lightness',-1),('symmetry',1)]:
    print(f, round(np.corrcoef(s*z(df[f]),df.rugged)[0,1],2))
print('corr rugged vs other raters:',df[['rugged','rater_approachability','rater_premiumness','rater_excitement','rater_trustworthiness']].corr().round(2).iloc[0].to_dict())
