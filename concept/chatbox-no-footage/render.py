"""Original visual concept only. No product screenshot, screen recording or stock footage."""
import asyncio, hashlib, json, math, os, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edge_tts
W,H,FPS=720,1280,30
OUT=Path(os.environ.get('PACK_OUTPUT','output'));OUT.mkdir(parents=True,exist_ok=True)
WORK=Path(os.environ.get('RUNNER_TEMP','/tmp'))/'chatbox-concept';WORK.mkdir(exist_ok=True)
VOICE='hi-IN-MadhurNeural'
DARK=(7,18,24);DEEP=(11,35,35);MINT=(81,237,183);GOLD=(255,184,79);WHITE=(248,251,246);RED=(255,112,111);MUTE=(141,177,174)
LINES=[
('Customer aapka.','Order kisi aur ka?','कस्टमर आपका था। ऑर्डर किसी और को मिल गया? क्यों? क्योंकि आपका जवाब देर से गया।'),
('Late reply.','Missed chance.','बार बार वही सवाल, अलग अलग चैट, और टीम का समय बर्बाद।'),
('One inbox.','One team.','चैटबॉक्स प्रो में इनबॉक्स, रिप्लाई ऑटोमेशन और टीम मैनेजमेंट के विकल्प एक जगह।'),
('ChatBox Pro','BY GETXTRA','चैटबॉक्स प्रो, बाय गेट एक्स्ट्रा। डेमो के लिए कमेंट करें गेट एक्स्ट्रा।')
]
def run(*cmd):
 r=subprocess.run([str(x) for x in cmd],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 if r.returncode:raise RuntimeError(r.stderr.decode('utf8','replace')[-1200:])
def duration(p):return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))
def font(size,bold=True):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def fit(d,s,width,size,b=True):
 while d.textlength(s,font=font(size,b))>width and size>14:size-=1
 return font(size,b)
def rr(d,b,r,fill,outline=None,width=1):
 d.rounded_rectangle(tuple(int(x) for x in b),r,fill=fill,outline=outline,width=width)
def lerp(a,b,t):return a+(b-a)*t
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def smooth(t,a,b):return ease((t-a)/(b-a))
def blend(c,d,t):return tuple(int(lerp(x,y,t)) for x,y in zip(c,d))
def title(d,text,y,color=WHITE,size=66):
 d.text((54,y),text,font=fit(d,text,W-108,size),fill=color)
def center(d,xy,s,size,color=WHITE):
 d.text(xy,s,font=font(size),fill=color,anchor='mm')
def bg(scene):
 yy,xx=np.mgrid[:H,:W];a=np.array(DARK,dtype=float);b=np.array(MINT if scene>=2 else GOLD,dtype=float)
 glow=np.exp(-(((xx-W*.84)/(W*.65))**2+((yy-H*.56)/(H*.5))**2))
 left=np.exp(-(((xx-W*.08)/(W*.63))**2+((yy-H*.89)/(H*.59))**2))
 im=np.stack([a[k]+b[k]*.15*glow+np.array(DEEP)[k]*.30*left for k in range(3)],axis=-1)
 rng=np.random.default_rng(909+scene);im+=rng.normal(0,.6,(H,W,1))
 img=Image.fromarray(np.clip(im,0,255).astype('uint8'),'RGB');d=ImageDraw.Draw(img)
 for x in range(0,W,80):d.line((x,350,x,H-150), fill=(19,42,43),width=1)
 for y in range(350,H-150,80):d.line((0,y,W,y),fill=(19,42,43),width=1)
 d.rounded_rectangle((24,24,W-25,H-25),radius=32,outline=(39,86,81),width=2)
 return img
BASE=[bg(i) for i in range(4)]
def glow_ring(im,x,y,r,color,strength=1):
 over=Image.new('RGBA',(W,H));d=ImageDraw.Draw(over)
 d.ellipse((x-r,y-r,x+r,y+r),outline=tuple(color)+(int(130*strength),),width=12)
 over=over.filter(ImageFilter.GaussianBlur(11));im.paste(over,(0,0),over)
 d=ImageDraw.Draw(im);d.ellipse((x-r,y-r,x+r,y+r),outline=tuple(color),width=3)
def bubble(d,x,y,w,h,col,label=None):
 rr(d,(x,y,x+w,y+h),22,(13,31,36),col,3)
 d.polygon([(x+33,y+h-2),(x+20,y+h+18),(x+52,y+h-1)],fill=(13,31,36))
 d.line((x+20,y+h+18,x+52,y+h-1),fill=col,width=3)
 if label:center(d,(x+w/2,y+h/2),label,22,col)
 else:
  for i in range(3):d.ellipse((x+w*.32+i*22,y+h*.5-4,x+w*.32+i*22+8,y+h*.5+4),fill=col)
