from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,hashlib
P=Path(__file__).parent;O=P/'out';O.mkdir(exist_ok=True)
W,H=1440,2560;S=W/1080
F=Path('/usr/share/fonts/truetype/artifacts')
fonts={'b':F/'dm-sans/DMSans_700Bold.ttf','r':F/'dm-sans/DMSans_400Regular.ttf','o':F/'oswald/Oswald_700Bold.ttf','s':F/'cormorant-garamond/CormorantGaramond_700Bold_Italic.ttf'}
logo=Image.open(P/'logo-dark.png').convert('RGBA');print('Source logo',hashlib.sha256((P/'logo-dark.png').read_bytes()).hexdigest())
def xy(b):return tuple(round(v*S) for v in b)
def sc(x):return round(x*S)
def tx(d,x,y,t,n,c,font='b',anchor='mm',lim=900):
 f=ImageFont.truetype(str(fonts[font]),sc(n))
 while d.textlength(t,font=f)>sc(lim):n-=1;f=ImageFont.truetype(str(fonts[font]),sc(n))
 d.text(xy((x,y)),t,font=f,fill=c,anchor=anchor)
def rr(d,b,r,c,o=None,w=2):d.rounded_rectangle(xy(b),sc(r),fill=c,outline=o,width=sc(w))
def line(d,p,c,w=2):d.line([xy(a) for a in p],fill=c,width=sc(w),joint='curve')
def bg(light):
 Y,X=np.mgrid[0:H,0:W].astype('float32');X/=W;Y/=H
 if light:b=np.array([246,249,240]);a=np.array([-13,5,-7]);c=np.array([7,2,-15])
 else:b=np.array([12,25,22]);a=np.array([10,60,43]);c=np.array([42,25,1])
 g=np.exp(-((X-.6)**2/.17+(Y-.49)**2/.11));h=np.exp(-((X-.13)**2/.09+(Y-.23)**2/.11))
 return Image.fromarray(np.uint8(np.clip(b+g[:,:,None]*a+h[:,:,None]*c,0,255)),'RGB').convert('RGBA')
def design(fb):
 im=bg(fb);d=ImageDraw.Draw(im)
 linec='#DCE5D6' if fb else '#284B3E'
 for y in range(340,1600,88):line(d,[(72,y),(1008,y)],linec,1)
 line(d,[(125,330),(125,1560)],'#D7B38C' if fb else '#8D6B36',2)
 rr(d,(105,438,510,555),22,'#0E2C23','#9D8250',2);logo2=logo.resize((sc(381),sc(101.6)),Image.Resampling.LANCZOS);im.alpha_composite(logo2,xy((117,446)));d=ImageDraw.Draw(im)
 rr(d,(761,468,970,511),21,'#E3F0E5' if fb else '#25483A','#A6C0AB' if fb else '#698571',1);tx(d,866,489,'AI-GENERATED',22,'#274B39' if fb else '#DAF4E0')
 if not fb:
  tx(d,540,639,'FEES KA HISAB?',113,'#F9FFF2','o')
  tx(d,540,765,'REGISTER SE?',115,'#FFCE76','o')
  line(d,[(108,842),(970,842)],'#779681',2);line(d,[(108,842),(390,842)],'#FFCE76',5)
  rr(d,(126,888,954,1166),33,'#102D25','#E4B866',3)
  rr(d,(149,913,360,1141),23,'#E5F2E3')
  # receipt illustration instead of generic workflow icon.
  rr(d,(204,934,308,1107),8,'#FFFFFF','#496E59',2)
  tx(d,256,977,'₹',52,'#175B41');line(d,[(218,1014),(295,1014)],'#60966E',3);line(d,[(218,1044),(295,1044)],'#60966E',3);line(d,[(218,1073),(285,1073)],'#60966E',3)
  tx(d,399,975,'Fees due',53,'#F2F9E9','b','lm',516);tx(d,399,1055,'Receipt ready',46,'#FFCE76','s','lm',515)
  tx(d,540,1221,'School management & ERP',34,'#F8F9EB')
 else:
  tx(d,540,638,'School ka kaam',100,'#123A2D','b')
  rr(d,(111,694,969,826),34,'#136353')
  tx(d,540,761,'EK ERP MEIN.',118,'#F4FCEF','o')
  for i,(lab,sub) in enumerate([('Students','Admission records'),('Fees','Collection & receipt'),('Attendance','Class-wise register')]):
   y=865+i*111
   rr(d,(144,y,936,y+96),22,'#FFFFFF','#ACCBAD',2)
   rr(d,(162,y+13,234,y+83),19,'#DDF0DE')
   tx(d,198,y+49,str(i+1),40,'#136353','o')
   tx(d,257,y+31,lab,34,'#12382B','b','lm',636)
   tx(d,257,y+69,sub,26,'#426B53','r','lm',635)
  tx(d,540,1224,'School management & ERP',32,'#1C5740')
 tx(d,540,1507,'EDUNOVA ERP  /  BY GETXTRA',27,'#7C9F85' if not fb else '#648774')
 return im
for fb in (False,True):
 p=O/f"EduNova-ERP-{'Facebook' if fb else 'Instagram'}-Reel-Cover.jpg";design(fb).convert('RGB').save(p,quality=97,subsampling=0,optimize=True);print(p.name,p.stat().st_size)
