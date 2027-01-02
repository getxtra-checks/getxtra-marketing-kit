import json,hashlib,subprocess,math,wave
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
V=ROOT/'voice';A=ROOT/'audio';A.mkdir(exist_ok=True)
S=[{"id":"01","speaker":"ravi","text":"मैं चैटबॉक्स प्रो क्यों खरीदूँ? व्हाट्सऐप तो पहले से ही है।","caption":"Why buy ChatBox Pro if I already have WhatsApp?"},{"id":"02","speaker":"arjun","text":"कस्टमर बढ़ें तो देर से जवाब देने पर बिक्री का मौका छूट सकता है। टीम इनबॉक्स में अलग अलग बातचीत एक जगह देखो।","caption":"Manage conversations together, reduce missed opportunities."},{"id":"03","speaker":"ravi","text":"मतलब, मेरा स्टाफ भी कस्टमर को जवाब दे पाएगा?","caption":"Can my staff handle customer replies too?"},{"id":"04","speaker":"arjun","text":"हाँ। टीम इनबॉक्स में सही चैट खोलो, सवाल पढ़ो और जवाब भेजो।","caption":"Read, reply and continue conversations as a team."},{"id":"05","speaker":"ravi","text":"डिलीवरी और प्राइस के वही सवाल बार बार आते हैं। समय बहुत जाता है!","caption":"Repeated delivery and price questions take time!"},{"id":"06","speaker":"arjun","text":"कीवर्ड के लिए रिप्लाई रूल सेट करो। मैच होने पर तय जवाब भेजने का वर्कफ़्लो देखो।","caption":"Configure keyword reply rules for repetitive questions."},{"id":"07","speaker":"ravi","text":"और कस्टमर का नाम और नंबर बाद में कहाँ मिलेगा?","caption":"Where do I find my customer details later?"},{"id":"08","speaker":"arjun","text":"कॉन्टैक्ट मैनेजमेंट में नाम और नंबर के रिकॉर्ड व्यवस्थित रखो।","caption":"Organise customer names and phone numbers."},{"id":"09","speaker":"ravi","text":"अच्छा! खरीदने पर क्या मिलेगा?","caption":"Great! What do I get when I buy?"},{"id":"10","speaker":"arjun","text":"चैटबॉक्स प्रो व्हाट्सऐप सी आर एम और मार्केटिंग सास स्क्रिप्ट है, सोर्स कोड के साथ। खरीदने से पहले असली डेमो देखो। गेट एक्स्ट्रा कमेंट करो।","caption":"WhatsApp CRM & marketing script with source code. Explore the real demo."}]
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
