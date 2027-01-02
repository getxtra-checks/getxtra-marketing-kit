from pathlib import Path
import json,shutil,subprocess,sys,os,math,hashlib
ROOT=Path(__file__).resolve().parent
# The exact approved reference source is retained at this sibling directory in the repository.
REF=ROOT/'template'
FONTS=ROOT.parent.parent/'preview-source'/'royal-counsel-reference'/'fonts'
STORIES=json.loads((ROOT/'stories.json').read_text())
FOLDER='inventory-management-system';BRAND='StockPilot Pro'
OUT=Path(os.environ.get('REFERENCE_OUTPUT','reference-output')).resolve()
WORK=Path(os.environ.get('RUNNER_TEMP','/tmp'))/'stock-reference-items'
WORK.mkdir(parents=True,exist_ok=True)
HOOK="""def hook(d,t,s,p):
 a=reveal(t,0,.28);r=98*max(.6,pop(t,.02,.38));cx,cy=540,706
 if a:
  for i in range(3):
   rad=r+23+i*26+(t*155+i*17)%38
   d.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),outline=rgba(p['accent'],a*(.20-i*.045)),width=3)
  circ(d,cx,cy,r,p['accent'],a);icon(d,STORY['icons'][0],cx+3*math.sin(t*26)*max(0,1-t*.5),cy,72,(255,255,255) if p['light'] else (11,19,36),a)
  tx(d,540,866,STORY['feature'].upper(),37,p['fg'],True,a=a,limit=930)
  tx(d,540,911,'REVIEW THE RECORD',24,p['warm'],True,a=a)
 labels=STORY['cards']+['RECORD KAHAN?']
 for i,label in enumerate(labels):
  xx=(112,588,112,588)[i];y=(990,990,1126,1126)[i];z=reveal(t,.44+i*.18,.34)
  if z:
   shift=18*(1-z);ox=xx+((i%2)*2-1)*shift
   rr(d,(ox,y+shift,ox+380,y+108+shift),24,p['card'],z,p['line'],2)
   icon(d,STORY['icons'][i%3] if i<3 else 'clock',ox+50,y+54+shift,23,p['accent'],z)
   tx(d,ox+216,y+55+shift,label,29,p['warm'] if i==3 else p['fg'],True,a=z,limit=290)
 b=reveal(t,1.64,.32)
 if b:
  rr(d,(112,1290,968,1406),24,p['accent'],b);tx(d,540,1348,'KAB TAK?',57,(11,19,36),True,a=b)
 tracked(d,540,1491,'ILLUSTRATIVE WAREHOUSE SCENARIO',20,p['muted'],reveal(t,1.85,.36),2)
"""
GAP="""def messages(d,t,s,p):
 for i,(label,ic) in enumerate(zip(STORY['cards'],STORY['icons'])):
  row(d,t,.25+i*.40,650+i*175,ic,label,'Review record',p,'CHECK' if i==2 else 'RECORD')
 z=reveal(t,1.45,.5);rr(d,(95,1225,985,1335),22,p['deep'],z,p['line'],2)
 tx(d,540,1280,STORY['gap'][1],42,p['fg'],True,a=z,limit=820)
"""
INBOX="""def inbox(d,t,s,p):
 for i,(label,ic) in enumerate(zip(STORY['cards'],STORY['icons'])):
  a=reveal(t,.18+i*.24,.42);x=96+i*302
  panel(d,x,657+30*(1-a),276,140,p,a);icon(d,ic,x+138,708+30*(1-a),28,p['accent'],a);tx(d,x+138,758+30*(1-a),label,28,p['fg'],True,a=a,limit=258)
  z=reveal(t,1.02+.18*i,.52)
  if z:
   ln(d,[(x+138,805),(x+138,855),(540,855),(540,913)],p['line'],4,z)
   yy=805+50*((t*.65+i*.23)%1);circ(d,x+138,yy,7,p['accent'],z)
 a=reveal(t,1.31,.52)
 panel(d,150,920+22*(1-a),780,225,p,a,True);circle_icon(d,260,1032+22*(1-a),STORY['icons'][0],p,a,64)
 tx(d,360,1004+22*(1-a),STORY['solution'][0],46,p['fg'],True,anchor='lm',a=a,limit=520)
 tx(d,360,1082+22*(1-a),STORY['solution'][1],30,p['muted'],False,anchor='lm',a=a,limit=525)
 tracked(d,W/2,1223,'ILLUSTRATIVE WORKFLOW',21,p['muted'],reveal(t,1.75,.45),3.5)
"""
DETAIL="""def rule(d,t,s,p):
 variant=STORY['variant'];cards=STORY['cards'];icons=STORY['icons']
 if variant=='timeline':
  for i,(label,ic) in enumerate(zip(cards,icons)):
   z=reveal(t,.25+i*.48,.42);y=650+i*190
   if i:ln(d,[(160,y-70),(160,y+5)],p['accent'],5,z)
   panel(d,95,y,890,140,p,z,True if i==2 else False);circle_icon(d,167,y+70,ic,p,z,43)
   tx(d,245,y+53,label,40,p['fg'],True,anchor='lm',a=z,limit=680)
   tx(d,245,y+105,'Review record',25,p['muted'],False,anchor='lm',a=z)
 elif variant=='form':
  a=reveal(t,.22,.48);panel(d,100,610,880,665,p,a,True)
  circle_icon(d,185,700,icons[0],p,a,48);tx(d,255,700,STORY['detail'][0],43,p['fg'],True,anchor='lm',a=a,limit=660)
  for i,label in enumerate(cards):
   z=reveal(t,.5+i*.39,.42);y=810+i*130;tx(d,155,y,label,32,p['muted'],False,anchor='lm',a=z)
   rr(d,(150,y+34,930,y+111),17,p['deep'],z,p['line'],2);tx(d,185,y+72,'Review available fields',29,p['fg'],True,anchor='lm',a=z)
 elif variant=='checklist':
  a=reveal(t,.2,.4);panel(d,95,628,890,650,p,a,True)
  tx(d,540,698,'REVIEW WORKSPACE',38,p['fg'],True,a=a)
  for i,label in enumerate(cards):
   z=reveal(t,.47+i*.42,.44);y=795+i*130;circ(d,175,y,29,p['deep'],z,p['accent'],2);icon(d,'check',175,y,16,p['accent'],z)
   tx(d,235,y,label,38,p['fg'],True,anchor='lm',a=z,limit=660)
 else:
  for i,(label,ic) in enumerate(zip(cards,icons)):
   z=reveal(t,.2+i*.44,.38);y=620+i*192;panel(d,105,y,870,154,p,z,i==1)
   circle_icon(d,190,y+76,ic,p,z,50);tx(d,275,y+55,label,41,p['fg'],True,anchor='lm',a=z,limit=650)
   tx(d,275,y+111,'Inspect the record',28,p['muted'],False,anchor='lm',a=z)
 tracked(d,540,1405,'ILLUSTRATIVE SOFTWARE WORKFLOW',20,p['muted'],reveal(t,1.55,.4),2)
"""
def replace_def(s,n,nextn,body):
 a=s.index('def '+n+'(');b=s.index('def '+nextn+'(',a);return s[:a]+body+s[b:]
