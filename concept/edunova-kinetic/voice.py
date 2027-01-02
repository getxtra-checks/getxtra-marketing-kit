import asyncio,json,hashlib,unicodedata,bisect,difflib
from pathlib import Path
import edge_tts
O=Path('out-edunova-kinetic');O.mkdir(exist_ok=True)
S=json.loads(Path('concept/edunova-kinetic/spec.json').read_text())
def norm(s):return ''.join(c for c in unicodedata.normalize('NFC',s) if unicodedata.category(c)[0] in 'LMN').casefold()
async def synth(speaker,voice,pitch,rate):
 phrases=[(s['id'],s['text']) for s in S if s['speaker']==speaker]
 p=O/(speaker+'.mp3');words=[]
 for i in range(5):
  try:
   await asyncio.sleep(3 if i==0 else min(70,10*2**i))
   words=[]
   with p.open('wb') as f:
    async for c in edge_tts.Communicate(' '.join(t for _,t in phrases),voice,rate=rate,pitch=pitch,boundary='WordBoundary',connect_timeout=20,receive_timeout=80).stream():
     if c['type']=='audio':f.write(c['data'])
     elif c['type']=='WordBoundary':words.append(c)
   assert p.stat().st_size>10000 and len(words)>20
   break
  except Exception as e:
   print('retry',speaker,i,type(e).__name__,flush=True)
   if i==4:raise
 actual=''.join(norm(w['text']) for w in words);expected=''.join(norm(t) for _,t in phrases);match=difflib.SequenceMatcher(None,expected,actual,autojunk=False)
 assert match.ratio()>.95
 offsets=[];pos=0
 for w in words:offsets.append(pos);pos+=len(norm(w['text']))
 starts=[];q=0
 for i,(_,t) in enumerate(phrases):
  if i==0:starts.append(0.)
  else:
   b=next((x for x in match.get_matching_blocks() if x.a<=q<x.a+x.size),None);assert b is not None
   at=b.b+q-b.a;idx=min(range(len(offsets)),key=lambda n:abs(offsets[n]-at));assert abs(offsets[idx]-at)<=2
   starts.append(max(0,words[idx]['offset']/1e7-.045))
  q+=len(norm(t))
 (O/(speaker+'-timing.json')).write_text(json.dumps({'speaker':speaker,'voice':voice,'pitch':pitch,'rate':rate,'ratio':match.ratio(),'phrases':phrases,'starts':starts,'words':words,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()},ensure_ascii=False,indent=2))
 print('PASS',speaker,voice,match.ratio(),flush=True)

asyncio.run(synth('narrator','hi-IN-MadhurNeural','-3Hz','+8%'))
