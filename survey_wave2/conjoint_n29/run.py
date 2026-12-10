import pandas as pd, numpy as np, re, warnings; warnings.filterwarnings('ignore')
import statsmodels.formula.api as smf, statsmodels.api as sm
from scipy import stats
U='/mnt/user-data/uploads/'
d=pd.read_csv(U+'51d4737d-Logo_Form_New_Responses_-_Form_responses_1.csv').drop(columns=['Email address'])
A=pd.read_csv('/tmp/cj/logo_attributes_24.csv')
rows=[];att={};known={}
for i,r in d.iterrows():
    for c in d.columns:
        m=re.match(r'Logo \d+ of 12 \((L\d+)\) \[(Approachable|Premium|Exciting)\]',c)
        if m and pd.notna(r[c]): rows.append((i,m.group(1),m.group(2),float(r[c])))
        if 'please select 4' in c and pd.notna(r[c]): att[i]=r[c]
    kn=[r[c] for c in d.columns if c.startswith('Which of these brands') and pd.notna(r[c])]
    known[i]=set(x.strip().lower() for x in (kn[0] if kn else '').split(','))
L=pd.DataFrame(rows,columns=['resp','code','param','rating']).merge(A,on='code')
L['knew']=[int(b.lower().replace('payless','payless') in known[r] or (b=='PayLess' and 'payless' in known[r])) for r,b in zip(L.resp,L.brand)]
fails=[i for i,v in att.items() if v!=4]
sd=L.groupby('resp').rating.std(); flat=list(sd[sd<0.6].index)
print('n resp',L.resp.nunique(),'attention fails',fails,'very flat responders',flat)
print('knew rates:',L.drop_duplicates(['resp','code']).groupby('brand').knew.mean().round(2).sort_values(ascending=False).head(10).to_dict())
DR={'Approachable':['roundness','descriptiveness','lightness'],
    'Premium':['roundness','lightness','vividness','n_colours','complexity'],
    'Exciting':['symmetry','vividness','warm_hue']}
ALL=['roundness','symmetry','complexity','lightness','vividness','n_colours','warm_hue','descriptiveness']
# z-score attributes across the 24 logos
for a in ALL: L[a+'_z']=(L[a]-A[a].mean())/A[a].std()
def fit(data,param,attrs,industry=True,knew=True):
    x=data[data.param==param].copy()
    f='rating ~ '+' + '.join(a+'_z' for a in attrs)+(' + C(industry)' if industry else '')+(' + knew' if knew else '')
    x['one']=1
    m=smf.mixedlm(f,x,groups='one',vc_formula={'resp':'0+C(resp)','logo':'0+C(code)'},re_formula='0').fit(reml=True,method='lbfgs')
    return m
out={}
for tag,data in [('main (attention fails excluded)',L[~L.resp.isin(fails)]),('all 29',L)]:
    print('\n=====',tag,'n resp',data.resp.nunique())
    for p,attrs in DR.items():
        m=fit(data,p,attrs)
        t=pd.DataFrame({'beta':m.params,'se':m.bse,'p':m.pvalues}).loc[[a+'_z' for a in attrs]+['knew']]
        imp=t.loc[[a+'_z' for a in attrs],'beta'].abs(); t['importance_%']=(100*imp/imp.sum()).round(0)
        print(f'\n-- {p} (pre-specified drivers + industry + knew), vc logo={m.vcomp[1]:.2f} resp={m.vcomp[0]:.2f}')
        print(t.round(3).to_string())
        out[(tag,p)]=t
# logo-level two-stage: respondent-centred means
M=L[~L.resp.isin(fails)].copy()
M['rc']=M.rating-M.groupby(['resp','param']).rating.transform('mean')
lm=M.groupby(['code','param']).rc.mean().unstack()
raw=M.groupby(['code','param']).rating.mean().unstack()
lm=lm.join(A.set_index('code')[ALL+['brand','industry','source']])
print('\n===== bivariate r (logo level, n=24, respondent-centred means) =====')
tab={}
for p in ['Approachable','Premium','Exciting']:
    tab[p]={a:stats.pearsonr(lm[a],lm[p]) for a in ALL}
print(pd.DataFrame({p:{a:f"{v[0]:+.2f} (p={v[1]:.2f})" for a,v in tab[p].items()} for p in tab}).to_string())
# full model OLS on logo means, all attributes + industry (exploratory)
print('\n===== exploratory logo-level OLS, all 8 attributes (z), no industry, n=24 =====')
for p in ['Approachable','Premium','Exciting']:
    X=(lm[ALL]-lm[ALL].mean())/lm[ALL].std(); X=sm.add_constant(X)
    r=sm.OLS(lm[p],X).fit(cov_type='HC3')
    print(p,'R2=%.2f adjR2=%.2f'%(r.rsquared,r.rsquared_adj)); print(pd.DataFrame({'b':r.params,'p':r.pvalues}).iloc[1:].round(2).T.to_string())
# variance explained by pre-specified drivers at logo level
print('\n===== logo-level R2 of pre-specified drivers (+industry) =====')
for p,attrs in DR.items():
    f=p+' ~ '+'+'.join(attrs); r1=smf.ols(f,lm).fit(); r2=smf.ols(f+'+C(industry)',lm).fit(); r0=smf.ols(p+'~C(industry)',lm).fit()
    print(p,'drivers R2=%.2f | industry only R2=%.2f | drivers+industry R2=%.2f'%(r1.rsquared,r0.rsquared,r2.rsquared))
print('\n===== logo means (raw, excl fails) =====')
print(raw.join(A.set_index('code')[['brand','industry','source']]).sort_values('Premium',ascending=False).round(2).to_string())
print('\nindustry means:'); print(raw.join(A.set_index('code')['industry']).groupby('industry').mean().round(2))
print('\nnew vs old:'); print(raw.join(A.set_index('code')['source']).groupby('source').mean().round(2))
# split-half reliability
rs=[];R=np.random.RandomState(1)
ids=M.resp.unique()
for v in (1,2):
    pass
for _ in range(500):
    h=R.permutation(ids); a,b=h[:len(h)//2],h[len(h)//2:]
    ma=M[M.resp.isin(a)].groupby(['code','param']).rating.mean(); mb=M[M.resp.isin(b)].groupby(['code','param']).rating.mean()
    j=pd.concat([ma,mb],axis=1).dropna(); 
    rs.append([j[j.index.get_level_values(1)==p].corr().iloc[0,1] for p in ['Approachable','Premium','Exciting']])
r=np.nanmean(rs,0); print('\nsplit-half SB reliability A/P/E:',np.round(2*r/(1+r),2))
print('param corr across logos:'); print(raw.corr().round(2))
lm.to_csv('/tmp/cj/logo_level.csv')
