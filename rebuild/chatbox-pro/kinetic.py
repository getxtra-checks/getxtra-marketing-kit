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
LOGO_BYTES=base64.b64decode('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')
LOGO=Image.open(io.BytesIO(LOGO_BYTES)).convert('RGBA')
assert hashlib.sha256(LOGO_BYTES).hexdigest()=='d54d1a5c4eb8c95051d4225e2e93f2a20975111250bcb1a26271cc42e0c2eaac'
def native_brand(d,w,y=130):
 im=d._image
 l=LOGO.resize((296,93),Image.Resampling.LANCZOS)
 d.rounded_rectangle((63,y-5,380,y+91),18,fill=(6,25,21))
 im.paste(l,(73,y-2),l)
 L.badge(d,w,y-2)
L.brand=native_brand
old_long_art=L.long_art
def new_long_art(*args,**kwargs):
 im=old_long_art(*args,**kwargs);d=ImageDraw.Draw(im);d.rounded_rectangle((62,46,740,158),19,fill=(5,25,21));l=LOGO.resize((345,108),Image.Resampling.LANCZOS);im.paste(l,(73,47),l);return im
L.long_art=new_long_art
COLORS=[((8,27,23),(112,231,175),(248,185,99)),((16,42,38),(126,213,221),(249,207,137)),((12,30,22),(191,237,158),(250,173,83)),((17,33,30),(113,217,182),(236,190,111))]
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
 base=np.array([247,249,237] if light else [7,20,16]);rgb=base+g[:,:,None]*((c-base)*(.12 if light else .18));im=Image.fromarray(np.uint8(np.clip(rgb,0,255)),'RGB');d=ImageDraw.Draw(im);col=(213,230,215) if light else (27,63,47)
 n=sum(map(ord,key))%4
 if n==0:
  for r in [300,390,480,570]:el(d,(540-r,940-r,540+r,940+r),None,col,1)
 elif n==1:
  for y in range(300,1700,140):ln(d,[(75,y),(1005,y)],col,1)
 elif n==2:
  for i in range(-2,7):ln(d,[(i*210,0),(i*210-300,1920)],col,1)
 else:
  for i in range(4):rr(d,(105+i*23,430+i*30,975-i*23,1450-i*28),40,None,col,1)
 return im
def icon(d,x,y,r,kind,c):
 k=str(kind).lower()
 if any(z in k for z in ['keyword','welcome','inbox','reply','chat','conversation','bot','ai']):
  rr(d,(x-r,y-r*.6,x+r,y+r*.46),int(r*.3),None,c,5);ln(d,[(x-r*.38,y+r*.46),(x-r*.5,y+r*.83),(x+r*.10,y+r*.46)],c,5)
  for t in [-.42,0,.42]:el(d,(x+t*r-6,y-6,x+t*r+6,y+6),c)
 elif any(z in k for z in ['contact','team','person','audience','segment']):
  el(d,(x-r*.32,y-r*.79,x+r*.32,y-r*.14),None,c,5);ln(d,[(x-r*.82,y+r*.65),(x-r*.72,y+r*.2),(x-r*.42,y),(x+r*.42,y),(x+r*.72,y+r*.2),(x+r*.82,y+r*.65)],c,5);ln(d,[(x-r*.82,y+r*.65),(x+r*.82,y+r*.65)],c,5)
 elif any(z in k for z in ['api','install','requirements','developer','integration','webhook','setup']):
  ln(d,[(x-r*.3,y-r*.75),(x-r,y),(x-r*.3,y+r*.75)],c,6);ln(d,[(x+r*.3,y-r*.75),(x+r,y),(x+r*.3,y+r*.75)],c,6);ln(d,[(x+r*.13,y-r*.84),(x-r*.13,y+r*.84)],c,5)
 elif any(z in k for z in ['analytics','dashboard','pipeline','activity','number','order','catalog']):
  for i,z in enumerate([.48,.84,1.31]):rr(d,(x-r*.85+i*r*.63,y+r*.62-z*r,x-r*.45+i*r*.63,y+r*.62),8,None,c,5)
  ln(d,[(x-r,y+r*.84),(x+r,y+r*.84)],c,4)
 else:
  el(d,(x-r,y-r,x+r,y+r),None,c,5);ln(d,[(x-r*.55,y),(x-r*.12,y+r*.42),(x+r*.6,y-r*.5)],c,6)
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
 rr(d,(100,440,448,544),20,(6,25,21));l=LOGO.resize((310,97),Image.Resampling.LANCZOS);im.paste(l,(118,443),l);d=ImageDraw.Draw(im)
 rr(d,(746,463,970,510),20,(220,241,228) if light else (24,63,46));T(d,858,487,'AI-GENERATED',22,fg)
 h1,h2=split(item['hook']) if not light else split(item['feature'])
 T(d,540,630,h1,112,fg,'c',lim=930);T(d,540,760,h2,96,hi,'s',lim=930)
 ln(d,[(114,830),(966,830)],hi,3)
 rr(d,(113,890,968,1154),34,(246,252,241) if light else (22,63,45),hi,2)
 icon(d,262,1021,83,item['shots'][0],hi);T(d,390,981,item['points'][0],46,fg,'b','lm',550);T(d,390,1064,item['points'][1] if len(item['points'])>1 else 'WhatsApp CRM',33,fg,'b','lm',550)
 T(d,540,1215,'WhatsApp CRM & Marketing SaaS',30,fg)
 return im
