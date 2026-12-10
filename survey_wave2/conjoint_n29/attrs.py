import pandas as pd, numpy as np, math
U='/mnt/user-data/uploads/'
fp=pd.read_csv(U+'logo_study_session/revision2/wave2_new_logos/FROZEN_predictions_wave2.csv')
mp=pd.read_csv(U+'logo_study_session/revision2/wave2_new_logos/FORM_LOGO_MAP.csv')
wh=lambda h: 0.0 if pd.isna(h) else max(0.0, math.cos(math.radians(h-50)))
old={ # brand_id rows from study attributes.csv
 'L17':dict(roundness=7.0,symmetry=1.0,complexity=1.300,lightness=46.85,vividness=86.62,n_colours=2,hue=33.35,descriptiveness=2.0),
 'L06':dict(roundness=3.148,symmetry=2.392,complexity=3.628,lightness=0.49,vividness=0.13,n_colours=3,hue=np.nan,descriptiveness=2.0),
 'L08':dict(roundness=3.787,symmetry=3.185,complexity=6.828,lightness=50.33,vividness=87.15,n_colours=2,hue=32.20,descriptiveness=1.0),
 'L19':dict(roundness=1.0,symmetry=1.778,complexity=3.871,lightness=1.00,vividness=0.0,n_colours=4,hue=np.nan,descriptiveness=1.0),
 'L20':dict(roundness=6.041,symmetry=6.292,complexity=2.277,lightness=48.36,vividness=95.92,n_colours=1,hue=40.32,descriptiveness=2.0),
 'L05':dict(roundness=4.031,symmetry=3.224,complexity=3.352,lightness=64.83,vividness=56.64,n_colours=4,hue=63.35,descriptiveness=3.0),
 'L07':dict(roundness=2.868,symmetry=2.852,complexity=4.872,lightness=14.68,vividness=18.33,n_colours=5,hue=283.81,descriptiveness=2.0),
 'L18':dict(roundness=3.331,symmetry=3.775,complexity=2.521,lightness=0.73,vividness=0.26,n_colours=2,hue=np.nan,descriptiveness=1.0)}
rows=[]
for r in mp.itertuples():
    if r.source=='new':
        a=fp[fp.logo_id==r.ref].iloc[0]
        d=dict(roundness=a.roundness,symmetry=a.symmetry,complexity=a.complexity,lightness=a.lightness,vividness=a.vividness,n_colours=a.n_colours,hue=a.hue,descriptiveness=a.descriptiveness)
    else: d=dict(old[r.code])
    d['warm_hue']=wh(d['hue']); d.update(code=r.code,brand=r.brand,industry=r.industry,source=r.source,version=r.version)
    rows.append(d)
A=pd.DataFrame(rows); A.to_csv('/tmp/cj/logo_attributes_24.csv',index=False)
print(A[['code','brand','source','roundness','symmetry','complexity','lightness','vividness','n_colours','warm_hue','descriptiveness']].round(2).to_string(index=False))
