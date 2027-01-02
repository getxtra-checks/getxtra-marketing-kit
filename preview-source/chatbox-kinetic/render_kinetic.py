"""Original reference-inspired typography-led ChatBox Pro marketing preview.
All graphics are conceptual interactions drawn from scratch, not screenshots."""
from pathlib import Path
import json,math,bisect,subprocess,wave,hashlib,random,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=Path(__file__).parent;O=P/'out';O.mkdir(exist_ok=True);W,H,FPS=1080,1920,30
T=json.loads((P/'audio/timeline.json').read_text());TOTAL=sum(s['frames'] for s in T);DURATION=TOTAL/FPS
LOGO=Image.open(P/'logo.png').convert('RGBA');assert hashlib.sha256((P/'logo.png').read_bytes()).hexdigest()=='d54d1a5c4eb8c95051d4225e2e93f2a20975111250bcb1a26271cc42e0c2eaac'
FROOT=Path('/usr/share/fonts/truetype/artifacts');fonts={}
def ft(size,b=True,serif=False,mono=False):
 k=(int(size),b,serif,mono)
 if k not in fonts:
  if serif:f=FROOT/'cormorant-garamond'/('CormorantGaramond_700Bold_Italic.ttf' if b else 'CormorantGaramond_400Regular_Italic.ttf')
  elif mono:f=Path('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')
  else:f=FROOT/'dm-sans'/('DMSans_700Bold.ttf' if b else 'DMSans_400Regular.ttf')
  fonts[k]=ImageFont.truetype(str(f),int(size))
 return fonts[k]
def rgba(c,a=1):
 if isinstance(c,str):c=tuple(int(c[i:i+2],16) for i in (1,3,5))
 return (*c[:3],round(255*max(0,min(1,a))))
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def reveal(t,start=.0,length=.55):return ease((t-start)/length)
def pop(t,start=0,length=.65):
 q=max(0,min(1,(t-start)/length));return 1+(2.1*(q-1)**3+1.1*(q-1)**2)
def lerp(a,b,f):return a+(b-a)*f
def tx(d,x,y,s,n=40,c=(244,251,247),b=True,serif=False,anchor='mm',a=1,limit=None,mono=False):
 if not s:return
 if limit:
  while d.textlength(s,font=ft(n,b,serif,mono))>limit and n>12:n-=1
 d.text((round(x),round(y)),s,font=ft(n,b,serif,mono),fill=rgba(c,a),anchor=anchor)
def tracked(d,cx,y,s,n=23,c=(147,215,180),a=1,spacing=4):
 lens=[d.textlength(k,font=ft(n,True)) for k in s];x=cx-(sum(lens)+spacing*(len(s)-1))/2
 for k,sz in zip(s,lens):
  d.text((round(x),round(y)),k,font=ft(n,True),fill=rgba(c,a),anchor='lm');x+=sz+spacing
def rr(d,b,r,c,a=1,ol=None,ow=2):
 d.rounded_rectangle(tuple(round(q) for q in b),int(r),fill=rgba(c,a),outline=rgba(ol,a) if ol else None,width=ow)
def ln(d,points,c,w=3,a=1):d.line([(round(x),round(y)) for x,y in points],fill=rgba(c,a),width=max(1,int(w)),joint='curve')
def circ(d,x,y,r,c,a=1,ol=None,w=2):
 d.ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),fill=rgba(c,a),outline=rgba(ol,a) if ol else None,width=w)
