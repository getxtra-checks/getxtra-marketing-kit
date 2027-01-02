import json,hashlib,subprocess,math,wave
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
V=ROOT/'voice';A=ROOT/'audio';A.mkdir(exist_ok=True)
S=json.loads((ROOT/'spec.json').read_text())
FPS=24;sr=48000
segments={}
for speaker in ('ravi','arjun'):
 q=json.loads((V/(speaker+'-timing.json')).read_text());p=V/(speaker+'.mp3')
 assert q['speaker']==speaker and q['voice'].startswith('hi-IN-') and q['ratio']>.98
 assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256']
 assert q['phrases']==[[s['id'],s['text']] for s in S if s['speaker']==speaker]
 dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))
 for i,(n,txt) in enumerate(q['phrases']):
  a=q['starts'][i];b=(q['starts']+[dur])[i+1]
  assert b-a>1
  f=A/(n+'.wav')
  subprocess.run(['ffmpeg','-v','error','-y','-i',str(p),'-ss',str(a),'-t',str(b-a),'-ac','1','-ar',str(sr),'-af','highpass=f=70',str(f)],check=True)
  ar=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-f','s16le','-ac','1','-ar',str(sr),'-']),dtype='<i2').astype(np.float32)/32768
  rms=float(np.sqrt(np.mean(ar*ar)));assert rms>.025
  ar*=min(1.6,.115/(rms+1e-8));ar*=min(1,.85/(np.max(np.abs(ar))+1e-8))
  with wave.open(str(f),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((ar*32767).astype('<i2').tobytes())
  segments[n]=(ar,q['voice'],q['pitch'])
allau=[];timeline=[];start=0
for s in S:
 ar,v,pi=segments[s['id']]
 # 0.20-sec space gives the listener a natural beat to react.
 length=math.ceil((len(ar)/sr+.22)*FPS);buf=np.zeros(round(length/FPS*sr),np.float32);buf[:len(ar)]=ar
 timeline.append({**s,'start':start/FPS,'frames':length,'duration':length/FPS,'speech_duration':len(ar)/sr,'voice':v,'pitch':pi})
 start+=length;allau.append(buf)
audio=np.concatenate(allau)
with wave.open(str(A/'dialogue.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((audio*32767).astype('<i2').tobytes())
(A/'timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2))
print('Duration',start/FPS,'lines',len(timeline),'voice RMS',float(np.sqrt(np.mean(audio*audio))))
for x in timeline:print(x['id'],x['speaker'],x['voice'],x['pitch'],round(x['duration'],2),x['text'])
