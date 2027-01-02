from pathlib import Path
import json,math,bisect,hashlib,subprocess,sys,wave
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import numpy as np
ROOT=Path(__file__).resolve().parent;P=ROOT/'plates';O=ROOT/'out';A=ROOT/'audio';O.mkdir(exist_ok=True)
W,H,FPS=720,1280,24
T=json.loads((A/'timeline.json').read_text());C={s['id']:json.loads((A/'cues'/(s['id']+'.json')).read_text())['mouthCues'] for s in T}
WORD={}
for speaker in ('ravi','arjun'):
 q=json.loads((ROOT/'voice'/(speaker+'-timing.json')).read_text())
 for i,(lid,_) in enumerate(q['phrases']):
  st=q['starts'][i];en=(q['starts']+[999])[i+1]
  WORD[lid]=[(max(0,w['offset']/1e7-st),w['text']) for w in q['words'] if st<=w['offset']/1e7<en]
assert len(T)==8 and all(C.values())
dur=T[-1]['start']+T[-1]['duration'];pre=1.;post=1.5;total=int(round((pre+dur+post)*FPS))
logo=Image.open(ROOT.parent/'brand/logo-dark.png').convert('RGBA');mark=Image.open(ROOT.parent/'brand/favicon-512.png').convert('RGBA')
assert hashlib.sha256((ROOT.parent/'brand/logo-dark.png').read_bytes()).hexdigest()=='d54d1a5c4eb8c95051d4225e2e93f2a20975111250bcb1a26271cc42e0c2eaac'
cache={};fonts={};WHITE=(247,248,240);MINT=(160,238,198);MUTED=(192,209,201);NAVY=(9,21,20);GOLD=(251,209,147)
def ft(n,b=True,hi=False):
 k=(n,b,hi)
 if k not in fonts:
  p=('/usr/share/fonts/truetype/noto/NotoSansDevanagari-'+('Bold' if b else 'Regular')+'.ttf') if hi else '/usr/share/fonts/truetype/artifacts/dm-sans/DMSans_'+('700Bold' if b else '400Regular')+'.ttf'
  fonts[k]=ImageFont.truetype(p,n)
 return fonts[k]
def txt(d,xy,t,n=28,c=WHITE,b=True,anchor='la',hi=False):
 d.text(xy,t,font=ft(n,b,hi),fill=c,anchor=anchor,stroke_width=0)
def rr(d,box,r,c,ol=None,w=1):d.rounded_rectangle(tuple(round(v) for v in box),r,fill=c,outline=ol,width=w)
def line(d,pts,c,w=2):d.line(pts,fill=c,width=w)
def ease(v):v=max(0,min(1,v));return v*v*(3-2*v)
def load(k):
 if k not in cache:
  if not (P/(k+'.png')).exists():raise FileNotFoundError(k)
  den=ROOT/'oidn-plates';den.mkdir(exist_ok=True);dest=den/(k+'.png')
  if not dest.exists():
   from denoise import denoise
   denoise(P/(k+'.png'))
  im=Image.open(dest).convert('RGB')
  # reduce low-sample render speckle, retain edges and natural color
  im=im.resize((W,H),Image.Resampling.LANCZOS)
  # subtler film grade, soft highlights and rich shadows
  ar=np.asarray(im,dtype=np.float32)/255.;ar=np.clip((ar-.48)*1.10+.47,0,1)
  ar[:,:,0]=np.clip(ar[:,:,0]*1.035,0,1);ar[:,:,2]=np.clip(ar[:,:,2]*.97,0,1)
  cache[k]=Image.fromarray((ar*255).astype('uint8'))
 return cache[k]
def seq(k,n,v):
 smooth=ROOT/'smooth-oidn';fn=smooth/f'{k}-{max(1,min(25,1+round(24*v))):02}.png'
 if fn.exists():
  key='smooth-'+fn.name
  if key not in cache:
   im=Image.open(fn).convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
   ar=np.array(im,dtype=np.float32)/255.;ar=np.clip((ar-.48)*1.10+.47,0,1);ar[:,:,0]=np.clip(ar[:,:,0]*1.035,0,1);ar[:,:,2]=np.clip(ar[:,:,2]*.97,0,1)
   cache[key]=Image.fromarray((ar*255).astype('uint8'))
  return cache[key]
 f=max(0,min(n-1,v*(n-1)));i=int(f);j=min(i+1,n-1);a=load(f'{k}-{i:02}')
 return a if i==j else Image.blend(a,load(f'{k}-{j:02}'),f-i)
