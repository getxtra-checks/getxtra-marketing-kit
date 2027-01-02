import bpy, math, os, sys, json, random
from pathlib import Path
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).parent))
import actors as a
P=Path(__file__).parent/'cinema'; O=P/'plates';O.mkdir(exist_ok=True)
a.clear(); sc=bpy.context.scene
random.seed(22)
def mat(n,c,metal=0,rough=.55,emission=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1)
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if emission:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emission
 return m
wall=mat('Warm plaster',(.34,.28,.20));floor=mat('Travertine',(.20,.18,.15),rough=.48);wood=mat('Walnut',(.15,.075,.032));oak=mat('Oak edges',(.32,.17,.073));navy=mat('Midnight steel',(.027,.055,.064),.25);gold=mat('Brushed brass',(.56,.29,.075),.7);cream=mat('Ivory cartons',(.63,.58,.46));black=mat('Phone graphite',(.018,.022,.027),.6,.2);screen=mat('Phone screen',(.03,.15,.12),0,.2,1.0);ivory=mat('Ivory typography',(.82,.79,.65),0,.4,.15)
colors=[mat('Product '+str(i),c) for i,c in enumerate([(.19,.31,.22),(.46,.23,.09),(.55,.52,.42),(.075,.19,.23),(.29,.12,.10),(.30,.27,.19)])]
def box(n,loc,dim,m,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:mod=o.modifiers.new('Soft edges','BEVEL');mod.width=bevel;mod.segments=2;mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def label(n,txt,loc,sz,m,rotation=(math.pi/2,0,0)):
 bpy.ops.object.text_add(location=loc,rotation=rotation);o=bpy.context.object;o.name=n;o.data.body=txt;o.data.align_x='CENTER';o.data.size=sz;o.data.extrude=.001;o.data.materials.append(m);return o
def area(n,loc,target,energy,size,color):
 bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.name=n;l.data.energy=energy;l.data.shape='DISK';l.data.size=size;l.data.color=color;l.rotation_euler=(Vector(target)-l.location).to_track_quat('-Z','Y').to_euler()
box('Floor',(0,0,-.07),(8,9,.12),floor)
box('Ceiling',(0,0,3.40),(7,6,.12),wood)
box('Back wall',(0,2.10,1.7),(7,.18,3.4),wall)
box('Left wall',(-3.5,0,1.7),(.12,5,3.4),wall)
# Window opening suggested by luminous translucent panels, real depth and frame
window=mat('Daylight glass',(.55,.71,.82),rough=.25,emission=.55)
box('Shop window',(-3.40,-.1,1.86),(.05,2.6,2.05),window)
for y in [-1.4,-.72,-.05,.62,1.3]:box('Window mullion',(-3.34,y,1.86),(.08,.055,2.13),wood)
for z in [.82,1.85,2.9]:box('Window rail',(-3.34,-.05,z),(.08,2.7,.05),wood)
# shelving with carton assortment
for x in [-2.32,-1.23,1.23,2.32]:
 box('Shelf back',(x,1.96,1.41),(.98,.05,2.42),navy)
 for edge in [-.49,.49]:box('Shelf upright',(x+edge,1.68,1.4),(.05,.47,2.5),wood)
 for k in range(4):
  z=.35+k*.58
  box('Shelf plank',(x,1.67,z),(.99,.5,.065),oak,.009)
  box('Brass shelf edge',(x,1.40,z),(.99,.025,.045),gold)
  for j in range(3):
   w=random.uniform(.20,.26);h=random.uniform(.17,.36);px=x-.31+j*.31;py=1.62+random.uniform(-.06,.05)
   box('Stock carton',(px,py,z+.04+h/2),(w,.24,h),random.choice(colors),.012)
   box('Printed product label',(px,py-.126,z+.04+h*.58),(w*.65,.006,h*.24),cream,.003)
# Center sign: fictional shop not product mock screenshot
box('Sign backing',(0,1.91,2.48),(1.48,.06,.46),navy,.025)
label('Shop sign','CITY MART',(0,1.865,2.43),.17,ivory)
label('Shop tagline','DAILY ESSENTIALS',(0,1.862,2.28),.065,ivory)
# counter running left behind actors, a small edge in foreground
box('Counter cabinet',(-1.74,.33,.51),(1.58,.73,1.00),wood,.035)
box('Counter top',(-1.74,.33,1.04),(1.67,.80,.09),navy,.028)
box('Counter brass trim',(-1.74,-.075,.93),(1.56,.025,.04),gold,.004)
for i in range(4):box('Counter slat',(-2.30+i*.37,-.05,.53),(.025,.02,.73),oak)
# phone on small display counter, separate close-up insert
box('Small counter',(.03,.63,.48),(1.12,.56,.94),wood,.035)
box('Small counter top',(.03,.63,.97),(1.18,.60,.07),navy,.018)
phone=box('Phone',(.09,.57,1.025),(.15,.285,.018),black,.012)
box('Phone display',(.09,.57,1.035),(.133,.263,.004),screen,.009)
box('Receipt',(-.25,.53,1.015),(.12,.20,.004),cream,.002)
# two rigged actors, single shared set
people={}
for n,x,y,rot in [('ravi',-.59,-.10,.62),('arjun',.61,-.12,-.63)]:
 prev=set(bpy.data.objects);h,r=a.create(n);created=set(bpy.data.objects)-prev
 print('ROOTS',n,[(o.name,o.type,o.parent.name if o.parent else None) for o in created if o.parent not in created],flush=True)
 a.pose(r,n,0,True);a.expression(h,n,'X',listener=True);bpy.context.view_layer.update()
 # rotate the entire hierarchy using a parent empty
 root=bpy.data.objects.new(n+' block',None);sc.collection.objects.link(root)
 for o in created:
  if o.parent not in created:
   mw=o.matrix_world.copy();o.parent=root;o.matrix_world=mw
 root.location=(x,y,0);root.rotation_euler.z=rot
 people[n]=(h,r,root)
bpy.context.view_layer.update()
print('ACTORS',[(n,tuple(h.dimensions),tuple(h.matrix_world.translation)) for n,(h,r,root) in people.items()],flush=True)
# Key + fill and warm window; physically shared shadows
sc.world.color=(.22,.22,.22)
area('Window light',(-2.6,-1.3,3.0),(0,0,1.2),260,2.8,(1,.83,.64))
area('Soft face fill',(1.9,-3.0,2.4),(0,0,1.33),105,2.1,(.72,.86,1))
area('Shop practical',(0,1.0,3.1),(0,-.1,1.25),130,1.7,(1,.75,.43))
area('Shelf wash',(0,-.35,3.0),(0,1.5,1.7),55,2.2,(1,.89,.72))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.getenv('SAMPLES','10'));sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;sc.cycles.transparent_max_bounces=5;sc.render.threads_mode='FIXED';sc.render.threads=int(os.getenv('CIN_THREADS','8'))
sc.render.resolution_x=432;sc.render.resolution_y=768;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.film_transparent=False
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.45
def cam_at(loc,target,lens,focus=None):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.dof.use_dof=True;cam.data.dof.focus_distance= (Vector(focus or target)-cam.location).length;cam.data.dof.aperture_fstop=4.0
def set_person(n,shape='X',ges=0,blink=False,listener=True):
 h,r,root=people[n];a.pose(r,n,ges,listener);a.expression(h,n,shape,blink,listener)