def icon(d,kind,x,y,r,c,a=1):
 k=3
 if kind=='chat':
  d.rounded_rectangle((x-r,y-r*.72,x+r,y+r*.56),radius=int(r*.34),outline=rgba(c,a),width=max(3,int(r*.095)));ln(d,[(x-r*.35,y+r*.56),(x-r*.5,y+r*.96),(x+r*.05,y+r*.56)],c,max(3,r*.095),a)
  for i in (-.42,0,.42):circ(d,x+i*r,y-r*.08,r*.10,c,a)
 elif kind=='clock':
  d.ellipse((x-r,y-r,x+r,y+r),outline=rgba(c,a),width=max(3,int(r*.095)));ln(d,[(x,y-r*.56),(x,y),(x+r*.46,y+r*.21)],c,max(3,r*.095),a)
 elif kind=='inbox':
  d.rounded_rectangle((x-r,y-r*.69,x+r,y+r*.69),radius=int(r*.24),outline=rgba(c,a),width=max(3,int(r*.10)));ln(d,[(x-r,y),(x-r*.32,y),(x-r*.15,y+r*.31),(x+r*.15,y+r*.31),(x+r*.32,y),(x+r,y)],c,max(3,r*.1),a)
 elif kind=='person':
  d.ellipse((x-r*.37,y-r*.85,x+r*.37,y-r*.11),outline=rgba(c,a),width=max(3,int(r*.1)));d.arc((x-r*.81,y-r*.08,x+r*.81,y+r*1.12),180,360,fill=rgba(c,a),width=max(3,int(r*.1)))
 elif kind=='bolt':
  pts=[(x+r*.18,y-r),(x-r*.62,y+r*.09),(x-r*.03,y+r*.09),(x-r*.18,y+r),(x+r*.68,y-r*.18),(x+r*.09,y-r*.18)]
  d.polygon(pts,fill=rgba(c,a))
 elif kind=='check':ln(d,[(x-r*.65,y),(x-r*.2,y+r*.52),(x+r*.72,y-r*.57)],c,max(3,r*.16),a)
 elif kind=='code':
  ln(d,[(x-r*.3,y-r*.74),(x-r*.99,y),(x-r*.3,y+r*.74)],c,max(3,r*.11),a);ln(d,[(x+r*.3,y-r*.74),(x+r*.99,y),(x+r*.3,y+r*.74)],c,max(3,r*.11),a);ln(d,[(x+r*.12,y-r*.83),(x-r*.12,y+r*.83)],c,max(3,r*.10),a)
 elif kind=='send':
  ln(d,[(x-r*.92,y-r*.75),(x+r*.94,y),(x-r*.92,y+r*.75),(x-r*.58,y),(x+r*.92,y)],c,max(3,r*.09),a)
 elif kind=='arrow':ln(d,[(x-r,y),(x+r,y),(x+r*.33,y-r*.63),(x+r,y),(x+r*.33,y+r*.63)],c,max(3,r*.10),a)
 elif kind=='lock':
  d.arc((x-r*.55,y-r*1.03,x+r*.55,y+r*.11),180,360,fill=rgba(c,a),width=max(3,int(r*.12)));d.rounded_rectangle((x-r*.83,y-r*.13,x+r*.83,y+r*.85),radius=int(r*.21),outline=rgba(c,a),width=max(3,int(r*.10)));circ(d,x,y+r*.35,r*.14,c,a)
 else:tx(d,x,y,'?',int(r*1.7),c,True,a=a)
# Native-background raster field, subtly moving light without noisy pixels.
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
X=xx/W;Y=yy/H
rng=np.random.default_rng(123);grain=rng.normal(0,.55,(H,W,1)).astype(np.float32)
def bg(light):
 if light:base=np.array([246,248,239],np.float32);g1=np.array([-13,13,1]);g2=np.array([8,2,-4]);g3=np.array([-12,-3,-1])
 else:base=np.array([5,15,13],np.float32);g1=np.array([9,42,28]);g2=np.array([18,37,24]);g3=np.array([25,10,2])
 a=np.exp(-((X-.38)**2/.20+(Y-.15)**2/.13))
 b=np.exp(-((X-.87)**2/.18+(Y-.66)**2/.22))
 c=np.exp(-((X-.14)**2/.16+(Y-.91)**2/.14))
 x=base[None,None,:]+a[:,:,None]*g1+b[:,:,None]*g2+c[:,:,None]*g3+grain
 v=1-.12*((X-.5)**2+(Y-.5)**2);x*=v[:,:,None] if not light else 1
 return Image.fromarray(np.uint8(np.clip(x,0,255)),'RGB').convert('RGBA')