def speaking(s,local,k):
 cues=C[s['id']];i=max(0,bisect.bisect_right([v['start'] for v in cues],local)-1);q=cues[i];shape=q['value'] if local<=q['end'] else 'X'
 def fix(shape):
  if k.startswith('two'):return {'A':'X','E':'C','G':'B','H':'D'}.get(shape,shape)
  return shape
 shape=fix(shape);k1=f'{k}-{shape}'
 if shape=='X' and int(local*10)%27 in (13,14):k1=f'{k}-X-alt'
 elif not k.startswith('two') and shape in ('C','D') and math.sin(local*2.25)>.35:k1+= '-alt'
 im=load(k1)
 # short phoneme transitions instead of flickering between hard-cut symbols
 if i and local-q['start']<.045:
  prev=fix(cues[i-1]['value']);pa=load(f'{k}-{prev}');im=Image.blend(pa,im,max(0,min(1,(local-q['start'])/.045)))
 return im
def push(im,f,kind='center'):
 z=1.015+.072*ease(f)
 dx=(.012 if kind=='ravi' else -.012 if kind=='arjun' else .015)*math.sin(f*math.pi)
 dy=.008*math.sin(f*math.pi)
 ww=W/z;hh=H/z;cx=W*(.5+dx);cy=H*(.5+dy)
 return im.resize((W,H)) if z<=1 else im.crop((int(cx-ww/2),int(cy-hh/2),int(cx+ww/2),int(cy+hh/2))).resize((W,H),Image.Resampling.LANCZOS)
# film vignette and readable negative space for captions (not separate portrait tiles)
xx,yy=np.meshgrid(np.linspace(-1,1,W),np.linspace(0,1,H))
v=np.clip(.03+.17*xx**2+.30*np.maximum(0,(yy-.62)/.38)**1.15+.16*np.maximum(0,(.16-yy)/.16),0,.62)
vignette=Image.fromarray(np.uint8(v*255),'L')
def fade_gradient(im):
 dark=Image.new('RGB',(W,H),(4,12,13));return Image.composite(dark,im,vignette).convert('RGBA')
def logo_top(im):
 d=ImageDraw.Draw(im); rr(d,(25,25,210,88),15,(5,16,18,220));lg=logo.resize((165,52),Image.Resampling.LANCZOS);im.alpha_composite(lg,(35,30));rr(d,(W-181,35,W-25,71),16,(6,17,18,210));txt(d,(W-103,53),'AI-GENERATED',15,MUTED,True,'mm')
def capsule(d,x,y,t,detail,width=420,c=MINT):
 rr(d,(x,y,x+width,y+89),20,(6,23,24,231),(104,189,155,170),2);txt(d,(x+24,y+22),t,23,c);txt(d,(x+24,y+53),detail,19,WHITE,False)
def phone_display(im,local):
 # Original, illustrative phone UI mapped into the projected physical screen.
 f=ease(local/2.55);p0=np.array([[236,262],[368,315],[165,525],[44,453]],float);p1=np.array([[212,241],[368,290],[219,553],[39,481]],float)
 dst=(p0*(1-f)+p1*f)*(W/432)
 sw,sh=320,620;screen=Image.new('RGBA',(sw,sh),(9,34,29,255));d=ImageDraw.Draw(screen)
 txt(d,(18,18),'09:41',20,WHITE);txt(d,(302,18),'4G',16,MINT,True,'ra')
 rr(d,(10,62,310,122),17,(19,77,58));txt(d,(28,92),'CUSTOMER CHAT',22,WHITE,True,'lm')
 rr(d,(18,145,300,265),18,(244,248,235));txt(d,(36,170),'Customer',19,(21,70,52));txt(d,(36,205),'Is this product',23,(20,38,30));txt(d,(36,237),'available?',23,(20,38,30))
 if local>.75:
  rr(d,(99,286,301,340),15,(27,98,72));txt(d,(200,313),'No reply yet…',19,WHITE,False,'mm')
 if local>1.45:
  q=ease((local-1.45)/.3);dy=20*(1-q);rr(d,(18,373+dy,300,494+dy),17,(250,221,190));txt(d,(36,398+dy),'Customer',19,(105,65,39));txt(d,(36,432+dy),'I bought it',23,(57,43,33));txt(d,(36,464+dy),'elsewhere.',23,(57,43,33))
 txt(d,(160,577),'Illustrative chat',17,MUTED,False,'mm')
 src=np.array([[0,0],[sw,0],[sw,sh],[0,sh]],float);M=[];Y=[]
 for (x,y),(u,v) in zip(dst,src):
  M.append([x,y,1,0,0,0,-u*x,-u*y]);Y.append(u);M.append([0,0,0,x,y,1,-v*x,-v*y]);Y.append(v)
 coeff=np.linalg.solve(np.array(M),np.array(Y));warp=screen.transform((W,H),Image.Transform.PERSPECTIVE,coeff,Image.Resampling.BICUBIC)
 im.alpha_composite(warp)
