import pandas as pd, numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

P=["approachability","premiumness","excitement"]
b=pd.read_csv('brands.csv'); a=pd.read_csv('attributes.csv'); r=pd.read_csv('ai_rater_scores.csv')
fit=pd.read_csv('model_fit.csv'); W=pd.read_csv('model_weights.csv'); pr=pd.read_csv('predictions.csv'); S=pd.read_csv('survey_pairs.csv')
study=b[b.in_study].merge(a,on='brand_id')

F=Font(name='Arial',size=10); FB=Font(name='Arial',size=10,bold=True); FH=Font(name='Arial',size=10,bold=True,color='FFFFFF')
FT=Font(name='Arial',size=14,bold=True)
HF=PatternFill('solid',start_color='1F3864'); YF=PatternFill('solid',start_color='FFFF00')
GF=PatternFill('solid',start_color='E2EFDA'); OF=PatternFill('solid',start_color='FCE4D6'); RF=PatternFill('solid',start_color='F8CBAD')
wb=Workbook()

def table(ws,df,r0=1,widths=None,fmt=None):
    for j,c in enumerate(df.columns,1):
        x=ws.cell(r0,j,c); x.font=FH; x.fill=HF; x.alignment=Alignment(wrap_text=True,vertical='center')
    for i,row in enumerate(df.itertuples(index=False),r0+1):
        for j,v in enumerate(row,1):
            if isinstance(v,(float,np.floating)) and np.isnan(v): v=None
            if isinstance(v,(np.bool_,bool)): v=bool(v)
            if isinstance(v,np.integer): v=int(v)
            if isinstance(v,np.floating): v=float(v)
            x=ws.cell(i,j,v); x.font=F
            if fmt and df.columns[j-1] in fmt: x.number_format=fmt[df.columns[j-1]]
    for j,c in enumerate(df.columns,1):
        ws.column_dimensions[get_column_letter(j)].width=(widths or {}).get(c,max(10,min(34,len(str(c))+2)))
    ws.freeze_panes=ws.cell(r0+1,1)

# ---------- README ----------
ws=wb.active; ws.title='README'
lines=[("Logo positioning model – results",FT),("",F),
("What this workbook contains",FB),
("Model_Fit: how well the trained model (option B) and the literature baseline (option A) predict the AI-rater scores, per industry and parameter.",F),
("Survey_Pairs: the 8 survey pairs (2 per industry) plus 4 backups, with the AI's choice on each parameter. Images are in pair_images/ (same pair IDs).",F),
("Parameter_Test: the checks of Modernity (replacing Excitement) and Ruggedness (replacing Trustworthiness). Ruggedness adopted, Modernity not.",F),
("Survey_Questions: the wording to use in Google Forms.",F),
("Test_Predictions: predicted parameter scores (1–7) for all 59 test logos.",F),
("Model_Weights: fitted weight of each attribute (per 1 SD of the attribute, within industry).",F),
("Attributes: the 9 measured items for all 193 logos in the four industries, plus descriptors.",F),
("AI_Rater_Scores: the AI-rater training scores (134 training logos).",F),
("Human_Responses_Template: the format step4_compare_with_humans.py expects.",F),
("Industries: the industry assigned to every one of the 695 brands.",F),
("",F),("Method in brief",FB),
("1. Industries: Beverages (non-alcoholic) 45, Beauty & personal care 55, Packaged food & snacks 50, Fashion 43. (Revision 2: Beauty replaced Automotive.) Random 70/30 split per industry (seed 42).",F),
("2. Attributes: roundness, hue, lightness, vividness, dominance (+ colour count), contrast (+ light-on-dark), symmetry, descriptiveness, visual complexity.",F),
("   Roundness, symmetry and complexity are stretched to 1–7 over the 5th–95th percentile of all 697 logos.",F),
("   Descriptiveness was scored by the AI rater (1–7); a CLIP version is in optional_clip_descriptiveness.py.",F),
("3. Parameters: Approachability, Premiumness, Excitement (Trustworthiness and Modernity were tested and dropped; Ruggedness was tested, met its rule, but was then dropped by choice to keep three parameters). The AI rater (Claude) scored training logos 1–7, seeing only the logo and its industry.",F),
("4. Option B: per industry and parameter, a ridge regression on the literature-linked attributes, strength chosen by leave-one-out (LOO) error.",F),
("   Option A (baseline): equal weights on the same attributes in their expected direction, no fitting.",F),
("5. Survey: 2 pairs per industry (8 pairs, 24 questions, about 2 minutes), one version for everyone. Pairs are those with the clearest predicted",F),
("   differences where models A and B agree on at least 2 of 3 parameters. Answers: Logo A / Logo B / Cannot say. Left/right randomised.",F),
("",F),("How to read Model_Fit",FB),
("loo_r_model_B: correlation between the model's leave-one-out predictions and the rater scores. 'usable' ≥ 0.30, 'weak' 0–0.30, 'none' ≤ 0.",F),
("A negative LOO r means the attributes carry no usable signal for that parameter: the model shrinks to the average and its survey choices are close to guesses.",F),
("r_baseline_A: correlation of the literature baseline with the rater scores (no fitted parameters, so no LOO needed).",F),
("",F),("Limitations to state in the report",FB),
("The AI rater and the model builder are the same system (Claude), so the rater is not independent.",F),
("Each industry has only 30–35 training logos, so weights are noisy; read them as directions, not precise effects.",F),
("The logo set is US brands from around 2009; some students will recognise brands, which can colour their judgments.",F),
("Dominance, contrast and complexity links to the parameters are project assumptions, not findings from the papers.",F)]
for i,(t,f) in enumerate(lines,1):
    c=ws.cell(i,1,t); c.font=f
