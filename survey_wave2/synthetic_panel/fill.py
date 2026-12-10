import json, numpy as np, pandas as pd, csv
R=np.random.RandomState(777)
P=json.load(open('/tmp/w2/personas_raw.json'))
c=lambda x:2*(x-0.5)
# ---------- logo first-impression profiles for an Indian 21-40 viewer (base A, P, E on 1-7) ----------
# set by viewing each logo; independent of the study model, its predictions and the 29 real responses
L={
'L01':dict(b='Natura Siberica',ind='beauty',v=1,A=3.6,P=4.6,E=2.6,lux=.5,orn=1,nat=.6,why='Monochrome ornate seal with fine text: looks artisanal and organic but busy and hard to read'),
'L02':dict(b='hummel',ind='fashion',v=1,A=4.6,P=3.4,E=4.4,bold=.6,minim=.5,sport=1,why='Chunky rounded black wordmark with a bee mark: friendly, sporty, a bit cartoonish'),
'L03':dict(b='Lurisia',ind='beverages',v=1,A=3.8,P=4.8,E=3.2,lux=.6,orn=.4,nat=.4,why='Black line-art figure at a spring with quirky letters; the words "PREMIUM BEVERAGES" are printed under it'),
'L04':dict(b='Amedei',ind='food',v=1,A=3.0,P=6.2,E=3.0,lux=1,gold=1,why='Black square with gold border and gold monogram: reads like luxury chocolate or mithai-box packaging'),
'L05':dict(b='Payless',ind='fashion',v=1,A=5.0,P=2.0,E=3.6,bold=.4,known_P=-.3,why='Orange rounded wordmark; the name itself says "pay less", which reads as cheap'),
'L06':dict(b='Coca-Cola Zero',ind='beverages',v=1,A=4.8,P=4.6,E=5.3,bold=.7,known_P=.2,known_E=.3,why='Black box with the red Coca-Cola script: familiar, sleek and energetic'),
'L07':dict(b='Quaker Oats',ind='food',v=1,A=5.2,P=3.4,E=2.6,orn=.5,known_P=0,why='Smiling old man in a hat (two versions): wholesome, trustworthy, a bit old-fashioned'),
'L08':dict(b='Colgate',ind='beauty',v=1,A=5.5,P=3.0,E=4.0,bold=.6,known_P=-.3,why='Red slanted box with white italic text: the everyday toothpaste everyone has at home'),
'L09':dict(b='Kofola',ind='beverages',v=1,A=5.1,P=3.0,E=4.6,bold=.6,why='Orange leaf-heart icon and chunky brown italic wordmark: playful, casual'),
'L10':dict(b='Taffel',ind='food',v=1,A=4.6,P=2.2,E=5.8,bold=1,why='Yellow-red lightning burst with "THE ORIGINAL SNACKS": loud chips-packet energy'),
'L11':dict(b='Omorovicza',ind='beauty',v=1,A=4.4,P=5.6,E=3.0,lux=.8,minim=.6,why='Soft teal circle with fine sunburst lines and thin serif text: calm spa-like luxury'),
'L12':dict(b='Rodd & Gunn',ind='fashion',v=1,A=3.4,P=5.4,E=2.6,lux=.8,orn=.5,why='Black serif capitals with a hunting dog and "NEW ZEALAND": old-money, formal'),
'L13':dict(b='Faguo',ind='fashion',v=2,A=4.8,P=4.2,E=3.0,minim=.8,nat=.8,why='Dark green box, white tree, clean sans-serif: calm, eco, modern'),
'L14':dict(b='Urtekram',ind='beauty',v=2,A=4.2,P=4.4,E=3.4,nat=1,orn=.3,why='Black arched letters around a botanical sketch with "NORDIC BEAUTY": herbal, craft'),
'L15':dict(b='Kraš',ind='food',v=2,A=4.2,P=3.8,E=4.2,bold=.6,orn=1,why='Red ornate crest with "1911": heritage badge, festive red'),
'L16':dict(b='Fructal',ind='beverages',v=2,A=4.8,P=2.6,E=3.8,bold=.4,orn=.6,nat=.8,why='Apple tree illustration over red outlined letters: fruity but dated, like an old juice label'),
'L17':dict(b='7UP',ind='beverages',v=2,A=5.4,P=3.0,E=5.4,bold=.8,known_P=-.2,known_E=.2,why='Green 7 with red "up" dot: fun, fizzy, familiar'),
'L18':dict(b='Reebok',ind='fashion',v=2,A=4.4,P=4.6,E=5.0,bold=.6,minim=.6,sport=1,known_P=.6,known_E=.2,why='Bold black wordmark with red delta: sporty, confident, known sportswear'),
'L19':dict(b='CoverGirl',ind='beauty',v=2,A=4.0,P=4.8,E=3.2,lux=.5,minim=1,known_P=.3,why='Two small thin black wordmarks: minimal fashion-magazine look, low energy'),
'L20':dict(b='Heinz',ind='food',v=2,A=5.2,P=4.0,E=4.4,bold=.5,known_P=.3,why='Red keystone with white script: classic, a bit premium for ketchup in India'),
'L21':dict(b='Maison Dandoy',ind='food',v=2,A=3.6,P=5.4,E=2.4,lux=.8,orn=1,why='Black circular text, windmill, "Depuis 1829" in French: European patisserie heritage'),
'L22':dict(b='Radenska',ind='beverages',v=2,A=5.2,P=3.4,E=3.8,bold=.3,nat=.3,why='Green box, white script and three red hearts: cheerful, warm, slightly retro'),
'L23':dict(b='Mammut',ind='fashion',v=2,A=4.2,P=3.6,E=5.0,bold=.8,sport=1,why='Red circle with a black mammoth over a black bar: rugged, bold, outdoorsy'),
'L24':dict(b='Magrada',ind='beauty',v=2,A=4.8,P=5.8,E=3.6,lux=.9,gold=1,nat=.6,why='Gold lotus and gold gradient capitals: lotus and gold read as auspicious and premium in India'),
}
for k,d in L.items():
    for t in ['lux','orn','nat','bold','minim','gold','sport','known_P','known_E']: d.setdefault(t,0)
