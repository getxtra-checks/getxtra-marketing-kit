from pathlib import Path
from PIL import Image
import numpy as np,subprocess,sys,os
P=Path(__file__).resolve().parent;O=P/'oidn-plates';O.mkdir(exist_ok=True);TMP=P/'oidn-tmp';TMP.mkdir(exist_ok=True)
def denoise(src):
 src=Path(src);dst=O/src.name
 if dst.exists():return dst
 x=np.asarray(Image.open(src).convert('RGB'),dtype='<f4')/255;h,w=x.shape[:2]
 p=TMP/(src.stem+'-in.pfm');q=TMP/(src.stem+'-out.pfm')
 with p.open('wb') as f:f.write(f'PF\n{w} {h}\n-1.0\n'.encode());f.write(np.flipud(x).astype('<f4').tobytes())
 subprocess.run([str(P/'oidn/bin/oidnDenoise'),'-d','cpu','--ldr',str(p),'--srgb','-o',str(q),'--threads','2','--quality','high','--verbose','0'],check=True,stdout=subprocess.DEVNULL)
 with q.open('rb') as f:
  assert f.readline().strip()==b'PF';w,h=map(int,f.readline().split());scale=float(f.readline());y=np.frombuffer(f.read(),dtype='<f4' if scale<0 else '>f4').reshape(h,w,3)[::-1]
 Image.fromarray(np.uint8(np.clip(y,0,1)*255)).save(dst)
 p.unlink();q.unlink();return dst
if __name__=='__main__':
 for v in sys.argv[1:] or sorted((P/'plates').glob('*.png')):
  print(denoise(v),flush=True)
