import pandas as pd, numpy as np, re, json, warnings; warnings.filterwarnings('ignore')
import statsmodels.formula.api as smf
U='/mnt/user-data/uploads/'
A=pd.read_csv('/tmp/cj/logo_attributes_24.csv')
# ---- humans ----
d=pd.read_csv(U+'51d4737d-Logo_Form_New_Responses_-_Form_responses_1.csv').drop(columns=['Email address'])
rows=[]
for i,r in d.iterrows():
    kn=[r[c] for c in d.columns if c.startswith('Which of these brands') and pd.notna(r[c])]
    known=set(x.strip().lower() for x in (kn[0] if kn else '').split(','))
    att=[r[c] for c in d.columns if 'please select 4' in c and pd.notna(r[c])][0]
    for c in d.columns:
        m=re.match(r'Logo \d+ of 12 \((L\d+)\) \[(Approachable|Premium|Exciting)\]',c)
        if m and pd.notna(r[c]):
            b=A.set_index('code').brand[m.group(1)].lower()
            rows.append(dict(resp=f'H{i:02d}',source='human',code=m.group(1),param=m.group(2),rating=float(r[c]),knew=int(b in known),att_ok=int(att==4)))
H=pd.DataFrame(rows)
# ---- personas v2 ----
P=pd.read_csv('/home/claude/panel/long.csv'); aj={x['persona_id']:x['attention_row'] for x in json.load(open('/home/claude/panel/all_answers.json'))}
P=P.assign(resp=P.persona_id,source='persona',att_ok=P.persona_id.map(lambda p:int(aj[p]==4)))[['resp','source','code','param','rating','knew','att_ok']]
D=pd.concat([H,P]).merge(A.drop(columns=['source','brand','version']),on='code')
ALL=['roundness','symmetry','complexity','lightness','vividness','n_colours','warm_hue','descriptiveness']
for a in ALL: D[a+'_z']=(D[a]-A[a].mean())/A[a].std()
D['s']=np.where(D.source=='persona',0.5,-0.5)    # sum-coded: main effect = average of human & persona; interaction = persona minus human
D['code_src']=D.code+'_'+D.source
DR={'Approachable':['roundness','descriptiveness','lightness'],
    'Premium':['roundness','lightness','vividness','n_colours','complexity'],
    'Exciting':['symmetry','vividness','warm_hue']}
EXPECT={'Approachable':{'roundness':+1,'descriptiveness':+1,'lightness':+1},
        'Premium':{'roundness':-1,'lightness':-1,'vividness':-1,'n_colours':-1,'complexity':-1},
        'Exciting':{'symmetry':-1,'vividness':+1,'warm_hue':+1}}
out=[]
def run(data,tag):
    res=[]
    for p,attrs in DR.items():
        x=data[data.param==p].copy(); x['one']=1
        fx=' + '.join(f'{a}_z*s' for a in attrs)+' + C(industry) + knew*s'
        fit=None
        for meth in ['lbfgs','powell','nm']:
            try:
                m=smf.mixedlm('rating ~ '+fx,x,groups='one',re_formula='0',
                    vc_formula={'resp':'0+C(resp)','logo_src':'0+C(code_src)'}).fit(reml=True,method=meth,maxiter=3000)
                if m.converged: fit=m; break
                fit=fit or m
            except Exception as e: pass
        m=fit
        # two-stage check: logo means per source, OLS with logo-clustered SE
        g=x.groupby(['code','source','s','industry']+[a+'_z' for a in attrs]).agg(rating=('rating','mean'),knew=('knew','mean')).reset_index()
        o=smf.ols('rating ~ '+fx,g).fit(cov_type='cluster',cov_kwds={'groups':pd.factorize(g.code)[0]})
        for a in attrs+['knew']:
            t=a+'_z' if a!='knew' else 'knew'; ti=f'{t}:s'
            sh,shp=m.params[t],m.pvalues[t]; df_,dfp=m.params[ti],m.pvalues[ti]
            res.append(dict(sample=tag,parameter=p,feature=a,
                expected={1:'+',-1:'-'}.get(EXPECT[p].get(a),''),
                shared_effect=round(sh,2),shared_p=round(shp,3),
                human_effect=round(sh-df_/2,2),persona_effect=round(sh+df_/2,2),
                persona_minus_human=round(df_,2),difference_p=round(dfp,3),
                flag='DIFFERS' if dfp<0.05 else '',
                twostage_shared=round(o.params[t],2),twostage_shared_p=round(o.pvalues[t],3),twostage_diff_p=round(o.pvalues[ti],3),
                converged=m.converged))
        res.append(dict(sample=tag,parameter=p,feature='(panel level shift)',shared_effect=np.nan,persona_minus_human=round(m.params['s'],2),difference_p=round(m.pvalues['s'],3),flag='DIFFERS' if m.pvalues['s']<0.05 else '',converged=m.converged))
    return res
main=D[D.att_ok==1]
print('main sample: humans',main[main.source=='human'].resp.nunique(),'personas',main[main.source=='persona'].resp.nunique())
R=pd.DataFrame(run(main,'attentive only')+run(D,'everyone'))
R.to_csv('/tmp/comb/combined_model_results.csv',index=False)
pd.set_option('display.width',250)
print(R[R['sample']=='attentive only'].drop(columns=['sample']).to_string(index=False))
print('\nrobustness (everyone):'); print(R[R['sample']=='everyone'][['parameter','feature','shared_effect','shared_p','persona_minus_human','difference_p','flag']].to_string(index=False))
# variance components and R2-like summary
