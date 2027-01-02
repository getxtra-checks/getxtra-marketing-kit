import bpy, math, os, sys, json, random
from pathlib import Path
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).parent))

P=Path(__file__).parent/'realism'; O=P/'out';O.mkdir(exist_ok=True)
sys.path.insert(0,str(P))
import products_qa as products
import detail
import materials_v3
sys.path.insert(0,str(Path(__file__).parent/'scanned'))
from import_humans import import_asset

for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
sc=bpy.context.scene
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
# Physically modelled stock with custom readable package designs.
materials_v3.wood_grain(wood,.18,.055,'Z');materials_v3.wood_grain(oak,.43,.16,'X');materials_v3.tile_surface(floor);products.noisy(wall,.07,180)
for x in [-2.32,-1.23,1.23,2.32]:
 box('Shelf back',(x,1.96,1.40),(.98,.05,2.64),navy)
 for edge in [-.49,.49]:box('Shelf upright',(x+edge,1.68,1.39),(.052,.47,2.64),wood,.005)
 for k in range(5):
  z=.21+k*.48
  box('Shelf plank',(x,1.67,z),(.99,.50,.06),oak,.008)
  box('Shelf price rail',(x,1.40,z),(.99,.025,.04),navy,.002)
  products.shelf_stock(x,z,k)
  for j in range(4):
   px=x-.35+j*.23;box('Paper price strip',(px,1.382,z),(.16,.004,.026),cream,.001)
   label('Shelf price',str([49,79,129,199][j])+'.00',(px,1.378,z-.008),.018,black)
# Center sign: fictional shop not product mock screenshot
box('Sign backing',(0,1.91,2.48),(1.48,.06,.46),navy,.025)
label('Shop sign','CITY MART',(0,1.865,2.43),.17,ivory)
label('Shop tagline','DAILY ESSENTIALS',(0,1.862,2.28),.065,ivory)
for z in [1.28,1.78]:
 box('Center mini shelf',(0,1.63,z),(1.46,.43,.055),oak,.007)
 for j,k in enumerate((['coffee','tea','cookies','oats','mango','honey'] if z<1.5 else ['rice','lentils','masala','turmeric','oil','milk'])):
  products.product(k,-.60+j*.24,1.59,z+.034,.18,.28 if k!='mango' else .32)
# Receipt printer and actual checkout supplies.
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
box('Receipt printer',(-1.85,.38,1.15),(.24,.32,.13),black,.025)
box('Printed receipt',(-1.85,.17,1.158),(.12,.15,.004),cream,.002)
products.product('oil',-2.17,.10,1.09,.13,.29)
products.product('tea',-1.45,.31,1.09,.18,.24)
products.product('coffee',-.35,.62,1.035,.14,.22)
products.product('cookies',.35,.62,1.035,.16,.24)
box('Counter display card',(-.44,.66,1.18),(.22,.02,.19),cream,.004)
label('Display name','FRESH STOCK',(-.44,.645,1.18),.033,black)
box('Counter receipt tray',(-1.7,.28,1.09),(.31,.30,.025),black,.008)
# Completely different human meshes, no previous MakeHuman actor geometry.
ravi=import_asset('Scanned model','robot_ceo/CEO.gltf',-.42,-.11,.67,False)
arjun=import_asset('High detail model','man-in-t-shirt-rigged.glb',.43,-.11,-.69,True)
# Cinematic practical lighting: strong directional key, low fill, real rim and warm shelf accents.
sc.world.color=(.055,.062,.075)
area('Warm window key',(-2.2,-1.3,2.58),(-.12,-.08,1.35),255,1.0,(1.,.79,.56))
area('Cool soft bounce',(1.8,-2.6,1.97),(0,-.06,1.39),42,2.0,(.71,.84,1.))
area('Cool edge from storefront',(1.65,1.12,2.55),(.32,-.12,1.44),185,.66,(.56,.76,1.))
area('Golden edge from back left',(-1.38,.92,2.38),(-.35,-.12,1.46),95,.55,(1.,.62,.30))
area('Warm ceiling practical',(.05,.50,3.07),(0,-.03,1.18),54,.95,(1.,.86,.66))
# Narrow realistic shelf LEDs: geometric diffuser plus emitting area aimed at the package labels.
led=mat('Warm LED diffuser',(.98,.72,.38),0,.24,3.8)
for cx in [-2.32,-1.23,1.23,2.32]:
 for k in range(1,5):
  z=.21+k*.48
  box('Warm recessed shelf light',(cx,1.425,z-.043),(.88,.018,.011),led,.002)
  bpy.ops.object.light_add(type='AREA',location=(cx,1.39,z-.055))
  l=bpy.context.object;l.name='Label practical wash';l.data.energy=4.5;l.data.color=(1,.83,.57);l.data.shape='RECTANGLE';l.data.size=.83;l.data.size_y=.025
  l.rotation_euler=(Vector((cx,1.68,z-.36))-l.location).to_track_quat('-Z','Y').to_euler()