def overlay_features(d,id,local,du):
 # One concise, animated visual action concurrent with the spoken benefit.
 if id=='04' and local>.4:
  y=835;f=ease((local-.4)/.65)
  txt(d,(W/2,y-40),'TEAM INBOX',20,MINT,True,'mm')
  for j,t in enumerate(['Customer A','Customer B','Customer C']):
   q=ease((local-.45-j*.52)/.45)
   if q<=0:continue
   x=43+j*203;dy=20*(1-q)
   rr(d,(x,y+dy,x+187,y+dy+57),16,(10,35,30,230),(120,218,165,220),2);txt(d,(x+93,y+dy+29),t,19,WHITE,True,'mm')
   if local>4.33:
    yy=y+64+25*ease((local-4.33)/.5);line(d,[(x+94,y+61),(x+94,yy),(360,yy),(360,y+123)],(116,220,170,200),3)
  if local>5.58:
   rr(d,(190,y+120,530,y+185),17,(18,86,58,245),(145,238,192),2);txt(d,(360,y+153),'STAFF REPLY  ✓',23,WHITE,True,'mm')
 elif id=='06' and local>0.8:
  y=865
  if local<5.83:
   txt(d,(W/2,y-32),'CONFIGURED KEYWORD RULE',19,MINT,True,'mm')
   rr(d,(45,y,298,y+80),19,(7,27,24,235),(120,218,165),2);txt(d,(171,y+40),'“Delivery”',26,WHITE,True,'mm')
   rr(d,(420,y,675,y+80),19,(20,83,58,238),(120,218,165),2);txt(d,(547,y+40),'Saved reply',25,WHITE,True,'mm')
   q=ease((local-2.82)/1.0);line(d,[(310,y+40),(408,y+40)],(151,231,194),3)
   if q>0: d.ellipse((310+98*q-6,y+34,310+98*q+6,y+46),fill=MINT)
  else:
   txt(d,(W/2,y-32),'CONTACT MANAGEMENT',19,MINT,True,'mm');rr(d,(120,y,600,y+95),19,(6,30,26,239),(120,218,165),2)
   txt(d,(146,y+24),'Customer record',25,WHITE);txt(d,(146,y+60),'Name  •  Phone number',22,MUTED,False);txt(d,(571,y+47),'✓',31,MINT,True,'mm')
