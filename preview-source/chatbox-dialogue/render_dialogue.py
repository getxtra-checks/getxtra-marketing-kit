"""Buyer-benefit dialogue with two realistic digital actors and audio-aligned phonetic mouth cues.
All illustrative workflows are original graphics, not a screenshot or screen recording."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import json,math,bisect,hashlib,subprocess,sys
import numpy as np
try:import cv2
except ImportError:cv2=None
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'out';OUT.mkdir(exist_ok=True)
AS=ROOT/'assets';AU=ROOT/'audio';W,H,FPS=720,1280,24
LOGO=Image.open(ROOT/'brand/logo-dark.png').convert('RGBA')
MARK=Image.open(ROOT/'brand/favicon-512.png').convert('RGBA')
assert hashlib.sha256((ROOT/'brand/logo-dark.png').read_bytes()).hexdigest()=='d54d1a5c4eb8c95051d4225e2e93f2a20975111250bcb1a26271cc42e0c2eaac'
TIMELINE=json.loads((AU/'timeline.json').read_text())
CUES={s['id']:json.loads((AU/'cues'/(s['id']+'.json')).read_text())['mouthCues'] for s in TIMELINE}
assert len(TIMELINE)==10 and all(CUES[s['id']] for s in TIMELINE)
WHITE='#f4f9f5';MINT='#8ce1b7';GREEN='#208b6b';TEAL='#245b49';INK='#102c24';MUTED='#adc9bb';WARM='#f8c484';PAPER='#e1eddf';RED='#ef9f82'
FROOT=Path('/usr/share/fonts/truetype/artifacts/dm-sans');FONT={}
def font(z,b=True,hindi=False):
 key=(int(z),b,hindi)
 if key not in FONT:
  path=('/usr/share/fonts/truetype/noto/NotoSansDevanagari-'+('Bold.ttf' if b else 'Regular.ttf')) if hindi else str(FROOT/('DMSans_700Bold.ttf' if b else 'DMSans_400Regular.ttf'))
  FONT[key]=ImageFont.truetype(path,int(z))
 return FONT[key]
def txt(d,xy,s,z=23,c=WHITE,b=True,anchor='la',limit=None,hindi=False):
 if limit:
  while d.textlength(s,font=font(z,b,hindi))>limit and z>14:z-=1
 d.text(xy,s,font=font(z,b,hindi),fill=c,anchor=anchor)
def rr(d,b,r,f,outline=None,w=1):d.rounded_rectangle(tuple(round(x) for x in b),int(r),fill=f,outline=outline,width=w)
def circle(d,x,y,r,c,outline=None,w=1):
 if r>0:d.ellipse((int(x-r),int(y-r),int(x+r),int(y+r)),fill=c,outline=outline,width=w)
def line(d,p,c,w=3):d.line([tuple(map(int,k)) for k in p],fill=c,width=max(1,int(w)),joint='curve')
def clamp(x):return min(1,max(0,x))
def ease(x):x=clamp(x);return x*x*(3-2*x)
def L(a,b,p):return a+(b-a)*p
def check(d,x,y,s=1,col=INK):line(d,[(x-9*s,y),(x-2*s,y+7*s),(x+13*s,y-9*s)],col,4*s)
def arrow(d,a,b,col=MINT,w=3):
 line(d,[a,b],col,w);ang=math.atan2(b[1]-a[1],b[0]-a[0]);r=9;d.polygon([b,(b[0]-r*math.cos(ang-.5),b[1]-r*math.sin(ang-.5)),(b[0]-r*math.cos(ang+.5),b[1]-r*math.sin(ang+.5))],fill=col)
def brand(im,x,y,width):
 z=LOGO.resize((width,round(width*LOGO.height/LOGO.width)),Image.Resampling.LANCZOS);im.paste(z,(round(x),round(y)),z)
# Premium studio set: a soft asymmetric background and a calm floor line, no flashy effects.
yy,xx=np.mgrid[:H,:W]
g=np.exp(-(((xx-360)/550)**2+((yy-590)/570)**2));g2=np.exp(-(((xx-590)/420)**2+((yy-580)/490)**2))
a=np.empty((H,W,3),np.uint8)
for k,(v,b,c) in enumerate([(8,15,3),(22,26,10),(19,20,8)]):a[:,:,k]=np.clip(v+g*b+g2*c,0,255).astype('uint8')
BASE=Image.fromarray(a,'RGB')
ACTORS={};AV={};SCALED={}
def load_asset(path):
 z=Image.open(path).convert('RGBA')
 # Remove fine Monte Carlo grain while retaining the human mesh's facial details.
 if cv2 is not None:
  ar=np.asarray(z).copy();rgb=ar[:,:,:3];smooth=cv2.bilateralFilter(rgb,5,18,5);ar[:,:,:3]=smooth;z=Image.fromarray(ar,'RGBA')
 else:z=z.filter(ImageFilter.SMOOTH)
 return z
def actor_image(name,shape,alt,listen=False,blink=False):
 if listen:key=(name,'listen',int(blink));fn=f'{name}-listen-{int(blink)}.png'
 else:
  alt=alt if shape in ('X','B','C','D','E','F') else 0
  key=(name,shape,alt);fn=f'{name}-talk-{shape}-{alt}.png'
 if key not in ACTORS:
  p=AS/fn
  if not p.exists():p=AS/f'{name}-talk-X-0.png'
  z=load_asset(p);ACTORS[key]=z.crop((0,48,z.width,426))
 return ACTORS[key],key
def avatar(im,name,x,y,r):
 key=(name,int(r));r=int(r)
 if key not in AV:
  z=load_asset(AS/f'{name}-portrait.png').resize((2*r,2*r),Image.Resampling.LANCZOS)
  bg=Image.new('RGBA',(2*r,2*r),'#d4e7dc');bg.alpha_composite(z)
  m=Image.new('L',(2*r,2*r));ImageDraw.Draw(m).ellipse((0,0,2*r-1,2*r-1),fill=255);bg.putalpha(m)
  ImageDraw.Draw(bg).ellipse((1,1,2*r-2,2*r-2),outline='#9acbb3',width=max(1,r//12));AV[key]=bg
 im.paste(AV[key],(round(x-r),round(y-r)),AV[key])
def shape_at(s,t):
 cues=CUES[s['id']];j=bisect.bisect_right([c['start'] for c in cues],t)-1
 if j<0 or t>=s['speech_duration'] or t>=cues[-1]['end']:return 'X'
 return cues[j]['value'] if cues[j]['value'] in 'ABCDEFGHX' else 'X'
def mouth_actor(im,name,s,t,x,active):
 sh=shape_at(s,t) if active else 'X'
 # Real rigged hand poses change during phrases. Inactive actor listens and blinks.
 alt=(int((t+.35)/1.6)%2);blink=(s['start']+t+(0.8 if name=='arjun' else 0))%3.7<.13
 z,key=actor_image(name,sh,alt,not active,blink)
 # Keep the head and torso visible. Physical perspective of each digital human faces inwards.
 hh=398 if active else 373
 ww=round(hh*z.width/z.height)
 sk=(key,ww,hh)
 if sk not in SCALED:SCALED[sk]=z.resize((ww,hh),Image.Resampling.LANCZOS)
 sprite=SCALED[sk]
 y=759-hh+round(2.5*math.sin((t+s['start'])*1.6))
 # Cinematic waist-up crop within the two adjacent panes: mouths are visible at reel size.
 x0=round(x-ww/2);left,right=(74,355) if name=='ravi' else (366,646);top,bottom=355,757
 ix0=max(left,x0);iy0=max(top,y);ix1=min(right,x0+ww);iy1=min(bottom,y+hh)
 if ix1>ix0 and iy1>iy0:
  crop=sprite.crop((ix0-x0,iy0-y,ix1-x0,iy1-y));im.paste(crop,(ix0,iy0),crop)
def name_tag(im,name,x,active,t):
 d=ImageDraw.Draw(im);w=269
 rr(d,(x-w/2,759,x+w/2,834),22,'#d7e9de' if active else '#1b4034','#8cd6ae' if active else '#42604f',2)
 avatar(im,name,x-w/2+36,796,25)
 d=ImageDraw.Draw(im);fg=INK if active else WHITE;sub=TEAL if active else MUTED
 txt(d,(x-w/2+71,775),name.capitalize(),25,fg)
 txt(d,(x-w/2+71,803),'Customer' if name=='ravi' else 'Product expert',17,sub,False)
 if active:
  for j in range(3):
   h=8+15*abs(math.sin(t*8+j*1.7));rr(d,(x+w/2-33+j*7,796-h/2,x+w/2-29+j*7,796+h/2),2,GREEN)
def bubble(d,x,y,w,h,s,col=PAPER,fg=INK):
 rr(d,(x-w/2,y-h/2,x+w/2,y+h/2),12,col)
 txt(d,(x,y),s,20,fg,True,'mm',w-16)
def gear(d,x,y,r,t):
 pts=[]
 for j in range(32):
  a=t*1.2+j*math.pi/16;rad=r if j%4 in (0,1) else r*.81;pts.append((x+rad*math.cos(a),y+rad*math.sin(a)))
 d.polygon(pts,fill=GREEN);circle(d,x,y,r*.48,PAPER);circle(d,x,y,r*.22,TEAL)
HEADLINES=[
 ('WHY BUY CHATBOX PRO?','WhatsApp pehle se hai.','Why buy another tool?'),
 ('01 / TEAM INBOX','Missed chats?','One team inbox.'),
 ('02 / TEAM COLLABORATION','Team ka jawab?','Can staff handle chats?'),
 ('02 / TEAM COLLABORATION','Read. Reply.','Continue as a team.'),
 ('03 / REPLY AUTOMATION','Same questions?','Save repetitive typing.'),
 ('03 / REPLY AUTOMATION','Keyword rule.','Configured reply.'),
 ('04 / CONTACT MANAGEMENT','Customer details?','Find them later.'),
 ('04 / CONTACT MANAGEMENT','Manage contacts.','Names and numbers.'),
 ('05 / PURCHASE VALUE','What do I get?','Before buying.'),
 ('05 / PURCHASE VALUE','Full source code.','Explore the real demo.')]
# Build Hindi subtitles from the actual voice model word timing, not guessed timing.
SUB={}
for who in ('ravi','arjun'):
 q=json.loads((ROOT/'voice'/(who+'-timing.json')).read_text())
 for j,(n,_) in enumerate(q['phrases']):
  start=q['starts'][j];end=q['starts'][j+1] if j+1<len(q['starts']) else 1e6
  words=[(max(0,w['offset']/1e7-start),w['text']) for w in q['words'] if start-.01<=w['offset']/1e7<end]
  groups=[];buf=[]
  for k,(t,w) in enumerate(words):
   if buf and (len(buf)>=7 or t-buf[0][0]>2.6):
    groups.append((buf[0][0],' '.join(x[1] for x in buf)));buf=[]
   buf.append((t,w))
  if buf:groups.append((buf[0][0],' '.join(x[1] for x in buf)))
  SUB[n]=groups
def subtext(s,t):
 q=SUB.get(s['id'],[])
 if not q:return s['text']
 j=max(0,bisect.bisect_right([u[0] for u in q],t)-1)
 return q[j][1]
def feature(im,s,t):
 d=ImageDraw.Draw(im);u=clamp(t/s['duration']);i=int(s['id'])
 rr(d,(54,855,666,1002),22,'#1b3d32','#335c4b',1)
 if i==1:
  bubble(d,177,916,189,53,'WhatsApp',PAPER)
  arrow(d,(280,916),(333,916),MINT,3)
  bubble(d,487,916,257,53,'ChatBox Pro?',MINT)
  txt(d,(360,974),'WHY BUY?',19,MUTED,True,'mm')
 elif i==2:
  for j,label in enumerate(('Price?','Hello!','Delivery?')):
   p=ease((u-.08-j*.12)/.48);x=L(114,434,p);y=L(883+j*39,919,p)
   if p<.99:bubble(d,x,y,123,33,label,PAPER)
  rr(d,(464,872,632,963),16,GREEN);rr(d,(479,883,617,935),12,TEAL);rr(d,(483,926,613,951),8,MINT)
  txt(d,(548,975),'TEAM INBOX',19,MINT,True,'mm')
 elif i in (3,4):
  avatar(im,'ravi',118,928,34);avatar(im,'arjun',594,928,34)
  d=ImageDraw.Draw(im);arrow(d,(163,908),(546,908),'#6b9e83',3)
  p=ease(u/.70);x=L(205,509,p);bubble(d,x,895,123,43,'In stock?',PAPER)
  if i==4 and u>.42:
   q=ease((u-.42)/.44);x=L(510,206,q);bubble(d,x,951,175,43,'Yes, available!',MINT)
 elif i in (5,6):
  bubble(d,148,919,157,55,'Delivery?',PAPER)
  arrow(d,(231,919),(314,919),MINT,3)
  circle(d,360,919,40,PAPER);gear(d,360,919,28,t)
  arrow(d,(405,919),(477,919),MINT,3)
  if i==6 and u>.26:
   p=ease((u-.26)/.30)
   if p>.24:bubble(d,555,919,172*p,54*p,'Set reply',MINT)
  else:bubble(d,555,919,170,53,'Rule?',PAPER)
  txt(d,(360,981),'MATCH THE KEYWORD → CONFIGURED REPLY',17,MUTED,True,'mm',560)
 elif i in (7,8):
  for j,n in enumerate(('asha','ravi','meera')):
   p=ease((u-.05-j*.12)/.30)
   if p>.02:
    x=L(650,90+190*j,p);rr(d,(x,875,x+171,969),15,PAPER)
    avatar(im,n,x+38,919,25);dd=ImageDraw.Draw(im);txt(dd,(x+70,902),n.capitalize(),20,INK);txt(dd,(x+70,930),'Number',15,TEAL,False)
  if i==8:txt(ImageDraw.Draw(im),(360,984),'CONTACT DETAILS ORGANISED',17,MINT,True,'mm')
 elif i==9:
  txt(d,(102,910),'{ }',48,MINT);txt(d,(184,900),'SOURCE CODE',26,WHITE);txt(d,(184,938),'Ready-made CRM & marketing script',23,MUTED,False,limit=450)
 else:
  # Actual brand logo and clear call to action; no fake UI.
  brand(im,79,874,273);d=ImageDraw.Draw(im)
  rr(d,(371,885,634,966),13,MINT);txt(d,(502,914),'COMMENT',22,INK,True,'mm',238);txt(d,(502,940),'GETXTRA',24,INK,True,'mm',238)
  txt(d,(360,983),'GETXTRA.IN • EXPLORE THE REAL DEMO',17,MUTED,True,'mm')
def frame(s,t):
 i=int(s['id'])-1;im=BASE.copy();d=ImageDraw.Draw(im)
 brand(im,54,69,229);d=ImageDraw.Draw(im);txt(d,(665,104),'AI-GENERATED',16,MUTED,True,'ra')
 for j in range(5):
  x=55+j*123;rr(d,(x,148,x+112,153),2,'#416455')
  if j<i//2:rr(d,(x,148,x+112,153),2,MINT)
  elif j==i//2:rr(d,(x,148,x+max(2,112*((i%2+t/s['duration'])/2)),153),2,MINT)
 lab,h1,h2=HEADLINES[i]
 txt(d,(57,182),lab,20,MINT);txt(d,(57,219),h1,56,WHITE,True,limit=608);txt(d,(57,286),h2,53,MINT,True,limit=608)
 # Dark professional studio, subtle accent only around speaking actor.
 rr(d,(54,354,666,744),29,'#17352c','#2d5142',1)
 rr(d,(75,366,354,734),24,'#204637' if s['speaker']=='ravi' else '#1c3b32')
 rr(d,(366,366,645,734),24,'#204637' if s['speaker']=='arjun' else '#1c3b32')
 mouth_actor(im,'ravi',s,t,212,s['speaker']=='ravi')
 mouth_actor(im,'arjun',s,t,508,s['speaker']=='arjun')
 name_tag(im,'ravi',212,s['speaker']=='ravi',t)
 name_tag(im,'arjun',508,s['speaker']=='arjun',t)
 feature(im,s,t)
 d=ImageDraw.Draw(im);rr(d,(54,1018,666,1115),17,'#08231c','#30594c',1)
 sub=subtext(s,t)
 txt(d,(360,1065),sub,32,WHITE,True,'mm',565,True)
 txt(d,(360,1151),'Fictional digital actors • Illustrative workflow',17,MUTED,False,'mm')
 return im
def run(a):subprocess.run([str(x) for x in a],check=True)
def review():
 sheet=Image.new('RGB',(5*216,2*384))
 for i,s in enumerate(TIMELINE):
  sheet.paste(frame(s,s['duration']*.58).resize((216,384),Image.Resampling.LANCZOS),((i%5)*216,(i//5)*384))
 sheet.save(OUT/'dialogue-review.jpg',quality=94)
 frame(TIMELINE[0],3).resize((1080,1920),Image.Resampling.LANCZOS).save(OUT/'ChatBox-Pro-Why-Buy-Cover.jpg',quality=95)
def render():
 review();vid=OUT/'ChatBox-Pro-Why-Buy-Realistic-Dialogue.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(AU/'dialogue.wav'),'-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=bilinear,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','3','-crf','22','-c:a','aac','-b:a','112k','-shortest','-movflags','+faststart','-metadata','comment=Fictional human-style digital actors, Microsoft Hindi dialogue with approximate phonetic lip animation, original motion diagrams, no product screen footage',str(vid)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for s in TIMELINE:
  for f in range(s['frames']):p.stdin.write(frame(s,f/FPS).tobytes())
  print('PASS line',s['id'],s['speaker'],round(s['duration'],2),flush=True)
 p.stdin.close();assert p.wait()==0
 run(['ffmpeg','-v','error','-i',vid,'-f','null','-'])
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(vid)]))
 v=next(x for x in info['streams'] if x['codec_type']=='video');assert (v['width'],v['height'])==(1080,1920)
 dur=float(info['format']['duration']);assert abs(dur-sum(x['duration'] for x in TIMELINE))<.2
 (OUT/'qa.json').write_text(json.dumps({'duration':dur,'lines':TIMELINE,'sha256':hashlib.sha256(vid.read_bytes()).hexdigest(),'rhubarb_phonetic_lip_cues':{x['id']:len(CUES[x['id']]) for x in TIMELINE},'fictional_digital_actors':True,'actual_mouth_shape_variants':list('ABCDEFGHX'),'profile_portraits':['ravi','arjun','asha','meera'],'actual_logo':True,'no_screenshots_or_recording':True,'ai_disclosure':True},ensure_ascii=False,indent=2))
 print('DONE',vid.stat().st_size,flush=True)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='review':review()
 else:render()