for z in [1.78]:
 box('Center shelf recessed LED',(0,1.42,z-.036),(1.35,.016,.012),led,.002)
 bpy.ops.object.light_add(type='AREA',location=(0,1.39,z-.047));l=bpy.context.object;l.name='Center shelf label wash';l.data.energy=7.4;l.data.color=(1,.78,.49);l.data.shape='RECTANGLE';l.data.size=1.30;l.data.size_y=.025;l.rotation_euler=(Vector((0,1.68,z-.38))-l.location).to_track_quat('-Z','Y').to_euler()
# Distinct cinema color scheme without flooding faces.
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.getenv('SAMPLES','48'));sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.035;sc.cycles.max_bounces=5;sc.cycles.transparent_max_bounces=5;sc.render.threads_mode='FIXED';sc.render.threads=int(os.getenv('CIN_THREADS','8'))
sc.render.resolution_x=1080;sc.render.resolution_y=1920;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.film_transparent=False
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.30
def cam_at(loc,target,lens,focus=None):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.dof.use_dof=True;cam.data.dof.focus_distance= (Vector(focus or target)-cam.location).length;cam.data.dof.aperture_fstop=11.0

def render(name):
 sc.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);print('PLATE',name,flush=True)
# Motion-only test with the new rigged characters. No invented facial lip sync.
for i in range(5):
 f=i/4
 # genuine armature gesture and head nod, not cutout moving over flat image
 for r,side,fac in [(ravi,'Left',-1),(arjun,'Right',1)]:
  for b in r.pose.bones:
   pass
  if i==0:
   r['pose_base_saved']=True
  # cache initial local pose matrices in Python
  if i==0:
   if r==ravi:rb={b.name:b.matrix_basis.copy() for b in r.pose.bones}
   else:ab={b.name:b.matrix_basis.copy() for b in r.pose.bones}
  else:
   for b in r.pose.bones:b.matrix_basis=(rb if r==ravi else ab)[b.name]
  bpy.context.view_layer.update()
  b=r.pose.bones.get('Head') or r.pose.bones.get('mixamorig_Head')
  if b:
   pos=b.head.copy();axis=(r.matrix_world.to_3x3().inverted()@Vector((1,0,0))).normalized()
   b.matrix=Matrix.Translation(pos)@Matrix.Rotation(.055*math.sin(math.pi*f)*fac,4,axis)@Matrix.Translation(-pos)@b.matrix
  if r==arjun:
   b=r.pose.bones.get('RightForeArm') or r.pose.bones.get('mixamorig_RightForeArm')
   if b:
    pos=b.head.copy();axis=(r.matrix_world.to_3x3().inverted()@Vector((0,1,0))).normalized()
    b.matrix=Matrix.Translation(pos)@Matrix.Rotation(.14*math.sin(math.pi*f),4,axis)@Matrix.Translation(-pos)@b.matrix
  bpy.context.view_layer.update()
 cam_at((-.58+.36*f,-2.82+.25*f,1.66),(0.,-.06,1.45),44)
 render(f'qa-new-motion-{i:02}')