def shot(k,phase=0):
 # camera angles intentionally vary, not tiled portraits
 if k=='wide':cam_at((.12+phase*.28,-4.40+phase*.28,1.62),(0,0,1.21),31)
 if k=='ravi':cam_at((.07,-2.12+phase*.1,1.65),(-.56,-.05,1.49),53)
 if k=='arjun':cam_at((-.07,-2.12+phase*.1,1.65),(.55,-.05,1.49),53)
 if k=='two':cam_at((0,-3.0+phase*.22,1.58),(0,-.07,1.35),36)
 if k=='phone':cam_at((.50,-.35,1.72),(.09,.57,1.03),49)
 if k=='reverse':cam_at((-1.06,-3.2+phase*.12,1.67),(.38,-.03,1.40),40)
 if k=='reverseR':cam_at((1.08,-3.2+phase*.12,1.67),(-.38,-.03,1.40),40)
 if k=='end':cam_at((.12+phase*.25,-3.75-phase*.35,1.63),(0,0,1.31),32)
def render(name):
 sc.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);print('PLATE',name,flush=True)
if 'walk' in sys.argv:
 # Real skeletal gait key poses with tracking camera. Two alternating footfalls.
 sc.cycles.samples=6
 for i in range(10):
  f=i/9; phase=f*math.pi*4
  set_person('ravi','X',1,i==5,True)
  set_person('arjun','X',0,False,True)
  h,r,root=people['arjun'];root.location.x=.61+1.27*(1-f);root.rotation_euler.z=-1.31+.68*f;root.location.z=.022*abs(math.sin(phase))
  for side,sg in [('l',1),('r',-1)]:
   swing=math.sin(phase)*sg*(1-f*.75)
   for bone,d in [('thigh_'+side,(0,.37*swing,-1)),('calf_'+side,(0,-.16-.32*max(0,-swing),-1)),('foot_'+side,(0,-1,.03)),('upperarm_'+side,(.12*sg,-.23*swing,-1)),('lowerarm_'+side,(.05*sg,-.18-.15*swing,-1))]:
    if bone in r.pose.bones:a.aim(r,bone,d)
  bpy.context.view_layer.update();cam_at((.58-.46*f,-4.50+.60*f,1.58),(0.37-.35*f,0,1.21),31);render(f'walk-{i:02}')
elif 'test' in sys.argv:
 shot('two');set_person('ravi','D',1,False,False);set_person('arjun','X',0,False,True);render('test')
else:
 # actual sequential camera positions and character poses on opening and ending.
 for k,N in [('wide',5),('phone',3),('end',4)]:
  for i in range(N):
   f=i/max(N-1,1)
   set_person('ravi','X',2 if k=='wide' else 0, i==4,True);set_person('arjun','X',0,i==3,True)
   # entrance movement in opening (human blocking, no card)
   people['arjun'][2].location.x=.61+(1-f)*1.0 if k=='wide' else .61
   if k=='phone':cam_at((.45-.12*f,.03+.04*f,1.72-.05*f),(.09,.57,1.03),55)
   else:shot(k,f)
   render(f'{k}-{i:02}')
 people['arjun'][2].location.x=.61
 # Expression-specific 3D scene plates, gestures and angles.
 for k,n in [('ravi','ravi'),('arjun','arjun'),('twoR','ravi'),('twoA','arjun')]:
  shot('two' if k.startswith('two') else k)
  other='arjun' if n=='ravi' else 'ravi'
  set_person(other,'X',0,False,True)
  for shape in (a.VISEME if not k.startswith('two') else ('X','B','C','D','F')):
   set_person(n,shape,1,False,False);render(k+'-'+shape)
  # additional body poses and blinks
  for shape,gesture in ([('X',0),('C',2),('D',2)] if not k.startswith('two') else [('X',0)]):
   set_person(n,shape,gesture,shape=='X',False);render(k+'-'+shape+'-alt')