def shop(d,x,y,w,h,col,label):
 rr(d,(x,y,x+w,y+h),24,(10,27,32),col,2)
 # Stylised storefront: original geometric object, not an app screenshot.
 rr(d,(x+20,y+26,x+w-20,y+66),8,col)
 for i in range(5):
  q=x+20+i*(w-40)/5
  d.rectangle((q,y+27,q+(w-40)/10,y+65),fill=blend(col,WHITE,.24))
 rr(d,(x+42,y+84,x+w*.54,y+h-51),8,(18,53,50),col,2)
 rr(d,(x+w*.59,y+84,x+w-37,y+h-51),6,(20,45,44),col,2)
 center(d,(x+w*.5,y+h-25),label,18,col)
def arrow(d,a,b,col,width=4):
 d.line((a,b),fill=col,width=width);ang=math.atan2(b[1]-a[1],b[0]-a[0]);l=14
 d.polygon([b,(b[0]-l*math.cos(ang-.5),b[1]-l*math.sin(ang-.5)),(b[0]-l*math.cos(ang+.5),b[1]-l*math.sin(ang+.5))],fill=col)
def stamp(d,i,t):
 rr(d,(54,55,300,113),14,(15,48,45),(74,142,121),1)
 d.text((72,68),'CHATBOX PRO',font=font(26),fill=WHITE);d.text((72,95),'BY GETXTRA',font=font(13),fill=GOLD)
 rr(d,(410,55,666,113),14,(16,35,39),(99,153,142),1)
 rr(d,(424,67,460,102),8,GOLD);center(d,(442,84),'AI',17,DARK)
 d.text((471,66),'AI-ASSISTED',font=font(20),fill=WHITE)
 d.text((471,90),'CONCEPT ANIMATION',font=font(12),fill=MUTE)
 d.line((54,1194,666,1194),fill=(47,100,93),width=2)
 d.text((54,1210),'ILLUSTRATIVE CONCEPT • NO PRODUCT UI FOOTAGE',font=fit(d,'ILLUSTRATIVE CONCEPT • NO PRODUCT UI FOOTAGE',610,17,False),fill=MUTE)
 for k in range(4):rr(d,(54+k*154,139,54+k*154+145,144),2,MINT if k<=i else (34,72,69))
