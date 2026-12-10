import numpy as np, pandas as pd, json, math
R = np.random.RandomState(20261201)

# ---------------- quotas (agreed with user) ----------------
CITY_N = {'Mumbai':26,'Delhi NCR':23,'Kolkata':20,'Chennai':12,'Bengaluru':12,'Hyderabad':11,'Ahmedabad':9,'Pune':7}
# occupation x ageband counts
OCC_AGE = {'student':{'21-24':34,'25-29':14},
           'salaried':{'21-24':6,'25-29':16,'30-34':18,'35-40':14},
           'founder/freelancer':{'25-29':6,'30-34':8,'35-40':4}}
AGE_RANGE = {'21-24':(21,24),'25-29':(25,29),'30-34':(30,34),'35-40':(35,40)}

CITY_INFO = {
 'Mumbai':dict(loc=['Andheri West','Powai','Bandra West','Dadar','Thane West','Vashi (Navi Mumbai)','Borivali','Chembur','Malad','Goregaon'],
   origins=[('Maharashtra','Marathi',0.40),('Gujarat','Gujarati',0.18),('Uttar Pradesh','Hindi',0.14),('Kerala','Malayalam',0.06),('Goa/Mangaluru','Konkani',0.06),('Punjab','Punjabi',0.06),('Hyderabad (Deccani Muslim family)','Urdu/Hindi',0.10)],
   qc='Zepto / Blinkit'),
 'Delhi NCR':dict(loc=['Dwarka','Lajpat Nagar','Gurugram Sector 56','Noida Sector 62','Rohini','Saket','Laxmi Nagar','Vasant Kunj','Indirapuram (Ghaziabad)','Janakpuri'],
   origins=[('Delhi','Hindi/Punjabi',0.30),('Uttar Pradesh','Hindi',0.22),('Punjab','Punjabi',0.12),('Haryana','Hindi',0.10),('Bihar','Hindi/Maithili',0.10),('Uttarakhand','Hindi/Garhwali',0.06),('Old Delhi (Muslim family)','Urdu/Hindi',0.10)],
   qc='Blinkit'),
 'Kolkata':dict(loc=['Salt Lake','Behala','Garia','New Town','Ballygunge','Dum Dum','Jadavpur','Howrah'],
   origins=[('West Bengal','Bengali',0.74),('Rajasthan (Marwari family)','Marwari/Hindi',0.12),('Bihar','Hindi',0.06),('Kolkata (Muslim family)','Urdu/Bengali',0.08)],
   qc='Blinkit'),
 'Chennai':dict(loc=['Adyar','Velachery','Anna Nagar','T. Nagar','Sholinganallur (OMR)','Tambaram','Mylapore','Porur'],
   origins=[('Tamil Nadu','Tamil',0.78),('Andhra Pradesh','Telugu',0.08),('Kerala','Malayalam',0.08),('Tamil Nadu (Christian family)','Tamil',0.06)],
   qc='Swiggy Instamart'),
 'Bengaluru':dict(loc=['Koramangala','HSR Layout','Whitefield','Indiranagar','Jayanagar','Electronic City','Marathahalli','Hebbal'],
   origins=[('Karnataka','Kannada',0.35),('Kerala','Malayalam',0.13),('Andhra Pradesh / Telangana','Telugu',0.14),('Tamil Nadu','Tamil',0.10),('Bihar / Jharkhand','Hindi',0.10),('Rajasthan','Hindi/Marwari',0.06),('Mangaluru (Christian family)','Konkani/Tulu',0.06),('Odisha','Odia',0.06)],
   qc='Swiggy Instamart / Zepto'),
 'Hyderabad':dict(loc=['Gachibowli','Madhapur','Banjara Hills','Kukatpally','Secunderabad','Tolichowki','Kondapur','LB Nagar'],
   origins=[('Telangana','Telugu',0.42),('Andhra Pradesh','Telugu',0.20),('Hyderabad (Deccani Muslim family)','Urdu',0.20),('Uttar Pradesh','Hindi',0.08),('Odisha','Odia',0.05),('Kerala','Malayalam',0.05)],
   qc='Swiggy Instamart'),
 'Ahmedabad':dict(loc=['Navrangpura','Satellite','Bopal','Maninagar','Vastrapur','Chandkheda','Prahlad Nagar'],
   origins=[('Gujarat','Gujarati',0.80),('Rajasthan','Hindi/Marwari',0.10),('Ahmedabad (Muslim family)','Gujarati/Urdu',0.10)],
   qc='Zepto / Blinkit'),
 'Pune':dict(loc=['Kothrud','Baner','Hinjewadi','Viman Nagar','Hadapsar','Aundh','Wakad'],
   origins=[('Maharashtra','Marathi',0.55),('Uttar Pradesh / Bihar','Hindi',0.12),('Andhra Pradesh / Telangana','Telugu',0.10),('Kerala','Malayalam',0.08),('Rajasthan','Hindi',0.08),('Punjab','Punjabi',0.07)],
   qc='Zepto / Blinkit'),
}
NAMES = {  # language/community -> (female first, male first, surnames)
 'Marathi':(['Sayali','Prajakta','Ketaki','Rutuja','Mrunal','Gauri','Aditi','Shruti','Manasi','Pooja'],['Omkar','Siddhesh','Aniket','Tejas','Pranav','Rohit','Sagar','Nikhil','Akshay','Ninad'],['Joshi','Kulkarni','Deshpande','Patil','Jadhav','Gokhale','Pawar','Kale','Bhosale','Sawant']),
 'Gujarati':(['Krupa','Dhwani','Hetal','Nidhi','Riddhi','Janvi','Khushi','Bhumi','Foram','Mansi'],['Harsh','Parth','Jay','Dhruv','Kunal','Chirag','Nirav','Smit','Yash','Hardik'],['Patel','Shah','Mehta','Desai','Trivedi','Parikh','Joshi','Thakkar','Vora','Dave']),
 'Hindi':(['Ananya','Shreya','Priya','Neha','Kritika','Ritika','Sakshi','Anjali','Tanya','Divya'],['Aditya','Rahul','Saurabh','Ankit','Vivek','Abhishek','Gaurav','Shubham','Rohan','Kartik'],['Sharma','Verma','Gupta','Mishra','Srivastava','Tiwari','Pandey','Agarwal','Singh','Yadav']),
 'Punjabi':(['Simran','Harleen','Jasleen','Gurleen','Mehak','Navneet'],['Harpreet','Gurpreet','Arjun','Karan','Jaskaran','Manveer'],['Kaur','Singh','Sethi','Arora','Malhotra','Khanna','Bedi','Kapoor']),
 'Urdu':(['Ayesha','Zoya','Sana','Fatima','Mariam','Nazia','Hiba','Iqra'],['Faizan','Imran','Arshad','Zaid','Sameer','Rehan','Adil','Tariq'],['Khan','Siddiqui','Qureshi','Ansari','Shaikh','Hussain','Mirza','Baig']),
 'Bengali':(['Ritwika','Sohini','Debolina','Ankita','Moumita','Srijita','Paromita','Ishita','Tanushree','Rupsa'],['Sayan','Arnab','Soumyadeep','Debarghya','Rajarshi','Anirban','Subhankar','Pritam','Arijit','Sourav'],['Chatterjee','Banerjee','Mukherjee','Ghosh','Bose','Das','Sen','Dutta','Roy','Bhattacharya']),
 'Marwari':(['Pooja','Shweta','Nikita','Radhika','Megha'],['Ankit','Vikas','Rohit','Nitin','Saket'],['Agarwal','Maheshwari','Jain','Bajaj','Khaitan','Poddar']),
 'Tamil':(['Keerthana','Divya','Harini','Swathi','Nandhini','Janani','Aishwarya','Kavya','Lakshmi','Vaishnavi'],['Karthik','Arun','Vignesh','Prasanna','Hari','Sriram','Balaji','Gokul','Dinesh','Aravind'],['Subramanian','Raghavan','Krishnan','Venkatesan','Natarajan','Rajendran','Iyer','Murugan','Sundaram','Ramesh']),
 'Telugu':(['Sravya','Lahari','Manasa','Harika','Sahithi','Deepika','Bhavana','Tejaswi'],['Sai Kiran','Venkat','Ravi Teja','Srikanth','Pavan','Naveen','Harsha','Abhinav'],['Reddy','Rao','Naidu','Chowdary','Varma','Goud','Kumar','Prasad']),
 'Kannada':(['Spoorthi','Anusha','Chaitra','Rakshitha','Sahana','Meghana'],['Chiranjeevi','Pradeep','Manjunath','Darshan','Raghav','Vinay'],['Gowda','Hegde','Shetty','Rao','Bhat','Murthy']),
 'Malayalam':(['Anjana','Aswathy','Gopika','Meera','Nimisha','Parvathy'],['Arjun','Jithin','Nikhil','Rahul','Vishnu','Akhil'],['Nair','Menon','Pillai','Kurian','Thomas','Varghese']),
 'Konkani':(['Sharon','Ria','Alisha','Natasha','Prisca'],['Ryan','Joel','Clinton','Gavin','Keith'],['Fernandes','D\'Souza','Pinto','Rodrigues','Lobo']),
 'Odia':(['Sasmita','Ipsita','Smruti','Subhashree'],['Debasish','Sambit','Ashutosh','Satyajit'],['Mohanty','Panda','Mishra','Behera']),
 'Christian-Tamil':(['Jennifer','Sharon','Angel','Beulah'],['Samuel','Joseph','Daniel','Jebin'],['Raj','Prabhu','Selvaraj','David']),
}
def name_key(region, lang):
    if 'Muslim' in region or lang.startswith('Urdu'): return 'Urdu'
    if 'Christian' in region and 'Tamil' in region: return 'Christian-Tamil'
    if 'Christian' in region or lang.startswith('Konkani'): return 'Konkani'
    if 'Marwari' in region or 'Marwari' in lang: return 'Marwari'
    for k in ['Marathi','Gujarati','Punjabi','Bengali','Tamil','Telugu','Kannada','Malayalam','Odia']:
        if lang.startswith(k): return k
    return 'Hindi'