DARK=bg(False);LIGHT=bg(True)
# Offscreen glows are soft and subtle; no copied artwork from the reference.
def glow_tile(color,sz=460):
 y,x=np.mgrid[-1:1:complex(sz),-1:1:complex(sz)];a=np.clip(np.exp(-7*(x*x+y*y))*0.25,0,1)
 v=np.zeros((sz,sz,4),dtype=np.uint8);v[:,:,:3]=color;v[:,:,3]=(a*255).astype(np.uint8);return Image.fromarray(v)
GLOW=glow_tile((61,196,132),420);WARMGLOW=glow_tile((235,170,72),420)
LIGHT_IDS={'inbox','contacts','cta'}
def palette(light):
 return dict(light=light,fg=(11,39,30) if light else (244,248,235),muted=(73,107,91) if light else (155,191,172),accent=(10,116,76) if light else (105,232,169),warm=(150,88,23) if light else (247,185,95),card=(252,253,246) if light else (13,37,29),line=(183,216,195) if light else (49,106,77),deep=(232,242,230) if light else (5,22,17),red=(165,59,37) if light else (255,131,100))
def panel(d,x,y,w,h,p,a=1,accent=False):
 rr(d,(x+2,y+10,x+w+2,y+h+10),22,(3,18,13),.14*a)
 rr(d,(x,y,x+w,y+h),22,p['card'],.98*a,p['accent'] if accent else p['line'],2 if not accent else 3)
def circle_icon(d,x,y,kind,p,a=1,r=48):
 circ(d,x,y,r,p['deep'],a,p['line'],2);icon(d,kind,x,y,r*.48,p['accent'],a)
def row(d,t,delay,y,kind,title,sub,p,tag='',tag_col=None,x=95,w=890,h=127):
 a=reveal(t,delay,.52)
 if a<=0:return
 dy=lerp(35,0,a);y+=dy
 panel(d,x,y,w,h,p,a)
 circle_icon(d,x+75,y+h/2,kind,p,a,45)
 tx(d,x+145,y+43,title,42,p['fg'],True,anchor='lm',a=a,limit=w-250)
 tx(d,x+145,y+91,sub,26,p['muted'],False,anchor='lm',a=a,limit=w-222)
 if tag:tx(d,x+w-27,y+h/2,tag,27,tag_col or p['accent'],True,anchor='rm',a=a,limit=240)
def headline(d,s,t,p):
 a=reveal(t,0,.48);b=reveal(t,.19,.55)
 tracked(d,W/2,229+24*(1-a),s['kicker'],23,p['muted'],a,5.3)
 tx(d,W/2,322+30*(1-a),s['head'],79,p['fg'],True,a=a,limit=970)
 tx(d,W/2,422+26*(1-b),s['accent'],96,p['accent'],True,True,a=b,limit=970)
# Visual storyboard. Cards show conceptual examples, not actual product UI.
def hook(d,t,s,p):
 a=reveal(t,.6,.65);r=136*pop(t,.55,.7);cx,cy=540,855;r*=1+.025*math.sin(t*3.4)
 if a:
  for i in range(3):
   rradius=r+46+i*38
   d.ellipse((cx-rradius,cy-rradius,cx+rradius,cy+rradius),outline=rgba(p['accent'],a*(.12-i*.026)),width=2)
  circ(d,cx,cy,r,p['accent'],a);icon(d,'chat',cx,cy,75,(6,36,23),a)
  # moving orbital question marker
  angle=-.65+t*.72;px=cx+235*math.cos(angle);py=cy+235*math.sin(angle)
  circ(d,px,py,50,p['card'],a,p['line'],2);icon(d,'clock',px,py,27,p['warm'],a)
 for i,(label,xx,y) in enumerate([('NEW MESSAGE',90,650),('WAITING…',720,1120),('REPLY?',80,1235)]):
  z=reveal(t,.95+i*.65,.43)
  if z:
   rr(d,(xx,y+25*(1-z),xx+268,y+80+25*(1-z)),24,p['card'],z,p['line'],2);tx(d,xx+134,y+41+25*(1-z),label,24,p['warm'] if i==2 else p['muted'],True,a=z)
