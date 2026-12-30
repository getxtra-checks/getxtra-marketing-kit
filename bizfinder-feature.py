import asyncio,json,hashlib,importlib.metadata
from pathlib import Path
import edge_tts
SEG=json.loads("[{\"chapter\":\"c01\",\"beat\":0,\"text\":\"अपने शहर की बिजनेस डायरेक्टरी कैसे बनाएं?\",\"direction\":\"curious\"},{\"chapter\":\"c01\",\"beat\":1,\"text\":\"बिज फाइंडर प्रो में खोज और कैटेगरी से शुरुआत करें।\",\"direction\":\"confident\"},{\"chapter\":\"c02\",\"beat\":0,\"text\":\"शहर, क्षेत्र और कैटेगरी चुनें।\",\"direction\":\"curious\"},{\"chapter\":\"c02\",\"beat\":1,\"text\":\"खुले व्यवसाय और वेरिफाइड लिस्टिंग के फिल्टर भी देखें।\",\"direction\":\"confident\"},{\"chapter\":\"c03\",\"beat\":0,\"text\":\"बिजनेस प्रोफाइल में फोटो, सेवाएं और समय देखें।\",\"direction\":\"curious\"},{\"chapter\":\"c03\",\"beat\":1,\"text\":\"यहां समीक्षा, संपर्क और पता दिखाने के विकल्प हैं।\",\"direction\":\"confident\"},{\"chapter\":\"c04\",\"beat\":0,\"text\":\"मेंबर अकाउंट से बिजनेस पैनल खोलें।\",\"direction\":\"curious\"},{\"chapter\":\"c04\",\"beat\":1,\"text\":\"अपनी लिस्टिंग की स्थिति और प्रोफाइल की पूर्णता देखें।\",\"direction\":\"confident\"},{\"chapter\":\"c05\",\"beat\":0,\"text\":\"नया बिजनेस जोड़ने के लिए जानकारी भरने का विजार्ड है।\",\"direction\":\"curious\"},{\"chapter\":\"c05\",\"beat\":1,\"text\":\"स्थान, संपर्क और समय के चरण मौजूद हैं।\",\"direction\":\"confident\"},{\"chapter\":\"c06\",\"beat\":0,\"text\":\"लिस्टिंग एडिटर में बेसिक जानकारी और समय बदलें।\",\"direction\":\"curious\"},{\"chapter\":\"c06\",\"beat\":1,\"text\":\"सेवाएं, फोटो और प्रीव्यू एक जगह व्यवस्थित हैं।\",\"direction\":\"confident\"},{\"chapter\":\"c07\",\"beat\":0,\"text\":\"लीड इनबॉक्स में प्राप्त पूछताछ देखिए।\",\"direction\":\"curious\"},{\"chapter\":\"c07\",\"beat\":1,\"text\":\"नई, संपर्क की गई और बंद लीड की स्थिति संभालें।\",\"direction\":\"confident\"},{\"chapter\":\"c08\",\"beat\":0,\"text\":\"बिजनेस की समीक्षाएं और जवाब के विकल्प देखें।\",\"direction\":\"curious\"},{\"chapter\":\"c08\",\"beat\":1,\"text\":\"व्यू, कॉल और पूछताछ के आंकड़े भी उपलब्ध हैं।\",\"direction\":\"confident\"},{\"chapter\":\"c09\",\"beat\":0,\"text\":\"एडमिन में लॉग इन करके डायरेक्टरी बोर्ड खोलें।\",\"direction\":\"curious\"},{\"chapter\":\"c09\",\"beat\":1,\"text\":\"लिस्टिंग और लंबित काम की स्थिति देखें।\",\"direction\":\"confident\"},{\"chapter\":\"c10\",\"beat\":0,\"text\":\"एडमिन लिस्टिंग मैनेजर में फिल्टर और वेरिफिकेशन विकल्प हैं।\",\"direction\":\"curious\"},{\"chapter\":\"c10\",\"beat\":1,\"text\":\"क्लेम क्यू में स्वामित्व अनुरोध देखें।\",\"direction\":\"confident\"},{\"chapter\":\"c11\",\"beat\":0,\"text\":\"समीक्षा मॉडरेशन में रिपोर्ट की गई समीक्षाएं देखिए।\",\"direction\":\"curious\"},{\"chapter\":\"c11\",\"beat\":1,\"text\":\"कैटेगरी और शहर की सूची एडमिन से संभालें।\",\"direction\":\"confident\"},{\"chapter\":\"c12\",\"beat\":0,\"text\":\"प्लान लिमिट में फोटो और लीड इनबॉक्स जैसे विकल्प हैं।\",\"direction\":\"curious\"},{\"chapter\":\"c12\",\"beat\":1,\"text\":\"फीचर्ड और टॉप स्लॉट प्लान पर निर्भर हैं।\",\"direction\":\"confident\"},{\"chapter\":\"c13\",\"beat\":0,\"text\":\"बिज फाइंडर प्रो का मेट्रो एटलस डिजाइन स्थानीय खोज आसान बनाता है।\",\"direction\":\"curious\"},{\"chapter\":\"c13\",\"beat\":1,\"text\":\"जानकारी चाहिए तो कमेंट में लिखें गेट एक्स्ट्रा।\",\"direction\":\"confident\"}]")
async def main():
 out=Path('voice-output');out.mkdir()
 text=' '.join(s['text'] for s in SEG)
 assert len(text.encode('utf-8'))<=4096
 c=edge_tts.Communicate(text=text,voice='hi-IN-MadhurNeural',rate='+0%',pitch='+0Hz',boundary='WordBoundary',max_retries=0)
 chunks=list(c.texts);assert len(chunks)==1,'Client would split; stop'
 c.texts=iter(chunks)
 mp=out/'voice.mp3';words=[]
 with mp.open('wb') as f:
  async for m in c.stream():
   assert m['type'] in ('audio','WordBoundary')
   if m['type']=='audio':f.write(m['data'])
   else:words.append({k:m[k] for k in ['text','offset','duration']})
 assert mp.stat().st_size>10000 and words and all(w['duration']>0 for w in words)
 receipt={'model_id':'hi-IN-MadhurNeural','provider':'Microsoft Edge TTS','edge_tts_version':importlib.metadata.version('edge-tts'),'single_stream':True,'retry_count':0,'text':text,'input_bytes':len(text.encode('utf-8')),'segments':SEG,'word_boundaries':words,'audio_sha256':hashlib.sha256(mp.read_bytes()).hexdigest()}
 (out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
 print('Completed one joined stream:',len(words),mp.stat().st_size)
asyncio.run(main())
