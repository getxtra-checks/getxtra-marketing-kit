import asyncio, json, hashlib, re, os, importlib.metadata
from pathlib import Path
import edge_tts
SCRIPTS={"c01":"[curious] अपने शहर में क्लासिफाइड मार्केटप्लेस कैसे बनाएं? [confident] क्लासी मार्केट प्रो का मार्केट डिस्ट्रिक्ट होम पेज खोज और कैटेगरी से शुरुआत करता है।","c02":"[calm] शहर और कैटेगरी के हिसाब से लिस्टिंग खोजिए। [happy] कीमत, कंडीशन और संबंधित फिल्टर से पसंद की वस्तु तक पहुंचें।","c03":"[curious] डिटेल पेज पर फोटो, वस्तु की जानकारी और सेलर प्रोफाइल देखिए। [confident] यहीं सुरक्षा सुझाव, पसंदीदा और रिपोर्ट के विकल्प मिलते हैं।","c04":"[calm] मेंबर अकाउंट में लॉग इन कीजिए। [happy] माय ऐड्स में ड्राफ्ट, पेंडिंग और प्रकाशित विज्ञापनों की स्थिति अलग अलग दिखाई देती है।","c05":"[curious] नया विज्ञापन बनाने के लिए कैटेगरी चुनें। [confident] छह चरणों वाले पोस्ट विजार्ड में अपनी वस्तु की जानकारी और फोटो व्यवस्थित करें।","c06":"[calm] कीमत, स्थान और प्रीव्यू के चरण आगे दिखाई देते हैं। [happy] इस स्थानीय डेमो में कोई विज्ञापन लाइव प्रकाशित नहीं कर रहे हैं।","c07":"[curious] चैट इनबॉक्स में खरीदार और विक्रेता के संवाद अलग देखिए। [confident] ऑफर और उसके स्टेटस एक ही थ्रेड में व्यवस्थित रहते हैं।","c08":"[calm] पसंदीदा विज्ञापन और सेव्ड सर्च को दोबारा खोल सकते हैं। [happy] इससे अपनी रुचि की लिस्टिंग पर वापस जाना आसान है।","c09":"[curious] डीलर अपने शॉप पेज पर लिस्टिंग दिखा सकते हैं। [confident] मेंबर क्षेत्र में बूस्ट विकल्प भी मौजूद हैं, जो प्लान पर निर्भर हैं।","c10":"[calm] ओनर एडमिन में लॉग इन करें। [confident] क्लासिफाइड डैशबोर्ड में विज्ञापन की स्थिति, रिपोर्ट और मॉडरेशन की जरूरत देखिए।","c11":"[curious] मॉडरेशन क्यू में विज्ञापन की समीक्षा कर सकते हैं। [confident] रिपोर्ट और ऐड मैनेजर से जरूरी फैसलों के विकल्प मिलते हैं।","c12":"[calm] कैटेगरी और उनके फील्ड्स के साथ शहर और लोकैलिटी मैनेज करें। [happy] प्लान लिमिट्स और सेटिंग्स से नियम निर्धारित कर सकते हैं।","c13":"[happy] क्लासी मार्केट प्रो का नया मार्केट डिस्ट्रिक्ट डिजाइन खरीददार, विक्रेता और ओनर को एक जगह जोड़ता है। [excited] इस प्रोडक्ट की जानकारी के लिए बायो चेक करें या कमेंट में लिखें गेट एक्स्ट्रा।"}
async def main():
    out=Path("classimarket-feature-voice");out.mkdir()
    receipt={"model_id":"hi-IN-MadhurNeural","provider":"Microsoft Edge TTS","edge_tts_version":importlib.metadata.version("edge-tts"),"chapters":[]}
    rate={"curious":"-2%","confident":"+3%","happy":"+4%","calm":"-4%","excited":"+6%"}
    pitch={"curious":"+2Hz","confident":"+0Hz","happy":"+3Hz","calm":"-1Hz","excited":"+4Hz"}
    for key,script in SCRIPTS.items():
        chapter=out/key;chapter.mkdir()
        beats=re.findall(r"\[([^\]]+)\]\s*([^\[]+)",script)
        assert len(beats)==2
        chapter_info=[]
        for i,(tag,text) in enumerate(beats):
            text=text.strip()
            c=edge_tts.Communicate(text=text,voice="hi-IN-MadhurNeural",rate=rate[tag],pitch=pitch[tag],boundary="WordBoundary")
            mp=chapter/f"b{i}.mp3";words=[]
            with mp.open("wb") as fd:
                async for message in c.stream():
                    assert message["type"] in ("audio","WordBoundary"),message["type"]
                    if message["type"]=="audio":fd.write(message["data"])
                    else:words.append({"text":message["text"],"offset":message["offset"],"duration":message["duration"]})
            assert mp.stat().st_size>4000 and words and all(x["duration"]>0 for x in words)
            meta={"text":text,"direction":tag,"rate":rate[tag],"pitch":pitch[tag],"word_boundaries":words,"audio_sha256":hashlib.sha256(mp.read_bytes()).hexdigest()}
            (chapter/f"b{i}.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2))
            chapter_info.append({"beat":i,"word_count":len(words),"audio_sha256":meta["audio_sha256"]})
            print(key,i,len(words),flush=True)
        receipt["chapters"].append({"chapter":key,"beats":chapter_info})
    (out/"receipt.json").write_text(json.dumps(receipt,indent=2))
asyncio.run(main())