def messages(d,t,s,p):
 row(d,t,.65,635,'chat','New enquiry','Customer: Product available?',p,'NEW')
 row(d,t,1.8,790,'clock','Reply pending','Customer is waiting…',p,'LATE',p['warm'])
 row(d,t,3.0,945,'chat','Opportunity missed','Customer ordered elsewhere',p,'MISSED',p['red'])
 a=reveal(t,3.9,.6);rr(d,(95,1125,985,1225),20,p['deep'],a,p['line'],2)
 tx(d,540,1175,'Messages alone are not a business workflow.',29,p['fg'],True,a=a,limit=830)
def inbox(d,t,s,p):
 # incoming conversations converge into a conceptual team inbox.
 for i,(label,ic) in enumerate([('Customer A','chat'),('Customer B','chat'),('Customer C','chat')]):
  a=reveal(t,.5+.35*i,.5);x=96+i*302
  panel(d,x,657+30*(1-a),276,140,p,a);icon(d,ic,x+138,708+30*(1-a),28,p['accent'],a);tx(d,x+138,758+30*(1-a),label,30,p['fg'],True,a=a)
  z=reveal(t,1.4+.25*i,.65)
  if z:
   line=[(x+138,805),(x+138,855),(540,855),(540,913)]
   ln(d,line,p['line'],4,z)
   # pulse toward inbox
   yy=805+50*((t*.65+i*.23)%1)
   circ(d,x+138,yy,7,p['accent'],z)
 a=reveal(t,1.75,.62)
 panel(d,150,920+22*(1-a),780,225,p,a,True);circle_icon(d,260,1032+22*(1-a),'inbox',p,a,64)
 tx(d,360,1004+22*(1-a),'Team inbox',56,p['fg'],True,anchor='lm',a=a)
 tx(d,360,1082+22*(1-a),'One shared place for chats',30,p['muted'],False,anchor='lm',a=a,limit=525)
 tracked(d,W/2,1223,'ILLUSTRATIVE WORKFLOW',21,p['muted'],reveal(t,2.4,.45),3.5)
def reply(d,t,s,p):
 a=reveal(t,.55,.6);panel(d,105,618,870,630,p,a)
 circle_icon(d,185,705,'person',p,a,45);tx(d,255,685,'Customer A',42,p['fg'],True,anchor='lm',a=a);tx(d,255,737,'Team conversation',27,p['muted'],False,anchor='lm',a=a)
 ln(d,[(137,789),(943,789)],p['line'],2,a)
 b=reveal(t,1.25,.52);rr(d,(155,832+20*(1-b),740,935+20*(1-b)),23,p['deep'],b,p['line'],2);tx(d,185,884+20*(1-b),'Delivery kab hogi?',36,p['fg'],False,anchor='lm',a=b)
 c=reveal(t,2.4,.48);rr(d,(287,980+20*(1-c),925,1087+20*(1-c)),23,p['accent'],c)
 msg='Delivery details bhej raha hoon.'
 typed=msg[:min(len(msg),int(max(0,t-2.35)*26))]
 tx(d,320,1034+20*(1-c),typed,32,(5,45,29) if not p['light'] else (255,255,255),True,anchor='lm',a=c,limit=565)
 d1=reveal(t,3.4,.4);icon(d,'check',886,1064,13,(8,66,40) if not p['light'] else (255,255,255),d1)
 rr(d,(153,1137,927,1205),22,p['deep'],a,p['line'],2);tx(d,184,1171,'Write a reply…',27,p['muted'],False,anchor='lm',a=a);icon(d,'send',877,1172,23,p['accent'],a)
 tracked(d,540,1312,'ILLUSTRATIVE CONVERSATION',20,p['muted'],a,3)
