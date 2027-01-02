"""Verify pack completeness, file size, playable streams, branding metadata and native recording evidence."""
import json,subprocess,hashlib,os,re
from pathlib import Path
from PIL import Image
H=Path(__file__).resolve().parent;S=json.loads((H/'content-v10.json').read_text());root=Path(os.environ['PACK_OUTPUT']);f=S['folder'];items=S['pack']['items']
assert len(items)==38 and len({x['no'] for x in items})==len({x['key'] for x in items})==38
assert len(S['reels'])==16 and len(S['shorts'])==2 and len(S['posts'])==16 and len(S['stories'])==2 and len(S['long'])==2
def want(p):
    assert p.is_file() and 0<p.stat().st_size<=104857600,str(p)
    return p
def image(p,size=None):
    p=want(p);im=Image.open(p);im.verify();im=Image.open(p);assert im.size==size if size else im.width>=1080, (p,im.size)
def video(p,size,minsec):
    p=want(p)
    j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
    v=next(x for x in j['streams'] if x['codec_type']=='video');a=next(x for x in j['streams'] if x['codec_type']=='audio')
    assert (v['width'],v['height'])==size and float(j['format']['duration'])>=minsec and a['codec_name']=='aac' and int(a.get('bit_rate',0))>20000,str(p)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(p),'-f','null','-'],check=True,stdout=subprocess.DEVNULL)
    assert p.stat().st_size<10400000,('transfer limit',p,p.stat().st_size)
    pcm=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-vn','-f','s16le','-ac','1','-ar','8000','-'])
    import array,math
    x=array.array('h');x.frombytes(pcm)
    rms=math.sqrt(sum(i*i for i in x)/max(1,len(x)));assert rms>150,('silent',p,rms)
    return {'audio_rms':rms,'path':str(p.relative_to(root)),'duration':float(j['format']['duration']),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
def text(p):
    s=want(p).read_text();assert 'AI-generated narration' in s and 'StockPilot Pro' in s,p;return s
rows=[];caps=set();short=root/'yt-shorts'/f;ig=root/'instagram'/f;yt=root/'youtube-videos'/f
for x in S['reels']+S['stories']:
    k=x['key'];rows.append(video(ig/f'{k}.mp4',(1080,1920),8 if k.startswith('story') else 15))
    for suffix in ['-cover.jpg','-ig-cover.jpg','-fb-cover.jpg']:image(ig/f'{k}{suffix}',(1080,1920))
    for suffix in ['-caption.txt','-fb.txt']:
        s=text(ig/f'{k}{suffix}');assert s not in caps,(k,suffix);caps.add(s)
for x in S['shorts']:
    k=x['key'];rows.append(video(short/f'{k}.mp4',(1080,1920),15));image(short/f'{k}-cover.jpg',(1080,1920));text(short/f'{k}.txt');seo=json.loads(want(short/f'{k}-seo.json').read_text());assert seo['ai_disclosure'] and seo['tags'] and seo['keywords']
for x in S['posts']:
    k=x['key']
    for i in range(1,8):image(ig/f'{k}-{i}.jpg',(1080,1350))
    for suffix in ['-caption.txt','-fb.txt']:
        s=text(ig/f'{k}{suffix}');assert s not in caps,(k,suffix);caps.add(s)
for k,suffix in [('inventory-management-system',''),('inventory-management-system-02','-02')]:
    rows.append(video(yt/f'{k}.mp4',(1920,1080),60));meta=text(yt/f'youtube-metadata{suffix}.txt')
    for field in ['TITLE','DESCRIPTION','CHAPTERS','TAGS','HASHTAGS','THUMBNAIL TEXT','PINNED COMMENT']:assert field in meta,(k,field)
    for name in ['thumbnail','thumbnail-welcome','thumbnail-ending']:image(yt/f'{name}{suffix}.png',(1280,720))
assert len({r['sha256'] for r in rows})==len(rows)==22
assert all(15<=r['duration']<=25 for r in rows if Path(r['path']).name.startswith(('reel-','short-')))
proof=json.loads((H/'input/feature-chapters.json').read_text());install=json.loads((H/'input/install-markers.json').read_text())
assert proof['version']=='10.0.0' and proof['native_synthetic_demo_only'] and len(proof['chapters'])>=25 and len(install['events'])>=8
for item in S['long'][0]['chapters']:assert item[0] in {c['id'] for c in proof['chapters']}
(ig/'pack.json').write_text(json.dumps(S['pack'],ensure_ascii=False,indent=2)+'\n')
for b in ['youtube-videos','yt-shorts','instagram']:
    (root/b/f/'ai-disclosure.json').write_text(json.dumps({'product':S['brand'],'version':'10.0.0','ai_generation':'AI-generated narration; AI-assisted editing; actual product UI and synthetic demo data. StockPilot screenshots contain fictional demo records only and are actual native browser screens.','visible_badge':S['disclosure']['visible'],'official_disclosure_required':True,'youtube_status_containsSyntheticMedia':True,'meta_is_ai_generated':True,'note':'Metadata is a publishing instruction, not evidence that the platform label was applied. Do not publish if official disclosure is unsupported.'},ensure_ascii=False,indent=2))
manifest={str(p.relative_to(root)):sha for p in sorted(root.rglob('*')) if p.is_file() for sha in [hashlib.sha256(p.read_bytes()).hexdigest()]}
(root/'qa-evidence.json').write_text(json.dumps({'product':S['brand'],'version':'10.0.0','items':len(items),'video_checks':rows,'caption_variants':len(caps),'file_count':len(manifest),'file_hashes':manifest,'native_feature_recording':True,'native_installer_recording':True,'no_social_upload':True},indent=2))
print('PASS',len(items),'pack items',len(rows),'unique decoded videos',len(manifest),'files; 112 carousel slides, all metadata and cover variants')






