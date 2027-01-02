"""Native kinetic graphic shorts/reels; legacy genuine video/post method retained.
This script produces staging assets only, never publishes.
"""
from pathlib import Path
import asyncio,base64,io,bisect,difflib,hashlib,json,math,os,subprocess,sys,unicodedata,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont,features
import render as L
import edge_tts
H=L.HERE
W,Ht,FPS,SR=1080,1920,30,48000
LOGO_PATH=L.INPUT/'screens'/'brand-logo.png'
LOGO=Image.open(LOGO_PATH).convert('RGBA')
assert hashlib.sha256(LOGO_PATH.read_bytes()).hexdigest()=='b88fda45e0e2cad5ce0596344a05a29cadbc69884f278bf090c5a5c9113c7bd2'
def fit_logo(w,h):
 l=LOGO.copy();l.thumbnail((w,h),Image.Resampling.LANCZOS);return l
def native_brand(d,w,y=130):
 im=d._image
 l=fit_logo(330,88)
 d.rounded_rectangle((63,y-5,380,y+91),18,fill=(35,31,32))
 im.paste(l,(73,y-2),l)
 L.badge(d,w,y-2)

old_long_art=L.long_art
def new_long_art(*args,**kwargs):
 im=old_long_art(*args,**kwargs);d=ImageDraw.Draw(im);d.rounded_rectangle((62,46,740,158),19,fill=(35,31,32));l=fit_logo(345,92);im.paste(l,(73,47),l);return im
L.long_art=new_long_art
COLORS=[((15,16,20),(216,176,114),(245,218,177)),((36,33,34),(143,183,160),(205,232,212)),((32,27,27),(216,176,114),(250,237,212)),((28,25,25),(183,20,66),(251,177,199))]
def F(n,t='b'):
 if t=='h':p='/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf'
 elif t=='s':p='/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf'
 elif t=='c':p='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
 else:p='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
 return ImageFont.truetype(p,n)
def T(d,x,y,s,n,c,t='b',a='mm',lim=920):
 while d.textlength(s,font=F(n,t))>lim and n>15:n-=1
 d.text((int(x),int(y)),s,font=F(n,t),fill=c,anchor=a)
def rr(d,b,r,c,o=None,w=2):d.rounded_rectangle(tuple(int(x) for x in b),r,fill=c,outline=o,width=w)
def ln(d,p,c,w=3):d.line([(int(x),int(y)) for x,y in p],fill=c,width=w,joint='curve')
def el(d,b,c=None,o=None,w=2):d.ellipse(tuple(int(x) for x in b),fill=c,outline=o,width=w)
def fade(x):x=max(0,min(1,x));return x*x*(3-2*x)
def bg(key,accent,light):
 yy,xx=np.mgrid[0:Ht,0:W].astype(np.float32)
 glow=np.exp(-((xx-W*.65)**2/(W*.65)**2+(yy-Ht*.43)**2/(Ht*.5)**2));base=np.array([250,249,246] if light else [15,16,20]);c=np.array(accent)
 rgb=base+glow[:,:,None]*((c-base)*(.09 if light else .15));im=Image.fromarray(np.uint8(np.clip(rgb,0,255)),'RGB');d=ImageDraw.Draw(im)
 col=(229,219,203) if light else (54,45,43)
 rr(d,(36,43,1044,1877),25,None,col,2)
 # Editorial storefront windows, shopping tags and packaging strip.
 for x in (95,402,709):
  rr(d,(x,590,x+260,1400),12,None,col,3);ln(d,[(x,840),(x+260,840)],col,2)
 for x in range(90,1000,56):ln(d,[(x,510),(x+21,510)],col,3)
 ln(d,[(90,1450),(990,1450)],col,2)
 return im
