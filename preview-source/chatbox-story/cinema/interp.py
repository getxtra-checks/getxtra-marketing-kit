from pathlib import Path
import subprocess,sys
P=Path(__file__).resolve().parent
for name,n in [('wide',5),('phone',3),('end',4),('walk',10)]:
 if not (P/'plates'/f'{name}-{n-1:02}.png').exists():continue
 o=P/'smooth-oidn';o.mkdir(exist_ok=True)
 if len(list(o.glob(name+'-*.png')))>=25:continue
 for i in range(n):
  src=P/'plates'/f'{name}-{i:02}.png';dst=P/'oidn-plates'/src.name
  if not dst.exists():
   from denoise import denoise
   denoise(src)
 # interpolate real render camera positions with motion-compensated optical motion.
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-filter_threads','2','-framerate',str(n-1),'-start_number','0','-i',str(P/'oidn-plates'/f'{name}-%02d.png'),'-vf','tpad=stop_mode=clone:stop_duration=0.6,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1','-frames:v','25',str(o/f'{name}-%02d.png')],check=True)
 print(name,len(list(o.glob(name+'-*.png'))),flush=True)
