"""Builds the designed images for the Google Form survey: banner, guide card, 8 side-by-side pair cards."""
import os, pandas as pd
from PIL import Image, ImageDraw, ImageFont
OUT='../survey/drive_upload'; os.makedirs(OUT,exist_ok=True)
D='/usr/share/fonts/truetype/dejavu/'
def F(sz,b=False): return ImageFont.truetype(D+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),sz)
INK=(31,41,55); MUTED=(107,114,128); BG=(247,245,240); NAVY=(45,42,110); LIGHT=(201,199,240); BORDER=(217,214,204)
def wrap(d,text,font,maxw):
    out=[];line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: line=t
        else: out.append(line); line=w
    if line: out.append(line)
    return out
def center(d,cx,y,text,font,fill): d.text((cx-d.textlength(text,font=font)/2,y),text,font=font,fill=fill)

# ---- banner ----
W,H=1400,340; im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
center(d,W/2,62,'Logo Race!',F(92,True),'white')
center(d,W/2,176,'Two logos. Three questions. A 2-minute survey.',F(38),LIGHT)
chips=[('Approachable',(255,255,255),NAVY),('Premium',(255,255,255),NAVY),('Exciting',(255,255,255),NAVY)]
f=F(30,True); ws=[d.textlength(c[0],font=f)+64 for c in chips]; x=(W-sum(ws)-2*24)/2
for (t,bg,fg),w in zip(chips,ws):
    d.rounded_rectangle([x,248,x+w,300],radius=26,fill=bg); d.text((x+32,255),t,font=f,fill=fg); x+=w+24
im.save(f'{OUT}/00_banner.png')

# ---- guide card ----
W,H=1400,910; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
center(d,W/2,28,'The three questions, explained',F(46,True),INK)
cards=[('Approachable',(222,235,255),(37,99,235),'Friendly, warm and easy to relate to. Feels welcoming, like a brand you would feel comfortable talking to.','Less of it:  cold, distant, formal'),
       ('Premium',(255,240,214),(194,120,3),'Luxurious, upscale and prestigious. Looks high-end, like something worth paying extra for.','Less of it:  basic, budget, everyday'),
       ('Exciting',(252,228,236),(219,39,119),'Energetic, bold and lively. Grabs your attention and feels full of energy.','Less of it:  calm, quiet, subdued')]
cw=(W-100-2*30)//3
for i,(h,tint,acc,df,low) in enumerate(cards):
    x=50+i*(cw+30); y=110
    d.rounded_rectangle([x,y,x+cw,y+510],radius=28,fill='white',outline=BORDER,width=2)
    d.rounded_rectangle([x,y,x+cw,y+110],radius=28,fill=tint); d.rectangle([x,y+60,x+cw,y+110],fill=tint)
    d.ellipse([x+28,y+34,x+28+42,y+34+42],fill=acc); d.text((x+86,y+30),h,font=F(40,True),fill=INK)
    ty=y+140
    for ln in wrap(d,df,F(30),cw-60): d.text((x+30,ty),ln,font=F(30),fill=INK); ty+=44
    ty=y+385; d.line([x+30,ty,x+cw-30,ty],fill=BORDER,width=2); ty+=22
    for ln in wrap(d,low,F(27),cw-60): d.text((x+30,ty),ln,font=F(27),fill=MUTED); ty+=38
d.rounded_rectangle([50,640,W-50,880],radius=28,fill=(232,230,245))
center(d,W/2,658,'How to answer: use the 1 to 7 scale under each pair',F(34,True),NAVY)
for k in range(1,8):
    cx=W/2+(k-4)*135; cy=748
    d.ellipse([cx-30,cy-30,cx+30,cy+30],fill=NAVY if k!=4 else (255,255,255),outline=NAVY,width=4)
    center(d,cx,cy-19,str(k),F(34,True),'white' if k!=4 else NAVY)
d.line([W/2-3*135+34,748,W/2-34,748],fill=NAVY,width=3) if False else None
center(d,W/2-3*135,790,'Logo A is much more',F(25),INK); center(d,W/2,790,'both about equal',F(25),INK); center(d,W/2+3*135,790,'Logo B is much more',F(25),INK)
center(d,W/2,837,'Slide toward the logo that fits better. Choose 4 if you really see no difference.',F(24),MUTED)
im.save(f'{OUT}/01_guide.png')

# ---- pair cards ----
S=pd.read_csv('survey_pairs.csv').set_index('pair_id')
ORDER=['BEAU-1','FASH-1','BEV-1','FOOD-1','BEAU-2','FASH-2','BEV-2','FOOD-2']
pd.DataFrame({'pair_number':range(1,9),'pair_id':ORDER}).to_csv('../survey/PAIR_ORDER.csv',index=False)
def card(d,im,x,y,w,h,bid,letter):
    d.rounded_rectangle([x,y,x+w,y+h],radius=30,fill='white',outline=BORDER,width=3)
    lg=Image.open(f'logos/{bid}.png').convert('RGB'); box=(w-90,h-90); r=min(box[0]/lg.width,box[1]/lg.height,1.6)
    lg=lg.resize((max(1,int(lg.width*r)),max(1,int(lg.height*r))),Image.LANCZOS); im.paste(lg,(int(x+(w-lg.width)/2),int(y+(h-lg.height)/2)))
    pw=210; px=x+(w-pw)/2; d.rounded_rectangle([px,y+h+24,px+pw,y+h+84],radius=30,fill=NAVY)
    center(d,x+w/2,y+h+36,f'LOGO {letter}',F(32,True),'white')
for n,pid in enumerate(ORDER,1):
    r=S.loc[pid]; W,H=1400,780; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    ind=r.industry.replace('–','-'); f=F(32,True); cw_=d.textlength('Industry: '+ind,font=f)+70
    d.rounded_rectangle([(W-cw_)/2,28,(W+cw_)/2,86],radius=29,fill=(232,230,245)); center(d,W/2,38,'Industry: '+ind,f,NAVY)
    card(d,im,70,130,580,470,int(r.logo_A_id),'A'); card(d,im,750,130,580,470,int(r.logo_B_id),'B')
    d.ellipse([W/2-44,320,W/2+44,408],fill=NAVY); center(d,W/2,343,'VS',F(36,True),'white')
    im.save(f'{OUT}/pair_{n}.png')
print(sorted(os.listdir(OUT)))
