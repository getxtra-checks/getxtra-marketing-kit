from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random, math
O=Path(__file__).parent/'labels';O.mkdir(exist_ok=True)
FONT='/usr/share/fonts/truetype/artifacts/dm-sans/'
def font(size,b=True):return ImageFont.truetype(FONT+('DMSans_700Bold.ttf' if b else 'DMSans_400Regular.ttf'),size)
items=[
 ('tea','ASSAM','TEA','Strong & aromatic','250 g',('#283e2e','#f5da83','#214b33'), 'leaf'),
 ('rice','BASMATI','RICE','Long grain','1 kg',('#e8dfba','#6d2340','#99412d'), 'grain'),
 ('coffee','ROASTED','COFFEE','Ground coffee','200 g',('#3e211e','#f5c971','#72412a'), 'coffee'),
 ('turmeric','PURE','TURMERIC','Ground spice','100 g',('#c76710','#fff0b5','#a6450e'), 'spice'),
 ('masala','GARAM','MASALA','Traditional blend','100 g',('#7b2924','#f3dfb3','#b24f30'), 'spice'),
 ('oil','SUNFLOWER','OIL','Cooking oil','1 L',('#f9e8a1','#245c38','#d6a224'), 'sun'),
 ('cookies','BUTTER','COOKIES','Freshly baked','200 g',('#163e69','#f1e1b3','#286cab'), 'cookie'),
 ('oats','ROLLED','OATS','Whole grain','500 g',('#d2ba7e','#133e50','#52838b'), 'grain'),
 ('mango','MANGO','JUICE','Fruit drink','500 ml',('#fca419','#284b30','#fbe260'), 'fruit'),
 ('chips','POTATO','CHIPS','Classic salted','80 g',('#2056a4','#f9e5a0','#14346b'), 'chip'),
 ('milk','FRESH','MILK','Toned milk','500 ml',('#e8f0fb','#1d4f9f','#5496c8'), 'milk'),
 ('lentils','MASOOR','DAL','Red lentils','500 g',('#efb271','#8d302a','#b84a35'), 'grain'),
 ('soap','ALOE','SOAP','Gentle care','100 g',('#d3ede0','#285c49','#4ba57b'), 'leaf'),
 ('honey','NATURAL','HONEY','Flower honey','250 g',('#b48027','#fbefc7','#714720'), 'sun'),
]
for key,big1,big2,sub,wt,pal,icon in items:
 random.seed(key);bg,fg,alt=pal
 im=Image.new('RGB',(768,1024),bg);d=ImageDraw.Draw(im)
 d.rectangle((0,0,768,55),fill=alt);d.rectangle((0,969,768,1024),fill=alt)
 d.rounded_rectangle((38,72,730,952),radius=45,outline=fg,width=7)
 d.text((384,146),'CITY SELECT',font=font(41),fill=fg,anchor='mm')
 d.line((184,193,584,193),fill=fg,width=3)
 for title,yy in ((big1,282),(big2,395)):
  sz=110
  while d.textlength(title,font=font(sz))>660:sz-=2
  d.text((384,yy),title,font=font(sz),fill=fg,anchor='mm')
 # Graphic illustration rather than anonymous flat box
 d.ellipse((218,478,550,810),fill=alt,outline=fg,width=9)
 if icon in ('leaf','grain','coffee','spice','chip'):
  for i in range(48):
   cx=random.randint(250,517);cy=random.randint(515,779)
   if (cx-384)**2+(cy-644)**2>133**2:continue
   if icon=='leaf':d.ellipse((cx-18,cy-8,cx+23,cy+8),fill=('#86a658' if i%2 else '#d9d882'))
   elif icon=='grain':d.ellipse((cx-10,cy-5,cx+11,cy+5),fill=('#e7d9b1' if key!='lentils' else '#a73b28'))
   elif icon=='coffee':d.ellipse((cx-16,cy-11,cx+16,cy+11),fill='#50231b',outline='#bd8452',width=2);d.line((cx,cy-9,cx,cy+9),fill='#c18c66',width=2)
   elif icon=='spice':d.ellipse((cx-9,cy-7,cx+9,cy+7),fill='#f2b541' if key=='turmeric' else '#ed8a45')
   else:d.ellipse((cx-25,cy-12,cx+25,cy+12),fill='#e8c47b',outline='#c3994f')
 elif icon=='cookie':
  for x,y in [(330,600),(439,665),(367,720)]:
   d.ellipse((x-65,y-65,x+65,y+65),fill='#d9ad61',outline='#8f652c',width=6)
   for _ in range(13):
    xx=x+random.randint(-42,42);yy=y+random.randint(-42,42);d.ellipse((xx-6,yy-6,xx+6,yy+6),fill='#694027')
 elif icon=='fruit':
  d.ellipse((278,550,489,740),fill='#f8b323',outline='#e27920',width=8);d.ellipse((380,525,496,583),fill='#517b31')
 elif icon=='sun':
  d.ellipse((315,575,453,713),fill='#75401c'); 
  for j in range(14):
   a=j*math.tau/14;x=384+111*math.cos(a);y=644+111*math.sin(a);d.ellipse((x-23,y-23,x+23,y+23),fill='#f7da56')
 else:d.rounded_rectangle((304,540,464,744),18,fill='#eff8fb',outline='#7ba0cf',width=5)
 d.text((384,853),sub,font=font(39,False),fill=fg,anchor='mm')
 d.text((384,911),wt,font=font(43),fill=fg,anchor='mm')
 im.save(O/(key+'.png'))
print('Created',len(items),'detailed package labels')
