"""ChatBox Pro cinematic concept animation V2 — exact released brand assets, AI art, no product footage."""
import asyncio,hashlib,json,math,os,subprocess,wave
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import edge_tts
HERE=Path(__file__).resolve().parent
W,H,FPS=720,1280,30
OUT=Path(os.environ.get('PACK_OUTPUT','output'));OUT.mkdir(parents=True,exist_ok=True)
WORK=Path(os.environ.get('RUNNER_TEMP','/tmp'))/'chatbox-concept-v2';WORK.mkdir(exist_ok=True)
VOICE='hi-IN-MadhurNeural';WHITE=(247,252,248);GOLD=(255,189,79);MINT=(82,241,185);MUTE=(180,207,198);DARK=(4,16,17);ORANGE=(255,121,65);RED=(255,101,93)
BRAND_HASH='d54d1a5c4eb8c95051d4225e2e93f2a20975111250bcb1a26271cc42e0c2eaac'
assert hashlib.sha256((HERE/'brand/logo-dark.png').read_bytes()).hexdigest()==BRAND_HASH
LOGO=Image.open(HERE/'brand/logo-dark.png').convert('RGBA')
MARK=Image.open(HERE/'brand/favicon-512.png').convert('RGBA')
SHEET=Image.open(HERE/'scene-art.png').convert('RGB')
# Three original independent art panels; crop only for the vertical video composition.
PANELS=[]
for j in range(3):
 x0=round(SHEET.width*j/3)+5;x1=round(SHEET.width*(j+1)/3)-5
 PANELS.append(SHEET.crop((x0,0,x1,SHEET.height)))
SCENES=[
 {'eyebrow':'01  /  THE MISSED OPPORTUNITY','title':['Customer aapka.','Order kisi aur ka?'],'sub':'Late reply can cost you a sale.','voice':'कस्टमर आपका था। पर ऑर्डर किसी और के पास? देर से जवाब, मौका हाथ से निकल सकता है।'},
 {'eyebrow':'02  /  THE COST OF WAITING','title':['Every minute','matters.'],'sub':'Scattered chats. Repeated questions.','voice':'हर नई चैट पर वही सवाल। बिखरी बातचीत, और जवाब देने में देर। इन्हें एक जगह लाने की ज़रूरत है।'},
 {'eyebrow':'03  /  THE BETTER WORKFLOW','title':['One inbox.','One team.'],'sub':'Give customer conversations a clear workflow.','voice':'चैटबॉक्स प्रो में टीम इनबॉक्स, रिप्लाई ऑटोमेशन और कॉन्टैक्ट मैनेजमेंट के विकल्प एक साथ देखिए।'},
 {'eyebrow':'04  /  EXPLORE THE PRODUCT','title':['Built for','conversation.'],'sub':'WhatsApp CRM & Marketing SaaS Script','voice':'चैटबॉक्स प्रो, बाय गेट एक्स्ट्रा। असली डेमो देखने के लिए कमेंट करें, गेट एक्स्ट्रा।'}
]
def run(*args):
 r=subprocess.run([str(x) for x in args],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 if r.returncode:raise RuntimeError(r.stderr.decode('utf8','replace')[-1200:])
def duration(p):return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))
def font(s,b=True):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',max(12,int(s)))
def fit(d,s,w,size,b=True):
 while d.textlength(s,font=font(size,b))>w and size>15:size-=1
 return font(size,b)
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def smooth(t,a,b):return ease((t-a)/(b-a))
def lerp(a,b,t):return a+(b-a)*t
def mix(c,d,t):return tuple(int(lerp(x,y,t)) for x,y in zip(c,d))
def rr(d,b,r,fill,outline=None,w=1):d.rounded_rectangle(tuple(map(int,b)),r,fill=fill,outline=outline,width=w)
def center(d,xy,s,size,color=WHITE,b=True):d.text(xy,s,font=font(size,b),fill=color,anchor='mm')
def paste_logo(im,x,y,w,opacity=1):
 a=LOGO.resize((int(w),int(w*LOGO.height/LOGO.width)),Image.Resampling.LANCZOS)
 if opacity<1:a.putalpha(a.getchannel('A').point(lambda v:int(v*opacity)))
 im.paste(a,(int(x),int(y)),a)