def write_metadata(item,out):
 key=item['key'];hook=item['hook'][0]+' '+item['hook'][1];points=item['cards'];keywords=[item['feature'],BRAND,'inventory warehouse management software','stock management PHP script','GetXTRA']
 body=hook+'\n\n'+BRAND+' — By GetXTRA\n\n'+'\n'.join('• Review '+v for v in points)+'\n\nComment GETXTRA and explore the genuine demo. Link in bio.\nAI-generated narration; original conceptual motion graphics only. Software demonstration only; no stock or business outcome guarantee.\n#StockPilotPro #Inventory #WarehouseManagement #GetXTRA'
 if key.startswith('reel'):
  (out/(key+'-caption.txt')).write_text(body);(out/(key+'-fb.txt')).write_text(item['feature']+' | '+BRAND+' — By GetXTRA\n\n'+body)
 else:
  title=hook+' | '+BRAND+' #Shorts'
  (out/(key+'.txt')).write_text('TITLE: '+title+'\nDESCRIPTION:\n'+body+'\n\nKeywords: '+', '.join(keywords))
  (out/(key+'-seo.json')).write_text(json.dumps({'title':title,'description':body,'tags':keywords,'keywords':keywords,'caption':body,'ai_disclosure':True},ensure_ascii=False,indent=2))