ws.column_dimensions['A'].width=150

# ---------- Model_Fit ----------
ws=wb.create_sheet('Model_Fit')
f2=fit.copy(); f2['industry']=f2.industry; 
table(ws,f2,fmt={'loo_r_model_B':'0.00','loo_mae_model_B':'0.00','r_baseline_A':'0.00'},widths={'industry':28,'parameter':17})
n=len(f2)+1; col={c:get_column_letter(j) for j,c in enumerate(f2.columns,1)}
for i in range(2,n+1):
    s=ws[f"{col['model_B_signal']}{i}"].value
    ws[f"{col['model_B_signal']}{i}"].fill={'usable':GF,'weak':OF,'none':RF}[s]
k=n+2
ws.cell(k,1,'Summary').font=FB
items=[('Average LOO r, model B',f"=AVERAGE({col['loo_r_model_B']}2:{col['loo_r_model_B']}{n})",'0.00'),
       ('Average r, baseline A',f"=AVERAGE({col['r_baseline_A']}2:{col['r_baseline_A']}{n})",'0.00'),
       ('Cells where model B is usable',f"=COUNTIF({col['model_B_signal']}2:{col['model_B_signal']}{n},\"usable\")",'0'),
       ('Cells where baseline A r ≥ 0.30',f"=COUNTIF({col['r_baseline_A']}2:{col['r_baseline_A']}{n},\">=0.3\")",'0'),
       ('Total industry × parameter cells',f"=COUNTA({col['parameter']}2:{col['parameter']}{n})",'0')]
for i,(lab,fm,nf) in enumerate(items,k+1):
    ws.cell(i,1,lab).font=F; c=ws.cell(i,2,fm); c.font=F; c.number_format=nf

# ---------- Survey_Pairs ----------
ws=wb.create_sheet('Survey_Pairs')
cols=['pair_id','use','industry','logo_A','logo_B']+[f'AI_B_{p}' for p in P]+[f'AI_A_{p}' for p in P]+[f'gap_B_{p}' for p in P]+['logo_A_id','logo_B_id']
table(ws,S[cols],widths={'industry':28,'logo_A':20,'logo_B':20})
ws.cell(len(S)+4,1,"use = survey (ask these) or backup (only if a survey pair has to be replaced).").font=F
ws.cell(len(S)+3,1,"AI_B_* = trained model's choice (A or B). AI_A_* = literature baseline's choice. gap_B_* = model's predicted score of A minus B on the 1–7 scale; small gaps are close calls.").font=F

# ---------- Survey_Questions ----------
ws=wb.create_sheet('Survey_Questions')
qs=pd.DataFrame([
 ('Intro','You will see pairs of logos from the same industry. Judge them only on how the logo looks. There are no right answers.'),
 ('Approachability','Which logo looks more approachable – friendly, warm and easy to relate to?'),
 ('Premiumness','Which logo looks more premium – luxurious, upscale or prestigious?'),
 ('Excitement','Which logo looks more exciting – energetic, bold or youthful?'),

 ('Answer options','Logo A / Logo B / Cannot say (one choice per question)'),
 ('Structure','One section per pair: the pair image, then the four questions above. Pairs: BEAU-1, BEAU-2, BEV-1, BEV-2, FASH-1, FASH-2, FOOD-1, FOOD-2. Shuffle section order if Forms allows. 24 questions in total.')],
 columns=['item','text'])
table(ws,qs,widths={'item':18,'text':130})

# ---------- Test_Predictions ----------
ws=wb.create_sheet('Test_Predictions')
p2=pr[['brand_id','brand','industry']+[f'pred_{p}' for p in P]+[f'baseline_{p}' for p in P]]
table(ws,p2,fmt={c:'0.00' for c in p2.columns if c.startswith(('pred','baseline'))},widths={'brand':22,'industry':28})
ws.cell(len(p2)+3,1,'pred_* = model B score on the 1–7 rater scale. baseline_* = option A score in standard units (higher = more of the parameter; not on the 1–7 scale).').font=F