BEAUTY=[k for k,d in L.items() if d['ind']=='beauty']

# ---------- brand awareness (see research table) ----------
def aware(p,code):
    ys=p['youth']; eu=p['europe']; ab=p['abroad']
    b={'L01':.01+(.06 if p['beauty_involvement']>.7 and p['nature_affinity']>.6 else 0),
       'L02':.06+(.15 if p['fitness'] else 0)+(.05 if ys>.7 else 0)+(.2 if eu else 0),
       'L03':.005+(.1 if eu else 0),
       'L04':.01+(.08 if p['foodie']>.7 and p['lux_orient']>.6 else 0)+(.15 if eu else 0),
       'L05':.05+(.08 if p['age']>=28 else 0)+(.04 if p['city'] in ('Mumbai','Bengaluru','Hyderabad','Pune') else 0)+(.1 if ab else 0),
       'L06':.62+.15*ys,'L07':.78+(.1 if p['fitness'] else 0),'L08':.97,
       'L09':.003+(.1 if eu else 0),'L10':.005+(.05 if eu else 0),'L11':.005+(.05 if p['beauty_involvement']>.7 and p['lux_orient']>.6 else 0)+(.05 if eu else 0),
       'L12':.005+(.05 if ab else 0),
       'L13':.005+(.08 if eu else 0),'L14':.005+(.05 if eu and p['beauty_involvement']>.5 else 0),'L15':.003+(.1 if eu else 0),
       'L16':.005+(.08 if eu else 0),'L17':.92,'L18':.86+(.08 if p['fitness'] else 0),
       'L19':(0.06+0.35*p['beauty_involvement'] if p['gender']=='Woman' else .03)+(.1 if ab else 0),
       'L20':.5+(.1 if p['lux_orient']>.6 else 0)+(.1 if p['foodie']>.6 else 0),
       'L21':.003+(.1 if eu else 0),'L22':.003+(.08 if eu else 0),'L23':.01+(.25 if p['outdoor'] else 0)+(.1 if eu else 0),'L24':.003}[code]
    return min(b,.99)

