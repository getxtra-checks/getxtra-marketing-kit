import asyncio,json,hashlib,subprocess,unicodedata,bisect,difflib
from pathlib import Path
import edge_tts
O=Path('out-batch');O.mkdir(exist_ok=True)
spec=json.loads(Path('concept/chatbox-five-strategies/spec.json').read_text())
phrases=[(s['key']+'-'+k,s[k]) for s in spec for k in ('hook','cta')]
def norm(s):
 return ''.join(c for c in unicodedata.normalize('NFC',s) if unicodedata.category(c)[0] in 'LMN').casefold()
async def main():
 text=' '.join(x[1] for x in phrases)
 p=O/'complete.mp3';words=[]
 for i in range(5):
  try:
   await asyncio.sleep(4 if i==0 else min(75,12*2**i))
   words=[]
   with p.open('wb') as f:
    async for chunk in edge_tts.Communicate(text,'hi-IN-MadhurNeural',rate='+12%',pitch='-3Hz',boundary='WordBoundary',connect_timeout=20,receive_timeout=80).stream():
     if chunk['type']=='audio':f.write(chunk['data'])
     elif chunk['type']=='WordBoundary':words.append(chunk)
   assert p.stat().st_size>20000 and len(words)>40
   break
  except Exception as e:
   print('retry',i,type(e).__name__,flush=True)
   if i==4:raise
 actual=''.join(norm(w['text']) for w in words)
 expected=''.join(norm(t) for _,t in phrases)
 match=difflib.SequenceMatcher(None,expected,actual,autojunk=False)
 print('Word-boundary alignment',match.ratio(),len(words),flush=True)
 assert match.ratio()>.94
 offsets=[];pos=0
 for w in words:
  offsets.append(pos);pos+=len(norm(w['text']))
 duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))
 starts=[];q=0
 for i,(_,t) in enumerate(phrases):
  if i==0:starts.append(0.)
  else:
   matches=match.get_matching_blocks()
   b=next((x for x in matches if x.a<=q<x.a+x.size),None)
   assert b is not None
   at=b.b+q-b.a
   idx=bisect.bisect_left(offsets,at)
   if idx>=len(offsets) or offsets[idx]!=at:
    idx=min(range(len(offsets)),key=lambda n:abs(offsets[n]-at))
   assert abs(offsets[idx]-at)<=2
   starts.append(max(0,words[idx]['offset']/1e7-.055))
  q+=len(norm(t))
 assert all(y-x>2 for x,y in zip(starts,starts[1:]+[duration]))
 proof=[]
 for i,(name,t) in enumerate(phrases):
  a=starts[i];b=(starts+[duration])[i+1]
  f=O/(name+'.mp3')
  subprocess.run(['ffmpeg','-v','error','-y','-i',str(p),'-ss',str(a),'-t',str(b-a),'-c:a','libmp3lame','-b:a','96k',str(f)],check=True)
  subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','null','-'],check=True)
  proof.append({'name':f.name,'text':t,'duration':b-a,'voice':'hi-IN-MadhurNeural','sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
  print('PASS',name,b-a,flush=True)
 (O/'voice-qa.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
 (O/'word-timing.json').write_text(json.dumps({'ratio':match.ratio(),'words':words,'starts':starts},ensure_ascii=False,indent=2))
 p.unlink()
asyncio.run(main())