def main(item):
 key=item['key'];w=WORK/key;w.mkdir(exist_ok=True)
 for f in ('voice.py','timeline.py','verify.py','logo.png'):
  shutil.copy2(REF/f,w/f)
 if not (w/'fonts').exists():shutil.copytree(FONTS,w/'fonts')
 (w/'story.json').write_text(json.dumps(item,ensure_ascii=False))
 # Compact five-scene storytelling, using exact phrase-timed actual TTS words.
 names=['hook','messages','inbox','rule','cta'];ks=['hook','gap','solution','detail']
 scenes=[]
 for i,k in enumerate(ks):
  head,accent,voice,caption=item[k]
  scenes.append(dict(id=f'{i+1:02}',speaker='narrator',text=voice,head=head,accent=accent,kicker=['STOCK RECORD  •  TIME TICKING','THE REAL PROBLEM','REVIEW THE WORKSPACE','REVIEW ACTUAL FEATURES'][i],scene=names[i]))
 scenes[-1]['kicker']=item['feature'].upper()
 scenes.append(dict(id='05',speaker='narrator',text='असली डेमो? गेट एक्स्ट्रा कमेंट करो।',head='Real demo',accent='dekhna hai?',kicker='TRY BEFORE YOU BUY',scene='cta'))
 (w/'spec.json').write_text(json.dumps(scenes,ensure_ascii=False,indent=2))
 src=(REF/'render_kinetic.py').read_text()
 src=src.replace("P=Path(__file__).parent;O=", "P=Path(__file__).parent;STORY=json.loads((P/'story.json').read_text());O=")
 src=replace_def(src,'hook','messages',HOOK);src=replace_def(src,'messages','inbox',GAP);src=replace_def(src,'inbox','reply',INBOX);src=replace_def(src,'rule','contacts',DETAIL)
 caps={n:[(0,item[k][3],item[k][0].split()[0])] for n,k in zip(names,ks)}
 caps['cta']=[(0,'Asli demo? GETXTRA comment karo.','GETXTRA')]
 a=src.index('CAPS={');b=src.index('def caption(',a);src=src[:a]+'CAPS='+repr(caps)+'\n'+src[b:]
 # Force short, readable caption at scene start; titles remain in platform safe region.
 src=src.replace("if '--test' in sys.argv:","""if '--covers' in sys.argv:
 s=T[0];t=min(s['duration']-.1,2.6)
 # Keep strong hook, hide timed caption for both covers; distinct dark and light variants.
 caption=lambda *args:None
 compose_scene(s,t,0).save(O/'ig-cover.jpg',quality=97,subsampling=0)
 LIGHT_IDS.add('hook');compose_scene(s,t,0).save(O/'fb-cover.jpg',quality=97,subsampling=0)
 sys.exit(0)
if '--test' in sys.argv:""")
 # On light cover use white lettering on dark accent urgency bar.
 src=src.replace("'KAB TAK?',57,(11,19,36)","'KAB TAK?',57,(255,255,255) if p['light'] else (11,19,36)")
 (w/'render_kinetic.py').write_text(src)
 for rate in ('+8%','+14%','+20%','+25%','-2%'):
  vp=w/'voice.py';orig=(REF/'voice.py').read_text();vp.write_text(orig.replace("'-3Hz','+8%'","'-3Hz','"+rate+"'"))
  subprocess.run([sys.executable,'voice.py'],cwd=w,check=True)
  subprocess.run([sys.executable,'timeline.py'],cwd=w,check=True)
  tl=json.loads((w/'audio/timeline.json').read_text());dur=sum(x['frames'] for x in tl)/30
  if 15.10<=dur<=24.85:break
  if dur<15.10 and rate!='-2%':
   # Retime naturally by slowing the next attempt, not trimming narration.
   continue
 else:raise ValueError((key,dur,'15–25 gate failed'))
 subprocess.run([sys.executable,'render_kinetic.py','--test'],cwd=w,check=True)
 subprocess.run([sys.executable,'render_kinetic.py'],cwd=w,check=True)
 subprocess.run([sys.executable,'render_kinetic.py','--covers'],cwd=w,check=True)
 f=w/'out/StockPilot-Pro-Reference-Style-Reel.mp4'
 subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(f),'-f','null','-'],check=True)
 with (w/'out/ffprobe.json').open('wb') as q:subprocess.run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(f)],stdout=q,check=True)
 subprocess.run([sys.executable,'verify.py'],cwd=w,check=True)
 proof=json.loads((w/'out/qa.json').read_text());assert 15<=proof['duration']<=25 and proof['scenes']==5 and proof['word_match']>.97 and proof['voice_pcm_correlation']>.98
 proof['key']=key;proof['style']='Reference-derived five-scene distinct narrative';proof['timed_captions']=True;proof['source_feature']=item['feature'];proof['actual_spoken_hook']=item['hook'][2]
 out=OUT/('instagram' if key.startswith('reel') else 'yt-shorts')/FOLDER;out.mkdir(parents=True,exist_ok=True)
 shutil.copy2(f,out/(key+'.mp4'));shutil.copy2(w/'out/ig-cover.jpg',out/(key+'-cover.jpg'))
 if key.startswith('reel'):
  shutil.copy2(w/'out/ig-cover.jpg',out/(key+'-ig-cover.jpg'));shutil.copy2(w/'out/fb-cover.jpg',out/(key+'-fb-cover.jpg'))
 write_metadata(item,out)
 q=OUT/'reference-qa';q.mkdir(exist_ok=True)
 (q/(key+'.json')).write_text(json.dumps(proof,ensure_ascii=False,indent=2))
 for j in (1,2,3,4,5):shutil.copy2(w/'out'/f'check-{j:02}.jpg',q/f'{key}-scene-{j:02}.jpg')
 print('REFERENCE ITEM PASS',key,proof['duration'],proof['sha256'],flush=True)
if __name__=='__main__':
 g=sys.argv[1]
 if g=='shorts':items=STORIES[-2:]
 elif g=='flagship':items=[STORIES[0],STORIES[-2]]
 else:
  i=int(g.split('-')[-1]);items=STORIES[(i-1)*4:i*4]
 for item in items:main(item)
