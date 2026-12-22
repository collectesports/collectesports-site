"""Example only: how the Dplus KIA 2025 checklist and its branded placeholder cards were made (Dec 2026).
Paths assume the old workspace; adapt them (pictures -> img/, data -> source/data/) before reusing."""
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/home/claude/site'; FD='/home/claude/collectesports-site/tools/fonts/'
A=lambda n:ImageFont.truetype(FD+'Anton.woff',n); I=lambda n,b=False:ImageFont.truetype(FD+('Inter-Bold.otf' if b else 'Inter-SemiBold.otf'),n)
lg=Image.open(S+'/img/brands/dplus-kia.webp').convert('L'); lg=lg.crop(lg.point(lambda v:255 if v>40 else 0).getbbox())
logo=Image.new('RGBA',lg.size,(255,255,255,0)); logo.putalpha(lg)
MINT=(143,227,196)
TIER={'Base':(170,176,172),'Special':(143,227,196),'Uniform':(214,232,140),'Rookie Patch Auto':(245,178,26),'Sticker Auto':(196,240,90),'On-Auto':(255,122,200)}
first=[('Siwoo','Jeon Si-woo','TOP'),('Lucid','Choi Yong-hyeok','JGL'),('ShowMaker','Heo Su','MID'),('Aiming','Kim Ha-ram','ADC'),('BeryL','Cho Geon-hee','SPT')]
second=[('Jaehyuk','Kwon Jae-hyuk','Academy'),('Sharvel','Kim Dan-woo','Academy'),('Garden','Seol Jeong-won','Academy'),('Wayne','Hwang Seo-hyeon','Academy'),('Thumb','Noh Hyeong-jun','Academy'),('Berr','Lee Jun-min','Academy')]
coach=[('Bengi','Bae Seong-ung','Head Coach')]
cards=[]
def add(pl,rar,cat,circ=None,real=None,team=False):
    cards.append(dict(pl=pl,rar=rar,cat=cat,circ=circ,real=real,team=team))
for p,_,_ in first:
    for n in range(1,21): add(p,'Base',f'Base #{n:02d}')
for n in range(1,4): add('Dplus KIA','Base',f'Team Base #{n}',team=True)
for p,_,_ in first:
    for n in range(1,4): add(p,'Special',f'Exclusive Cut #{n}')
for n in range(1,7): add('Dplus KIA','Special',f'Team Exclusive Cut #{n}',team=True)
for p,_,_ in first: add(p,'Special','Moving Lenticular')
for p,_,_ in first:
    for cat,c in (('Uniform Base',None),('Uniform Parallel',None),('Uniform Silver',10),('Uniform Gold',5),('Uniform Name Marking',None)): add(p,'Uniform',cat,c)
add('Siwoo','Rookie Patch Auto','Rookie Patch Auto',10)
for p,_,_ in first+second+coach:
    for cat,c in (('Sticker Auto',None),('Sticker Auto Lime',50),('Sticker Auto Yellow',30),('Sticker Auto Black',15),('Sticker Auto 1 of 1',1)): add(p,'Sticker Auto',cat,c)
for p,_,_ in first:
    for cat,c in (('In-Game On-Auto',30),('Exclusive Cut On-Auto',20),('Exclusive Cut On-Auto 1 of 1',1)): add(p,'On-Auto',cat,c)
add('Dplus KIA','On-Auto','Team On-Auto',team=True)
assert len(cards)==231,len(cards)
REAL={('Aiming','Exclusive Cut #1'):'excl-aiming',('BeryL','Moving Lenticular'):'lent-beryl',('Siwoo','Rookie Patch Auto'):'rpa-siwoo',('BeryL','Uniform Base'):'uni-beryl',
 ('ShowMaker','Uniform Name Marking'):'name-showmaker',('ShowMaker','Sticker Auto'):'sticker-showmaker',('Lucid','In-Game On-Auto'):'ingame-lucid',('Siwoo','Exclusive Cut On-Auto'):'exclon-siwoo'}
