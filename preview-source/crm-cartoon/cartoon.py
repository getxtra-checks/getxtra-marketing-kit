from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
import math,json,hashlib,subprocess,bisect,wave,sys,random
import numpy as np
P=Path(__file__).parent;O=P/'out';O.mkdir(exist_ok=True)
W,H,FPS=1080,1920,30
T=json.loads((P/'audio/timeline.json').read_text());TOTAL=sum(s['frames'] for s in T);DURATION=TOTAL/FPS
assert 15<=DURATION<=25,DURATION
LOGO=Image.open(P/'logo.png').convert('RGBA')
assert hashlib.sha256((P/'logo.png').read_bytes()).hexdigest()=='0fcfd14bd9be551f5694f0f20c6c1f4cdaf04307bfc7e67bc3ec8c729df7833d'
LOGO.thumbnail((252,82),Image.Resampling.LANCZOS)
FONT=P/'fonts'/'dm-sans'
def font(n,b=True):return ImageFont.truetype(str(FONT/('DMSans_700Bold.ttf' if b else 'DMSans_400Regular.ttf')),max(8,int(n)))
def fit(d,s,n,w,b=True):
 while d.textlength(s,font=font(n,b))>w and n>20:n-=1
 return font(n,b)
def tx(d,x,y,s,n=40,c='#15223b',b=True,anchor='mm',limit=960):
 d.text((int(x),int(y)),s,fill=c,font=fit(d,s,n,limit,b),anchor=anchor)
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def rev(t,a=.0,d=.45):return ease((t-a)/d)
def mix(a,b,t):return a+(b-a)*t
def rr(d,coords,r,fill,outline=None,width=2):d.rounded_rectangle(tuple(map(int,coords)),radius=int(r),fill=fill,outline=outline,width=width)
def line(d,pts,c,w=4):d.line([(int(x),int(y)) for x,y in pts],fill=c,width=int(w),joint='curve')
def el(d,b,c,ol=None,w=2):d.ellipse(tuple(map(int,b)),fill=c,outline=ol,width=w)
def shadow(d,x,y,w,h):el(d,(x-w/2,y-h/2,x+w/2,y+h/2),'#b8bec9')
def grad(c1,c2):
 a=np.array(c1,float);b=np.array(c2,float);t=np.linspace(0,1,H,dtype=float)[:,None];x=a+(b-a)*t
 return Image.fromarray(np.uint8(np.repeat(x[:,None,:],W,axis=1)),'RGB')
