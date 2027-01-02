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
assert hashlib.sha256(LOGO_PATH.read_bytes()).hexdigest()=='2b19e0beceb8b348b54e021d99da6a91376654af12f760ca6311471d86e2e63f'
def native_brand(d,w,y=130):
 im=d._image
 l=LOGO.resize((330,88),Image.Resampling.LANCZOS)
 d.rounded_rectangle((63,y-5,380,y+91),18,fill=(6,25,21))
 im.paste(l,(73,y-2),l)
 L.badge(d,w,y-2)

old_long_art=L.long_art
def new_long_art(*args,**kwargs):
 im=old_long_art(*args,**kwargs);d=ImageDraw.Draw(im);d.rounded_rectangle((62,46,740,158),19,fill=(5,25,21));l=LOGO.resize((345,92),Image.Resampling.LANCZOS);im.paste(l,(73,47),l);return im
L.long_art=new_long_art
COLORS=[((16,59,53),(119,217,174),(247,182,72)),((16,20,20),(141,218,181),(255,203,97)),((26,44,39),(205,222,190),(222,156,63)),((16,36,32),(125,193,159),(233,173,82))]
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
 yy,xx=np.mgrid[0:Ht,0:W].astype(np.float32);g=np.exp(-((xx-W*.65)**2/(W*.6)**2+(yy-Ht*.47)**2/(Ht*.40)**2));c=np.array(accent)
 base=np.array([243,249,245] if light else [16,20,20]);rgb=base+g[:,:,None]*((c-base)*(.12 if light else .18));im=Image.fromarray(np.uint8(np.clip(rgb,0,255)),'RGB');d=ImageDraw.Draw(im);col=(213,230,215) if light else (27,63,47)
 n=sum(map(ord,key))%3
 if n==0:
  for y in range(340,1660,102):ln(d,[(74,y),(1006,y)],col,1)
  ln(d,[(126,300),(126,1650)],(196,160,97) if light else (93,70,39),2)
 elif n==1:
  for y in range(300,1700,140):ln(d,[(75,y),(1005,y)],col,1)
 elif n==2:
  for i in range(5):rr(d,(110+i*25,390+i*38,970-i*25,1470-i*22),30,None,col,1)
 else:
  for i in range(4):rr(d,(105+i*23,430+i*30,975-i*23,1450-i*28),40,None,col,1)
 return im
def icon(d,x,y,r,kind,c):
 k=str(kind).lower()
 def line(p,w=5):ln(d,[(x+a*r,y+b*r) for a,b in p],c,w)
 def box(a,b,w,h,rad=.12):rr(d,(x+a*r,y+b*r,x+(a+w)*r,y+(b+h)*r),int(r*rad),None,c,5)
 def circle(a,b,z):el(d,(x+(a-z)*r,y+(b-z)*r,x+(a+z)*r,y+(b+z)*r),None,c,5)
 if any(t in k for t in ['fee','payroll']):
  box(-.69,-.9,1.38,1.8);T(d,x,y-r*.32,'₹',int(r*.85),c);line([(-.44,.20),(.44,.20)]);line([(-.44,.50),(.31,.50)])
 elif any(t in k for t in ['transport','route']):
  box(-.92,-.62,1.84,1.27,.19);box(-.72,-.45,1.44,.49,.04);circle(-.55,.73,.16);circle(.55,.73,.16);line([(-.69,.28),(.69,.28)])
 elif 'android' in k or 'parent' in k:
  box(-.55,-.96,1.10,1.92,.22);line([(-.22,-.72),(.22,-.72)]);line([(-.33,.08),(-.04,.39),(.35,-.20)],6)
 elif any(t in k for t in ['attendance','calendar','timetable']):
  box(-.87,-.72,1.74,1.46,.13);line([(-.86,-.28),(.86,-.28)]);line([(-.46,-.89),(-.46,-.47)]);line([(.46,-.89),(.46,-.47)])
  for a in [-.45,0,.45]:
   for b in [.01,.37]:circle(a,b,.085)
 elif 'library' in k:
  box(-.86,-.68,.86,1.35,.04);box(0,-.68,.86,1.35,.04);line([(-.61,-.29),(-.20,-.29)]);line([(.20,-.29),(.61,-.29)])
 elif any(t in k for t in ['student','admission','staff','roles']):
  circle(0,-.45,.28);line([(-.80,.70),(-.72,.23),(-.42,.02),(.42,.02),(.72,.23),(.80,.70),(-.80,.70)])
 elif any(t in k for t in ['exam','result','certificate']):
  box(-.73,-.86,1.46,1.72,.10);line([(-.39,-.27),(-.15,-.03),(.24,-.47)],6);line([(-.46,.26),(.46,.26)]);line([(-.46,.56),(.38,.56)])
 elif 'install' in k:
  line([(-.29,-.72),(-.94,0),(-.29,.72)],6);line([(.29,-.72),(.94,0),(.29,.72)],6);line([(-.12,.82),(.12,-.82)],5)
 else:
  line([(-.96,-.10),(0,-.90),(.96,-.10)],5);box(-.73,-.10,1.46,.90,.06);box(-.18,.14,.36,.66,.03);circle(0,-.34,.16)