def subtitle(d,s,local):
 # use timed Hindi words from verified Microsoft service; split by sentence/short phrases
 timed=WORD[s['id']];words=[x[1] for x in timed];n=len(words);chunk=5
 at=min(max(0,bisect.bisect_right([x[0] for x in timed],local)-1),n-1)
 group=min(at//chunk,(n-1)//chunk);text=' '.join(words[group*chunk:group*chunk+chunk])
 while d.textlength(text,font=ft(35,True,True))>W-72 and len(text)>6:
  # fit on two lines rather than shrink below readability
  parts=text.split();m=len(parts)//2;text1=' '.join(parts[:m]);text2=' '.join(parts[m:]);break
 else:text1=text;text2=''
 y=1173 if not text2 else 1145
 # shadows and a modest caption band
 rr(d,(30,y-23,W-30,y+(69 if text2 else 39)),17,(2,13,15,210))
 txt(d,(W/2,y),text1,35,WHITE,True,'mm',True)
 if text2:txt(d,(W/2,y+42),text2,35,WHITE,True,'mm',True)
def frame(t):
 tt=t-pre;id='';s=None;local=0
 if tt<0:
  raw=push(load('wide-00'),t/pre)
 elif tt>=dur:
  raw=seq('end',4,ease((tt-dur)/post))
 else:
  i=max(0,bisect.bisect_right([s['start'] for s in T],tt)-1);s=T[i];local=tt-s['start'];id=s['id'];du=s['duration'];f=local/du
  if id=='01' and local<2.55:raw=seq('phone',3,ease(local/2.55))
  elif id=='02' and local<1.4:raw=seq('walk',10,ease(local/1.4))
  elif id=='08' and f>.8:raw=seq('end',4,ease((f-.8)/.2))
  else:
   # protagonist and listener share the set; use a wide two-shot at alternating dialogue beats
   k=('twoR' if s['speaker']=='ravi' else 'twoA') if (id in ('03','05','07') or (id in ('04','06') and .40<f<.68)) else s['speaker']
   raw=push(speaking(s,local,k),f,k)
 im=fade_gradient(raw);d=ImageDraw.Draw(im,'RGBA');logo_top(im);d=ImageDraw.Draw(im,'RGBA')
 if tt<0:
  txt(d,(W/2,940),'एक जवाब देर से...',48,WHITE,True,'mm',True);txt(d,(W/2,1000),'एक ग्राहक चला गया!',43,GOLD,True,'mm',True)
 elif tt>=dur or (id=='08' and local>7.48):
  # End card only; keep shared human set visible through background.
  rr(d,(48,766,W-48,1122),30,(4,20,19,235),(113,211,161,210),2)
  im.alpha_composite(logo.resize((420,132),Image.Resampling.LANCZOS),((W-420)//2,801))
  d=ImageDraw.Draw(im,'RGBA');txt(d,(W/2,966),'Full source code  •  Real demo',25,WHITE,True,'mm')
  rr(d,(117,1010,W-117,1087),24,(101,222,156,245));txt(d,(W/2,1049),'COMMENT  GETXTRA',28,(5,37,22),True,'mm')
 elif s:
  if id=='01' and local<2.55:phone_display(im,local);d=ImageDraw.Draw(im,'RGBA')
  overlay_features(d,id,local,s['duration']);subtitle(d,s,local)
 return im.convert('RGB')
if '--test' in sys.argv:
 for i,t in enumerate([0.5,2.5,5.5,9.5,17.5,24.5,34.5,43.5,54.5,59.0]):
  try:frame(t).save(O/f'check-{i}.jpg',quality=90)
  except FileNotFoundError as e:print(e)
 sys.exit()
def cover():
 im=fade_gradient(push(load('twoR-X'),.70));logo_top(im);d=ImageDraw.Draw(im,'RGBA');txt(d,(W/2,960),'एक जवाब देर से...',52,WHITE,True,'mm',True);txt(d,(W/2,1020),'एक ग्राहक चला गया!',43,GOLD,True,'mm',True);txt(d,(W/2,1090),'ChatBox Pro • Why your business needs it',23,MINT,True,'mm');im.convert('RGB').save(O/'ChatBox-Pro-Cinematic-Cover.jpg',quality=93)
if '--cover' in sys.argv:
 cover();sys.exit()
# Low ambience only: silent underlay apart from original quiet notification foley.
with wave.open(str(A/'dialogue.wav'),'rb') as w:
 sr=w.getframerate();speech=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
n=int(total/FPS*sr);audio=np.zeros(n,dtype=np.float32);j=int(pre*sr);audio[j:j+len(speech)]=speech
# Tiny original alert sound, no music and no copyrighted notification imitation.
for t0 in (.42,pre+1.4):
 m=int(.18*sr);x=np.arange(m)/sr;sig=.025*np.sin(2*math.pi*(720*x-220*x*x))*np.exp(-x*23)*np.minimum(1,x*180)
 k=int(t0*sr);audio[k:k+m]+=sig
with wave.open(str(O/'mix.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(audio,-.99,.99)*32767).astype('<i2').tobytes())
f=O/'ChatBox-Pro-Cinematic-Story.mp4'
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-i',str(O/'mix.wav'),'-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-threads','5','-preset','veryfast','-b:v','525k','-maxrate','720k','-bufsize','1440k','-pix_fmt','yuv420p','-c:a','aac','-b:a','80k','-movflags','+faststart','-shortest',str(f)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(total):
 p.stdin.write(frame(i/FPS).tobytes())
 if i%120==0:print(f'COMPOSE {i}/{total}',flush=True)
p.stdin.close();assert p.wait()==0
cover()
print(f,f.stat().st_size)
