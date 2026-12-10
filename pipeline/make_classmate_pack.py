"""Pick 20 training logos (5 per industry, none from survey/backup pairs) spread across the AI rater's scores,
and build the classmate rating workbook (no AI scores shown) + a private answer key."""
import numpy as np, pandas as pd
from PIL import Image
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font, Alignment, PatternFill
P=["approachability","premiumness","excitement"]
b=pd.read_csv('brands.csv'); r=pd.read_csv('ai_rater_scores.csv'); s=pd.read_csv('survey_pairs.csv')
used=set(s.logo_A_id)|set(s.logo_B_id)
tr=b[b.in_study&(b.split=='train')&~b.brand_id.isin(used)].merge(r,on='brand_id')
rng=np.random.default_rng(11); picked=[]
for ind,g in tr.groupby('industry'):
    X=g[[f'rater_{p}' for p in P]].to_numpy(float); ids=list(g.brand_id)
    sel=[int(np.argmax(X[:,1]))]
    while len(sel)<5:
        d=np.min(((X[:,None,:]-X[sel][None,:,:])**2).sum(2),axis=1); d[sel]=-1; sel.append(int(np.argmax(d)))
    picked+= [ids[i] for i in sel]
picked=list(rng.permutation(picked))
key=pd.DataFrame({'code':[f'L{i+1:02d}' for i in range(20)],'brand_id':picked}).merge(b[['brand_id','brand','industry']],on='brand_id').merge(r[['brand_id']+[f'rater_{p}' for p in P]],on='brand_id')
key.to_csv('../classmate_check/PRIVATE_ai_key.csv',index=False)
print(key[['code','brand','industry']+[f'rater_{p}' for p in P]].to_string(index=False))
# ---- workbook ----
wb=Workbook(); ws=wb.active; ws.title='Instructions'
txt=["Logo rating task (about 8 minutes)",
"Thank you! You will rate 20 logos. For each logo, give three ratings from 1 to 7 based on your first impression of the LOGO (not the company).",
"Each logo is shown with its industry. Rate how the logo looks for a brand in that industry. Use the whole scale; there are no right answers.",
"",
"Approachability: 1 = cold / distant / hard to relate to ... 7 = friendly, warm, easy to relate to",
"Premiumness:     1 = cheap / mass-market ... 7 = luxurious, upscale, prestigious",
"Excitement:      1 = calm / sedate / old-fashioned ... 7 = energetic, bold, youthful",
"",
"Please rate on your own, without discussing with others. Do not look up the brands.",
"Fill the yellow cells in the 'Ratings' sheet. Type your name or initials in cell B1 there. Save the file and send it back."]
for i,t in enumerate(txt,1): ws.cell(i,1,t)
ws['A1'].font=Font(bold=True,size=14); ws.column_dimensions['A'].width=130
for row in ws.iter_rows(): 
    for c in row: c.alignment=Alignment(wrap_text=True,vertical='top')
w=wb.create_sheet('Ratings'); w['A1']='Rater name / initials:'; w['A1'].font=Font(bold=True)
w['B1'].fill=PatternFill('solid',fgColor='FFF2CC')
hdr=['Code','Logo','Industry','Approachability (1-7)','Premiumness (1-7)','Excitement (1-7)']
for j,h in enumerate(hdr,1):
    c=w.cell(3,j,h); c.font=Font(bold=True); c.alignment=Alignment(wrap_text=True,horizontal='center')
for k in 'ABCDEFG': w.column_dimensions[k].width={'A':8,'B':34,'C':26}.get(k,18)
dv=DataValidation(type='whole',operator='between',formula1=1,formula2=7,showErrorMessage=True,error='Enter a whole number from 1 to 7'); w.add_data_validation(dv)
import os; os.makedirs('/tmp/cm',exist_ok=True)
for i,(_,row) in enumerate(key.iterrows()):
    rr=4+i; w.row_dimensions[rr].height=95
    w.cell(rr,1,row.code).alignment=Alignment(vertical='center',horizontal='center')
    w.cell(rr,3,row.industry).alignment=Alignment(vertical='center',wrap_text=True)
    im=Image.open(f'logos/{row.brand_id}.png').convert('RGB'); im.thumbnail((230,120)); p=f'/tmp/cm/{row.code}.png'; im.save(p)
    xi=XLImage(p); xi.width,xi.height=im.size[0]*0.62,im.size[1]*0.62; w.add_image(xi,f'B{rr}')
    for j in range(4,7):
        c=w.cell(rr,j); c.fill=PatternFill('solid',fgColor='FFF2CC'); c.alignment=Alignment(horizontal='center',vertical='center'); dv.add(c)
w.freeze_panes='A4'
wb.save('../classmate_check/Classmate_rating_sheet.xlsx')