def norm(s):return ''.join(x for x in unicodedata.normalize('NFC',s) if unicodedata.category(x)[0] in 'LMN').casefold()
async def synth(say,out):
 for i in range(4):
  try:
   words=[]
   with out.open('wb') as f:
    async for c in edge_tts.Communicate(say,'hi-IN-MadhurNeural',rate='+8%',pitch='-3Hz',boundary='WordBoundary',connect_timeout=20,receive_timeout=80).stream():
     if c['type']=='audio':f.write(c['data'])
     elif c['type']=='WordBoundary':words.append(c)
   ratio=difflib.SequenceMatcher(None,norm(say),norm(''.join(w['text'] for w in words)),autojunk=False).ratio()
   assert words and ratio>.93 and out.stat().st_size>1500,(say,ratio)
   return words,ratio
  except Exception:
   if i==3:raise
   await asyncio.sleep(7*(i+1))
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
 w=d.textlength(s,font=F(n,'h'));x=540-w/2;rr(d,(x-28,1634,x+w+28,1720),28,(5,25,20))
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
 fg=(19,55,42) if light else (246,253,243);hi=(19,108,75) if light else warm
 rr(d,(100,440,448,544),20,(6,25,21));l=LOGO.resize((310,83),Image.Resampling.LANCZOS);im.paste(l,(118,443),l);d=ImageDraw.Draw(im)
 rr(d,(746,463,970,510),20,(220,241,228) if light else (24,63,46));T(d,858,487,'AI-GENERATED',22,fg)
 h1,h2=split(item['hook']) if not light else split(item['feature'])
 T(d,540,630,h1,112,fg,'c',lim=930);T(d,540,760,h2,96,hi,'s',lim=930)
 ln(d,[(114,830),(966,830)],hi,3)
 rr(d,(113,890,968,1154),34,(246,252,241) if light else (22,63,45),hi,2)
 icon(d,262,1021,83,item['shots'][0],hi);T(d,390,981,item['points'][0],46,fg,'b','lm',550);T(d,390,1064,item['points'][1] if len(item['points'])>1 else 'School ERP',33,fg,'b','lm',550)
 T(d,540,1215,'School Management & ERP Software',30,fg)
 return im