# ---------------- occupations (role, education, income anchor, design_savvy, lux bump, notes) ----------------
STUDENT_ROLES = [
 ('Final-year BTech (Computer Science)','Engineering college',0.3),('Final-year BCom','Commerce college',0.2),
 ('Final-year BBA','Management college',0.4),('Final-year BMS','Management college',0.4),('Final-year BA Economics','University college',0.3),
 ('Final-year BSc','University college',0.2),('Final-year BDes (Communication Design)','Design institute',0.95),
 ('Final-year BArch','Architecture college',0.85),('MBA (2-year PGP), first year','B-school',0.6),('MBA (2-year PGP), second year','B-school',0.65),
 ('MTech','Engineering institute',0.3),('MSc Data Science','University',0.35),('MA Mass Communication','Media school',0.7),
 ('LLB (5-year), final year','Law school',0.4),('MBBS intern','Medical college',0.2),('CA final + articleship','CA firm (articleship)',0.25),
 ('MCom','University',0.2),('BHM (hotel management), final year','Hotel management institute',0.6),('PhD scholar (social sciences)','University',0.4),
 ('MFA / fashion design','Fashion institute',0.95)]
SAL_ROLES = [ # role, sector, anchor multiplier vs Indeed sector average, design_savvy, lux
 ('Software engineer','IT services company',1.3,0.3,0.4),('Senior software engineer','Product startup',1.9,0.4,0.55),
 ('Product manager','Consumer-tech company',2.4,0.6,0.65),('Data analyst','E-commerce company',1.3,0.35,0.45),
 ('Associate consultant','Big-4 consulting firm',1.8,0.45,0.6),('Relationship manager','Private bank',1.1,0.3,0.55),
 ('Brand manager','FMCG company',2.0,0.75,0.65),('Marketing executive','Digital agency',1.0,0.7,0.5),
 ('HR business partner','Manufacturing company',1.2,0.35,0.45),('School teacher','Private CBSE school',0.7,0.3,0.3),
 ('Staff nurse','Multi-speciality hospital',0.8,0.15,0.3),('Chartered accountant','Mid-size CA firm',1.5,0.25,0.5),
 ('UX designer','SaaS company',1.6,0.95,0.55),('Medical sales manager','Pharma company',1.2,0.25,0.45),
 ('Assistant section officer','State government department',1.0,0.2,0.3),('Journalist','Digital news outlet',0.9,0.6,0.4),
 ('Architect','Architecture firm',1.2,0.9,0.55),('Customer success manager','SaaS company',1.3,0.45,0.5),
 ('Supply-chain analyst','Quick-commerce company',1.2,0.3,0.4),('Cabin crew','Domestic airline',1.0,0.55,0.6),
 ('Front-office manager','Five-star hotel',1.0,0.6,0.7),('Associate lawyer','Corporate law firm',1.7,0.4,0.65),
 ('Resident doctor','Government hospital',1.4,0.2,0.45),('Fashion merchandiser','Apparel retail chain',1.1,0.8,0.65),
 ('Content strategist','Edtech company',1.0,0.65,0.45),('Investment banking analyst','Investment bank',3.0,0.45,0.8),
 ('Store manager','Premium sportswear retailer',0.9,0.5,0.5),('Bank PO / officer','Public-sector bank',1.0,0.2,0.35)]