def frame(scene,t,dur):
 im=BASE[scene].copy();d=ImageDraw.Draw(im);stamp(d,scene,t)
 # Dramatic title entrance with safe margins.
 slide=int(28*(1-smooth(t,0,.5)));a,b,_=LINES[scene]
 title(d,a,210+slide,WHITE,68 if scene!=3 else 79)
 title(d,b,297+slide,GOLD if scene in (0,1,3) else MINT,68 if scene!=3 else 57)
 if scene==0:
  d.text((58,386),'A reply can change the next sale.',font=fit(d,'A reply can change the next sale.',600,30,False),fill=MUTE)
  x,y=360,565;glow_ring(im,x,y,62,GOLD,.65);d=ImageDraw.Draw(im)
  # A customer icon, message and two distinct store icons.
  d.ellipse((x-24,y-33,x+24,y+15),fill=GOLD);d.rounded_rectangle((x-39,y+15,x+39,y+50),radius=18,fill=GOLD)
  bubble(d,263,438,194,83,MINT,'ENQUIRY')
  left=(60,777,248,238);right=(412,777,248,238)
  shop(d,*left,MUTE,'YOUR SHOP');shop(d,*right,GOLD,'OTHER SHOP')
  d.line((360,633,200,775),fill=(83,119,114),width=4);d.line((360,633,535,775),fill=GOLD,width=5)
  s=smooth(t,.8,3.7);px=lerp(360,535,s);py=lerp(633,775,s)
  glow_ring(im,int(px),int(py),31,GOLD,.9);d=ImageDraw.Draw(im);d.ellipse((px-25,py-25,px+25,py+25),fill=GOLD);center(d,(px,py),'₹',28,DARK)
  if t>2.3:
   rr(d,(80,1050,304,1115),16,(45,23,27),RED,2);center(d,(192,1082),'REPLY LATE',23,RED)
   rr(d,(417,1050,652,1115),16,(20,46,39),GOLD,2);center(d,(535,1082),'ORDER LOST?',22,GOLD)
 elif scene==1:
  d.text((58,389),'Scattered conversations. More waiting.',font=fit(d,'Scattered conversations. More waiting.',610,28,False),fill=MUTE)
  cx,cy=360,735;r=178
  glow_ring(im,cx,cy,r,RED,.55);d=ImageDraw.Draw(im)
  d.ellipse((cx-r+18,cy-r+18,cx+r-18,cy+r-18),fill=(11,29,36),outline=(68,107,103),width=3)
  for j in range(12):
   a0=j*math.pi/6
   x1=cx+math.cos(a0)*(r-35);y1=cy+math.sin(a0)*(r-35);x2=cx+math.cos(a0)*(r-47);y2=cy+math.sin(a0)*(r-47)
   d.line((x1,y1,x2,y2),fill=MUTE,width=3)
  a0=math.pi*1.5+t*2.2
  d.line((cx,cy,cx+math.cos(a0)*115,cy+math.sin(a0)*115),fill=RED,width=7)
  d.line((cx,cy,cx-44,cy-54),fill=WHITE,width=5);d.ellipse((cx-9,cy-9,cx+9,cy+9),fill=GOLD)
  for j,(x,y,lab) in enumerate([(54,477,'Price?'),(479,514,'Hello?'),(54,946,'Any reply?')]):
   off=int(13*math.sin(t*2+j));bubble(d,x,y+off,185,83,RED if j==2 else MUTE,lab)
  center(d,(360,1100),'EVERY MINUTE MATTERS',31,GOLD)
 elif scene==2:
  d.text((58,386),'Organise the conversation.',font=fit(d,'Organise the conversation.',610,30,False),fill=MUTE)
  cx,cy=360,735;rad=112
  for q in range(3):
   rradius=int(rad+q*29+8*math.sin(t*2+q));glow_ring(im,cx,cy,rradius,MINT,.30)
  d=ImageDraw.Draw(im)
  rr(d,(cx-104,cy-97,cx+104,cy+93),36,(20,73,60),MINT,4)
  bubble(d,cx-73,cy-46,145,82,WHITE)
  nodes=[(125,516,'INBOX'),(595,516,'TEAM'),(360,1025,'AUTOMATION')]
  for j,(x,y,lab) in enumerate(nodes):
   arrow(d,(x,y),(cx,cy),blend(MINT,GOLD,.25*j),4)
   d.ellipse((x-58,y-58,x+58,y+58),fill=(17,42,40),outline=GOLD if j==2 else MINT,width=3)
   if j==0:bubble(d,x-30,y-22,60,44,MINT)
   elif j==1:
    for off in [-22,22]:
     d.ellipse((x+off-12,y-20,x+off+12,y+4),fill=MINT);rr(d,(x+off-22,y+5,x+off+22,y+31),8,MINT)
   else:
    d.ellipse((x-26,y-26,x+26,y+26),outline=GOLD,width=6);d.line((x,y-18,x,y+18),fill=GOLD,width=4);d.line((x-18,y,x+18,y),fill=GOLD,width=4)
   yy=y-79 if j<2 else y+83;center(d,(x,yy),lab,20,WHITE)
   u=(t*.7+j*.33)%1;px=lerp(x,cx,u);py=lerp(y,cy,u);d.ellipse((px-7,py-7,px+7,py+7),fill=GOLD)
  d.text((58,1140),'Feature concept • explore actual demo separately',font=fit(d,'Feature concept • explore actual demo separately',600,23,False),fill=MUTE)
 else:
  cx,cy=360,633
  glow_ring(im,cx,cy,148,MINT,.9)
  d=ImageDraw.Draw(im);rr(d,(cx-123,cy-113,cx+123,cy+113),48,(17,72,57),MINT,4)
  bubble(d,cx-88,cy-54,176,102,WHITE)
  center(d,(360,854),'WhatsApp CRM & Marketing',32,WHITE)
  center(d,(360,903),'SaaS Script',35,MINT)
  p=.5+.5*math.sin(t*3)
  rr(d,(60,994,660,1101),24,blend(GOLD,(255,216,145),p*.30))
  center(d,(360,1047),'COMMENT GETXTRA',34,DARK)
  center(d,(360,1140),'EXPLORE THE ACTUAL PRODUCT DEMO',21,MUTE)
 # small animated particles, unobtrusive and original
 d=ImageDraw.Draw(im)
 for k in range(7):
  x=int((91+k*83+t*(16+k*2))%W);y=int(420+(k*137)%690);col=blend(MINT,GOLD,(k%3)/3)
  d.ellipse((x-2,y-2,x+2,y+2),fill=col)
 return im
