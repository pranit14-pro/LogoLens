import json, numpy as np, pandas as pd
R=np.random.RandomState(99)
P=json.load(open('/tmp/w2/personas_full.json')); L=json.load(open('/tmp/w2/logo_profiles.json'))
CI={'Mumbai':['Andheri West','Powai','Bandra West','Dadar','Thane West','Vashi (Navi Mumbai)','Borivali','Chembur','Malad','Goregaon'],
 'Delhi NCR':['Dwarka','Lajpat Nagar','Gurugram Sector 56','Noida Sector 62','Rohini','Saket','Laxmi Nagar','Vasant Kunj','Indirapuram','Janakpuri'],
 'Kolkata':['Salt Lake','Behala','Garia','New Town','Ballygunge','Dum Dum','Jadavpur','Howrah'],
 'Chennai':['Adyar','Velachery','Anna Nagar','T. Nagar','Sholinganallur (OMR)','Tambaram','Mylapore','Porur'],
 'Bengaluru':['Koramangala','HSR Layout','Whitefield','Indiranagar','Jayanagar','Electronic City','Marathahalli','Hebbal'],
 'Hyderabad':['Gachibowli','Madhapur','Banjara Hills','Kukatpally','Secunderabad','Tolichowki','Kondapur','LB Nagar'],
 'Ahmedabad':['Navrangpura','Satellite','Bopal','Maninagar','Vastrapur','Chandkheda','Prahlad Nagar'],
 'Pune':['Kothrud','Baner','Hinjewadi','Viman Nagar','Hadapsar','Aundh','Wakad']}
def edu(p):
    r=p['role']
    if p['occ']=='student': return 'Currently enrolled: '+r
    m={'Software':'BTech','Product manager':'BTech + MBA','Data':'BSc Statistics','consultant':'MBA','Relationship':'BCom + MBA','Brand':'MBA (Marketing)',
       'Marketing':'BMS','HR':'MBA (HR)','teacher':'BA + BEd','nurse':'BSc Nursing','Chartered':'CA','UX':'BDes','Medical sales':'BPharm','section officer':'BA (state civil services exam)',
       'Journalist':'MA Journalism','Architect':'BArch','Customer':'BBA','Supply':'BTech + PGDM','Cabin':'BA + aviation diploma','Front-office':'BHM','lawyer':'BA LLB',
       'doctor':'MBBS','merchandiser':'Fashion design diploma (NIFT)','Content':'BA English','Investment':'BTech + MBA (Finance)','Store':'BCom','Bank':'BSc + bank PO exam',
       'skincare':'BPharm + MBA','kitchen':'Hotel management diploma','graphic':'BFA','photographer':'BA (dropped photography course)','Fitness':'BCom + ACE certification',
       'creator':'BMM','boutique':'Fashion design diploma','SaaS':'BTech','developer':'BCA','planner':'BBA','Café':'BHM','textile':'BCom','interior':'Interior design diploma',
       'coaching':'MSc Maths','travel':'BTech + MBA','copywriter':'BA English','bakery':'Patisserie diploma','financial advisor':'BCom + CFP'}
    for k,v in m.items():
        if k.lower() in r.lower(): return v
    return 'Graduate'
STY={'extreme':'Answers decisively and uses the ends of the scale (1s and 7s) freely.','moderate':'Answers carefully, mostly between 2 and 6.',
     'midpoint':'Cautious; stays close to the middle of the scale and rarely goes below 3 or above 5.','acquiescent':'Agreeable; tends to rate a little on the high side across the board.',
     'careless:straightline_5':'Careless: rushed through and gave 5 to every row (fails the attention check).','careless:straightline_4':'Careless: gave 4 to every row (passes the attention check by accident).',
     'careless:same_per_logo':'Careless: gave the same number to all three rows of each logo.','careless:random_fast':'Careless: clicked quickly without reading; answers are close to random.'}