def render(item,kind,idx):
 k=item['key'];folder=L.OUT/('yt-shorts' if kind=='short' else 'instagram')/L.FOLDER;folder.mkdir(parents=True,exist_ok=True)
 work=L.TMP/('kinetic-'+k);work.mkdir(exist_ok=True);voices=[];scenes=[]
 say=list(item['voice'])
 if kind!='story':say.append('एडुनोवा ई आर पी, बाय गेट एक्स्ट्रा। असली डेमो गेट एक्स्ट्रा पर देखिए।')
 for i,line in enumerate(say):
  words,ratio,a=voice(line,work/f'{i:02}.mp3');voices.append(a);scenes.append({'words':words,'ratio':ratio,'n':len(a)//1600,'text':line})
 audio=np.concatenate(voices);dur=len(audio)/SR
 with wave.open(str(work/'voice.wav'),'wb') as q:q.setnchannels(1);q.setsampwidth(2);q.setframerate(SR);q.writeframes((audio*32767).astype('<i2').tobytes())
 f=folder/f'{k}.mp4';cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{Ht}','-framerate','30','-i','pipe:0','-i',str(work/'voice.wav'),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','21','-maxrate','1700k','-bufsize','3400k','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart','-shortest',str(f)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE);global_n=0;alln=sum(s['n'] for s in scenes);dark,accent,warm=COLORS[idx%4]
 for i,s in enumerate(scenes):
  light=(i+idx)%3==1;fg=(18,49,38) if light else (248,253,243);mut=(76,113,91) if light else (183,214,196);ac=(13,104,68) if light else accent;card=(253,254,247) if light else (16,50,36)
  b=bg(k+str(i),accent,light);d=ImageDraw.Draw(b);rr(d,(81,53,378,141),20,(7,27,22));logo=LOGO.resize((270,72),Image.Resampling.LANCZOS);b.paste(logo,(94,55),logo)
  d=ImageDraw.Draw(b);rr(d,(780,69,1000,116),18,card,ac,1);T(d,890,92,'AI-GENERATED',21,fg)
  last=i==len(scenes)-1 and kind!='story'
  if i==0:h1,h2=split(item['hook'])
  elif last:h1,h2='Real demo','dekhna hai?'
  else:h1,h2=split(item['points'][min(i-1,len(item['points'])-1)])
  for j in range(s['n']):
   t=j/FPS;im=b.copy();d=ImageDraw.Draw(im);ratio=fade(t/.42);ratio2=fade((t-.20)/.53)
   ln(d,[(80,160),(1000,160)],mut,2);ln(d,[(80,160),(80+920*global_n/max(1,alln),160)],warm,4)
   if ratio>0:T(d,540,243+26*(1-ratio),item['feature'].upper() if i==0 else 'EDUNOVA ERP  /  '+('SEE THE DEMO' if last else f'WORKFLOW {i:02}'),26,mut,'b',lim=940)
   if ratio>0:T(d,540,335+42*(1-ratio),h1,86,fg,'c',lim=940)
   if ratio2>0:T(d,540,440+40*(1-ratio2),h2,89,warm if not light else ac,'s',lim=945)
   if last:
    r=fade((t-.45)/.6)
    if r>0:
     rr(d,(150,710,930,970),34,card,ac,2);rr(d,(210,764,870,905),26,(5,25,21));l=LOGO.resize((480,128),Image.Resampling.LANCZOS);im.paste(l,(300,756),l);d=ImageDraw.Draw(im)
     typed='GETXTRA.IN'[:int(max(0,t-1)*8)];rr(d,(125,1030,955,1154),26,ac);T(d,540,1092,typed,54,(250,255,245))
   elif i==0:
    r=fade((t-.45)/.6)
    if r>0:
     radius=128*r;el(d,(540-radius,815-radius,540+radius,815+radius),card,ac,4);icon(d,540,815,70,item['shots'][0],ac)
     for a in range(3):
      q=fade((t-.8-a*.38)/.55)
      if q>0:
       yy=1045+a*106+25*(1-q);rr(d,(136,yy,944,yy+88),22,card,ac,2);rr(d,(150,yy+11,221,yy+77),15,ac);T(d,185,yy+44,str(a+1),30,(255,255,240));T(d,248,yy+44,item['points'][a%len(item['points'])],32,fg,'b','lm',675)
   else:
    point=item['points'][min(i-1,len(item['points'])-1)]
    r=fade((t-.35)/.65)
    if r>0:
     yy=715+30*(1-r);rr(d,(115,yy,965,yy+236),34,card,ac,2);el(d,(146,yy+37,308,yy+199),None,ac,2);icon(d,227,yy+118,51,item['shots'][min(i,len(item['shots'])-1)],ac)
     a1,a2=split(point);T(d,345,yy+88,a1,47,fg,'b','lm',585);T(d,345,yy+151,a2,37,mut,'b','lm',585)
    q=fade((t-1.25)/.55)
    if q>0:
     ln(d,[(540,980),(540,1043)],ac,4);rr(d,(156,1048,924,1168),24,card,ac,2);T(d,540,1106,item['points'][i%len(item['points'])],37,fg,'b',lim=725)
    T(d,540,1260,'ILLUSTRATIVE SCHOOL WORKFLOW',22,mut)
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
