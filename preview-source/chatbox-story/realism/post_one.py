from pathlib import Path
import sys, subprocess,time, numpy as np
from PIL import Image,ImageFilter
p=Path(__file__).parent;src=p/'out'/sys.argv[1];dst=p/'out'/sys.argv[2]
while not src.exists():time.sleep(2)
for _ in range(10):
 try:im=Image.open(src).convert('RGB');im.load();break
 except Exception:time.sleep(2)
assert im.size==(1080,1920)
x=np.asarray(im,dtype='<f4')/255;h,w=x.shape[:2];a=p/(src.stem+'-in.pfm');b=p/(src.stem+'-out.pfm')
with a.open('wb') as f:f.write(f'PF\n{w} {h}\n-1.0\n'.encode());f.write(np.flipud(x).astype('<f4').tobytes())
subprocess.run([str(p/'oidn/bin/oidnDenoise'),'-d','cpu','--ldr',str(a),'--srgb','-o',str(b),'--threads','4','--quality','high','--verbose','0'],check=True)
with b.open('rb') as f:
 assert f.readline().strip()==b'PF';w,h=map(int,f.readline().split());scale=float(f.readline());ar=np.frombuffer(f.read(),dtype='<f4' if scale<0 else '>f4').reshape(h,w,3)[::-1]
clean=Image.fromarray(np.uint8(np.clip(ar,0,1)*255));im=Image.blend(clean,im,.14).filter(ImageFilter.UnsharpMask(radius=.7,percent=40,threshold=4));im.save(dst,quality=97,subsampling=0);print('READY',dst,im.size,dst.stat().st_size)
a.unlink();b.unlink()