recs=[]; md=["# Synthetic persona panel: 120 personas (AI-generated)\n","These personas are fictional. They are built from published aggregate data (see METHOD file); none is a real person. Their form answers are AI-generated and must be labelled as such and kept separate from real responses.\n"]
OUT={'Chennai':'Tamil/English','Kolkata':'Bengali/English','Bengaluru':'English/Kannada','Hyderabad':'Telugu/Hindi/English','Mumbai':'Hindi/Marathi/English','Pune':'Marathi/Hindi/English','Ahmedabad':'Gujarati/Hindi/English','Delhi NCR':'Hindi/English'}
for p in P:
    p['hobbies']=[h if 'Sahyadris' not in h or p['city'] in ('Mumbai','Pune') else 'weekend hikes near the city' for h in p['hobbies']]
    loc=CI[p['city']][R.randint(len(CI[p['city']]))]
    p['locality']=loc; p['education']=edu(p)
    trav=('Has travelled to Europe' if p['europe'] else 'Has travelled abroad (Gulf/South-East Asia)' if p['abroad'] else 'Has not travelled abroad')
    act=('Exercises regularly' if p['fitness'] else 'Does not exercise regularly')+('; goes trekking' if p['outdoor'] else '')
    home=('grew up in '+p['city']) if p['born_city'] else ('moved to '+p['city']+' from '+p['region'])
    known=', '.join(L[k]['b'] for k in p['known']) or 'none'
    bio=(f"{p['name']} ({p['age']}, {p['gender'].lower()}) is a {p['role'].lower()} ({p['institution']}) living in {loc}, {p['city']}; family from {p['region']}, {home}. "
         f"Speaks {p['lang']} at home and {OUT[p['city']]} outside. {p['living'].capitalize()}. {p['inc_txt']}. Shops on {p['channels']}. "
         f"Free time: {', '.join(p['hobbies'])}. {act}. {trav}. Taste: {p['aesthetic']}.")
    p['bio']=bio
    recs.append(dict(persona_id=p['persona_id'],name=p['name'],gender=p['gender'],age=p['age'],age_band=p['band'],city=p['city'],locality=loc,
        family_region=p['region'],home_language=p['lang'],grew_up_in_city=p['born_city'],occupation_group=p['occ'],role=p['role'],organisation_type=p['institution'],
        education=p['education'],monthly_income=p['inc_txt'],living_situation=p['living'],shopping_channels=p['channels'],hobbies='; '.join(p['hobbies']),
        exercises_regularly=p['fitness'],trekking=p['outdoor'],travelled_abroad=p['abroad'],travelled_to_europe=p['europe'],
        luxury_orientation=round(p['lux_orient'],2),design_savvy=round(p['design_savvy'],2),traditional_taste=round(p['traditional_taste'],2),
        nature_affinity=round(p['nature_affinity'],2),beauty_involvement=round(p['beauty_involvement'],2),foodie=round(p['foodie'],2),
        aesthetic_summary=p['aesthetic'],survey_style=p['style'],survey_style_description=STY[p['style']],birth_month=p['month'],form_version=p['version'],
        brands_known=p['brands_ticked'],attention_check_answer=p['attention'],bio=bio,source='synthetic persona (AI-generated)'))
    md.append(f"## {p['persona_id']} · {p['name']}, {p['age']}, {p['city']}\n\n{bio}\n\n- **Education:** {p['education']}\n- **Survey behaviour:** {STY[p['style']]}\n- **Birth month / form version:** {p['month']} / version {p['version']}\n- **Brands known before today:** {known}\n")
    rt=p['ratings']; line=' · '.join(f"{L[k]['b']} {'/'.join(map(str,rt[k]))}" for k in rt)
    md.append(f"- **Ratings (Approachable/Premium/Exciting):** {line}\n- **Attention row:** {p['attention']}\n")
pd.DataFrame(recs).to_csv('/tmp/w2/synthetic_personas.csv',index=False)
open('/tmp/w2/synthetic_personas.md','w').write('\n'.join(md))
print(recs[3]['bio']); print(recs[57]['bio'])
