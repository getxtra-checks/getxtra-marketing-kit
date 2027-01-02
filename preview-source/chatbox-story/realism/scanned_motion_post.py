from pathlib import Path
import subprocess,sys,time,numpy as np,hashlib,json
from PIL import Image,ImageFilter,ImageDraw,ImageFont
P=Path(__file__).parent;O=P/'out';D=P/'scanned-motion-clean';D.mkdir(exist_ok=True);T=P/'scanned-motion-tmp';T.mkdir(exist_ok=True)
logo=Image.open(P.parent/'brand/logo-dark.png').convert('RGBA');assert hashlib.sha256((P.parent/'brand/logo-dark.png').read_bytes()).hexdigest()=='d54d1a5c4eb8c95051d4225e2e93f2a20975111250bcb1a26271cc42e0c2eaac'
for i in range(5):
 src=O/f'qa-new-motion-{i:02}.png';dest=D/f'frame-{i:02}.png'
 while not src.exists():time.sleep(2)
 for _ in range(20):
  try:im=Image.open(src).convert('RGB');im.load();break
  except Exception:time.sleep(2)
 assert im.size==(1080,1920)
 ar=np.asarray(im,dtype='<f4')/255;h,w=ar.shape[:2]
 a=T/f'{i}-in.pfm';b=T/f'{i}-out.pfm'
 with a.open('wb') as f:f.write(f'PF\n{w} {h}\n-1.0\n'.encode());f.write(np.flipud(ar).astype('<f4').tobytes())
 subprocess.run([str(P/'oidn/bin/oidnDenoise'),'-d','cpu','--ldr',str(a),'--srgb','-o',str(b),'--threads','2','--quality','high','--verbose','0'],check=True)
 with b.open('rb') as f:
  assert f.readline().strip()==b'PF';w,h=map(int,f.readline().split());scale=float(f.readline());ar=np.frombuffer(f.read(),dtype='<f4' if scale<0 else '>f4').reshape(h,w,3)[::-1]
 clean=Image.fromarray(np.uint8(np.clip(ar,0,1)*255));final=Image.blend(clean,im,.12).filter(ImageFilter.UnsharpMask(radius=.7,percent=37,threshold=4));final.save(dest)
 print('READY',dest.name,flush=True);a.unlink();b.unlink()
# Motion compensation between real rendered 3D poses, then overlay stationary logo and AI disclosure.
ov=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(ov);d.rounded_rectangle((24,26,304,122),20,fill=(7,23,20,225));ov.alpha_composite(logo.resize((250,78),Image.Resampling.LANCZOS),(39,34));d=ImageDraw.Draw(ov);d.rounded_rectangle((817,35,1053,84),18,fill=(7,23,20,225));ft=ImageFont.truetype('/usr/share/fonts/truetype/artifacts/dm-sans/DMSans_700Bold.ttf',24);d.text((935,59),'AI-GENERATED',font=ft,fill=(232,247,239),anchor='mm');d.rounded_rectangle((34,1824,1046,1892),18,fill=(7,23,20,210));d.text((540,1858),'NATIVE 1080p  ·  NEW CHARACTER MOTION TEST',font=ft,fill=(232,247,239),anchor='mm');ov.save(T/'overlay.png')
f=O/'ChatBox-Pro-QA7-New-Human-Motion-FHD.mp4'
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','6','-framerate','3','-start_number','0','-i',str(D/'frame-%02d.png'),'-i',str(T/'overlay.png'),'-filter_complex','[0:v]tpad=stop_mode=clone:stop_duration=0.75,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1[v];[v][1:v]overlay=0:0','-t','1.75','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(f)]
subprocess.run(cmd,check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,duration:format=size,duration','-of','json',str(f)]));subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','null','-'],check=True);print('PASS',probe,hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
(O/'motion-qa.json').write_text(json.dumps(probe,indent=2))