# ---------- Model_Weights ----------
ws=wb.create_sheet('Model_Weights')
table(ws,W,fmt={'weight_per_sd':'0.000'},widths={'industry':28,'parameter':17,'attribute':16})

# ---------- Attributes ----------
ws=wb.create_sheet('Attributes')
at=study[['brand_id','brand','industry','split','roundness','hue','lightness','vividness','dominance','n_colours','contrast','light_on_dark','symmetry','descriptiveness','complexity','on_box','main_rgb']]
table(ws,at,fmt={c:'0.00' for c in ['roundness','hue','lightness','vividness','dominance','contrast','symmetry','complexity']},widths={'brand':22,'industry':28})
ws.cell(len(at)+3,1,'hue blank = black/grey (chroma < 10). on_box = logo sits on a coloured box that reaches the image edge (box and mark pooled for roundness).').font=F

# ---------- AI_Rater_Scores ----------
ws=wb.create_sheet('AI_Rater_Scores')
rr=b.merge(r,on='brand_id'); rr=rr[rr.split=='train'][['brand_id','brand','industry']+[f'rater_{p}' for p in P]+['rater_ruggedness','rater_trustworthiness','rater_modernity']]
table(ws,rr,widths={'brand':22,'industry':28})

ws.cell(len(rr)+3,1,'rater_trustworthiness (old industries only) and rater_modernity were kept only for the parameter tests; they are not used in the final model.').font=F

# ---------- Parameter_Test ----------
ws=wb.create_sheet('Parameter_Test',2)
old=pd.read_csv('parameter_test.csv'); of=pd.read_csv('../../data/model_fit.csv')
pt=pd.concat([fit[fit.parameter.isin(['excitement','ruggedness'])][['industry','parameter','loo_r_model_B','r_baseline_A']].assign(drivers=lambda d:d.parameter.map({'excitement':'symmetry (−), vividness (+), warm_hue (+)','ruggedness':'roundness (−), lightness (−), symmetry (+)'})),
 of[of.parameter=='trustworthiness'][['industry','parameter','loo_r_model_B','r_baseline_A']].assign(drivers='descriptiveness (+), roundness (−), blue_hue (+)  [old 4 industries; dropped]'),
 old[old.parameter=='modernity'].assign(drivers=lambda d:d.drivers.astype(str)+'  [old 4 industries; dropped]')],ignore_index=True)[['industry','parameter','drivers','loo_r_model_B','r_baseline_A']]
table(ws,pt,fmt={'loo_r_model_B':'0.00','r_baseline_A':'0.00'},widths={'industry':28,'parameter':14,'drivers':48})
k=len(pt)+3
ws.cell(k,1,'Summary').font=FB
for i,(lab,par,c) in enumerate([('Average baseline r – Excitement','excitement','E'),('Average baseline r – Ruggedness','ruggedness','E'),('Average baseline r – Trustworthiness (old 4 industries)','trustworthiness','E'),('Average baseline r – Modernity (old 4 industries)','modernity','E'),
                                 ('Average LOO r (model B) – Excitement','excitement','D'),('Average LOO r (model B) – Ruggedness','ruggedness','D')],k+1):
    ws.cell(i,1,lab).font=F
    x=ws.cell(i,2,f'=AVERAGEIF($B$2:$B${len(pt)+1},"{par}",{c}2:{c}{len(pt)+1})'); x.font=F; x.number_format='0.00'
ws.cell(k+8,1,'Decisions: Modernity was not better than Excitement, so Excitement stays. Ruggedness (average baseline r about 0.29, above the 0.25 rule fixed beforehand) was tested but dropped by choice, leaving three parameters. Excitement is weakest in Beauty (baseline r 0.03) and should be read cautiously. Ruggedness overlaps with Excitement (r = 0.49 between AI ratings).').font=F

# ---------- Human_Responses_Template ----------
ws=wb.create_sheet('Human_Responses_Template')
ws['A1']='Fill one row per respondent × pair × question, then save this sheet as human_responses.csv (columns A–D only) for step4_compare_with_humans.py.'; ws['A1'].font=FB
ws['A2']='Yellow cells are where data goes. Row 4 is an example – delete it before saving.'; ws['A2'].font=F
for j,c in enumerate(['respondent_id','pair_id','parameter','choice'],1):
    x=ws.cell(3,j,c); x.font=FH; x.fill=HF; ws.column_dimensions[get_column_letter(j)].width=18
for j,v in enumerate(['R001','BEV-1','premiumness','A'],1):
    x=ws.cell(4,j,v); x.font=F; x.fill=YF
ws['F3']='parameter must be one of: approachability, premiumness, excitement. choice must be A, B or C (C = Cannot say).'; ws['F3'].font=F

# ---------- Industries ----------
ws=wb.create_sheet('Industries')
ind=b[['brand_id','brand','industry','in_study','split']]
table(ws,ind,widths={'brand':30,'industry':36})

wb.save('../logo_positioning_model_results_v2.xlsx'); print('saved')
