"""Original reference-inspired typography-led ChatBox Pro marketing preview.
All graphics are conceptual interactions drawn from scratch, not screenshots."""
from pathlib import Path
import json,math,bisect,subprocess,wave,hashlib,random,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=Path(__file__).parent;O=P/'out';O.mkdir(exist_ok=True);W,H,FPS=1080,1920,30
T=json.loads((P/'audio/timeline.json').read_text());TOTAL=sum(s['frames'] for s in T);DURATION=TOTAL/FPS
LOGO=Image.open(P/'logo-dark.png').convert('RGBA')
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
 if light:base=np.array([246,249,240],np.float32);g1=np.array([-10,5,-5]);g2=np.array([7,1,-8]);g3=np.array([-10,2,-4])
 else:base=np.array([12,23,22],np.float32);g1=np.array([9,32,24]);g2=np.array([10,38,29]);g3=np.array([30,19,2])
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
LIGHT_IDS={'register','attendance','results','cta'}
def palette(light):
 return dict(light=light,fg=(18,46,39) if light else (246,248,235),muted=(67,98,85) if light else (171,202,181),accent=(19,99,83) if light else (119,217,174),warm=(137,88,21) if light else (255,203,97),card=(252,253,246) if light else (18,40,34),line=(185,210,192) if light else (65,109,87),deep=(220,235,223) if light else (8,27,22),red=(165,59,37) if light else (255,131,100))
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
# Academic blueprint: papers, structured rows, actual feature examples, no actual UI screenshot.
def doc(d,x,y,w,h,p,a=1,title='',rows=(),stamp=''):
 panel(d,x,y,w,h,p,a)
 tx(d,x+35,y+44,title,38,p['fg'],True,anchor='lm',a=a,limit=w-70)
 ln(d,[(x+35,y+87),(x+w-35,y+87)],p['accent'],3,a)
 for j,(lab,val) in enumerate(rows):
  yy=y+132+j*80
  tx(d,x+35,yy,lab,31,p['muted'],False,anchor='lm',a=a,limit=w*.52)
  tx(d,x+w-35,yy,val,32,p['fg'],True,anchor='rm',a=a,limit=w*.43)
  ln(d,[(x+35,yy+36),(x+w-35,yy+36)],p['line'],1,a)
 if stamp:
  rr(d,(x+35,y+h-86,x+w-35,y+h-27),17,p['deep'],a,p['line'],2)
  tx(d,x+w/2,y+h-57,stamp,27,p['accent'],True,a=a)
def paper_stack(d,t,s,p):
 for i,(name,sub) in enumerate([('School fees','Collection register'),('Attendance','Class-wise register'),('Exam marks','Result sheets')]):
  a=reveal(t,.25+i*.36,.58);y=660+i*157+45*(1-a);x=116+35*(i%2)
  panel(d,x,y,830,137,p,a);circ(d,x+75,y+68,44,p['deep'],a,p['line'],2);rr(d,(x+55,y+42,x+95,y+94),5,p['card'],a,p['accent'],2);ln(d,[(x+63,y+54),(x+87,y+54)],p['accent'],2,a);ln(d,[(x+63,y+66),(x+87,y+66)],p['accent'],2,a);ln(d,[(x+63,y+78),(x+82,y+78)],p['accent'],2,a)
  tx(d,x+142,y+48,name,44,p['fg'],True,anchor='lm',a=a)
  tx(d,x+142,y+101,sub,30,p['muted'],False,anchor='lm',a=a)
  tx(d,x+795,y+69,'?',45,p['warm'],True,anchor='rm',a=a)
 a=reveal(t,1.5,.45);tracked(d,540,1207,'3 DIFFERENT WORKFLOWS',22,p['muted'],a,4)
def register(d,t,s,p):
 a=reveal(t,.3,.55);x=135+42*(1-a)
 doc(d,x,643,810,500,p,a,'Daily school records', [('Fees','Register A'),('Attendance','Register B'),('Results','Register C')], 'Time spent searching')
 b=reveal(t,2,.55);rr(d,(210,1212,870,1297),25,p['accent'],b)
 tx(d,540,1255,'One organised system?',34,(255,255,255),True,a=b)
def admission(d,t,s,p):
 a=reveal(t,.4,.6);doc(d,115,646,850,552,p,a,'Student admission',[('Name','Sample student'),('Class','VI-A'),('Admission date','01 Jan 2027')],'Student profile')
 b=reveal(t,2.1,.45);circle_icon(d,873,690,'check',p,b,56)
 tracked(d,540,1260,'ILLUSTRATIVE STUDENT RECORD',21,p['muted'],reveal(t,1.2,.45),3)