async def speech(text,path):
 for k in range(5):
  try:
   await asyncio.sleep(3 if k==0 else min(90,15*2**(k-1)))
   await edge_tts.Communicate(text,VOICE,rate='+10%',pitch='-3Hz',max_retries=1,connect_timeout=20,receive_timeout=60).save(str(path))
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
 for i,(_,__,text) in enumerate(LINES):
  a=WORK/f'voice-{i}.mp3';asyncio.run(speech(text,a));dur=math.ceil((max([4.6,3.8,4.6,4.2][i],duration(a)+.45))*FPS)/FPS;durations.append(dur);audios.append(a)
  path=WORK/f'scene-{i}.mp4';proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','20','-preset','veryfast','-threads','2','-an',str(path)],stdin=subprocess.PIPE)
  n=round(dur*FPS)
  for f in range(n):proc.stdin.write(frame(i,f/FPS,dur).tobytes())
  proc.stdin.close();assert proc.wait()==0
  clips.append(path);frame(i,min(dur-.1,2.6),dur).resize((324,576)).save(WORK/f'proof-{i}.jpg',quality=92);proof.append({'scene':i+1,'seconds':dur,'voice_text':text,'voice':VOICE})
  print('PASS scene',i+1,dur,flush=True)
 total=sum(durations);r=48000;n=round(total*r);mix=np.zeros((n,2),dtype=np.float32);rng=np.random.default_rng(590)
 # Original non-musical sound design only: brief clicks and soft swept noise. Narration remains foreground.
 start=0
 for i,(dur,p) in enumerate(zip(durations,audios)):
  a=raw_audio(p);a*=min(2.1,.104/(np.sqrt(np.mean(a*a))+1e-8));a*=min(1,.83/(np.max(np.abs(a))+1e-8));ix=round((start+.08)*r);nn=min(len(a),n-ix);mix[ix:ix+nn]+=a[:nn,None]*.82
  effect_n=int(.35*r);nt=np.arange(effect_n)/r;fx=rng.standard_normal(effect_n).astype(np.float32);fx=np.convolve(fx,np.ones(19)/19,'same')*(np.sin(np.pi*nt/.35)**2)*.04
  j=round(start*r);m=min(effect_n,n-j);mix[j:j+m]+=fx[:m,None]
  start+=dur
 mix=np.clip(mix,-.95,.95);wav=WORK/'mix.wav'
 with wave.open(str(wav),'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(r);f.writeframes((mix*32767).astype('<i2').tobytes())
 lst=WORK/'concat.txt';lst.write_text(''.join(f"file '{p.resolve()}'\n" for p in clips))
 video=OUT/'ChatBox-Pro-Concept-No-Screenshots.mp4';run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-i',wav,'-c:v','copy','-c:a','aac','-b:a','128k','-t',f'{total:.3f}','-movflags','+faststart','-metadata','comment=AI-generated Microsoft Madhur narration; original illustrative animation; no screenshot or recording',video)
 cover=frame(0,2.8,durations[0]).resize((1080,1920),Image.Resampling.LANCZOS);cover.save(OUT/'ChatBox-Pro-Concept-Cover.jpg',quality=94)
 sheet=Image.new('RGB',(1296,576))
 for i in range(4):sheet.paste(Image.open(WORK/f'proof-{i}.jpg'),(i*324,0))
 sheet.save(OUT/'ChatBox-Pro-Concept-Scene-Review.jpg',quality=92)
 run('ffmpeg','-v','error','-i',video,'-f','null','-')
 j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
 v=next(s for s in j['streams'] if s['codec_type']=='video');a=next(s for s in j['streams'] if s['codec_type']=='audio')
 assert (v['width'],v['height'])==(1080,1920) and a['codec_name']=='aac' and float(j['format']['duration'])>16
 assert np.sqrt(np.mean(mix*mix))>.012
 (OUT/'concept-qa.json').write_text(json.dumps({'duration':float(j['format']['duration']),'voice':VOICE,'product':'ChatBox Pro','visuals':'original procedural animation only; no screenshots, recordings, photos or generated UI','ai_disclosure':True,'scenes':proof,'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'audio_rms':float(np.sqrt(np.mean(mix*mix)))},ensure_ascii=False,indent=2))
 (OUT/'caption.txt').write_text('Customer aapka. Order kisi aur ka?\nOrganise customer conversations, reply automation and your team with ChatBox Pro — By GetXTRA.\nComment GETXTRA to explore the actual demo.\nAI-generated narration and original illustrative motion graphics. No product screenshots or screen recordings. Official AI disclosure recommended when posting.\n#ChatBoxPro #WhatsAppCRM #GetXTRA\n',encoding='utf8')
 print('PASS concept reel:',total,'seconds, 1080x1920, Microsoft Madhur, no footage',flush=True)
if __name__=='__main__':render()