def rule(d,t,s,p):
 a=reveal(t,.65,.5);panel(d,95,640+24*(1-a),890,150,p,a)
 circle_icon(d,174,715+24*(1-a),'chat',p,a,48);tx(d,245,692+24*(1-a),'Customer asks',34,p['muted'],False,anchor='lm',a=a);tx(d,245,747+24*(1-a),'PRICE?',49,p['fg'],True,anchor='lm',a=a)
 z=reveal(t,1.83,.58);ln(d,[(540,795),(540,869)],p['accent'],4,z);icon(d,'arrow',540,845,24,p['accent'],z) if False else None
 panel(d,180,870+25*(1-z),720,154,p,z,True);circle_icon(d,265,947+25*(1-z),'bolt',p,z,47);tx(d,342,923+25*(1-z),'Keyword rule',40,p['fg'],True,anchor='lm',a=z);tx(d,342,980+25*(1-z),'PRICE  →  configured reply',28,p['muted'],False,anchor='lm',a=z)
 b=reveal(t,4.58,.65);ln(d,[(540,1030),(540,1090)],p['accent'],4,b);panel(d,95,1101+25*(1-b),890,150,p,b)
 circle_icon(d,174,1175+25*(1-b),'check',p,b,46);tx(d,245,1154+25*(1-b),'Saved reply sent',41,p['fg'],True,anchor='lm',a=b);tx(d,245,1208+25*(1-b),'Price details share karte hain.',29,p['muted'],False,anchor='lm',a=b)
 tracked(d,540,1315,'CONFIGURE THE RULE FIRST',22,p['muted'],reveal(t,4.5,.5),3)
def contacts(d,t,s,p):
 for i,(n,sub) in enumerate([('Aarav S.','Customer record'),('Meera K.','Customer record'),('Rohan P.','Customer record')]):
  a=reveal(t,.5+.48*i,.55);y=625+i*170+28*(1-a)
  panel(d,95,y,890,140,p,a);circle_icon(d,173,y+70,'person',p,a,45);tx(d,245,y+44,n,43,p['fg'],True,anchor='lm',a=a);tx(d,245,y+102,sub,26,p['muted'],False,anchor='lm',a=a)
  z=reveal(t,1.3+.48*i,.35);tx(d,955,y+70,'+91 ••••• •••••',28,p['accent'],True,anchor='rm',a=z)
 a=reveal(t,2.4,.55);rr(d,(165,1190,915,1285),22,p['accent'],a);tx(d,540,1238,'Name + phone number, organised.',32,(248,255,248),True,a=a,limit=700)
def ownership(d,t,s,p):
 a=reveal(t,.6,.60);panel(d,105,650+28*(1-a),870,250,p,a,True);circle_icon(d,237,775+28*(1-a),'code',p,a,78)
 tx(d,365,742+28*(1-a),'Full source code',54,p['fg'],True,anchor='lm',a=a,limit=565)
 tx(d,365,815+28*(1-a),'Ready-made PHP script',33,p['muted'],False,anchor='lm',a=a,limit=565)
 row(d,t,2.1,940,'inbox','WhatsApp CRM','Manage business conversations',p)
 row(d,t,3.35,1093,'bolt','Marketing SaaS script','Keyword reply workflow',p)
 a=reveal(t,4.43,.60);tracked(d,540,1280,'BY GETXTRA',26,p['accent'],a,4)