def icon(d,x,y,r,kind,c):
 k=str(kind).lower()
 def line(p,w=5):ln(d,[(x+a*r,y+b*r) for a,b in p],c,w)
 def box(a,b,w,h,rad=.12):rr(d,(x+a*r,y+b*r,x+(a+w)*r,y+(b+h)*r),int(r*rad),None,c,5)
 def circle(a,b,z):el(d,(x+(a-z)*r,y+(b-z)*r,x+(a+z)*r,y+(b+z)*r),None,c,5)
 if any(t in k for t in ['product','category','brand','catalog','field']):
  box(-.78,-.67,1.56,1.34,.12);line([(-.39,-.67),(-.39,-.94),(.39,-.94),(.39,-.67)],6);line([(-.44,.05),(.44,.05)],5)
 elif any(t in k for t in ['cart','order','checkout','returns','delivery','shipping']):
  line([(-.92,-.70),(-.60,-.70),(-.36,.26),(.62,.26),(.81,-.43),(-.48,-.43)],7);circle(-.28,.65,.14);circle(.55,.65,.14)
 elif any(t in k for t in ['stock','warehouse','location','pack']):
  box(-.79,-.62,1.58,1.24,.08);line([(-.79,-.15),(.79,-.15)],5);line([(0,-.62),(0,.62)],5)
 elif any(t in k for t in ['payment','gst','wallet','cod']):
  box(-.82,-.55,1.64,1.10,.12);line([(-.82,-.17),(.82,-.17)],7);T(d,x,y+r*.25,'₹',int(r*.55),c)
 elif any(t in k for t in ['customer','review','question','help','message']):
  circle(0,-.42,.28);line([(-.78,.7),(-.6,.12),(-.35,0),(.35,0),(.6,.12),(.78,.7),(-.78,.7)],6)
 elif any(t in k for t in ['insight','dashboard','marketing','seo','smart','scale']):
  for i,h in enumerate([.50,.92,1.32]):box(-.82+i*.6,.73-h,.37,h,.05)
  line([(-.87,.84),(.9,.84)],5)
 else:
  box(-.8,-.74,1.6,1.48,.1);line([(-.8,-.20),(.8,-.20)],5);line([(-.35,.12),(.35,.12)],5)
def norm(s):return ''.join(x for x in unicodedata.normalize('NFC',s) if unicodedata.category(x)[0] in 'LMN').casefold()
async def synth(say,out):
 for i in range(10):
  try:
   words=[]
   with out.open('wb') as f:
    async for c in edge_tts.Communicate(say,'hi-IN-MadhurNeural',rate='+8%',pitch='-3Hz',boundary='WordBoundary',connect_timeout=20,receive_timeout=80).stream():
     if c['type']=='audio':f.write(c['data'])
     elif c['type']=='WordBoundary':words.append(c)
   ratio=difflib.SequenceMatcher(None,norm(say),norm(''.join(w['text'] for w in words)),autojunk=False).ratio()
   assert words and ratio>.93 and out.stat().st_size>1500,(say,ratio)
   return words,ratio
  except Exception as exc:
   print('Microsoft voice retry',type(exc).__name__,i+1,flush=True)
   if i==9:raise
   await asyncio.sleep(min(90,15*(i+1)))
def voice(say,out):
 words,ratio=asyncio.run(synth(say,out))
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(out),'-f','s16le','-ac','1','-ar',str(SR),'-']),dtype='<i2').astype(np.float32)/32768
 # Original speech retained; no musical bed.
 a=a[:min(len(a),int(((words[-1]['offset']+words[-1]['duration'])/1e7+.33)*SR))]
 rms=np.sqrt(np.mean(a*a));assert rms>.01
 a*=min(1.8,.115/(rms+1e-6),.84/(np.max(np.abs(a))+1e-6))
 dur=max(4.7,len(a)/SR+.55);n=math.ceil(dur*FPS)*1600;buf=np.zeros(n,np.float32);lead=int(.15*SR);buf[lead:lead+len(a)]=a
 return words,ratio,buf
def word_caption(d,words,t,accent):
 # Exact spoken Hindi tokens, grouped into readable phrases with timed highlight.
 stamps=[w['offset']/1e7+.15 for w in words];idx=max(0,bisect.bisect_right(stamps,t)-1);start=idx//5*5
 phrase=words[start:start+5];s=' '.join(w['text'] for w in phrase)
 if not s:return
 n=38
 while d.textlength(s,font=F(n,'h'))>900:n-=1
 w=d.textlength(s,font=F(n,'h'));x=540-w/2;rr(d,(x-28,1634,x+w+28,1720),28,(35,31,32))
 for i,word in enumerate(phrase,start):
  token=word['text']+(' ' if i<start+len(phrase)-1 else '')
  d.text((int(x),1676),token,font=F(n,'h'),fill=accent if i==idx else (250,254,245),anchor='lm')
  x+=d.textlength(token,font=F(n,'h'))