DARK=grad((17,23,52),(34,29,80));LIGHT=grad((245,247,255),(232,237,250));CTA=grad((33,37,90),(12,24,51))
INK='#202e48';PURPLE='#4f46e5';CYAN='#06b6d4';YELLOW='#ffd275';SKIN='#df9b70';HAIR='#25283c';OUTLINE='#29344b'
# 2× antialiased articulated character, original clean editorial cartoon.
def person(scale=1,pose='worried',phase=0,blink=False,speak=False,gender='male'):
 z=2;ww,hh=520,720;im=Image.new('RGBA',(ww*z,hh*z),(0,0,0,0));d=ImageDraw.Draw(im)
 def S(box):return tuple(int(q*z) for q in box)
 def R(b,r,f,o=OUTLINE,w=3):d.rounded_rectangle(S(b),radius=int(r*z),fill=f,outline=o,width=int(w*z))
 def E(b,f,o=None,w=2):d.ellipse(S(b),fill=f,outline=o,width=w*z)
 def L(ps,c,w):d.line([(int(x*z),int(y*z)) for x,y in ps],fill=c,width=int(w*z),joint='curve')
 def Poly(ps,c,o=None,w=3):d.polygon([(int(x*z),int(y*z)) for x,y in ps],fill=c);L(ps+[ps[0]],o,w) if o else None
 # legs and trousers with folds
 R((157,475,245,666),35,'#344260');R((267,475,355,666),35,'#344260')
 R((142,644,250,696),23,'#202b43');R((267,644,378,696),23,'#202b43')
 L([(178,683),(225,683)],'#dfebfb',3);L([(293,683),(349,683)],'#dfebfb',3)
 # torso and collar, sleeves, arms
 shirt='#5455bd' if gender=='male' else '#128b9c'
 R((128,234,392,507),71,shirt);Poly([(213,235),(255,281),(299,235),(315,265),(268,323),(258,292),(240,322),(192,268)],'#e6eefc',OUTLINE,2)
 # neck 
 R((226,194,294,255),28,SKIN);E((228,208,292,235),'#ba784f')
 # left arm always visible; dynamic hand pose
 if pose=='worried': left=[(150,273),(120,381),(181,411)];right=[(371,275),(417,346),(368,195)]
 elif pose=='point':left=[(150,273),(106,385),(178,408)];right=[(371,275),(417,328),(485,258+6*math.sin(phase*5))]
 elif pose=='typing':left=[(150,273),(126,355),(220,414)];right=[(371,275),(401,351),(302,415)]
 else:left=[(150,273),(122,355),(198,415)];right=[(371,275),(412,339),(460,288)]
 for ps in (left,right):
  L(ps,OUTLINE,31);L(ps,shirt,24);hx,hy=ps[-1];E((hx-20,hy-18,hx+20,hy+18),SKIN,OUTLINE,3)
 if pose=='point':L([(right[-1][0]+12,right[-1][1]-9),(right[-1][0]+36,right[-1][1]-26)],OUTLINE,11);L([(right[-1][0]+12,right[-1][1]-9),(right[-1][0]+36,right[-1][1]-26)],SKIN,7)
 # ears, face and hair 
 E((149,79,193,159),SKIN,OUTLINE,3);E((327,79,371,159),SKIN,OUTLINE,3)
 R((173,38,349,218),75,SKIN);E((202,135,224,150),'#d98568');E((298,135,320,150),'#d98568')
 if gender=='male':
  Poly([(170,96),(159,71),(163,40),(183,19),(222,12),(249,5),(290,13),(322,14),(346,36),(358,63),(348,83),(331,65),(319,54),(286,75),(238,61),(211,75),(185,82)],HAIR,OUTLINE,3)
  L([(185,38),(225,26),(253,30)],'#3f4559',4)
 else:
  Poly([(167,93),(158,57),(182,21),(227,7),(287,9),(332,29),(358,68),(361,169),(341,191),(332,116),(331,72),(303,51),(254,69),(208,58),(187,88),(186,164),(167,188)],HAIR,OUTLINE,3)
 # eyebrows: worried raised inner ends, confident curved readable
 if pose=='worried':
  L([(198,92),(218,82),(235,86)],HAIR,5);L([(287,86),(305,82),(323,92)],HAIR,5)
 else:
  L([(198,90),(217,86),(236,90)],HAIR,5);L([(285,90),(306,86),(324,91)],HAIR,5)
 if blink:
  L([(198,112),(235,112)],HAIR,4);L([(287,112),(323,112)],HAIR,4)
 else:
  E((196,98,237,131),'#fffdf8',OUTLINE,2);E((285,98,326,131),'#fffdf8',OUTLINE,2)
  gaze=4 if pose=='point' else -3 if pose=='worried' else 1
  E((212+gaze,103,227+gaze,127),HAIR);E((300+gaze,103,315+gaze,127),HAIR)
  E((215+gaze,104,219+gaze,109),'white');E((303+gaze,104,307+gaze,109),'white')
 L([(260,121),(253,142),(265,144)],'#af634f',3)
 if speak:E((241,160,281,182+int(5*math.sin(phase*18))), '#743f4b',OUTLINE,2);E((248,163,275,169),'#fff8ed')
 elif pose=='worried':L([(239,175),(253,169),(268,169),(281,175)],'#854844',4)
 else:d.arc(S((239,144,283,183)),10,170,fill='#854844',width=4*z)
 # Clothing accent chest badge and folds.
 R((282,325,335,357),10,'#383b9d',None,0);L([(294,340),(305,346),(322,334)],'#d8deff',3)
 L([(175,471),(195,484)],'#383b9d',4);L([(348,469),(326,483)],'#383b9d',4)
 return im.resize((int(ww*scale),int(hh*scale)),Image.Resampling.LANCZOS)