def cta(d,t,s,p):
 a=reveal(t,.45,.6);# Source logo used unmodified, dark backing ensures brand text contrast.
 panel(d,185,630,710,146,p,a,True)
 rr(d,(330,660,750,740),20,(7,27,22),a)
 # logo composited separately in scene renderer
 panel(d,100,825+18*(1-a),880,185,p,a)
 tracked(d,540,870+18*(1-a),'COMMENT BELOW',25,p['accent'],a,4)
 tx(d,540,934+18*(1-a),'Explore the actual demo first.',39,p['fg'],True,a=a,limit=810)
 b=reveal(t,1.4,.55);rr(d,(100,1057+25*(1-b),980,1172+25*(1-b)),23,p['card'],b,p['accent'],3)
 txtype='GETXTRA';typed=txtype[:min(len(txtype),int(max(0,t-1.65)*7))]
 tx(d,150,1114+25*(1-b),typed,50,p['fg'],True,anchor='lm',a=b,mono=True)
 if int(t*2.5)%2==0 and typed!='GETXTRA':ln(d,[(154+len(typed)*32,1084+25*(1-b)),(154+len(typed)*32,1147+25*(1-b))],p['accent'],4,b)
 rr(d,(765,1080+25*(1-b),955,1149+25*(1-b)),16,p['accent'],b);tx(d,860,1114+25*(1-b),'Post →',29,(255,255,255),True,a=b)
 c=reveal(t,3.0,.5);rr(d,(280,1210,800,1272),24,p['deep'],c,p['line'],2);tx(d,540,1241,'✓  Demo information by GetXTRA',24,p['accent'],True,a=c)
SCENES={'hook':hook,'messages':messages,'inbox':inbox,'reply':reply,'rule':rule,'contacts':contacts,'ownership':ownership,'cta':cta}
# Roman Hindi caption phrases are word-timed using actual TTS offsets.
CAPS={
 'hook':[(0,'WhatsApp par message aa rahe hain','WhatsApp'),(6,'phir bhi customer kyun chale jaate hain?','customer')],
 'messages':[(0,'Der se jawaab aur bikhri hui chat','Der'),(8,'bikri ka mauka chheen sakti hai.','mauka')],
 'inbox':[(0,'ChatBox Pro mein team inbox se','team inbox'),(6,'customer ki baat ek jagah.','ek jagah')],
 'reply':[(0,'Staff sahi chat khole','Staff'),(4,'sawaal padhe aur jawaab bheje.','jawaab')],
 'rule':[(0,'Baar baar ke sawaalon ke liye','sawaalon'),(6,'keyword reply rule set karo.','keyword'),(11,'Match hone par tay jawaab bhejo.','Match')],
 'contacts':[(0,'Contact management mein','Contact management'),(3,'naam aur number organised rakho.','number')],
 'ownership':[(0,'ChatBox Pro: WhatsApp CRM','WhatsApp CRM'),(6,'aur marketing SaaS script','SaaS'),(11,'poore source code ke saath.','source code')],
 'cta':[(0,'Asli demo dekhna hai?','demo'),(4,'GETXTRA comment karo.','GETXTRA')],
}
def caption(d,s,t,p):
 groups=CAPS[s['scene']];times=[s['words'][min(idx,len(s['words'])-1)]['t'] for idx,_,_ in groups]
 idx=max(0,bisect.bisect_right(times,t)-1);_,caption,hi=groups[idx]
 aa=reveal(t,s['lead'],.25)
 sz=34
 while d.textlength(caption,font=ft(sz,True))>900:sz-=1
 width=d.textlength(caption,font=ft(sz,True));x=540-width/2
 rr(d,(x-27,1642,x+width+27,1712),28,(4,17,12) if p['light'] else (19,38,29),.95*aa)
 # highlight one phrase while retaining legible white contrast in each scene.
 if hi.lower() in caption.lower():
  q=caption.lower().index(hi.lower());parts=[(caption[:q],(249,250,240)),(caption[q:q+len(hi)],(115,238,171)),(caption[q+len(hi):],(249,250,240))]
 else:parts=[(caption,(249,250,240))]
 for word,c in parts:
  if word:tx(d,x,1677,word,sz,c,True,anchor='lm',a=aa);x+=d.textlength(word,font=ft(sz,True))
