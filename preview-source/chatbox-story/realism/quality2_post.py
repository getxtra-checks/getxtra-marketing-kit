from pathlib import Path
import sys,subprocess,json,hashlib,time
import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
P=Path(__file__).parent;O=P/'out';T=P/'qa2tmp';T.mkdir(exist_ok=True)
names=['qa2-two-shot-native1080','qa2-face-native1080','qa2-products-native1080']
for i,n in enumerate(names):
 src=O/(n+'.png');dst=O/('ChatBox-Pro-QA'+str(i+1)+'-Native-FHD.jpg')
 while not src.exists():time.sleep(3)
 if dst.exists():continue
 for _ in range(10):
  try:
   im=Image.open(src).convert('RGB');im.load();break
  except Exception:time.sleep(2)
 assert im.size==(1080,1920),im.size
 x=np.asarray(im,dtype='<f4')/255;h,w=x.shape[:2]
 a=T/(n+'-in.pfm');b=T/(n+'-out.pfm')
 with a.open('wb') as f:f.write(f'PF\n{w} {h}\n-1.0\n'.encode());f.write(np.flipud(x).astype('<f4').tobytes())
 subprocess.run([str(P/'oidn/bin/oidnDenoise'),'-d','cpu','--ldr',str(a),'--srgb','-o',str(b),'--threads','2','--quality','high','--verbose','0'],check=True)
 with b.open('rb') as f:
  assert f.readline().strip()==b'PF';w,h=map(int,f.readline().split());scale=float(f.readline());ar=np.frombuffer(f.read(),dtype='<f4' if scale<0 else '>f4').reshape(h,w,3)[::-1]
 clean=Image.fromarray(np.uint8(np.clip(ar,0,1)*255))
 # preserve original true render micro-detail; use no upscale or heavy smoothing
 final=Image.blend(clean,im,.15).filter(ImageFilter.UnsharpMask(radius=.75,percent=45,threshold=4))
 final.save(dst,quality=97,subsampling=0)
 print('READY',dst.name,final.size,dst.stat().st_size,flush=True)
 a.unlink();b.unlink()
 print(hashlib.sha256(dst.read_bytes()).hexdigest())
# OCR read of original shelf names (may not identify all on oblique cylinder labels).
try:
 txt=subprocess.check_output(['tesseract',str(O/'ChatBox-Pro-QA3-Native-FHD.jpg'),'stdout','--psm','11'],stderr=subprocess.DEVNULL).decode();(O/'QA3-label-ocr.txt').write_text(txt);print('OCR',txt,flush=True)
except Exception as e:print('OCR unavailable',e)
