"""Original nonmusical transition effects for existing approved kinetic videos.
Video stream is copied bit-for-bit; no source music, no music bed, no voice retime.
"""
from pathlib import Path
import sys,subprocess,json,hashlib,math,wave
import numpy as np
from scipy.signal import butter,sosfilt,find_peaks
SR=48000
def ff(*args):return subprocess.check_output(['ffmpeg','-v','error',*map(str,args)])
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
def pcm(p,ch):return np.frombuffer(ff('-i',p,'-vn','-ac',ch,'-ar',SR,'-f','s16le','-'),dtype='<i2').astype(np.float64).reshape(-1,ch)/32768
def bits(p):return hashlib.sha256(ff('-i',p,'-map','0:v:0','-c:v','copy','-bsf:v','h264_mp4toannexb','-f','h264','-')).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def scene_cues(p,dur):
 raw=ff('-i',p,'-vf','fps=10,scale=90:160,format=gray','-f','rawvideo','-')
 a=np.frombuffer(raw,np.uint8).reshape(-1,160,90).astype(np.float32)
 score=np.abs(a[1:,16:120]-a[:-1,16:120]).mean(axis=(1,2))
 ix,_=find_peaks(score,distance=28,prominence=1.5,height=1.7)
 peaks=[(round(float((i+1)/10),2),float(score[i])) for i in ix if 1.8<(i+1)/10<dur-1.4]
 # Real cut/fade boundaries in actual decoded frames; no fabricated timings.
 return [t for t,s in peaks if s>=2.0]
def normalized(x,peak):
 return x*(peak/max(1e-10,np.max(np.abs(x))))
def effect(kind,seed):
 rng=np.random.default_rng(seed)
 if kind=='whoosh':
  n=int(.34*SR);t=np.arange(n)/SR;noise=rng.standard_normal(n)
  low=sosfilt(butter(3,[320,3200],fs=SR,btype='band',output='sos'),noise)
  high=sosfilt(butter(2,[1700,6500],fs=SR,btype='band',output='sos'),noise)
  env=np.sin(np.pi*np.linspace(0,1,n))**1.8;blend=np.linspace(.12,.88,n)
  return normalized((low*(1-blend)+high*blend*.8)*env,.105)
 if kind=='pop':
  n=int(.12*SR);t=np.arange(n)/SR;env=(1-np.exp(-t*240))*np.exp(-t*48)
  noise=sosfilt(butter(2,[500,2300],fs=SR,btype='band',output='sos'),rng.standard_normal(n))
  return normalized((.5*noise+.7*np.sin(2*np.pi*(360*t-850*t*t)))*env,.063)
 n=int(.25*SR);t=np.arange(n)/SR;env=(1-np.exp(-t*210))*np.exp(-t*24)
 noise=sosfilt(butter(2,[80,600],fs=SR,btype='band',output='sos'),rng.standard_normal(n))
 return normalized((np.sin(2*np.pi*(105*t-100*t*t))+.45*noise)*env,.087)
def render(src,dst,product):
 p=probe(src);v=next(x for x in p['streams'] if x['codec_type']=='video');a=next(x for x in p['streams'] if x['codec_type']=='audio');ch=int(a['channels']);dur=float(p['format']['duration']);assert (v['width'],v['height'])==(1080,1920)
 source=pcm(src,ch);cues=scene_cues(src,dur);assert len(cues)>=2,(src,cues)
 fx=np.zeros((len(source),ch));events=[(.18,'pop')]
 for t in cues[:-1]:events.extend([(max(0,t-.14),'whoosh'),(t+.20,'pop')])
 if cues:events.extend([(max(0,cues[-1]-.14),'whoosh'),(cues[-1]+.20,'cta-hit')])
 seed=int(hashlib.sha256((product+src.name).encode()).hexdigest()[:8],16)
 for i,(t,kind) in enumerate(events):
  st=round(t*SR);e=effect(kind,seed+i);n=min(len(e),len(source)-st)
  if n>0:fx[st:st+n,:]+=e[:n,None]
 # Keep original speech at exactly its gain; trim only the effects that would cause clipping.
 head=(.96-np.abs(source)).clip(0);fx=np.clip(fx,-head,head)
 mix=source+fx
 wav=dst.with_suffix('.tmp.wav');dst.parent.mkdir(parents=True,exist_ok=True)
 with wave.open(str(wav),'wb') as w:w.setnchannels(ch);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix.clip(-.999,.999)*32767).astype('<i2').tobytes())
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-i',str(wav),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','96k','-movflags','+faststart','-shortest',str(dst)],check=True);wav.unlink()
 q=probe(dst);assert abs(float(q['format']['duration'])-dur)<.08,(src,dur,q['format']['duration'])
 same=bits(src)==bits(dst);assert same,src
 out=pcm(dst,ch);n=min(len(source),len(out));cor=float(np.corrcoef(source[:n].flatten(),out[:n].flatten())[0,1])
 peak=float(np.max(np.abs(out)));effect_rms=float(np.sqrt(np.mean(fx*fx)));assert cor>.965 and peak<.9999 and effect_rms>.0008,(src,cor,peak,effect_rms)
 subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(dst),'-f','null','-'],check=True)
 row={'file':src.name,'duration':dur,'source_sha256':sha(src),'new_sha256':sha(dst),'source_video_unchanged':same,'voice_pcm_correlation':cor,'peak':peak,'effect_rms':effect_rms,'events':[{'time':round(t,3),'type':k} for t,k in events],'bytes':dst.stat().st_size,'music_added':False,'audio_effects':'Original synthesized nonmusical whoosh/pop/CTA hit'}
 print(product,src.name,len(cues),round(cor,5),row['bytes'],flush=True)
 return row
def main():
 root=Path(sys.argv[1]);folder=sys.argv[2];out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
 files=[(f'instagram/{folder}/reel-{i:02}.mp4') for i in range(1,17)]+[(f'yt-shorts/{folder}/short-{i:02}.mp4') for i in range(1,3)]
 rows=[]
 for f in files:
  row=render(root/f,out/f,folder);row['path']=f;rows.append(row)
  (out/'sfx-qa.json').write_text(json.dumps({'folder':folder,'finished':len(rows),'required':18,'items':rows},indent=2))
 assert len(rows)==18 and all(x['source_video_unchanged'] for x in rows)
 print('SFX FINAL PASS',folder,len(rows),flush=True)
if __name__=='__main__':main()