def phone(d,x,y,w=176,h=294,buzz=0):
 rr(d,(x+5,y+8,x+w+5,y+h+8),24,'#a9b2c8');rr(d,(x,y,x+w,y+h),24,'#26334e','#14223f',4)
 rr(d,(x+12,y+14,x+w-12,y+h-14),16,'#f7f9ff');rr(d,(x+w*.32,y+21,x+w*.68,y+31),5,'#283650')
 el(d,(x+w*.31,y+65,x+w*.69,y+65+w*.38),'#d8dcff');tx(d,x+w*.5,y+210,'Incoming lead',22,'#26334f',True,limit=w-20)
 rr(d,(x+w*.13,y+h-58,x+w*.87,y+h-29),11,PURPLE);tx(d,x+w*.5,y+h-43,'NEW',16,'white')
 if buzz:
  for i in range(3):
   d.arc((x-23-i*15,y+52-i*13,x+w+23+i*15,y+h-50+i*13),197,245,fill=CYAN,width=4)
   d.arc((x-23-i*15,y+52-i*13,x+w+23+i*15,y+h-50+i*13),-65,-17,fill=CYAN,width=4)
def laptop(d,x,y,w=440,h=250,stage=0):
 rr(d,(x+8,y+13,x+w+8,y+h+13),25,'#8994b0');rr(d,(x,y,x+w,y+h),22,'#27334f','#121d35',4)
 rr(d,(x+14,y+14,x+w-14,y+h-15),13,'#edf2fe')
 for i in range(3):
  q=x+28+i*((w-50)/3)
  rr(d,(q,y+46,q+(w-76)/3,y+h-36),11,'#d6defb')
  for j in range(2):
   yy=y+71+j*51
   rr(d,(q+7,yy,q+(w-76)/3-7,yy+36),7,'#f9fbff')
   line(d,[(q+16,yy+11),(q+(w-76)/3-20,yy+11)],'#8896c4',3)
  if i==stage:rr(d,(q+6,y+70,q+(w-76)/3-6,y+112),7,'#bec9fb',PURPLE,3)
 tx(d,x+w/2,y+28,'ILLUSTRATIVE LEAD BOARD',15,'#3e4870')
 d.polygon([(int(x-32),int(y+h)),(int(x+w+32),int(y+h)),(int(x+w+70),int(y+h+26)),(int(x-70),int(y+h+26))],fill='#7682a1',outline=OUTLINE,width=3)
def plant(d,x,y,s=1):
 for dx,dy in [(-32,-100),(-65,-70),(33,-110),(65,-76),(2,-140)]:
  line(d,[(x,y),(x+dx*s,y+dy*s)],'#397d75',int(5*s));el(d,(x+(dx-22)*s,y+(dy-20)*s,x+(dx+24)*s,y+(dy+16)*s),'#53a99a')
 rr(d,(x-41*s,y,x+41*s,y+76*s),12*s,'#d99256','#a65d34',3)
def office(im,scene,t):
 d=ImageDraw.Draw(im)
 # Wide cel-shaded office backdrop with intentional decorative detail.
 rr(d,(70,270,1008,1320),44,'#eff2fa','#cbd5eb',3)
 # window + silhouette, calendar, shelf
 rr(d,(100,350,380,650),26,'#b7d5f4','#8fa9cf',4)
 for x in (220,325):line(d,[(x,355),(x,645)],'#ecf4ff',6)
 line(d,[(104,505),(375,505)],'#ecf4ff',6)
 for i,h in enumerate((100,150,82,192,117)):
  x=118+i*45;rr(d,(x,646-h,x+32,646),3,'#91add4')
 rr(d,(690,349,976,384),9,'#7a83a0')
 for i,(cl,h) in enumerate([('#7769ce',70),('#ffca82',88),('#2a91a3',66),('#b5a8e0',95)]):
  x=705+i*49;rr(d,(x,349-h,x+39,349),5,cl,'#53617e',2);line(d,[(x+8,349-h+14),(x+32,349-h+14)],'#f4f6ff',2)
 el(d,(475,345,608,478),'#ffffff','#aebbd6',5);line(d,[(541,412),(541+29*math.sin(t*3),412-29*math.cos(t*3))],'#4f46e5',4);line(d,[(541,412),(568,430)],'#354663',5);el(d,(535,406,547,418),'#354663')
 # desk floor
 rr(d,(75,1095,1005,1268),25,'#c9a886','#a67e59',4)
 rr(d,(100,1260,160,1390),13,'#a8805d','#8f6b4e',3);rr(d,(920,1260,976,1390),13,'#a8805d','#8f6b4e',3)
 plant(d,923,979,.8)