def render(item,kind,idx):
 k=item['key'];folder=L.OUT/('yt-shorts' if kind=='short' else 'instagram')/L.FOLDER;folder.mkdir(parents=True,exist_ok=True)
 work=L.TMP/('kinetic-'+k);work.mkdir(exist_ok=True);voices=[];scenes=[]
 say=list(item['voice'])
 if kind!='story':say.append('चैटबॉक्स प्रो, बाय गेट एक्स्ट्रा। असली डेमो गेट एक्स्ट्रा पर देखिए।')
 for i,line in enumerate(say):
  words,ratio,a=voice(line,work/f'{i:02}.mp3');voices.append(a);scenes.append({'words':words,'ratio':ratio,'n':len(a)//1600,'text':line})
 audio=np.concatenate(voices);dur=len(audio)/SR
 with wave.open(str(work/'voice.wav'),'wb') as q:q.setnchannels(1);q.setsampwidth(2);q.setframerate(SR);q.writeframes((audio*32767).astype('<i2').tobytes())
 f=folder/f'{k}.mp4';cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{Ht}','-framerate','30','-i','pipe:0','-i',str(work/'voice.wav'),'-c:v','libx264','-threads','3','-preset','veryfast','-crf','21','-maxrate','1700k','-bufsize','3400k','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart','-shortest',str(f)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE);global_n=0;alln=sum(s['n'] for s in scenes);dark,accent,warm=COLORS[idx%4]
 for i,s in enumerate(scenes):
  light=(i+idx)%3==1;fg=(18,49,38) if light else (248,253,243);mut=(76,113,91) if light else (183,214,196);ac=(13,104,68) if light else accent;card=(253,254,247) if light else (16,50,36)
  b=bg(k+str(i),accent,light);d=ImageDraw.Draw(b);rr(d,(81,53,378,141),20,(7,27,22));logo=LOGO.resize((270,85),Image.Resampling.LANCZOS);b.paste(logo,(94,55),logo)
  d=ImageDraw.Draw(b);rr(d,(780,69,1000,116),18,card,ac,1);T(d,890,92,'AI-GENERATED',21,fg)
  last=i==len(scenes)-1 and kind!='story'
  if i==0:h1,h2=split(item['hook'])
  elif last:h1,h2='Real demo','dekhna hai?'
  else:h1,h2=split(item['points'][min(i-1,len(item['points'])-1)])
  for j in range(s['n']):
   t=j/FPS;im=b.copy();d=ImageDraw.Draw(im);ratio=fade(t/.42);ratio2=fade((t-.20)/.53)
   ln(d,[(80,160),(1000,160)],mut,2);ln(d,[(80,160),(80+920*global_n/max(1,alln),160)],warm,4)
   if ratio>0:T(d,540,243+26*(1-ratio),item['feature'].upper() if i==0 else 'CHATBOX PRO  /  '+('SEE THE DEMO' if last else f'WORKFLOW {i:02}'),26,mut,'b',lim=940)
   if ratio>0:T(d,540,335+42*(1-ratio),h1,86,fg,'c',lim=940)
   if ratio2>0:T(d,540,440+40*(1-ratio2),h2,89,warm if not light else ac,'s',lim=945)
   if last:
    r=fade((t-.45)/.6)
    if r>0:
     rr(d,(150,710,930,970),34,card,ac,2);rr(d,(210,764,870,905),26,(5,25,21));l=LOGO.resize((480,150),Image.Resampling.LANCZOS);im.paste(l,(300,756),l);d=ImageDraw.Draw(im)
     typed='GETXTRA.IN'[:int(max(0,t-1)*8)];rr(d,(125,1030,955,1154),26,ac);T(d,540,1092,typed,54,(250,255,245))
   elif i==0:
    r=fade((t-.45)/.6)
    if r>0:
     radius=128*r;el(d,(540-radius,815-radius,540+radius,815+radius),card,ac,4);icon(d,540,815,70,item['shots'][0],ac)
     for a in range(3):
      q=fade((t-.8-a*.38)/.55)
      if q>0:
       yy=1045+a*106+25*(1-q);rr(d,(136,yy,944,yy+88),22,card,ac,2);T(d,169,yy+44,item['points'][a%len(item['points'])],33,fg,'b','lm',735)
   else:
    point=item['points'][min(i-1,len(item['points'])-1)]
    r=fade((t-.35)/.65)
    if r>0:
     yy=715+30*(1-r);rr(d,(115,yy,965,yy+236),34,card,ac,2);el(d,(146,yy+37,308,yy+199),None,ac,2);icon(d,227,yy+118,51,item['shots'][min(i,len(item['shots'])-1)],ac)
     a1,a2=split(point);T(d,345,yy+88,a1,47,fg,'b','lm',585);T(d,345,yy+151,a2,37,mut,'b','lm',585)
    q=fade((t-1.25)/.55)
    if q>0:
     ln(d,[(540,980),(540,1043)],ac,4);rr(d,(156,1048,924,1168),24,card,ac,2);T(d,540,1106,item['points'][i%len(item['points'])],37,fg,'b',lim=725)
    T(d,540,1260,'ILLUSTRATIVE WORKFLOW',22,mut)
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