STYLE={'extreme':(1.55,0),'moderate':(1.1,0),'midpoint':(0.55,0),'acquiescent':(1.0,0.45)}
def rate(p,code,known):
    d=L[code]
    A=d['A']+0.5*known+0.5*d['nat']*c(p['nature_affinity'])+0.4*d['orn']*c(p['traditional_taste'])+0.4*d['bold']*c(p['youth'])+0.3*d['lux']*c(p['lux_orient'])
    Pm=d['P']+d['known_P']*known+0.8*d['lux']*c(p['lux_orient'])+0.4*d['lux']*c(p['design_savvy'])+0.6*d['minim']*c(p['design_savvy'])-0.5*d['bold']*c(p['design_savvy'])+0.5*d['orn']*c(p['traditional_taste'])+0.3*d['gold']*c(p['traditional_taste'])
    E=d['E']+d['known_E']*known+0.8*d['bold']*c(p['youth'])+0.7*d['sport']*(0.6 if p['fitness'] else -0.3)-0.25*(d['orn']+d['lux'])*c(p['youth'])
    out=[]
    for x in (A,Pm,E):
        if code in BEAUTY: x=4+(x-4)*(0.8+0.4*p['beauty_involvement'])
        s,a=STYLE[p['style']]; x=4+(x-4)*s+a
        x+=float(np.clip(R.normal(0,0.45),-1,1))
        out.append(int(np.clip(np.floor(x+0.5),1,7)))
    return out

rows=[]; ratings_long=[]
V1=[k for k in L if L[k]['v']==1]; V2=[k for k in L if L[k]['v']==2]
for n,p in enumerate(P):
    pid=f"SP{n+1:03d}"; p['persona_id']=pid
    codes=V1 if p['version']==1 else V2
    known=[k for k in codes if R.rand()<aware(p,k)]
    res={}
    st=p['style']
    if st.startswith('careless'):
        kind=st.split(':')[1]
        for k in codes:
            if kind=='straightline_5': r=[5,5,5]
            elif kind=='straightline_4': r=[4,4,4]
            elif kind=='same_per_logo': v=int(R.randint(3,7)); r=[v,v,v]
            else: r=[int(x) for x in R.randint(1,8,3)]
            res[k]=r
        att={'straightline_5':5,'straightline_4':4,'same_per_logo':res[codes[5]][0],'random_fast':int(R.randint(1,8))}[kind]
        known=[k for k in known if aware(p,k)>.85 and R.rand()<.5]
    else:
        for k in codes: res[k]=rate(p,k,1 if k in known else 0)
        att=4
    p['known']=known; p['attention']=att
    names=[L[k]['b'] for k in codes if k in known]
    p['brands_ticked']=', '.join(names) if names else 'None of these'
    p['ratings']=res
    for k in codes:
        for par,v in zip(['approachability','premiumness','excitement'],res[k]):
            ratings_long.append(dict(persona_id=pid,version=p['version'],logo_code=k,brand=L[k]['b'],industry=L[k]['ind'],parameter=par,rating=v,knew_brand=int(k in known),source='synthetic persona (AI-generated)'))

# ---------- form-layout CSV (same columns as Google Form export, minus Timestamp/Email; plus persona_id, source) ----------
hdr=['persona_id','source','In which month were you born?']
def blk(codes):
    h=[]
    for pos,k in enumerate(codes,1):
        for r in ['Approachable','Premium','Exciting']: h.append(f"Logo {pos} of 12 ({k}) [{r}]")
        if pos==6: h.append(f"Logo 6 of 12 ({k}) [For this row, please select 4]")
    h.append('Which of these brands did you know before today? Tick all that apply.')
    return h
H1,H2=blk(V1),blk(V2); hdr+=H1+H2
out=[]
for p in P:
    row=[p['persona_id'],'synthetic persona (AI-generated)',p['month']]
    for vv,codes,H in ((1,V1,H1),(2,V2,H2)):
        if p['version']!=vv: row+=['']*len(H); continue
        for pos,k in enumerate(codes,1):
            row+=p['ratings'][k]
            if pos==6: row.append(p['attention'])
        row.append(p['brands_ticked'])
    out.append(row)
with open('/tmp/w2/synthetic_responses_form_layout.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(hdr); w.writerows(out)
pd.DataFrame(ratings_long).to_csv('/tmp/w2/synthetic_ratings_long.csv',index=False)
json.dump(P,open('/tmp/w2/personas_full.json','w'),default=str)
json.dump(L,open('/tmp/w2/logo_profiles.json','w'))
lg=pd.DataFrame(ratings_long)
print(lg.groupby(['logo_code','brand','parameter']).rating.mean().unstack().round(2))
print(lg.rating.value_counts().sort_index().to_dict())
print(pd.Series([len(p['known']) for p in P]).describe())