def header(im,light=False):
 d=ImageDraw.Draw(im);rr(d,(46,68,344,157),18,'#111931');im.paste(LOGO,(195-LOGO.width//2,112-LOGO.height//2),LOGO)
 rr(d,(770,88,1034,139),19,'#edf1ff' if light else '#24305a');tx(d,902,113,'AI-GENERATED',22,'#334569' if light else '#d7e3ff')
def cap(d,s,t):
 text={'ring':'Lead aayi, phone baja. Follow-up kahan hai?','mess':'Bikhre records dhoondhte waqt nikal jata hai.','solution':'CRM Nexus Pro: lead, deal aur follow-up dekho.','cta':'Asli demo chahiye? GETXTRA comment karo.'}[s['scene']]
 rr(d,(62,1640,1018,1746),22,'#182844');tx(d,540,1692,text,37,'#fbfdff',True,limit=904)
def draw_scene(s,t,g):
 scene=s['scene'];im=(LIGHT if scene in ('ring','solution') else DARK if scene=='mess' else CTA).copy();d=ImageDraw.Draw(im)
 if scene=='ring':
  office(im,scene,t)
  d=ImageDraw.Draw(im);tx(d,540,230,'LEAD AAYI!',90,'#342fac');tx(d,540,1420,'FOLLOW-UP KAHAN HAI?',63,'#1c2d50',True,limit=960)
  # Worker acts: reaches for the ringing phone, eyes glance, blinking, worried expression.
  a=person(1.02,'worried',t,blink=int((t+.3)*1.8)%9==0,speak=int(t*6)%3==0)
  im.paste(a,(340+int(8*math.sin(t*3)),470),a)
  d=ImageDraw.Draw(im);laptop(d,112,888,410,225,0)
  px=780+int(7*math.sin(t*28))*int(t<2.8);phone(d,px,692,150,244,buzz=True)
  z=rev(t,.12,.4);d.polygon([(int(778+25*(1-z)),655),(965,655),(965,704),(842,704),(822,728),(822,704),(778,704)],fill='#ffd275',outline='#a87828',width=3);tx(d,871,680,'PING!',32,'#603818')
  # Clean action lines and missed follow-up clock, not a fake performance claim.
  for j in range(3):
   y=1042+j*27;line(d,[(782,y),(833+8*j,y)],'#8455d5',4)
 elif scene=='mess':
  # Split-comic desk view: tilted search slips zoom and scatter, no repeated card-stack template.
  tx(d,540,245,'PHIR SE SEARCH?',81,'#f2f3ff');tx(d,540,335,'TIME IS TICKING',45,'#9ce4f6')
  rr(d,(82,410,998,1350),46,'#293050','#576b9a',4)
  # animated floating record slips behind hero.
  for i,label in enumerate(['LEAD NOTE','CALL BACK','DEAL RECORD','MEETING','FOLLOW-UP']):
   x=120+(i%2)*595+27*math.sin(t*1.9+i);y=485+i*147+15*math.sin(t*2+i)
   card=Image.new('RGBA',(265,150));q=ImageDraw.Draw(card);rr(q,(4,4,261,146),14,['#e7edff','#ffe3a3','#f0d9ff','#bbf0ec','#fce1c9'][i], '#53638e',3);tx(q,132,42,label,23,'#26344e',True,limit=245)
   for j in range(3):line(q,[(23,77+j*13),(218-13*j,77+j*13)],'#8190b6',3)
   ang=((-1)**i)*(10+6*math.sin(t*1.7+i));rot=card.rotate(ang,resample=Image.Resampling.BICUBIC,expand=True);im.paste(rot,(int(x),int(y)),rot)
  a=person(1.1,'worried',t,blink=int(t*1.7)%8==0,speak=int(t*6)%3==0);im.paste(a,(236,548),a)
  d=ImageDraw.Draw(im);rr(d,(174,1230,907,1310),20,'#ffd275');tx(d,540,1271,'Bikhre records = extra time',40,'#302940',limit=680)
 elif scene=='solution':
  # Clean split-screen cartoon scene, actual CRM topic title not fake software screenshot.
  tx(d,540,230,'CRM NEXUS PRO',76,'#342fac')
  tx(d,540,326,'Lead. Deal. Follow-up.',48,'#435685')
  rr(d,(70,390,1010,1420),44,'#e6ecff','#b7c6ee',3)
  # Expanding conceptual lead board with animated path and labels
  for i,(title,cl) in enumerate([('LEAD',PURPLE),('DEAL','#2786c8'),('FOLLOW-UP','#11969b')]):
   x=106+i*309;y=462
   rr(d,(x,y,x+278,y+391),24,'#fafcff','#b2c1ed',3)
   rr(d,(x+10,y+10,x+268,y+68),15,cl);tx(d,x+139,y+39,title,33,'white')
   for j in range(2):
    a=rev(t,.12+i*.30+j*.18,.5);yy=y+108+j*108+32*(1-a)
    rr(d,(x+23,yy,x+255,yy+83),14,'#e9edff','#cad4f6',2)
    tx(d,x+139,yy+40,['Review record','Next action'][j],23,'#465782',True)
   if i<2:
    q=rev(t,.8+i*.3,.5);xx=x+282+18*q
    line(d,[(x+280,y+220),(xx,y+220)],cl,5);line(d,[(xx-9,y+210),(xx,y+220),(xx-9,y+230)],cl,4)
  # Salesperson gestures confidently; colleague appears as cartoon co-worker.
  c=person(.78,'point',t,blink=int(t*2)%7==0,speak=int(t*6)%3==0);im.paste(c,(88,846),c)
  p2=person(.70,'happy',t+.4,blink=int(t*1.7)%8==0,gender='female');im.paste(p2,(640,910),p2)
  d=ImageDraw.Draw(im);rr(d,(384,1050,696,1160),24,'#ffffff','#b3c4ed',3);tx(d,540,1084,'Review available',30,'#435585');tx(d,540,1126,'CRM workspaces',30,'#4f46e5')
  tx(d,540,1485,'ILLUSTRATIVE WORKFLOW',23,'#617096')
 else:
  # Hero end frame: confident worker at side, deep purple motion rays and genuine logo, one strong CTA.
  for k in range(11):
   a=k*2*math.pi/11+.08*math.sin(t);d.line((540,935,540+1800*math.cos(a),935+1800*math.sin(a)),fill='#2c3774',width=5)
  tx(d,540,254,'REAL DEMO?',93,'#f5f7ff')
  tx(d,540,348,'DEKHNA HAI?',56,'#b2c7ff')
  rr(d,(170,465,910,639),33,'#10182d','#6579c7',3)
  lg=Image.open(P/'logo.png').convert('RGBA');lg.thumbnail((530,135),Image.Resampling.LANCZOS);im.paste(lg,(540-lg.width//2,552-lg.height//2),lg)
  a=person(.96,'point',t,blink=int(t*2)%8==0,speak=int(t*5)%3==0);im.paste(a,(69,700),a)
  d=ImageDraw.Draw(im);b=rev(t,.7,.55);xx=465+55*(1-b)
  rr(d,(xx,850,998,1060),27,'#edf2ff','#9aaeea',3)
  tx(d,(xx+998)/2,901,'COMMENT BELOW',30,'#465685')
  typed='GETXTRA'[:max(0,min(7,int((t-.8)*8)))]
  rr(d,(xx+23,930,975,1021),18,'#4f46e5');tx(d,(xx+998)/2,976,typed,57,'white')
  tx(d,540,1487,'Explore the genuine demo first.',31,'#b9c6f2')
 header(im,scene in ('ring','solution'));d=ImageDraw.Draw(im);cap(d,s,t)
 return im
def render(t):
 i=max(0,bisect.bisect_right([s['start'] for s in T],t)-1);s=T[i];local=t-s['start'];im=draw_scene(s,local,t)
 if i and local<.18:
  p=T[i-1];prior=draw_scene(p,p['duration']-.04,p['start']+p['duration']-.04);im=Image.blend(prior,im,ease(local/.18))
 return im
if '--test' in sys.argv:
 for i,s in enumerate(T):render(s['start']+s['duration']*.52).save(O/f'cartoon-scene-{i+1}.jpg',quality=96,subsampling=0)
 sys.exit(0)
with wave.open(str(P/'audio/narration.wav'),'rb') as w:sr=w.getframerate();audio=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
fx=np.zeros_like(audio);rng=np.random.default_rng(428)
def add(t,y):
 j=int(t*sr);n=min(len(y),len(fx)-j)
 if n>0:fx[j:j+n]+=y[:n]
# Original nonmusical foley: phone ping/noise tap, scene whoosh, record pop and CTA hit. No music.
for s in T:
 n=int(.22*sr);x=np.arange(n)/sr;noise=np.convolve(rng.normal(0,1,n),np.ones(11)/11,mode='same');add(s['start'],.052*noise*np.sin(np.pi*x/.22)**2)
 for delay in (.46,1.45,2.15):
  if delay>s['duration']-.2:continue
  n=int(.10*sr);x=np.arange(n)/sr;add(s['start']+delay,.029*np.sin(2*np.pi*(950*x-1500*x*x))*np.exp(-x*44)*(1-np.exp(-x*300)))
n=int(.21*sr);x=np.arange(n)/sr;add(T[-1]['start']+1.04,.072*np.sin(2*np.pi*(180*x-100*x*x))*np.exp(-x*24)*(1-np.exp(-x*250)))
mix=audio+fx;peak=float(np.max(np.abs(mix)));corr=float(np.corrcoef(audio,mix)[0,1]);assert peak<.99 and corr>.98
with wave.open(str(O/'mix.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((mix*32767).astype('<i2').tobytes())
f=O/'CRM-Nexus-Pro-Cartoon-Reel.mp4'
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate','30','-i','pipe:0','-i',str(O/'mix.wav'),'-c:v','libx264','-threads','4','-preset','veryfast','-crf','19','-maxrate','2600k','-bufsize','5200k','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart','-shortest',str(f)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(TOTAL):
 p.stdin.write(render(i/FPS).convert('RGB').tobytes())
 if i%150==0:print('FRAME',i,'/',TOTAL,flush=True)
p.stdin.close();assert p.wait()==0
render(1.5).save(O/'CRM-Nexus-Pro-Cartoon-Cover.jpg',quality=96,subsampling=0)
subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(f),'-f','null','-'],check=True)
j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]));v=next(x for x in j['streams'] if x['codec_type']=='video');a=next(x for x in j['streams'] if x['codec_type']=='audio');assert (v['width'],v['height'],v['r_frame_rate'])==(1080,1920,'30/1') and a['codec_name']=='aac' and 15<=float(j['format']['duration'])<=25
q=json.loads((P/'voice/narrator-timing.json').read_text());assert q['ratio']>.97 and q['voice']=='hi-IN-MadhurNeural'
proof={'product':'CRM Nexus Pro','style':'Original editorial 2D animated cartoon story; not actual software UI','duration':DURATION,'scenes':len(T),'video':'1080x1920@30','voice':q['voice'],'word_match':q['ratio'],'voice_pcm_correlation':corr,'peak':peak,'original_nonmusical_sfx':['whoosh','pop','cta-hit'],'actual_brand_logo_sha256':hashlib.sha256((P/'logo.png').read_bytes()).hexdigest(),'ai_label':True,'strict_decode':True,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'no_social_post':True}
(O/'qa.json').write_text(json.dumps(proof,indent=2));print('CARTOON PASS',proof,flush=True)