ROLE={p:r for p,_,r in first+second+coach}; ROLE['Dplus KIA']='Team'
def placeholder(c):
    W,H=480,672; im=Image.new('RGB',(W,H),(8,10,9)); d=ImageDraw.Draw(im,'RGBA')
    g=Image.new('L',(W,H),0); ImageDraw.Draw(g).ellipse((-160,300,640,980),fill=110); g=g.filter(ImageFilter.GaussianBlur(90))
    im.paste(Image.new('RGB',(W,H),(40,80,66)),(0,0),g)
    for y in range(0,H,6): d.line([(0,y),(W,y)],fill=(255,255,255,5))
    tc=TIER[c['rar']]
    d.rounded_rectangle((14,14,W-15,H-15),26,outline=MINT+(170,),width=3)
    d.rounded_rectangle((26,26,W-27,H-27),18,outline=(255,255,255,30),width=1)
    l=logo.copy(); l.thumbnail((150,110),Image.LANCZOS); im.paste(l,((W-l.width)//2,70),l)
    t='2025 OFFICIAL COLLECTION CARD'; f=I(17,True); d.text(((W-d.textlength(t,font=f))/2,70+l.height+18),t,font=f,fill=MINT)
    name=c['pl'].upper(); 
    for sz in (92,80,68,58,50):
        f=A(sz)
        if d.textlength(name,font=f)<=W-70: break
    bb=d.textbbox((0,0),name,font=f); ny=360-(bb[1]+bb[3])//2; d.text(((W-d.textlength(name,font=f))/2,ny),name,font=f,fill=(244,248,246))
    r=ROLE.get(c['pl'],''); f2=I(20,True); d.text(((W-d.textlength(r.upper(),font=f2))/2,ny+bb[3]+14),r.upper(),font=f2,fill=(150,165,158))
    cat=c['cat'].upper(); f3=I(22,True); w=d.textlength(cat,font=f3)
    while w>W-90: f3=I(f3.size-1,True); w=d.textlength(cat,font=f3)
    y=470; d.rounded_rectangle(((W-w)/2-18,y,(W+w)/2+18,y+44),22,fill=tc+(40,),outline=tc+(200,),width=2); d.text(((W-w)/2,y+9),cat,font=f3,fill=tc)
    if c['circ']: t=('1 OF 1' if c['circ']==1 else f"/{c['circ']}"); f4=A(30); d.text(((W-d.textlength(t,font=f4))/2,528),t,font=f4,fill=(244,248,246))
    t='IMAGE COMING SOON'; f5=I(15,True); d.text(((W-d.textlength(t,font=f5))/2,H-72),t,font=f5,fill=(120,135,128))
    return im.resize((240,336),Image.LANCZOS)
def real(n):
    im=Image.open(n+'.png').convert('RGB')
    if im.width>im.height:
        cell=Image.new('RGB',(240,336),(8,10,9)); t=im.resize((240,round(240*im.height/im.width)),Image.LANCZOS); cell.paste(t,(0,(336-t.height)//2)); return cell
    return im.resize((240,336),Image.LANCZOS)
rows=[];idx={}
for k,c in enumerate(cards):
    cid='dk25-%03d'%(k+1); key=(c['pl'],c['cat'])
    nm=f"Dplus KIA 2025 {c['cat']} {c['pl'] if not c['team'] else 'Team'}".replace('Team Team','Team')
    rows.append([cid,'dplus-2025',nm,c['pl'],'Dplus KIA',c['cat'].split(' #')[0],c['rar'],c['circ'],2025,'2025 Official Collection Card','',None,None,k+1])
    idx[cid]=['k%02d'%(k//100),k%100]; c['img']=real(REAL[key]) if key in REAL else placeholder(c)
for s in range(3):
    sh=Image.new('RGB',(2400,3360),(7,7,7))
    for j,c in enumerate(cards[s*100:(s+1)*100]): sh.paste(c['img'],((j%10)*240,(j//10)*336))
    sh.save(f'{S}/img/sk{s:02d}.webp',quality=80,method=6)
cj=json.load(open(S+'/data/cards.json')); cj=[r for r in cj if not str(r[0]).startswith('dk25-')]+rows; json.dump(cj,open(S+'/data/cards.json','w'),ensure_ascii=False,separators=(',',':'))
sj=json.load(open(S+'/data/sets.json')); sj['dplus-2025'].update(order='number',rarOrder=['On-Auto','Rookie Patch Auto','Sticker Auto','Uniform','Special','Base']); json.dump(sj,open(S+'/data/sets.json','w'),ensure_ascii=False,separators=(',',':'))
u=json.load(open(S+'/img/ud-index.json')); u={k:v for k,v in u.items() if not k.startswith('dk25-')}; u.update(idx); json.dump(u,open(S+'/img/ud-index.json','w'),separators=(',',':'))
placeholder(cards[0]).save('/tmp/ph1.png'); placeholder([c for c in cards if c['cat']=='Sticker Auto Black'][2]).save('/tmp/ph2.png'); placeholder([c for c in cards if c['cat']=='Team On-Auto'][0]).save('/tmp/ph3.png')
print('ok',len(rows),sum(1 for c in cards if (c['pl'],c['cat']) in REAL))
