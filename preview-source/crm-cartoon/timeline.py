from pathlib import Path
import json,subprocess,math,hashlib,wave
import numpy as np
P=Path(__file__).parent;A=P/'audio';V=P/'voice';A.mkdir(exist_ok=True)
S=json.loads((P/'spec.json').read_text());q=json.loads((V/'narrator-timing.json').read_text());p=V/'narrator.mp3'
assert q['voice']=='hi-IN-MadhurNeural' and q['ratio']>.97 and q['phrases']==[[s['id'],s['text']] for s in S]
assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256']
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)]))
FPS=30;sr=48000;start=0;allau=[];timeline=[]
for i,s in enumerate(S):
 st=q['starts'][i];end=(q['starts']+[dur])[i+1]
 raw=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-ss',str(st),'-t',str(end-st),'-af','highpass=f=72','-ac','1','-ar',str(sr),'-f','s16le','-']),dtype='<i2').astype(np.float32)/32768
 # Keep actual narrator speech; cut only redundant synthesized trailing silence.
 phrase_words=[w for w in q['words'] if st<=w['offset']/1e7<end]
 lastword=max((w['offset']+w['duration'])/1e7-st for w in phrase_words)
 raw=raw[:min(len(raw),round((lastword+(.20 if i==len(S)-1 else .43))*sr))]
 rms=np.sqrt(np.mean(raw*raw));assert rms>.015
 raw*=min(1.4,.115/(rms+1e-8));raw*=min(1,.84/(np.max(np.abs(raw))+1e-8))
 # each scene starts and ends at precise frame boundaries, with a small visual lead and pause.
 lead=.16 if i else .22;tail=.27 if i<len(S)-1 else .8
 frames=math.ceil((len(raw)/sr+lead+tail)*FPS);buf=np.zeros(frames*1600,np.float32);k=int(lead*sr);buf[k:k+len(raw)]=raw
 words=[{'t':max(0,w['offset']/1e7-st)+lead,'d':w['duration']/1e7,'text':w['text']} for w in q['words'] if st<=w['offset']/1e7<end]
 timeline.append({**s,'start':start/FPS,'frames':frames,'duration':frames/FPS,'speech_duration':len(raw)/sr,'lead':lead,'words':words})
 start+=frames;allau.append(buf)
audio=np.concatenate(allau)
with wave.open(str(A/'narration.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((audio*32767).astype('<i2').tobytes())
(A/'timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2))
print('DURATION',start/FPS,'VOICE',q['voice'],'ALIGNMENT',q['ratio'])
for s in timeline:print(s['scene'],round(s['duration'],2),[(round(w['t'],2),w['text']) for w in s['words']])