def attendance(d,t,s,p):
 a=reveal(t,.4,.5);panel(d,102,620,876,650,p,a)
 tx(d,137,677,'Class VI-A',42,p['fg'],True,anchor='lm',a=a)
 tx(d,943,677,'Daily register',27,p['muted'],False,anchor='rm',a=a)
 ln(d,[(136,735),(943,735)],p['accent'],3,a)
 for i,(name,status) in enumerate([('Aarav','Present'),('Meera','Present'),('Kabir','Absent'),('Anaya','Present')]):
  b=reveal(t,.78+i*.34,.65);yy=799+98*i+16*(1-b)
  rr(d,(140,yy-39,940,yy+39),16,p['deep'],b)
  tx(d,166,yy,name,37,p['fg'],True,anchor='lm',a=b)
  tx(d,908,yy,status,32,p['red'] if status=='Absent' else p['accent'],True,anchor='rm',a=b)
 b=reveal(t,2.7,.5);rr(d,(605,1196,943,1242),16,p['accent'],b);tx(d,774,1219,'Save attendance',23,(255,255,255),True,a=b)
def fees(d,t,s,p):
 for i,(lab,val) in enumerate([('Monthly fee','₹1,500'),('Amount received','₹1,500'),('Balance','₹0')]):
  a=reveal(t,.4+i*.6,.55);y=644+i*143
  panel(d,112,y,856,122,p,a)
  tx(d,149,y+61,lab,35,p['fg'],True,anchor='lm',a=a)
  tx(d,929,y+61,val,42,p['warm'] if i<2 else p['accent'],True,anchor='rm',a=a)
 b=reveal(t,2.3,.55);doc(d,233,1120+18*(1-b),614,158,p,b,'Receipt ready',[],'Sample payment recorded')
def results(d,t,s,p):
 a=reveal(t,.45,.5);panel(d,105,625,870,628,p,a);tx(d,141,677,'Sample report card',40,p['fg'],True,anchor='lm',a=a)
 for i,(label,score) in enumerate([('English',82),('Mathematics',91),('Science',88)]):
  b=reveal(t,.7+i*.4,.55);yy=760+i*129
  tx(d,142,yy,label,32,p['fg'],True,anchor='lm',a=b)
  tx(d,935,yy,str(round(score*b))+' / 100',34,p['accent'],True,anchor='rm',a=b)
  rr(d,(142,yy+34,935,yy+54),8,p['deep'],b)
  rr(d,(142,yy+34,142+793*score/100*b,yy+54),8,p['accent'],b)
 z=reveal(t,2.35,.56);rr(d,(143,1145,935,1205),14,p['accent'],z);tx(d,540,1175,'Report card • Publish to portal',29,(255,255,255),True,a=z,limit=750)
def portal(d,t,s,p):
 a=reveal(t,.35,.6);x=342;y=622
 rr(d,(x,y,x+396,y+668),52,p['deep'],a,p['warm'],4)
 rr(d,(x+18,y+18,x+378,y+650),38,p['card'],a)
 tx(d,540,y+85,'Parent portal',34,p['fg'],True,a=a)
 for i,(lab,v) in enumerate([('Attendance','View'),('Fees','View'),('Results','View')]):
  b=reveal(t,.75+i*.43,.55);yy=y+145+i*126+16*(1-b)
  rr(d,(x+36,yy,x+360,yy+96),14,p['deep'],b,p['line'],1)
  tx(d,x+54,yy+47,lab,29,p['fg'],True,anchor='lm',a=b)
  tx(d,x+337,yy+47,v,24,p['accent'],True,anchor='rm',a=b)
 tracked(d,540,1331,'ILLUSTRATIVE PHONE VIEW',20,p['muted'],reveal(t,2,.5),3)
def cta(d,t,s,p):
 a=reveal(t,.3,.55);panel(d,122,617,836,226,p,a,True);rr(d,(182,665,898,796),24,(8,32,26),a)
 b=reveal(t,.8,.6);row(d,t,.8,886,'code','Full source code','School management & ERP',p)
 z=reveal(t,2.0,.5);rr(d,(126,1081,954,1194),26,p['accent'],z)
 ty='GETXTRA.IN';typed=ty[:int(max(0,t-2)*9)]
 tx(d,540,1135,typed,50,(255,255,255),True,mono=True,a=z)
 tracked(d,540,1280,'SEE THE REAL DEMO',23,p['muted'],reveal(t,2.9,.4),3.5)
