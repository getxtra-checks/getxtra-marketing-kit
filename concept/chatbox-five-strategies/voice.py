import asyncio,json,hashlib,subprocess
from pathlib import Path
import edge_tts
S=json.loads(Path('concept/chatbox-five-strategies/spec.json').read_text())
O=Path('out-voice');O.mkdir(exist_ok=True)
V='hi-IN-MadhurNeural'
gate=asyncio.Semaphore(2)
async def render(s,k):
 async with gate:
  p=O/(s['key']+'-'+k+'.mp3')
  for n in range(6):
   try:
    await asyncio.sleep(4 if n==0 else min(75,10*2**n))
    await edge_tts.Communicate(s[k],V,rate='+12%',pitch='-3Hz',connect_timeout=20,receive_timeout=60).save(str(p))
    v=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))
    assert v>2 and p.stat().st_size>4000
    subprocess.run(['ffmpeg','-v','error','-i',str(p),'-f','null','-'],check=True)
    print('PASS',s['key'],k,v,flush=True)
    return {'name':p.name,'text':s[k],'duration':v,'voice':V,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
   except TypeError:
    raise
   except Exception as e:
    print('retry',s['key'],k,n,type(e).__name__,flush=True)
    if n==5:raise
async def main():
 result=await asyncio.gather(*[render(s,k) for s in S for k in ('hook','cta')])
 (O/'voice-qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
asyncio.run(main())
