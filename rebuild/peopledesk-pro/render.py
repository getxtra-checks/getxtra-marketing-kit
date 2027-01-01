"""GetXTRA marketing rebuild, PeopleDesk Pro v10: real UI source assets only."""
from pathlib import Path
from collections import Counter
import argparse, asyncio, hashlib, json, math, os, random, re, shutil, subprocess, tempfile, wave
import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE=Path(__file__).resolve().parent; SPEC=json.loads((HERE/'content-v10.json').read_text())
INPUT=HERE/'input';OUT=Path(os.environ.get('PACK_OUTPUT',HERE/'output'));TMP=Path(os.environ.get('RUNNER_TEMP','/tmp'))/'gxpeopledesk-render';TMP.mkdir(parents=True,exist_ok=True)
BRANCHES=['youtube-videos','yt-shorts','instagram'];FOLDER=SPEC['folder'];PAL=SPEC['palette'];VOICE=SPEC['voice'];DISC=SPEC['disclosure']['caption'];S=48000
for b in BRANCHES:(OUT/b/FOLDER).mkdir(parents=True,exist_ok=True)
def cmd(*a):
    r=subprocess.run([str(x) for x in a],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    if r.returncode:raise RuntimeError('Media render failed: '+r.stderr.decode('utf8','replace')[-1000:])
def runout(*a):return subprocess.check_output([str(x) for x in a])
def duration(p):return float(runout('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def theme(c):return tuple(int(c[i:i+2],16) for i in (1,3,5)) if c.startswith('#') else c
DARK=theme(PAL['dark']);MINT=theme(PAL['mint']);GOLD=theme(PAL['accent']);WHITE=theme(PAL['white']);MUTE=(154,186,211)
def font(size,b=True):
    family='DejaVuSans'
    name=family+('-Bold.ttf' if b else '.ttf')
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+name,size)
def rr(d,b,r,fill,outline=None,w=1):d.rounded_rectangle(tuple(map(int,b)),r,fill,outline,width=w)
def fittext(d,text,w,size,b=True,minsize=20):
    while size>minsize and d.textlength(text,font=font(size,b))>w:size-=1
    return font(size,b)
def lines(d,text,w,size,b=True,maxlines=3):
    ss=text.split();ln=[];cur=''
    for s in ss:
        test=(cur+' '+s).strip()
        if cur and d.textlength(test,font=font(size,b))>w:ln.append(cur);cur=s
        else:cur=test
    if cur:ln.append(cur)
    if len(ln)>maxlines:return lines(d,text,w,size-3,b,maxlines)
    return ln,size
def block(d,x,y,text,w,size,color,b=True,maxlines=3,leading=1.12):
    ls,s=lines(d,text,w,size,b,maxlines)
    for j,line in enumerate(ls):d.text((x,y+j*round(s*leading)),line,font=font(s,b),fill=color)
    return y+round(len(ls)*s*leading)
def bg(w,h,key,accent):
    seed=int(hashlib.sha256(key.encode()).hexdigest()[:8],16)
    rng=np.random.default_rng(seed);yy,xx=np.mgrid[0:h,0:w]
    dark=np.array(DARK,dtype=float);a=np.array(accent,dtype=float)
    light=np.exp(-(((xx-w*.14)/(w*.54))**2+((yy-h*.33)/(h*.65))**2))
    halo=np.exp(-(((xx-w*.92)/(w*.48))**2+((yy-h*.78)/(h*.45))**2))
    pixels=np.stack([dark[k]+light*a[k]*.10+halo*a[k]*.055 for k in range(3)],axis=-1)+rng.normal(0,.50,(h,w,1))
    im=Image.fromarray(np.clip(pixels,0,255).astype('uint8'),'RGB');d=ImageDraw.Draw(im)
    # Corporate analytics aesthetic: abstract, non-data geometric lines and modular glass panels.
    lc=tuple(min(255,int(x*.22+17)) for x in accent)
    for x in range(0,w,86):d.line((x,0,x,h),fill=lc,width=1)
    for y in range(0,h,86):d.line((0,y,w,y),fill=lc,width=1)
    for k in range(4):
        off=k*34
        d.line((w*.69+off,0,w, h*.27-off),fill=tuple(int(v*.48) for v in accent),width=2)
    d.rounded_rectangle((22,22,w-22,h-22),radius=30,outline=tuple(int(v*.46) for v in accent),width=2)
    for j in range(3):
        x=w-228+j*65;d.rounded_rectangle((x,h-255-j*30,x+42,h-68),radius=12,outline=lc,width=2)
    return im
STYLES=['cinematic-urgency','technical-blueprint','day-in-the-life','myth-reveal','modular-mosaic','brand-reveal','analytics-lens','people-first','before-after','developer-inspect','checklist-motion','buyer-question','screen-tour','precision-zoom','decision-matrix','calm-editorial','fast-kinetic','sales-journey','urgent-story','technical-story','editorial','blueprint','timeline','myth','showcase','brand','data','calm','campaign','technical','checklist','faq','tour','tips','decision','people']
def accent(key,style):
    i=(STYLES.index(style) if style in STYLES else sum(map(ord,key)))%5
    return [MINT,GOLD,(149,178,255),(109,231,204),(201,166,245)][i]
def badge(d,w,y=125):
    x=w-380;rr(d,(x,y,w-66,y+76),18,(16,29,50),(76,146,184),2)
    rr(d,(x+14,y+15,x+60,y+61),11,GOLD);d.text((x+37,y+38),'AI',font=font(21),fill=DARK,anchor='mm')
    d.text((x+72,y+10),'AI-ASSISTED',font=font(26),fill=WHITE);d.text((x+72,y+44),'REAL PRODUCT UI',font=font(17),fill=MUTE)
def brand(d,w,y=130):
    logo=Image.open(INPUT/'screens'/'brand-logo.png').convert('RGBA')
    logo.thumbnail((335,88),Image.Resampling.LANCZOS)
    d._image.paste(logo,(65,y-10),logo)
    badge(d,w,y-2)
def screen(shot):
    p=INPUT/'screens'/f'{shot}.png'
    if not p.is_file():raise RuntimeError(f'Missing genuine screenshot: {shot}')
    return Image.open(p).convert('RGB')
def device(im,shot,box,ang=0,phone=False):
    src=screen(shot);x,y,w,h=map(int,box)
    phone=phone or src.height>src.width
    if phone:
        dh=h;dw=min(w,round(h*.475));frame=Image.new('RGBA',(dw,dh));dr=ImageDraw.Draw(frame)
        rr(dr,(0,0,dw-1,dh-1),max(15,dw//8),(13,27,25),(173,208,197),4)
        margin=max(8,dw//21);inside=src.resize((dw-2*margin,dh-2*margin),Image.Resampling.LANCZOS);m=Image.new('L',inside.size);ImageDraw.Draw(m).rounded_rectangle((0,0,inside.width-1,inside.height-1),radius=dw//12,fill=255)
        frame.paste(inside,(margin,margin),m);rr(dr,(dw*.38,margin*.65,dw*.62,margin*1.5),7,(9,16,13))
    else:
        dw=w;dh=int(w*.69);frame=Image.new('RGBA',(dw,dh));dr=ImageDraw.Draw(frame)
        rr(dr,(16,0,dw-17,dh-46),29,(13,24,24),(146,180,168),3)
        imagebox=(30,14,dw-30,dh-64);inside=src.resize((imagebox[2]-imagebox[0],imagebox[3]-imagebox[1]),Image.Resampling.LANCZOS)
        m=Image.new('L',inside.size);ImageDraw.Draw(m).rounded_rectangle((0,0,inside.width-1,inside.height-1),11,fill=255);frame.paste(inside,(30,14),m)
        dr.polygon([(16,dh-47),(dw-16,dh-47),(dw-1,dh-11),(2,dh-11)],fill=(149,170,165))
        dr.line((3,dh-10,dw-4,dh-10),fill=(220,235,226),width=3);dr.rounded_rectangle((dw*.43,dh-46,dw*.57,dh-38),3,fill=(52,74,71))
    if ang:frame=frame.rotate(ang,Image.Resampling.BICUBIC,expand=True)
    px=x+(w-frame.width)//2;py=y+(h-frame.height)//2
    im.paste(frame,(px,py),frame)
def style_variant(style):
    return (STYLES.index(style) if style in STYLES else sum(map(ord,style)))%6
def browser_panel(im,shot,box,crop=None,angle=0,label=None):
    src=screen(shot);x,y,w,h=map(int,box)
    if crop:src=src.crop(tuple(int(v*dim) for v,dim in zip(crop,[src.width,src.height,src.width,src.height])))
    bx=Image.new('RGBA',(w,h));d=ImageDraw.Draw(bx)
    rr(d,(0,0,w-1,h-1),28,(12,24,42),(95,151,207),3)
    rr(d,(9,9,w-10,48),13,(26,55,86))
    for i,col in enumerate([(245,166,94),(110,216,171),(188,215,207)]):d.ellipse((23+i*21,23,35+i*21,35),fill=col)
    d.text((88,29),label or 'ACTUAL PRODUCT UI',font=fittext(d,label or 'ACTUAL PRODUCT UI',w-112,23,minsize=15),fill=MUTE,anchor='lm')
    avail=(w-20,h-65);src.thumbnail(avail,Image.Resampling.LANCZOS)
    px=(w-src.width)//2;py=54+(h-65-src.height)//2;bx.paste(src,(px,py))
    if angle:bx=bx.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    im.paste(bx,(x+(w-bx.width)//2,y+(h-bx.height)//2),bx)
def art(item,idx,scenes,headline,sub,shot,cover=False,platform=''):
    w,h=1080,1920;style=item['style'];a=accent(item['key'],style);im=bg(w,h,item['key']+style+str(idx),a);d=ImageDraw.Draw(im);brand(d,w)
    rr(d,(65,255,1015,258),2,(67,111,155));rr(d,(65,255,65+int(950*(idx+1)/max(1,scenes)),260),2,a)
    label=item['feature'].upper();rr(d,(65,296,980,350),18,(20,43,68),(65,115,158),1);d.text((85,323),label,font=fittext(d,label,870,24,minsize=17),fill=a,anchor='lm')
    variant=style_variant(style)
    if screen(shot).height>screen(shot).width:
        y=block(d,68,385,headline,935,75,WHITE,maxlines=3)
        d.line((68,y+20,1010,y+20),fill=a,width=3)
        top=max(670,y+45)
        device(im,shot,(510,top,450,810),ang=-4,phone=True)
        d=ImageDraw.Draw(im)
        rr(d,(65,top+35,462,top+275),28,(18,48,78),(95,160,207),2)
        block(d,90,top+64,'EMPLOYEE PORTAL',342,40,GOLD,maxlines=2)
        block(d,90,top+160,'Real mobile UI',342,29,WHITE,b=False,maxlines=2)
        rr(d,(65,top+310,462,top+530),28,(19,41,65),(95,160,207),2)
        block(d,90,top+338,sub,340,34,WHITE,maxlines=3)
        block(d,90,top+450,'Browser demo',340,24,a,b=False,maxlines=2)
        d.line((67,1565,1013,1565),fill=(49,86,134),width=2)
        d.text((68,1595),'PeopleDesk Pro  •  Employee self-service',font=font(32),fill=WHITE)
        if platform:d.text((68,1647),platform.upper(),font=font(23),fill=a)
        d.text((68,1750),'MOBILE WEB UI  ·  FICTIONAL DEMO DATA',font=font(23,False),fill=MUTE)
        return im
    if variant==0: # Cinematic product theatre.
        y=block(d,68,386,headline,930,86 if cover or idx==0 else 74,WHITE,maxlines=3)
        y=block(d,71,y+18,sub,915,33,a,b=False,maxlines=3);d.rounded_rectangle((70,y+18,380,y+25),3,fill=a)
        device(im,shot,(45,max(675,y+42),985,720),ang=-4)
        if shot=='website':device(im,'mobile-dashboard',(692,1110,308,590),ang=-6,phone=True) if (INPUT/'screens'/'mobile-dashboard.png').is_file() else None
    elif variant==1: # Technical blueprint with full browser canvas, not a device mockup.
        d.text((70,377),'TECH / 0'+str(idx+1),font=font(27),fill=a)
        y=block(d,70,433,headline,934,79,WHITE,maxlines=3)
        d.line((70,y+25,995,y+25),fill=a,width=3)
        top=max(690,y+55);browser_panel(im,shot,(55,top,970,630),label='NATIVE BROWSER SCREEN')
        d=ImageDraw.Draw(im)
        for j,tx in enumerate(['HR WORKSPACE','LOCAL DEMO','V10.0.0']):
            x=65+j*320;rr(d,(x,1401,x+295,1470),14,(22,53,79),(88,152,189),2);d.text((x+16,1435),tx,font=fittext(d,tx,260,26),fill=a,anchor='lm')
        block(d,70,1490,sub,915,29,MUTE,maxlines=2)
    elif variant==2: # Editorial story with a vertical chapter spine and a second native detail.
        d.line((85,400,85,1450),fill=a,width=3)
        d.ellipse((68,395,102,429),fill=a);d.text((123,396),f'CHAPTER 0{idx+1}',font=font(27),fill=a)
        y=block(d,125,455,headline,865,76,WHITE,maxlines=3)
        y=block(d,127,y+17,sub,865,32,MUTE,b=False,maxlines=2)
        top=max(685,y+38);browser_panel(im,shot,(126,top,865,535),label='HR WORKSPACE')
        d=ImageDraw.Draw(im);d.ellipse((69,1248,101,1280),fill=a);rr(d,(125,1245,985,1475),26,(15,37,60),(71,123,166),2)
        d.text((155,1280),'REAL EXPERIENCE',font=font(29),fill=a)
        block(d,155,1332,sub,802,42,WHITE,maxlines=2)
    elif variant==3: # Question / answer stage with large typography and direct UI evidence.
        d.rounded_rectangle((66,389,1013,686),radius=30,fill=(38,28,19),outline=GOLD,width=2)
        d.text((93,419),'QUESTION',font=font(30),fill=GOLD)
        block(d,93,474,headline,884,65,WHITE,maxlines=2)
        browser_panel(im,shot,(70,716,940,617),label='ACTUAL SOFTWARE SCREEN')
        d=ImageDraw.Draw(im);d.rounded_rectangle((66,1358,1013,1497),radius=29,fill=(17,50,79),outline=MINT,width=2)
        d.text((90,1376),'THE PRACTICAL ANSWER',font=font(26),fill=MINT)
        block(d,90,1421,sub,872,34,WHITE,maxlines=2)
    elif variant==4: # Modular mosaic; a wide actual panel and a second distinct UI preview.
        y=block(d,68,384,headline,920,78,WHITE,maxlines=3)
        block(d,70,y+14,sub,900,30,a,b=False,maxlines=2)
        top=max(710,y+103);browser_panel(im,shot,(49,top,930,575),angle=-2,label='FEATURE 0'+str(idx+1))
        other=item['shots'][(idx+1)%len(item['shots'])]
        if (INPUT/'screens'/f'{other}.png').is_file():
            if screen(other).height>screen(other).width:device(im,other,(650,1120,346,450),ang=-5,phone=True)
            else:browser_panel(im,other,(426,1110,584,388),angle=5,label='NEXT MODULE')
        d=ImageDraw.Draw(im);rr(d,(66,1347,396,1508),22,(22,52,79),(72,137,190),2);block(d,87,1376,'ACTUAL UI\nMODULE 0'+str(idx+1),290,30,a,maxlines=3)
    else: # Precision detail magnification of the actual software capture.
        d.text((68,385),'FOCUS / 0'+str(idx+1),font=font(29),fill=a)
        y=block(d,68,444,headline,931,78,WHITE,maxlines=3)
        browser_panel(im,shot,(55,max(685,y+48),970,525),label='REAL SCREEN')
        d=ImageDraw.Draw(im);d.line((550,1210,550,1250),fill=a,width=3)
        browser_panel(im,shot,(175,1135,835,310),crop=(.16,.17,.94,.76),label='MAGNIFIED REAL DETAIL')
        d=ImageDraw.Draw(im);rr(d,(67,1190,174,1285),17,(18,44,74),a,2);d.text((120,1236),'+',font=font(46),fill=a,anchor='mm')
        block(d,68,1470,sub,950,29,MUTE,maxlines=2)
    d=ImageDraw.Draw(im);d.line((67,1565,1013,1565),fill=(49,86,134),width=2)
    d.text((68,1595),'PeopleDesk Pro  •  HR & Payroll Software',font=font(32),fill=WHITE)
    if platform:d.text((68,1647),platform.upper(),font=font(23),fill=a)
    d.text((68,1750),'ACTUAL PRODUCT UI  ·  DEMO DATA',font=font(23,False),fill=MUTE)
    return im
def cta_art(item):
    im=bg(1080,1920,item['key']+'cta',MINT);d=ImageDraw.Draw(im);brand(d,1080)
    d.text((65,330),'PEOPLE',font=fittext(d,'PEOPLE',920,122),fill=WHITE);d.text((65,482),'DESK PRO.',font=fittext(d,'DESK PRO.',920,116),fill=MINT)
    block(d,72,650,'HR, Payroll & Attendance Management Software',900,54,WHITE,maxlines=2)
    device(im,item['shots'][0],(68,800,942,680),ang=-3)
    d=ImageDraw.Draw(im);rr(d,(70,1530,1010,1680),34,MINT);d.text((102,1570),'COMMENT GETXTRA',font=fittext(d,'COMMENT GETXTRA',860,54),fill=DARK);d.text((105,1630),'Link in bio • Explore the product',font=font(31,False),fill=DARK)
    d.text((70,1760),'ACTUAL UI • DEMO DATA',font=font(23,False),fill=MUTE)
    return im
async def speech(text,out,rate='+12%'):
    # Respect temporary provider throttling. Keep the explicitly requested Microsoft voice.
    for attempt in range(6):
        try:
            await asyncio.sleep(4 if attempt==0 else min(120,15*2**(attempt-1)))
            c=edge_tts.Communicate(text,VOICE,rate=rate,pitch='-2Hz',max_retries=1,connect_timeout=20,receive_timeout=60)
            await c.save(str(out))
            assert out.stat().st_size>1500 and duration(out)>.5
            return
        except Exception as e:
            print('Voice request temporarily unsuccessful',type(e).__name__,'attempt',attempt+1,flush=True)
            if attempt==5:raise
def tts(text,path,rate='+12%'):
    cache=TMP/'voice-cache';cache.mkdir(exist_ok=True)
    key=hashlib.sha256((VOICE+'|'+rate+'|'+text).encode()).hexdigest()
    hit=cache/(key+'.mp3')
    if hit.is_file():shutil.copyfile(hit,path);return
    asyncio.run(speech(text,path,rate));shutil.copyfile(path,hit)
def wav_read(path):
    data=runout('ffmpeg','-v','error','-i',path,'-vn','-f','s16le','-ac','1','-ar',str(S),'-')
    return np.frombuffer(data,dtype='<i2').astype(np.float32)/32768.
def soundmix(sc,total,path,seed):
    n=round(total*S);out=np.zeros((n,2),np.float32);rng=np.random.default_rng(seed)
    # Original subdued ambient tone and short synthesized transitions, never sampled music.
    t=np.arange(n,dtype=np.float32)/S;env=np.minimum(1,t/.45)*np.minimum(1,(total-t)/.75)
    grain=rng.standard_normal(n).astype(np.float32)
    grain=np.convolve(grain,np.ones(41)/41,'same')*.008*env
    out[:,0]+=grain;out[:,1]+=grain
    for start,voice in sc:
        a=wav_read(voice);rms=np.sqrt(np.mean(a*a));a*=min(2.5,.115/(rms+1e-8));peak=np.max(np.abs(a));a*=min(1,.83/(peak+1e-8))
        i=round((start+.12)*S);length=min(len(a),n-i)
        if length>0:out[i:i+length]+=a[:length,None]*.78
        if start>0:
            ns=round(.32*S);t0=np.arange(ns)/S;z=rng.standard_normal(ns);z=np.convolve(z,np.ones(11)/11,'same');x=z*np.sin(np.pi*t0/.32)**2*.024;j=max(0,round((start-.15)*S));nn=min(ns,n-j);out[j:j+nn]+=x[:nn,None]
    out=np.clip(out,-.94,.94);pcm=(out*32767).astype('<i2')
    with wave.open(str(path),'wb') as m:m.setnchannels(2);m.setsampwidth(2);m.setframerate(S);m.writeframes(pcm.tobytes())
def scene_video(jpg,dur,out,variant):
    n=max(2,round(dur*30));wave=1 if variant%2 else -1
    # Smooth camera drift and focus push on each actual UI composition; titles are safe-margin.
    x="iw/2-iw/zoom/2";y="ih/2-ih/zoom/2"
    z=f"1.0+0.035*(on/{max(n-1,1)})" if wave>0 else f"1.035-0.035*(on/{max(n-1,1)})"
    vf=f"scale=1440:2560,zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=1080x1920:fps=30,format=yuv420p"
    cmd('ffmpeg','-v','error','-y','-i',jpg,'-vf',vf,'-frames:v',str(n),'-c:v','libx264','-crf','20','-preset','veryfast','-threads','2',out)
def first_visible(src):
    # Drop only the blank browser startup frames from genuine screen captures.
    raw=runout('ffmpeg','-v','error','-i',src,'-t','3','-vf','fps=8,scale=120:68','-f','rawvideo','-pix_fmt','rgb24','-')
    arr=np.frombuffer(raw,dtype=np.uint8)
    frame=120*68*3
    if len(arr)<frame:return 0
    a=arr[:len(arr)//frame*frame].reshape((-1,68,120,3))
    valid=[np.std(f)>18 and np.mean(np.min(f,axis=-1)<170)>.06 for f in a]
    for i in range(len(valid)-1):
        if valid[i] and valid[i+1]:return (i+1)/8
    return 0
def live_insert(item,idx,headline,sub,shot,dur,out):
    """Actual browser screen motion inside a fresh product-specific editorial scene."""
    src=INPUT/'videos'/f'{shot}.webm'
    if not src.is_file():return False
    W,H=1080,1920;a=accent(item['key'],item['style']);im=bg(W,H,item['key']+'live'+str(idx),a);d=ImageDraw.Draw(im);brand(d,W)
    d.text((68,291),f'LIVE WORKFLOW  /  {idx+1:02d}',font=font(26),fill=a)
    y=block(d,65,360,headline,950,74,WHITE,maxlines=3)
    block(d,67,y+20,sub,938,32,MUTE,b=False,maxlines=2)
    portrait=screen(shot).height>screen(shot).width
    if portrait:
        bx,by,bw,bh=340,max(700,y+120),400,820
        rr(d,(bx-14,by-16,bx+bw+14,by+bh+16),46,(9,18,31),a,3)
        d.text((66,by+95),'EMPLOYEE',font=font(30),fill=GOLD)
        d.text((66,by+143),'MOBILE WEB',font=font(29),fill=WHITE)
    else:
        bx,by,bw,bh=65,max(720,y+145),950,535
        rr(d,(bx-9,by-60,bx+bw+9,by+bh+14),24,(12,24,44),a,3)
        rr(d,(bx-1,by-50,bx+bw,by-9),10,(32,60,93))
        for j,col in enumerate([GOLD,MINT,(176,190,223)]):d.ellipse((bx+15+j*22,by-36,bx+27+j*22,by-24),fill=col)
        d.text((bx+91,by-29),'ACTUAL NATIVE BROWSER RECORDING',font=font(19),fill=WHITE,anchor='lm')
    d.line((65,1565,1015,1565),fill=(72,120,168),width=2)
    d.text((68,1595),'PeopleDesk Pro  •  HR workflow',font=font(32),fill=WHITE)
    d.text((68,1750),'REAL UI  ·  FICTIONAL DEMO DATA',font=font(23,False),fill=MUTE)
    bgfile=out.with_suffix('.jpg');im.save(bgfile,quality=90)
    n=round(dur*30);seek=first_visible(src);extra=max(0,dur-(duration(src)-seek))+0.6
    vf=f"[1:v]scale={bw}:{bh}:force_original_aspect_ratio=decrease,pad={bw}:{bh}:(ow-iw)/2:(oh-ih)/2:color=0x14243b,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration={extra:.3f}[capture];[0:v][capture]overlay={bx}:{by}:shortest=1,format=yuv420p[v]"
    cmd('ffmpeg','-v','error','-y','-loop','1','-i',bgfile,'-ss',str(seek),'-i',src,'-filter_complex',vf,'-map','[v]','-an','-r','30','-frames:v',str(n),'-c:v','libx264','-crf','22','-maxrate','1600k','-bufsize','3200k','-preset','veryfast','-threads','2',out)
    return True
def concat_video(paths,out):
    f=out.with_suffix('.list.txt');f.write_text(''.join("file '"+str(p.resolve()).replace("'","'\\''")+"'\n" for p in paths));cmd('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f,'-c:v','copy',out);f.unlink()
def textwrite(p,s):p.write_text(s.strip()+'\n',encoding='utf-8')
def captions(item,kind,folder):
    k=item['key'];kw=', '.join(item['keywords']);tags='#PeopleDeskPro #HRMS #Payroll #GetXTRA'
    core=f"{item['hook']}\n\n"+'\n'.join('• '+p for p in item['points'] if p)+f"\n\nComment GETXTRA and explore the demo. Link in bio.\n{DISC}\n{tags}"
    if kind=='short':
        textwrite(folder/f'{k}.txt',f"TITLE: {item['hook']} | PeopleDesk Pro #Shorts\nDESCRIPTION:\n{core}\n\nKeywords: {kw}")
        (folder/f'{k}-seo.json').write_text(json.dumps({'title':item['hook']+' | PeopleDesk Pro #Shorts','description':core,'tags':item['keywords'],'keywords':item['keywords'],'caption':core,'ai_disclosure':True},ensure_ascii=False,indent=2))
    else:
        textwrite(folder/f'{k}-caption.txt',core)
        fb=f"{item['feature']} | PeopleDesk Pro — By GetXTRA\n\n"+'\n'.join(item['points'])+f"\n\nSee the actual product demo. Comment GETXTRA for the link.\n{DISC}\n{tags}"
        textwrite(folder/f'{k}-fb.txt',fb)
def short_render(item,kind):
    k=item['key'];folder=OUT/('yt-shorts' if kind=='short' else 'instagram')/FOLDER
    work=TMP/k;work.mkdir(exist_ok=True)
    voice=item['voice'];sc=[];paths=[];start=0
    for i,say in enumerate(voice):
        shot=item['shots'][min(i,len(item['shots'])-1)]
        title=item['hook'] if i==0 else item['points'][min(i,len(item['points'])-1)]
        sub=item['feature'] if i==0 else 'Real product UI · demo environment'
        im=art(item,i,len(voice)+1,title,sub,shot);jpg=work/f'{i}.jpg';im.save(jpg,quality=89)
        if i==0:shutil.copyfile(jpg,folder/f'{k}-cover.jpg')
        audio=work/f'{i}.mp3';tts(say,audio);dur=max(4.7 if kind!='story' else 4.0,duration(audio)+.25);dur=math.ceil(dur*30)/30
        vid=work/f'{i}.mp4'
        if i==0 or not live_insert(item,i,title,sub,shot,dur,vid):scene_video(jpg,dur,vid,i+style_variant(item['style']))
        paths.append(vid);sc.append((start,audio));start+=dur
    if kind!='story':
        im=cta_art(item);jpg=work/'cta.jpg';im.save(jpg,quality=89)
        audio=work/'cta.mp3';tts('पीपल डेस्क प्रो, बाय गेट एक्स्ट्रा। जानकारी के लिए कमेंट करें, गेट एक्स्ट्रा।',audio,rate='+15%')
        dur=math.ceil(max(4.8,duration(audio)+.25)*30)/30;vid=work/'cta.mp4';scene_video(jpg,dur,vid,2);paths.append(vid);sc.append((start,audio));start+=dur
    merged=work/'silent.mp4';concat_video(paths,merged);snd=work/'mix.wav';soundmix(sc,start,snd,sum(map(ord,k)))
    cmd('ffmpeg','-v','error','-y','-i',merged,'-i',snd,'-c:v','copy','-c:a','aac','-b:a','160k','-t',f'{start:.3f}','-metadata','comment='+DISC,'-movflags','+faststart',folder/f'{k}.mp4')
    if kind!='short':
        for platform in ['ig','fb']:
            im=art(item,0,4,item['hook'],item['feature'],item['shots'][0],cover=True,platform='Instagram' if platform=='ig' else 'Facebook')
            im.save(folder/f'{k}-{platform}-cover.jpg',quality=89)
    captions(item,kind,folder)
def post_render(item):
    k=item['key'];folder=OUT/'instagram'/FOLDER;a=accent(k,item['style']);variant=style_variant(item['style'])
    assert len(item['slide_shots'])==7 and len(item['slide_notes'])==5
    for i in range(7):
        im=bg(1080,1350,k+str(i),a);d=ImageDraw.Draw(im);brand(d,1080,74)
        label=item['feature'].upper();rr(d,(62,178,1012,226),16,(20,43,68),(66,112,160));d.text((81,202),label,font=fittext(d,label,900,23),fill=a,anchor='lm')
        title=item['hook'] if i==0 else item['points'][i-1] if i<6 else 'Explore PeopleDesk Pro'
        note=item['feature'] if i==0 else item['slide_notes'][i-1] if i<6 else 'Actual product demo. Comment GETXTRA for information.'
        shot=item['slide_shots'][i]
        if screen(shot).height>screen(shot).width:
            yy=block(d,64,275,title,950,66,WHITE,maxlines=2)
            top=max(460,yy+18)
            device(im,shot,(540,top,360,600),ang=-3,phone=True)
            d=ImageDraw.Draw(im)
            rr(d,(67,top+25,500,top+460),26,(18,46,76),(81,145,198),2)
            block(d,94,top+65,'EMPLOYEE PORTAL',378,39,GOLD,maxlines=2)
            block(d,94,top+180,'Responsive browser UI',378,37,WHITE,maxlines=3)
            block(d,94,top+320,'Fictional data • local demo',378,26,a,b=False,maxlines=3)
        elif variant==0: # Screen-first cinematic editorial
            yy=block(d,64,275,title,950,72 if i==0 else 66,WHITE,maxlines=2);d.rounded_rectangle((64,yy+10,380,yy+17),4,fill=a)
            top=max(475,yy+35);browser_panel(im,shot,(64,top,952,max(430,1060-top)),label='ACTUAL PRODUCT UI')
        elif variant==1: # Developer blueprint
            d.text((65,264),'TECH / '+f'{i+1:02d}',font=font(22),fill=a)
            yy=block(d,65,310,title,948,69,WHITE,maxlines=2);d.line((64,yy+19,1010,yy+19),fill=a,width=3)
            top=max(470,yy+33);browser_panel(im,shot,(65,top,950,max(430,1045-top)),label='NATIVE SOFTWARE SCREEN')
        elif variant==2: # Timeline/card story
            d.line((82,281,82,1065),fill=a,width=3);d.ellipse((65,276,99,310),fill=a)
            d.text((128,274),f'SLIDE {i+1:02d}',font=font(24),fill=a)
            yy=block(d,125,326,title,882,69,WHITE,maxlines=2)
            top=max(472,yy+27);browser_panel(im,shot,(126,top,878,max(430,1050-top)),label='REAL UI')
        elif variant==3: # FAQ / myth response
            rr(d,(63,255,1016,466),25,(37,29,23),GOLD,2);d.text((91,278),'QUESTION' if i==0 else 'IN PRACTICE',font=font(23),fill=GOLD)
            block(d,91,333,title,880,62,WHITE,maxlines=2);browser_panel(im,shot,(61,488,958,560),label='ACTUAL ANSWER / SOFTWARE UI')
        elif variant==4: # Product showcase, dual panels only as an actual same-screen magnification
            yy=block(d,68,275,title,920,70,WHITE,maxlines=2);d.line((65,yy+17,1010,yy+17),fill=a,width=2)
            top=max(470,yy+30);browser_panel(im,shot,(68,top,940,max(400,1035-top)),angle=-1,label='FEATURE '+f'{i+1:02d}')
            if i==0:device(im,shot,(700,750,285,340),ang=4,phone=screen(shot).height>screen(shot).width)
        else: # Precision detail, label the genuine cropped UI explicitly.
            d.text((70,266),'FOCUS / '+f'{i+1:02d}',font=font(23),fill=a)
            yy=block(d,66,312,title,945,65,WHITE,maxlines=2);top=max(465,yy+37)
            browser_panel(im,shot,(67,top,947,360),label='REAL SCREEN')
            browser_panel(im,shot,(267,top+285,735,295),crop=(.14,.15,.96,.79),label='MAGNIFIED DETAIL')
        d=ImageDraw.Draw(im)
        if i==6:
            rr(d,(65,1082,1010,1213),24,MINT);d.text((90,1100),'COMMENT GETXTRA  •  LINK IN BIO',font=fittext(d,'COMMENT GETXTRA  •  LINK IN BIO',900,36),fill=DARK);block(d,90,1154,note,880,26,DARK,b=False,maxlines=2)
        else:
            rr(d,(65,1082,1010,1213),24,(20,43,68),(66,112,160),2);block(d,91,1097,note,895,30,WHITE,b=False,maxlines=3)
        d.text((67,1268),f'{i+1}/7  ·  ACTUAL PRODUCT UI  •  DEMO DATA',font=font(22,False),fill=MUTE)
        im.save(folder/f'{k}-{i+1}.jpg',quality=89)
    captions(item,'post',folder)
def long_art(head,sub,shot,closing=False):
    im=bg(1920,1080,head,MINT);d=ImageDraw.Draw(im)
    d.text((75,63),'PeopleDesk Pro  ·  BY GETXTRA',font=font(37),fill=WHITE);badge(d,1920,54)
    y=block(d,70,238,head,850,91,WHITE,maxlines=3);block(d,73,y+25,sub,820,34,MINT,maxlines=3)
    device(im,shot,(900,225,955,700),ang=-3)
    d=ImageDraw.Draw(im);d.text((74,930),'ACTUAL SOFTWARE UI  •  LOCAL DEMO DATA',font=font(29),fill=MUTE)
    return im
def long_scene(src,start,end,dur,head,out):
    # Real original capture, no reconstructed UI or synthetic screen recording.
    w,h=1920,1080;ov=Image.new('RGBA',(w,h));d=ImageDraw.Draw(ov)
    d.rounded_rectangle((22,12,1160,64),14,fill=(13,28,49,255));d.text((39,37),head,font=fittext(d,head,1100,28),fill=WHITE,anchor='lm')
    badge(d,w,4);d.text((22,1059),'RECORDED FROM REAL PEOPLEDESK PRO • LOCAL DEMO',font=font(16,False),fill=(175,215,245),anchor='ls')
    png=out.with_suffix('.png');ov.save(png)
    length=max(.3,end-start);hold=max(0,dur-length)+.50;nframes=round(dur*30)
    vf=f"[0:v]scale=1600:900:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:72:color=0x101d31,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration={hold:.3f},trim=end_frame={nframes},setpts=N/(30*TB)[base];[base][1:v]overlay=0:0:format=auto,format=yuv420p[v]"
    cmd('ffmpeg','-v','error','-y','-ss',str(start),'-t',str(length),'-i',src,'-i',png,'-filter_complex',vf,'-map','[v]','-c:v','libx264','-preset','veryfast','-crf','23','-maxrate','2M','-bufsize','4M','-threads','2','-r','30','-fps_mode','cfr','-frames:v',str(nframes),out)
def long_card(im,d,out):
    jpg=out.with_suffix('.jpg');im.save(jpg,quality=89)
    cmd('ffmpeg','-v','error','-y','-loop','1','-i',jpg,'-t',str(d),'-c:v','libx264','-preset','veryfast','-crf','23','-maxrate','2M','-bufsize','4M','-threads','2','-r','30','-pix_fmt','yuv420p',out)
def mmss(t):t=int(t);return f'{t//60}:{t%60:02d}'
def render_long(item):
    key=item['key'];folder=OUT/'youtube-videos'/FOLDER;work=TMP/key;work.mkdir(exist_ok=True)
    filename=FOLDER if key=='video' else FOLDER+'-02';suffix='' if key=='video' else '-02'
    head='Actual Features Walkthrough' if key=='video' else 'Fresh Installation Walkthrough'
    thumbshot='dashboard' if key=='video' else 'install-requirements'
    welcome=long_art(head,'PeopleDesk Pro v10.0.0 • Genuine native screen recordings',thumbshot)
    welcome.resize((1280,720),Image.Resampling.LANCZOS).save(folder/f'thumbnail{suffix}.png')
    welcome.resize((1280,720),Image.Resampling.LANCZOS).save(folder/f'thumbnail-welcome{suffix}.png')
    closing=long_art('Explore PeopleDesk Pro','Comment GETXTRA • Link in bio',thumbshot,True)
    closing.resize((1280,720),Image.Resampling.LANCZOS).save(folder/f'thumbnail-ending{suffix}.png')
    voices=[];paths=[];t=0;chapters=[]
    # Welcome/ending cards bookend an otherwise genuine screen-recorded presentation.
    intro=work/'intro.mp3'
    tts('स्कूल चलाने के लिए कितने रजिस्टर बदलते हैं? एडुनोवा का वास्तविक डेमो देखिए।' if key=='video' else 'अपने सर्वर पर एच आर और पेरोल कैसे सेट अप करें? आज वास्तविक इंस्टॉलेशन देखते हैं।',intro,rate='+5%')
    intro_d=math.ceil(max(4,duration(intro)+.4)*30)/30
    v=work/'00-welcome.mp4';long_card(welcome,intro_d,v);paths.append(v);voices.append((0,intro));chapters.append((0,'Introduction'));t=intro_d
    for i,entry in enumerate(item['chapters'],1):
        ident,label,say=entry;audio=work/f'{i:02d}.mp3';tts(say,audio,rate='+5%')
        src=INPUT/'videos'/f'{ident}.webm';assert src.is_file(),ident;start=first_visible(src) if key=='video' else 0;end=duration(src)
        dur=math.ceil(max(7.0 if key=='video' else 11.0,end-start,duration(audio)+.40)*30)/30
        v=work/f'{i:02d}.mp4';long_scene(src,start,end,dur,label,v);paths.append(v);voices.append((t,audio));chapters.append((t,label));t+=dur
    outro=work/'outro.mp3';tts('अपनी कंपनी के लिए पीपल डेस्क प्रो का लाइव डेमो और इंस्टॉलेशन गाइड देखें। बाय गेट एक्स्ट्रा।',outro,rate='+5%')
    outro_d=math.ceil(max(5,duration(outro)+.4)*30)/30
    v=work/'99-ending.mp4';long_card(closing,outro_d,v);paths.append(v);voices.append((t,outro));t+=outro_d
    silent=work/'silent.mp4';concat_video(paths,silent);snd=work/'mix.wav';soundmix(voices,t,snd,sum(map(ord,key)))
    video_kbps=max(110,min(420,int(9_800_000*8/t/1000)-80))
    passlog=work/'encode-pass'
    cmd('ffmpeg','-v','error','-y','-i',silent,'-map','0:v:0','-c:v','libx264','-preset','slow','-b:v',f'{video_kbps}k','-pass','1','-passlogfile',passlog,'-an','-f','null','/dev/null')
    cmd('ffmpeg','-v','error','-y','-i',silent,'-i',snd,'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','slow','-b:v',f'{video_kbps}k','-pass','2','-passlogfile',passlog,'-c:a','aac','-b:a','80k','-t',f'{t:.3f}','-metadata','comment='+DISC,'-movflags','+faststart',folder/f'{filename}.mp4')

    chaptertext='\n'.join(f'{mmss(s)} {l}' for s,l in chapters);textwrite(folder/f'youtube-metadata{suffix}.txt',f"TITLE\n{item['title']}\n\nDESCRIPTION\n{item['description']}\n{DISC}\nComment GETXTRA. Link in bio.\n\nCHAPTERS\n{chaptertext}\n\nTAGS\n{', '.join(item['keywords'])}\n\nHASHTAGS\n#PeopleDeskPro #HRMS #Payroll #GetXTRA\n\nTHUMBNAIL TEXT\n{head}\n\nPINNED COMMENT\nSee the actual demo and installation guide. Comment GETXTRA for the product link.")
def main():
    p=argparse.ArgumentParser();p.add_argument('group');args=p.parse_args();g=args.group
    groups={'shorts':SPEC['shorts'],'stories':SPEC['stories'],'long-features':[SPEC['long'][0]],'long-install':[SPEC['long'][1]]}
    for n in range(4):groups[f'reels-{n+1}']=SPEC['reels'][n*4:n*4+4];groups[f'posts-{n+1}']=SPEC['posts'][n*4:n*4+4]
    for item in groups[g]:
        if g.startswith('long'):render_long(item)
        elif g.startswith('posts'):post_render(item)
        else:short_render(item,'short' if g=='shorts' else 'story' if g=='stories' else 'reel')
        print('COMPLETE',item['key'],flush=True)
if __name__=='__main__':main()