def compose_scene(s,t,global_t):
 light=s['scene'] in LIGHT_IDS;p=palette(light);im=(LIGHT if light else DARK).copy()
 # Subtle moving practical highlight in the background, not jitter.
 if not light:
  pos=(int(40+220*math.sin(global_t*.22)),int(80+125*math.sin(global_t*.25)))
  im.alpha_composite(GLOW,pos);im.alpha_composite(WARMGLOW,(int(675-75*math.sin(global_t*.19)),1160))
 layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer,'RGBA')
 # thin running progress and minimal header; genuine logo sits at native size on dark pill
 rr(d,(76,52,338,132),16,(7,27,22),1);rr(d,(W-286,70,W-78,113),15,p['card'],.88,p['line'],1)
 tx(d,W-182,91,'AI-GENERATED',20,p['muted'],True)
 ln(d,[(78,158),(1002,158)],p['line'],3,.85)
 ln(d,[(78,158),(78+924*min(1,global_t/DURATION),158)],p['accent'],5,1)
 headline(d,s,t,p);SCENES[s['scene']](d,t,s,p);caption(d,s,t,p)
 # tiny motion details away from headline/visual
 for j in range(5):
  px=100+(j*213+global_t*(7+j*1.2))%875;py=1480+j*19+12*math.sin(global_t*.6+j)
  circ(d,px,py,2.4,p['accent'],.18+.10*math.sin(global_t*.9+j))
 im.alpha_composite(layer)
 im.alpha_composite(LOGO,(92,56))
 if s['scene']=='cta' and t>.45:im.alpha_composite(LOGO,(425,664))
 return im.convert('RGB')
def render_frame(t):
 i=max(0,bisect.bisect_right([s['start'] for s in T],t)-1);s=T[i];local=t-s['start']
 img=compose_scene(s,local,t)
 # Brief transitions: elegant fade-through hero colors at dark/light cuts, no flashing.
 if i>0 and local<.21:
  prev=T[i-1];q=ease(local/.21);prior=compose_scene(prev,prev['duration']-.04,prev['start']+prev['duration']-.04)
  img=Image.blend(prior,img,q)
 return img
if '--test' in sys.argv:
 for i,s in enumerate(T):
  t=s['start']+s['duration']*.66;render_frame(t).save(O/f'check-{i+1:02}.jpg',quality=90,subsampling=0)
 print('TEST FRAMES',len(T),DURATION);sys.exit(0)
# Original nonmusical subtle click/soft swipe SFX only. No soundtrack taken from the user-provided reference.
with wave.open(str(P/'audio/narration.wav'),'rb') as w:sr=w.getframerate();audio=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
for s in T:
 for dly in ([.72,1.85,3.0] if s['scene']=='messages' else [.58,1.6]):
  if dly>=s['duration']-.4:continue
  t0=s['start']+dly;n=round(.085*sr);x=np.arange(n)/sr
  click=.012*np.sin(2*np.pi*(1080*x-1100*x*x))*np.exp(-x*65)*(1-np.exp(-x*420))
  j=int(t0*sr);audio[j:j+n]+=click[:len(audio[j:j+n])]
with wave.open(str(O/'mix.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(audio,-.99,.99)*32767).astype('<i2').tobytes())
f=O/'ChatBox-Pro-Reference-Style-Reel.mp4'
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','5','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-i',str(O/'mix.wav'),'-c:v','libx264','-threads','6','-preset','veryfast','-crf','19','-maxrate','2200k','-bufsize','4400k','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart','-shortest',str(f)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(TOTAL):
 p.stdin.write(render_frame(i/FPS).tobytes())
 if i%150==0:print('FRAME',i,'/',TOTAL,flush=True)
p.stdin.close();assert p.wait()==0
render_frame(.95).save(O/'ChatBox-Pro-Reference-Style-Cover.jpg',quality=95,subsampling=0)
print('EXPORT',f.name,f.stat().st_size,DURATION,flush=True)