# Static gradients preserve strong text contrast through animated cinematography.
yy,xx=np.mgrid[0:H,0:W]
top=np.clip((610-yy)/390,0,1)*.80
bottom=np.clip((yy-900)/380,0,1)*.80
shade=np.maximum(top,bottom)
SHADE=Image.fromarray(np.dstack([np.zeros((H,W,3),np.uint8),(shade*255).astype(np.uint8)]),'RGBA')
def art_frame(i,t,dur):
 stage=PANELS[min(i,2)]
 zoom=1.025+0.10*smooth(t,0,dur)
 scale=max(W/stage.width,H/stage.height)*zoom
 w,h=round(stage.width*scale),round(stage.height*scale)
 z=stage.resize((w,h),Image.Resampling.LANCZOS)
 drift=int(math.sin(t*.55+i)*min(16,(w-W)/3))
 x=max(0,min(w-W,(w-W)//2+drift));y=max(0,min(h-H,(h-H)//2+int(10*math.sin(t*.48))))
 return z.crop((x,y,x+W,y+H))
def atmospheric(i,t,dur):
 if i<3:
  im=art_frame(i,t,dur)
  if i>0 and t<.37:
   prev=art_frame(i-1,4,5);im=Image.blend(prev,im,smooth(t,0,.37))
  im=Image.alpha_composite(im.convert('RGBA'),SHADE).convert('RGB')
 else:
  # A fresh, wholly conceptual CTA stage: deep radial glow and amber/emerald light rings.
  g=np.exp(-(((xx-W*.5)/(W*.56))**2+((yy-H*.51)/(H*.45))**2))
  a=np.stack([DARK[k]+g*[12,64,43][k] for k in range(3)],axis=-1).astype(np.uint8);im=Image.fromarray(a,'RGB')
  d=ImageDraw.Draw(im)
  for r in (158,205,260,320):
   d.ellipse((360-r,575-r,360+r,575+r),outline=(24,85,62),width=2)
  d.arc((75,290,645,860),int(t*30)%360,int(t*30)%360+75,fill=GOLD,width=4)
 return im
def glow(im,x,y,r,col,strength=1):
 over=Image.new('RGBA',(W,H));d=ImageDraw.Draw(over)
 d.ellipse((x-r,y-r,x+r,y+r),outline=tuple(col)+(int(145*strength),),width=8)
 over=over.filter(ImageFilter.GaussianBlur(10));im.paste(over,(0,0),over)
 d=ImageDraw.Draw(im);d.ellipse((x-r,y-r,x+r,y+r),outline=col,width=2)
def header(im,i,t):
 d=ImageDraw.Draw(im)
 # Exact product wordmark, not retyped or AI-recreated.
 rr(d,(37,39,359,123),20,(8,26,26),(53,116,95),1)
 paste_logo(im,54,43,263)
 d=ImageDraw.Draw(im)
 rr(d,(427,45,684,116),17,(8,24,25),(75,137,116),1)
 rr(d,(440,59,480,102),10,GOLD);center(d,(460,80),'AI',19,DARK)
 d.text((490,60),'AI-GENERATED',font=font(18),fill=WHITE)
 d.text((490,88),'CONCEPT REEL',font=font(13,False),fill=MUTE)
 for k in range(4):
  x=43+k*161;rr(d,(x,143,x+151,148),2,(42,89,77))
  if k<i:rr(d,(x,143,x+151,148),2,MINT)
  if k==i:rr(d,(x,143,x+int(151*min(1,max(.02,t/6.2))),148),2,GOLD)
def text_reveal(d,s,x,y,w,sz,col,t,delay):
 p=smooth(t,delay,delay+.45);dy=round(22*(1-p))
 if p<=0:return
 # Fade colour against charcoal while text travels into place.
 d.text((x,y+dy),s,font=fit(d,s,w,sz),fill=mix((8,37,30),col,p))
def pill(d,x,y,w,h,txt,col):
 rr(d,(x,y,x+w,y+h),17,(8,31,28),col,2);d.text((x+w/2,y+h/2),txt,font=fit(d,txt,w-24,20),fill=col,anchor='mm')
def particles(im,i,t):
 d=ImageDraw.Draw(im)
 for j in range(18):
  px=int((35+j*41+math.sin(t*.5+j)*18)%W);py=int((310+j*53-t*(4+j%3))%900+250)
  a=.3+.7*(.5+.5*math.sin(t*2+j))
  c=mix((10,45,34),GOLD if j%4==0 else MINT,a*.65)
  r=1+(j%3==0);d.ellipse((px-r,py-r,px+r,py+r),fill=c)
def frame(i,t,dur):
 im=atmospheric(i,t,dur);particles(im,i,t);header(im,i,t)
 d=ImageDraw.Draw(im);s=SCENES[i]
 d.text((45,184),s['eyebrow'],font=fit(d,s['eyebrow'],630,22),fill=MINT)
 if i<3:
  text_reveal(d,s['title'][0],44,227,635,62,WHITE,t,0)
  text_reveal(d,s['title'][1],44,305,635,66,GOLD if i<2 else MINT,t,.18)
  # Quiet divider that draws itself as the hook lands.
  g=smooth(t,.3,.9);rr(d,(46,390,46+max(2,int(270*g)),395),2,GOLD)
  if i==0:
   if t>.85:
    # Shop-label overlays, explicitly conceptual, not a product screen.
    pill(d,50,915,260,54,'YOUR SHOP',MUTE);pill(d,410,915,260,54,'OTHER SHOP',GOLD)
   p=smooth(t,1.0,min(dur-.2,4.1));x=int(lerp(165,548,p));y=796-int(108*math.sin(math.pi*p))
   glow(im,x,y,28,GOLD,.75);d=ImageDraw.Draw(im);d.ellipse((x-22,y-22,x+22,y+22),fill=GOLD);center(d,(x,y),'₹',27,DARK)
   d.text((W/2,1024),'DID YOUR REPLY ARRIVE TOO LATE?',font=fit(d,'DID YOUR REPLY ARRIVE TOO LATE?',630,25),fill=GOLD,anchor='mm')
  elif i==1:
   p=smooth(t,.5,.9)
   for j,(x,lab) in enumerate([(55,'PRICE?'),(269,'HELLO?'),(483,'ANY REPLY?')]):
    if t>.55+j*.35:pill(d,x,948,183,57,lab,RED if j==2 else GOLD)
   # A red kinetic waiting indicator; no real data or UI.
   d.line((57,1053,663,1053),fill=(75,45,32),width=7);rr(d,(57,1049,57+max(2,int(606*smooth(t,0,dur))),1057),4,ORANGE)
   d.text((360,1090),'THE LONGER THE WAIT, THE GREATER THE RISK',font=fit(d,'THE LONGER THE WAIT, THE GREATER THE RISK',640,22),fill=WHITE,anchor='mm')
  else:
   # Animated feature chips match actual product capabilities, not fabricated UI panels.
   for j,(x,lab) in enumerate([(41,'INBOX'),(262,'AUTOMATION'),(483,'TEAM')]):
    if t>.6+j*.4:pill(d,x,976,195,64,lab,GOLD if j==1 else MINT)
   d.text((360,1094),'CONNECTED CUSTOMER WORKFLOW',font=fit(d,'CONNECTED CUSTOMER WORKFLOW',640,27),fill=WHITE,anchor='mm')
  d.text((W/2,1156),s['sub'],font=fit(d,s['sub'],630,24,False),fill=MUTE,anchor='mm')
 else:
  text_reveal(d,s['title'][0],45,225,630,55,WHITE,t,0)
  text_reveal(d,s['title'][1],45,295,630,58,GOLD,t,.2)
  # Real icon and genuine full dark logo appear prominently in the CTA.
  appear=smooth(t,.2,.95)
  icon_size=int(154+24*appear);mk=MARK.resize((icon_size,icon_size),Image.Resampling.LANCZOS)
  glow(im,360,528,119,MINT,.85)
  im.paste(mk,((W-icon_size)//2,528-icon_size//2),mk)
  paste_logo(im,(W-525)//2,683,525,appear)
  d=ImageDraw.Draw(im);d.text((360,866),s['sub'],font=fit(d,s['sub'],620,27),fill=WHITE,anchor='mm')
  # CTA breathing effect with original gold and kesariya gradient.
  pulse=.5+.5*math.sin(t*3)
  rr(d,(52,947,668,1053),24,mix(GOLD,(255,220,142),pulse*.24),(255,211,125),2)
  if t>1.0:
   shine=int(52+616*((t-1.0)%2.6)/2.6)
   d.line((shine,954,min(665,shine+33),1046),fill=(255,229,162),width=6)
  center(d,(360,994),'COMMENT GETXTRA',34,DARK)
  d.text((360,1108),'EXPLORE THE DEMO  •  GETXTRA.IN',font=fit(d,'EXPLORE THE DEMO  •  GETXTRA.IN',640,26),fill=MINT,anchor='mm')
 # Bottom label makes it explicit that art is not live product footage.
 d=ImageDraw.Draw(im);d.line((44,1202,676,1202),fill=(70,121,99),width=1)
 d.text((360,1230),'ILLUSTRATIVE AI VISUALS  •  NO SCREEN FOOTAGE',font=fit(d,'ILLUSTRATIVE AI VISUALS  •  NO SCREEN FOOTAGE',635,17,False),fill=MUTE,anchor='mm')
 return im
async def speech(text,path):
 for k in range(5):
  try:
   await asyncio.sleep(3 if k==0 else min(90,15*2**(k-1)))
   await edge_tts.Communicate(text,VOICE,rate='+12%',pitch='-3Hz',max_retries=1,connect_timeout=20,receive_timeout=60).save(str(path))
   assert path.stat().st_size>1500 and duration(path)>.5
   return
  except Exception as e:
   print('VOICE retry',k+1,type(e).__name__,flush=True)
   if k==4:raise
def raw_audio(path):
 b=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-f','s16le','-ac','1','-ar','48000','-'])
 return np.frombuffer(b,dtype='<i2').astype(np.float32)/32768
def render():
 durations=[];audios=[];clips=[];proof=[]
 for i,s in enumerate(SCENES):
  a=WORK/f'voice-{i}.mp3';asyncio.run(speech(s['voice'],a))
  dur=math.ceil(max([4.8,4.3,5.2,4.8][i],duration(a)+.35)*FPS)/FPS;durations.append(dur);audios.append(a)
  path=WORK/f'scene-{i}.mp4';proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','19','-preset','veryfast','-threads','2','-an',str(path)],stdin=subprocess.PIPE)
  for f in range(round(dur*FPS)):proc.stdin.write(frame(i,f/FPS,dur).tobytes())
  proc.stdin.close();assert proc.wait()==0;clips.append(path)
  frame(i,min(dur-.2,3),dur).resize((324,576)).save(WORK/f'proof-{i}.jpg',quality=93)
  proof.append({'scene':i+1,'seconds':dur,'voice_text':s['voice'],'voice':VOICE});print('PASS scene',i+1,dur,flush=True)
 total=sum(durations);r=48000;n=round(total*r);mix=np.zeros((n,2),dtype=np.float32);rng=np.random.default_rng(801)
 start=0
 for i,(dur,p) in enumerate(zip(durations,audios)):
  a=raw_audio(p);a*=min(2.1,.118/(np.sqrt(np.mean(a*a))+1e-8));a*=min(1,.85/(np.max(np.abs(a))+1e-8));ix=round((start+.07)*r);nn=min(len(a),n-ix);mix[ix:ix+nn]+=a[:nn,None]*.84
  # Original non-musical cinematic transitions: brushed noise and short low impact.
  effect_n=int(.5*r);nt=np.arange(effect_n)/r;fx=rng.standard_normal(effect_n).astype(np.float32);fx=np.convolve(fx,np.ones(27)/27,'same')*np.sin(np.pi*nt/.5)**2*.075
  impact=np.sin(2*np.pi*48*nt)*np.exp(-nt*18)*.024
  j=round(start*r);m=min(effect_n,n-j);mix[j:j+m]+=(fx+impact)[:m,None]
  start+=dur
 mix=np.clip(mix,-.95,.95);wav=WORK/'mix.wav'
 with wave.open(str(wav),'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(r);f.writeframes((mix*32767).astype('<i2').tobytes())
 lst=WORK/'concat.txt';lst.write_text(''.join(f"file '{p.resolve()}'\n" for p in clips))
 video=OUT/'ChatBox-Pro-Cinematic-Concept-V2.mp4';run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-i',wav,'-c:v','copy','-c:a','aac','-b:a','128k','-t',f'{total:.3f}','-movflags','+faststart','-metadata','comment=AI-generated cinematic concept art, original motion graphics, Microsoft Madhur narration; no product screenshot or screen recording',video)
 frame(0,3,durations[0]).resize((1080,1920),Image.Resampling.LANCZOS).save(OUT/'ChatBox-Pro-Cinematic-Cover-V2.jpg',quality=95)
 sheet=Image.new('RGB',(1296,576))
 for i in range(4):sheet.paste(Image.open(WORK/f'proof-{i}.jpg'),(i*324,0))
 sheet.save(OUT/'ChatBox-Pro-Cinematic-Scene-Review-V2.jpg',quality=92)
 run('ffmpeg','-v','error','-i',video,'-f','null','-')
 j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]));v=next(s for s in j['streams'] if s['codec_type']=='video');a=next(s for s in j['streams'] if s['codec_type']=='audio')
 assert (v['width'],v['height'])==(1080,1920) and a['codec_name']=='aac' and float(j['format']['duration'])>16
 assert np.sqrt(np.mean(mix*mix))>.012
 (OUT/'concept-qa.json').write_text(json.dumps({'duration':float(j['format']['duration']),'voice':VOICE,'product':'ChatBox Pro','real_logo_sha256':BRAND_HASH,'logo_placement':'header every frame and full wordmark plus real mark on closing CTA','visuals':'generated 3D concept illustration and animated graphics, no product screenshots or screen recording','ai_disclosure':True,'scenes':proof,'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'audio_rms':float(np.sqrt(np.mean(mix*mix)))},ensure_ascii=False,indent=2))
 (OUT/'caption.txt').write_text('Customer aapka. Order kisi aur ka?\nLate replies can cost an opportunity. Explore ChatBox Pro — WhatsApp CRM, team inbox and reply automation options.\nComment GETXTRA for the actual demo.\nAI-generated concept visuals and narration. No product UI footage. Use official platform AI disclosure as applicable.\n#ChatBoxPro #WhatsAppCRM #GetXTRA\n',encoding='utf8')
 print('PASS cinematic V2:',total,'seconds; actual logo header + CTA; 1080x1920; voiced; no UI footage',flush=True)
if __name__=='__main__':render()
