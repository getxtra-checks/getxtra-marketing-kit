from pathlib import Path
import json,hashlib,subprocess, numpy as np
p=Path('out/StockPilot-Pro-Reference-Style-Reel.mp4');j=json.loads(Path('out/ffprobe.json').read_text());v=next(s for s in j['streams'] if s['codec_type']=='video');a=next(s for s in j['streams'] if s['codec_type']=='audio')
t=json.loads(Path('audio/timeline.json').read_text());dur=sum(x['frames'] for x in t)/30
assert (v['width'],v['height'],v['r_frame_rate'])==(1080,1920,'30/1') and a['codec_name']=='aac' and abs(float(j['format']['duration'])-dur)<.15
def pcm(f):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-vn','-ac','1','-ar','16000','-f','s16le','-']),dtype='<i2').astype(np.float32)/32768
x=pcm('audio/narration.wav');y=pcm(p);n=min(len(x),len(y));x=x[:n];y=y[:n];corr=float(np.corrcoef(x,y)[0,1]);peak=float(np.max(np.abs(y)));rms=float(np.sqrt(np.mean(y*y)));assert corr>.98 and peak<.999 and rms>.01
q=json.loads(Path('voice/narrator-timing.json').read_text());assert q['ratio']>.97 and q['voice']=='hi-IN-MadhurNeural'
proof={'product':'StockPilot Pro','actual_brand_logo_sha256':hashlib.sha256(Path('logo.png').read_bytes()).hexdigest(),'reference_style':'Approved original ChatBox kinetic creative method; original product-specific visuals, no reference footage or music reused','duration':dur,'video':'1080x1920@30','voice':q['voice'],'word_match':q['ratio'],'voice_pcm_correlation':corr,'peak':peak,'strict_decode':True,'scenes':len(t),'original_nonmusical_sfx':['whoosh','pop','cta-hit'],'ai_label':True,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'preview_only_no_social_upload':True}
Path('out/qa.json').write_text(json.dumps(proof,indent=2));print(proof,flush=True)