def split(s):
 if '?' in s and len(s.split('?',1)[1].strip())>1:return s.split('?',1)[0]+'?',s.split('?',1)[1].strip()
 if '.' in s and len(s.split('.',1)[1].strip())>1:return s.split('.',1)[0]+'.',s.split('.',1)[1].strip()
 a=s.split();i=max(1,len(a)//2);return ' '.join(a[:i]),' '.join(a[i:])
def cover(item,folder,platform,idx):
 # Native 1080x1920 pack cover; separately rendered V2 1440 masters can be retained.
 light=platform=='fb';dark,accent,warm=COLORS[idx%4];im=bg(item['key']+platform,accent,light);d=ImageDraw.Draw(im)
 fg=(35,31,32) if light else (244,249,255);hi=(147,104,39) if light else warm
 rr(d,(100,440,448,544),20,(35,31,32));l=fit_logo(310,83);im.paste(l,(118,443),l);d=ImageDraw.Draw(im)
 rr(d,(746,463,970,510),20,(246,237,220) if light else (65,54,50));T(d,858,487,'AI-GENERATED',22,fg)
 h1,h2=split(item['hook']) if not light else split(item['feature'])
 T(d,540,630,h1,112,fg,'c',lim=930);T(d,540,760,h2,96,hi,'s',lim=930)
 ln(d,[(114,830),(966,830)],hi,3)
 rr(d,(113,890,968,1154),34,(250,249,246) if light else (44,36,34),hi,2)
 icon(d,262,1021,83,item['shots'][0],hi);T(d,390,981,item['points'][0],46,fg,'b','lm',550);T(d,390,1064,item['points'][1] if len(item['points'])>1 else 'POS',33,fg,'b','lm',550)
 T(d,540,1215,'Single Vendor Ecommerce PHP Script',30,fg)
 return im
def render(item,kind,idx):
 k=item['key'];folder=L.OUT/('yt-shorts' if kind=='short' else 'instagram')/L.FOLDER;folder.mkdir(parents=True,exist_ok=True)
 work=L.TMP/('kinetic-'+k);work.mkdir(exist_ok=True);voices=[];scenes=[]
 say=list(item['voice'])
 if kind!='story':say.append('ईकॉम बुटीक, बाय गेट एक्स्ट्रा। असली डेमो गेट एक्स्ट्रा पर देखिए।')
 for i,line in enumerate(say):
  words,ratio,a=voice(line,work/f'{i:02}.mp3');voices.append(a);scenes.append({'words':words,'ratio':ratio,'n':len(a)//1600,'text':line})
 audio=np.concatenate(voices);dur=len(audio)/SR
 with wave.open(str(work/'voice.wav'),'wb') as q:q.setnchannels(1);q.setsampwidth(2);q.setframerate(SR);q.writeframes((audio*32767).astype('<i2').tobytes())
 f=folder/f'{k}.mp4';cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{Ht}','-framerate','30','-i','pipe:0','-i',str(work/'voice.wav'),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','21','-maxrate','1700k','-bufsize','3400k','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart','-shortest',str(f)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE);global_n=0;alln=sum(s['n'] for s in scenes);dark,accent,warm=COLORS[idx%4]
 for i,s in enumerate(scenes):
  light=(i+idx)%3==1;fg=(35,31,32) if light else (248,252,255);mut=(97,89,83) if light else (216,176,114);ac=(147,104,39) if light else accent;card=(250,249,246) if light else (44,36,34)
  b=bg(k+str(i),accent,light);d=ImageDraw.Draw(b);rr(d,(81,53,378,141),20,(35,31,32));logo=fit_logo(270,72);b.paste(logo,(94,55),logo)
  d=ImageDraw.Draw(b);rr(d,(780,69,1000,116),18,card,ac,1);T(d,890,92,'AI-GENERATED',21,fg)
  last=i==len(scenes)-1 and kind!='story'
  if i==0:h1,h2=split(item['hook'])
  elif last:h1,h2='Real demo','dekhna hai?'
  else:h1,h2=split(item['points'][min(i-1,len(item['points'])-1)])
  for j in range(s['n']):
   t=j/FPS;im=b.copy();d=ImageDraw.Draw(im);ratio=fade(t/.42);ratio2=fade((t-.20)/.53)
   ln(d,[(80,160),(1000,160)],mut,2);ln(d,[(80,160),(80+920*global_n/max(1,alln),160)],warm,4)
   if ratio>0:T(d,540,243+26*(1-ratio),item['feature'].upper() if i==0 else 'ECOM BOUTIQUE  /  '+('SEE THE DEMO' if last else f'WORKFLOW {i:02}'),26,mut,'b',lim=940)
   if ratio>0:T(d,540,335+42*(1-ratio),h1,86,fg,'c',lim=940)
   if ratio2>0:T(d,540,440+40*(1-ratio2),h2,89,warm if not light else ac,'s',lim=945)
   if last:
    r=fade((t-.45)/.6)
    if r>0:
     rr(d,(150,710,930,970),34,card,ac,2);rr(d,(210,764,870,905),26,(35,31,32));l=fit_logo(480,128);im.paste(l,(300,756),l);d=ImageDraw.Draw(im)
     typed='GETXTRA.IN'[:int(max(0,t-1)*8)];rr(d,(125,1030,955,1154),26,ac);T(d,540,1092,typed,54,(15,16,20) if not light else (250,253,255))
   elif i==0:
    r=fade((t-.45)/.6)
    if r>0:
     radius=145*r;rr(d,(540-radius*1.5,815-radius,540+radius*1.5,815+radius),int(18*r),card,ac,4);icon(d,540,815,80,item['shots'][0],ac);T(d,540,965,'STOREFRONT',24,mut)
     for a in range(3):
      q=fade((t-.8-a*.38)/.55)
      if q>0:
       yy=1045+a*106;xx=136+int((1-q)*(150 if a%2==0 else -90));rr(d,(xx,yy,944,yy+88),14,card,ac,2);rr(d,(xx+12,yy+11,xx+83,yy+77),10,ac);T(d,xx+47,yy+44,f'{a+1:02}',28,(15,16,20) if not light else (255,255,255));T(d,xx+110,yy+44,item['points'][a%len(item['points'])],32,fg,'b','lm',675-int((1-q)*100))
   else:
    point=item['points'][min(i-1,len(item['points'])-1)]
    r=fade((t-.35)/.65)
    if r>0:
     yy=715+30*(1-r);rr(d,(115,yy,965,yy+236),34,card,ac,2);rr(d,(146,yy+37,308,yy+199),18,None,ac,2);icon(d,227,yy+118,51,item['shots'][min(i,len(item['shots'])-1)],ac)
     a1,a2=split(point);T(d,345,yy+88,a1,47,fg,'b','lm',585);T(d,345,yy+151,a2,37,mut,'b','lm',585)
    q=fade((t-1.25)/.55)
    if q>0:
     ln(d,[(540,980),(540,1043)],ac,4);rr(d,(156,1048,924,1168),24,card,ac,2);T(d,540,1106,item['points'][i%len(item['points'])],37,fg,'b',lim=725)
    T(d,540,1260,'ILLUSTRATIVE RETAIL WORKFLOW',22,mut)
   word_caption(d,s['words'],t,warm);p.stdin.write(im.tobytes());global_n+=1
 p.stdin.close();assert p.wait()==0
 cover(item,folder,'ig',idx).save(folder/f'{k}-cover.jpg',quality=96,subsampling=0)
 if kind!='short':
  for plat in ('ig','fb'):cover(item,folder,plat,idx).save(folder/f'{k}-{plat}-cover.jpg',quality=96,subsampling=0)
 L.captions(item,kind,folder)
 log={'key':k,'duration':dur,'voice':'hi-IN-MadhurNeural','word_match':[s['ratio'] for s in scenes],'render':'native kinetic animation','sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
 (work/'qa.json').write_text(json.dumps(log));subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','null','-'],check=True)
 print('KINETIC PASS',log,flush=True)
def main():
 assert features.check_feature('raqm'), 'Devanagari shaping unavailable'
 group=sys.argv[1]
 groups={'reel-15':[x for x in L.SPEC['reels'] if x['key']=='reel-15'],'shorts':L.SPEC['shorts'],'stories':L.SPEC['stories'],'long-features':[L.SPEC['long'][0]],'long-install':[L.SPEC['long'][1]]}
 for n in range(4):groups[f'reels-{n+1}']=L.SPEC['reels'][n*4:n*4+4];groups[f'posts-{n+1}']=L.SPEC['posts'][n*4:n*4+4]
 for item in groups[group]:
  if group.startswith('long'):L.render_long(item)
  elif group.startswith('posts'):L.post_render(item)
  else:render(item,'short' if group=='shorts' else 'story' if group=='stories' else 'reel',sum(map(ord,item['key'])))
  print('COMPLETE',item['key'],flush=True)
if __name__=='__main__':main()