SCENES={'hook':paper_stack,'register':register,'admission':admission,'attendance':attendance,'fees':fees,'results':results,'portal':portal,'cta':cta}
CAPS={
'hook':[(0,'School ki fees, attendance aur result','fees'),(6,'teen alag register mein?','register')],
'register':[(0,'Har din naya record dhoondhne mein','record'),(6,'samay nikal jaata hai.','samay')],
'admission':[(0,'EduNova ERP mein admission','EduNova ERP'),(6,'aur student ki jaankari ek jagah rakho.','ek jagah')],
'attendance':[(0,'Class aur section chuno,','Class'),(4,'roz ki attendance darj karo.','attendance')],
'fees':[(0,'Fees ki dendari dekho,','Fees'),(4,'payment darj karo aur receipt nikalo.','receipt')],
'results':[(0,'Pariksha ke ank bhar kar','ank'),(4,'report card taiyar karo aur publish karo.','report card')],
'portal':[(0,'Parent portal mein fees, attendance','Parent portal'),(5,'aur result dekh sakte hain.','result')],
'cta':[(0,'EduNova ERP, poore source code ke saath.','source code'),(9,'Asli demo ke liye GetXTRA par jao.','GetXTRA')]
}
def caption(d,s,t,p):
 groups=CAPS[s['scene']];times=[s['words'][min(idx,len(s['words'])-1)]['t'] for idx,_,_ in groups];j=max(0,bisect.bisect_right(times,t)-1);_,cap,hi=groups[j]
 a=reveal(t,s['lead'],.22);sz=34
 while d.textlength(cap,font=ft(sz,True))>900:sz-=1
 width=d.textlength(cap,font=ft(sz,True));x=540-width/2;rr(d,(x-28,1638,x+width+28,1713),28,(6,25,21),.95*a)
 q=cap.lower().find(hi.lower())
 parts=[(cap,(255,255,244))] if q<0 else [(cap[:q],(255,255,244)),(cap[q:q+len(hi)],(255,203,97)),(cap[q+len(hi):],(255,255,244))]
 for st,col in parts:
  if st:tx(d,x,1676,st,sz,col,True,anchor='lm',a=a);x+=d.textlength(st,font=ft(sz,True))
def compose_scene(s,t,total):
 light=s['scene'] in LIGHT_IDS;p=palette(light);im=(LIGHT if light else DARK).copy()
 if not light:
  im.alpha_composite(GLOW,(int(20+260*math.sin(total*.19)),80));im.alpha_composite(WARMGLOW,(650,1050))
 layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer,'RGBA')
 # ruled-paper academic motif; clean contrast
 for j in range(10):
  yy=530+j*100;ln(d,[(70,yy),(1010,yy)],p['line'],1,.12)
 rr(d,(70,50,400,143),20,(7,27,22),1);rr(d,(W-286,70,W-78,113),15,p['card'],.88,p['line'],1)
 tx(d,W-182,91,'AI-GENERATED',20,p['muted'])
 ln(d,[(78,162),(1002,162)],p['line'],3,.85);ln(d,[(78,162),(78+924*min(1,total/DURATION),162)],p['warm'],5,1)
 headline(d,s,t,p);SCENES[s['scene']](d,t,s,p);caption(d,s,t,p)
 im.alpha_composite(layer);im.alpha_composite(LOGO.resize((304,81),Image.Resampling.LANCZOS),(84,56))
 if s['scene']=='cta' and t>.45:im.alpha_composite(LOGO.resize((530,141),Image.Resampling.LANCZOS),(275,655))
 return im.convert('RGB')
def render_frame(t):
 i=max(0,bisect.bisect_right([s['start'] for s in T],t)-1);s=T[i];local=t-s['start'];im=compose_scene(s,local,t)
 if i and local<.20:
  prev=T[i-1];im=Image.blend(compose_scene(prev,prev['duration']-.03,prev['start']+prev['duration']-.03),im,ease(local/.2))
 return im
if '--test' in sys.argv:
 for i,s in enumerate(T):render_frame(s['start']+s['duration']*.67).save(O/f'check-{i+1:02}.jpg',quality=91)
 sys.exit(0)
with wave.open(str(P/'audio/narration.wav'),'rb') as w:sr=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
# Original quiet non-musical click, alongside synthesized speech.
for s in T:
 for delay in [.55,1.8]:
  if delay>s['duration']-.4:continue
  n=round(.08*sr);x=np.arange(n)/sr;v=.009*np.sin(2*np.pi*(980*x-930*x*x))*np.exp(-x*60)*(1-np.exp(-x*400));i=round((s['start']+delay)*sr);a[i:i+n]+=v[:len(a[i:i+n])]
with wave.open(str(O/'mix.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(a,-.99,.99)*32767).astype('<i2').tobytes())
f=O/'EduNova-ERP-Cinematic-Kinetic-Reel.mp4'
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','5','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(O/'mix.wav'),'-c:v','libx264','-threads','6','-preset','veryfast','-crf','19','-maxrate','1700k','-bufsize','3400k','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart','-shortest',str(f)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(TOTAL):
 p.stdin.write(render_frame(i/FPS).tobytes())
 if i%150==0:print('FRAME',i,'/',TOTAL,flush=True)
p.stdin.close();assert p.wait()==0
print('EXPORT',f.name,f.stat().st_size,DURATION,flush=True)