FOUNDER_ROLES = [
 ('Founder, D2C skincare brand','Own startup',0.85,0.75),('Owner, cloud kitchen','Own business',0.5,0.45),
 ('Freelance graphic designer','Freelance',0.95,0.5),('Wedding & portrait photographer','Freelance',0.85,0.6),
 ('Fitness coach / gym owner','Own business',0.4,0.5),('Instagram creator (food & travel)','Freelance creator',0.75,0.65),
 ('Owner, ethnic-wear boutique','Own business',0.8,0.65),('Co-founder, B2B SaaS startup','Own startup',0.5,0.6),
 ('Freelance full-stack developer','Freelance',0.35,0.45),('Event & wedding planner','Own business',0.7,0.7),
 ('Café owner','Own business',0.7,0.6),('Second-generation partner, family textile trading firm','Family business',0.3,0.55),
 ('Freelance interior designer','Freelance',0.9,0.7),('Owner, coaching / tuition centre','Own business',0.25,0.35),
 ('Co-founder, travel-experiences startup','Own startup',0.6,0.6),('Freelance copywriter','Freelance',0.7,0.45),
 ('Owner, specialty bakery','Own business',0.65,0.55),('Independent financial advisor','Own practice',0.3,0.55)]
# Indeed PayMap 2025 monthly salary anchors by experience
def salary_anchor(exp):
    if exp<=2: return 28000
    if exp<=5: return 46000
    if exp<=8: return 67000
    return 67000*(1+0.08*(exp-8))   # assumption: ~8%/yr beyond 8 yrs
