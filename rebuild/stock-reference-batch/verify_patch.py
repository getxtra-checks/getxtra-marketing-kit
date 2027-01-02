from pathlib import Path
import json,hashlib,subprocess
from PIL import Image
p=Path('staging-output');q=p/'reference-qa';folder='inventory-management-system'
keys=[f'reel-{i:02}' for i in range(1,17)]+['short-01','short-02']
proof=[]
for k in keys:
 d=json.loads((q/(k+'.json')).read_text());assert d['key']==k and 15<=d['duration']<=25 and d['video']=='1080x1920@30' and d['scenes']==5 and d['word_match']>.97 and d['voice_pcm_correlation']>.98 and d['peak']<.99 and d['strict_decode'] and d['actual_brand_logo_sha256']=='2e39596f71524438c835d4df0a009b02fdf9b0a82abb135c3dd40268e9452a50' and d['voice']=='hi-IN-MadhurNeural' and d['ai_label'] and d['original_nonmusical_sfx']==['whoosh','pop','cta-hit']
 b='instagram' if k.startswith('reel') else 'yt-shorts';f=p/b/folder/(k+'.mp4')
 assert hashlib.sha256(f.read_bytes()).hexdigest()==d['sha256'] and f.stat().st_size<10400000
 subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(f),'-f','null','-'],check=True)
 for suf in (['-cover.jpg','-ig-cover.jpg','-fb-cover.jpg'] if b=='instagram' else ['-cover.jpg']):
  im=Image.open(p/b/folder/(k+suf));assert im.size==(1080,1920);im.verify()
 proof.append(d)
files={f.relative_to(p).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for b in ('instagram','yt-shorts') for f in (p/b).rglob('*') if f.is_file() and f.name.startswith(('reel-','short-'))}
assert len(files)==104,(len(files),list(files))
(p/'reference-patch-qa.json').write_text(json.dumps({'verified':True,'items':18,'media_files':104,'durations_15_25':True,'minimum':min(x['duration'] for x in proof),'maximum':max(x['duration'] for x in proof),'files':files,'proof':proof,'no_music':True,'no_social_post':True},indent=2,ensure_ascii=False))
print('REFERENCE PATCH PASS',len(files),len(proof),flush=True)