def inr(x):
    if x>=100000: return f"₹{x/100000:.1f} lakh"
    return f"₹{int(round(x/1000))}k"

HOBBIES = {'fitness':['gym 4 days a week','running with a weekend club','badminton after work','yoga classes','cycling on Sundays','football league on weekends'],
           'outdoor':['Himalayan treks every year','weekend hikes in the Sahyadris','solo backpacking'],
           'food':['trying new cafés','home baking','food blogging on Instagram','cooking regional recipes'],
           'design':['sketching','collecting typography and packaging pictures','photography'],
           'culture':['Bollywood and OTT binge-watching','stand-up comedy shows','K-dramas','reading fiction','theatre','music gigs','cricket on TV','gaming'],
           'beauty':['skincare routines and reels','makeup tutorials','following beauty creators']}

personas=[]
pid=0
# build occupation x age x gender slots
slots=[]
for occ,d in OCC_AGE.items():
    for band,n in d.items():
        for i in range(n): slots.append((occ,band))
# gender: balance within occupation (24/24,27/27,9/9)
R.shuffle(slots)
slots.sort(key=lambda s:s[0])
gender=[]
for occ in OCC_AGE:
    k=sum(1 for s in slots if s[0]==occ)
    g=['Woman']*(k//2)+['Man']*(k-k//2); R.shuffle(g); gender+=g
cities=[c for c,n in CITY_N.items() for _ in range(n)]; R.shuffle(cities)
# version: balanced within occupation x gender
rows=list(zip(slots,gender,cities))
ver=[None]*120
from collections import defaultdict
grp=defaultdict(list)
for i,((occ,band),g,c) in enumerate(rows): grp[(occ,g)].append(i)
for k,idx in grp.items():
    R.shuffle(idx)
    for j,i in enumerate(idx): ver[i]=1 if j%2==0 else 2
# fix total to exactly 60/60
while sum(1 for v in ver if v==1)>60:
    i=[i for i,v in enumerate(ver) if v==1][R.randint(0,sum(1 for v in ver if v==1))]; ver[i]=2
while sum(1 for v in ver if v==2)>60:
    i=[i for i,v in enumerate(ver) if v==2][R.randint(0,sum(1 for v in ver if v==2))]; ver[i]=1

used_names=set()
ODD=['January','March','May','July','September','November']; EVEN=['February','April','June','August','October','December']
for i,((occ,band),g,city) in enumerate(rows):
    ci=CITY_INFO[city]
    lo,hi=AGE_RANGE[band]
    if occ=='student': hi=min(hi,27)
    age=int(R.randint(lo,hi+1))
    o=ci['origins']; p=np.array([x[2] for x in o]); p/=p.sum()
    region,lang,_=o[R.choice(len(o),p=p)]
    nk=name_key(region,lang); F,M,S=NAMES[nk]
    for _ in range(50):
        nm=f"{(F if g=='Woman' else M)[R.randint(len(F if g=='Woman' else M))]} {S[R.randint(len(S))]}"
        if nm not in used_names: break
    used_names.add(nm)
    born_city = region==city or region.startswith(city.split()[0]) or (city=='Mumbai' and region=='Maharashtra' and R.rand()<0.6) \
        or (city=='Pune' and region=='Maharashtra') or (city=='Kolkata' and region=='West Bengal') or (city=='Chennai' and 'Tamil' in region) \
        or (city=='Ahmedabad' and region=='Gujarat') or (city=='Hyderabad' and region in ('Telangana','Hyderabad (Deccani Muslim family)')) \
        or (city=='Bengaluru' and region=='Karnataka') or (city=='Delhi NCR' and region in ('Delhi','Old Delhi (Muslim family)'))
    if occ=='student':
        if age>=24: pool=[r for r in STUDENT_ROLES if any(t in r[0] for t in ['MBA','MTech','MSc','MA ','PhD','MCom','CA ','MFA','LLB','MBBS'])]
        else: pool=[r for r in STUDENT_ROLES if not any(t in r[0] for t in ['PhD','MBA (2-year PGP), second'])]
        role,inst,ds=pool[R.randint(len(pool))]
        exp=0; income=int(R.choice([6000,8000,10000,12000,15000,20000,25000]))
        if 'articleship' in role or 'MBBS' in role or 'PhD' in role: income=int(R.choice([15000,25000,37000]))
        inc_txt=f"Allowance/stipend about {inr(income)} a month"
        lux_bump=0.45; living=R.choice(['lives with parents','college hostel','shared PG accommodation','shared flat with two friends'],p=[0.45,0.2,0.2,0.15] if born_city else [0.05,0.4,0.35,0.2])
        sector=inst
    elif occ=='salaried':
        pool=SAL_ROLES if age>=25 else [r for r in SAL_ROLES if r[0] not in ('Product manager','Brand manager','Chartered accountant','Resident doctor','Associate lawyer','Front-office manager','Store manager')]
        role,sector,mult,ds,lux_bump=pool[R.randint(len(pool))]
        exp=max(0,age-22-int(R.randint(0,2)))
        income=int(round(salary_anchor(exp)*mult*R.uniform(0.85,1.15),-3))
        inc_txt=f"Take-home about {inr(income)} a month"
        living=R.choice(['lives with parents','rented 1BHK alone','shared flat','lives with spouse','lives with spouse and child'],
                        p=[0.5,0.2,0.3,0,0] if age<26 else ([0.2,0.2,0.15,0.3,0.15] if age<31 else [0.1,0.05,0.0,0.35,0.5]))
        inst=sector
    else:
        role,inst,ds,lux_bump=FOUNDER_ROLES[R.randint(len(FOUNDER_ROLES))]
        exp=age-23; income=int(round(R.choice([30000,50000,80000,120000,200000])*R.uniform(0.8,1.2),-3))
        inc_txt=f"Variable income, roughly {inr(income)} a month in a typical month"
        living=R.choice(['lives with parents','rented flat alone','lives with spouse','lives with spouse and child'],p=[0.25,0.15,0.3,0.3] if age<31 else [0.1,0.05,0.35,0.5])
        sector=inst
    personas.append(dict(i=i,occ=occ,band=band,gender=g,city=city,age=age,region=region,lang=lang,name=nm,born_city=bool(born_city),
                         role=role,institution=inst,ds_base=ds,lux_bump=lux_bump,income=income,inc_txt=inc_txt,living=living,version=ver[i],exp=exp))

# ---------------- traits ----------------
inc_rank=pd.Series([p['income'] for p in personas]).rank(pct=True).values
FIT_P = {'Man':0.30,'Woman':0.18}   # gym/regular exercise; Gympik 30% membership (20-35, metros); TUS 2024 urban men 19.5% vs women 8.1% daily
for k,p in enumerate(personas):
    youth=(40-p['age'])/19
    p['youth']=youth
    p['design_savvy']=float(np.clip(p['ds_base']+R.normal(0,0.12),0,1))
    p['lux_orient']=float(np.clip(0.25+0.35*inc_rank[k]+0.3*(p['lux_bump']-0.45)+R.normal(0,0.12),0,1))
    p['traditional_taste']=float(np.clip(0.35+0.3*(1-youth)+(0.15 if 'family' in p['role'].lower() or 'boutique' in p['role'].lower() else 0)+R.normal(0,0.15),0,1))
    p['nature_affinity']=float(np.clip(0.45+R.normal(0,0.2)+(0.15 if 'skincare' in p['role'] or 'yoga' in p['role'] else 0),0,1))
    fit = R.rand()< (FIT_P[p['gender']]*(1.2 if p['age']<=30 else 0.85)) or ('Fitness' in p['role']) or ('sportswear' in p['institution'])
    outdoor = R.rand()<0.08 or ('travel' in p['role'].lower() and R.rand()<0.6)
    p['fitness']=bool(fit); p['outdoor']=bool(outdoor)
    p['beauty_involvement']=float(np.clip((0.62 if p['gender']=='Woman' else 0.22)+0.15*youth-0.07+R.normal(0,0.15)+(0.3 if 'skincare' in p['role'] or 'Fashion' in p['role'] or 'MFA' in p['role'] else 0),0,1))
    p['foodie']=float(np.clip(0.45+R.normal(0,0.2)+(0.35 if any(t in p['role'] for t in ['kitchen','Café','bakery','food']) else 0),0,1))
    # foreign travel (Ministry of Tourism ~28-33M departures/yr; Europe ~13% of departures) -> assumption by income/occupation
    pa = 0.08 if p['occ']=='student' else 0.12+0.45*inc_rank[k]
    p['abroad']=bool(R.rand()<pa)
    p['europe']=bool(p['abroad'] and R.rand()<0.28)
    hob=[]
    if p['fitness']: hob.append(HOBBIES['fitness'][R.randint(6)])
    if p['outdoor']: hob.append(HOBBIES['outdoor'][R.randint(3)])
    if p['foodie']>0.65: hob.append(HOBBIES['food'][R.randint(4)])
    if p['design_savvy']>0.7: hob.append(HOBBIES['design'][R.randint(3)])
    if p['beauty_involvement']>0.7: hob.append(HOBBIES['beauty'][R.randint(3)])
    c=HOBBIES['culture']; hob+= [c[j] for j in R.choice(len(c),2 if len(hob)<2 else 1,replace=False)]
    p['hobbies']=hob
    # aesthetic label
    tags=[]
    if p['lux_orient']>0.62: tags.append('aspires to premium/luxury brands')
    elif p['lux_orient']<0.32: tags.append('value-conscious, distrusts "fancy" branding')
    if p['design_savvy']>0.7: tags.append('notices typography and layout; prefers clean, minimal design')
    if p['traditional_taste']>0.62: tags.append('likes heritage and ornate, "classic" looks')
    if p['youth']>0.75 and p['traditional_taste']<0.45: tags.append('drawn to bold, playful, meme-able visuals')
    if p['nature_affinity']>0.68: tags.append('warms to nature/organic cues')
    if not tags: tags.append('no strong design preference; goes by gut feel')
    p['aesthetic']='; '.join(tags)
    # scale style (Harzing 2006: Indian respondents higher acquiescence and extreme responding than East Asian)
    p['style']=R.choice(['extreme','moderate','midpoint','acquiescent'],p=[0.30,0.45,0.13,0.12])
# careless respondents: 5
careless_idx = list(R.choice(range(120),5,replace=False))
ctypes=['straightline_5','straightline_4','same_per_logo','random_fast','random_fast']
for j,k in enumerate(careless_idx): personas[k]['style']='careless:'+ctypes[j]
# birth months, balanced by version
for p in personas:
    p['month']=(ODD if p['version']==1 else EVEN)[R.randint(6)]

# shopping channels (BofA Nov 2025 qcom prefs; Myntra/Amazon Gen Z share)
for p in personas:
    ch=[CITY_INFO[p['city']]['qc']+' for groceries']
    ch.append('Myntra' if p['youth']>0.5 or p['beauty_involvement']>0.5 else 'Amazon')
    if p['beauty_involvement']>0.55: ch.append('Nykaa')
    if p['lux_orient']>0.6: ch.append('Tata CLiQ Luxury / brand stores in malls')
    if p['lux_orient']<0.35: ch.append('Meesho / local markets')
    ch.append(R.choice(['Amazon','Flipkart','Ajio']))
    p['channels']=', '.join(dict.fromkeys(ch))
json.dump(personas,open('/tmp/w2/personas_raw.json','w'),default=str)
print(pd.DataFrame(personas)[['occ','gender','city','band','version','style']].apply(lambda s:s.value_counts().to_dict()).to_string())
