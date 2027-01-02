"""Textured digital humans using MakeHuman CC0 core assets; Blender facial morphs, rig poses and studio illumination."""
import bpy,sys,math,os
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'assets';OUT.mkdir(exist_ok=True);DATA=ROOT/'mpfb-user'/'data'
sys.path.insert(0,str(ROOT/'addon'));bpy.ops.preferences.addon_enable(module='mpfb')
from mpfb.services.humanservice import HumanService
from mpfb.services.targetservice import TargetService
sc=bpy.context.scene
CFG={
 'ravi':{'gender':1,'age':.48,'weight':.46,'muscle':.52,'skin':'young_asian_male','hair':'short01','clothes':'male_casualsuit01','shoe':'shoes02'},
 'arjun':{'gender':1,'age':.56,'weight':.53,'muscle':.47,'skin':'middleage_asian_male','hair':'short04','clothes':'male_casualsuit05','shoe':'shoes02'},
 'asha':{'gender':0,'age':.47,'weight':.46,'muscle':.42,'skin':'young_asian_female','hair':'long01','clothes':'female_elegantsuit01','shoe':'shoes02'},
 'meera':{'gender':0,'age':.56,'weight':.51,'muscle':.44,'skin':'middleage_asian_female','hair':'braid01','clothes':'female_casualsuit01','shoe':'shoes02'},
}
UNITS={'Open':'mouth-open','Purse':'mouth-pursing','Protrude':'mouth-protusion','Compress':'mouth-compression','Pull':'mouth-corner-puller','Part':'mouth-part-later','Depress':'mouth-depression','BlinkL':'eye-left-closure','BlinkR':'eye-right-closure','BrowL':'eyebrows-left-up','BrowR':'eyebrows-right-up'}
VISEME={
 'X':{},'A':{'Compress':.38},'B':{'Part':.34,'Pull':.15},
 'C':{'Open':.28,'Part':.17},'D':{'Open':.66,'Depress':.15},
 'E':{'Open':.34,'Purse':.38},'F':{'Purse':.61,'Protrude':.18,'Open':.10},
 'G':{'Compress':.14,'Part':.20},'H':{'Open':.34,'Part':.08},
}
def asset(dir,n,ext='mhclo'):
 p=DATA/dir/n/(n+'.'+ext);assert p.exists(),p;return str(p)
def clear():
 for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
def create(name):
 p=CFG[name];macro=TargetService.get_default_macro_info_dict();macro.update({k:p[k] for k in ('gender','age','weight','muscle')});macro['race']={'asian':.62,'caucasian':.20,'african':.18}
 h=HumanService.create_human(macro_detail_dict=macro)
 for key,unit in UNITS.items():
  path=ROOT/'addon/mpfb/data/targets/expression/units/asian'/f'{unit}.target.gz'
  TargetService.load_target(h,str(path),weight=0.,name='Face'+key)
 TargetService.load_target(h,str(ROOT/'addon/mpfb/data/targets/mouth/mouth-angles-up.target.gz'),weight=0.0,name='SceneSmile')
 HumanService.set_character_skin(asset('skins',p['skin'],'mhmat'),h,skin_type='GAMEENGINE')
 rig=HumanService.add_builtin_rig(h,'game_engine')
 for sub,n,kind in [('eyes','high-poly','Eyes'),('eyebrows','eyebrow001','Eyebrows'),('eyelashes','eyelashes01','Eyelashes'),('teeth','teeth_base','Teeth'),('tongue','tongue01','Tongue'),('hair',p['hair'],'Hair'),('clothes',p['clothes'],'Clothes'),('clothes',p['shoe'],'Clothes')]:
  o=HumanService.add_mhclo_asset(asset(sub,n),h,asset_type=kind,material_type='GAMEENGINE',subdiv_levels=1)
  if name in ('asha','meera') and sub=='clothes' and n==p['clothes']:
   # Original plain fabric, no stock emblem.
   rgb=(.12,.36,.28) if name=='asha' else (.55,.22,.18)
   m=bpy.data.materials.new(name+' blouse');m.diffuse_color=(*rgb,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*rgb,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.72
   o.data.materials.clear();o.data.materials.append(m)
  print('ASSET',name,sub,n,flush=True)
 for o in bpy.data.objects:
  if o.type=='MESH':
   for po in o.data.polygons:po.use_smooth=True
 return h,rig
def aim(rig,n,direction):
 b=rig.pose.bones[n];p=b.head.copy();q=(b.tail-b.head).normalized().rotation_difference(Vector(direction).normalized())
 b.matrix=Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Translation(-p)@b.matrix;bpy.context.view_layer.update()
def pose(rig,name,gesture=0,listener=False):
 for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
 bpy.context.view_layer.update()
 for side in ('l','r'):
  pb=rig.pose.bones['upperarm_'+side];sign=1 if pb.head.x>0 else -1
  active=(side=='l' if name=='ravi' else side=='r')
  if active and gesture==1:
   aim(rig,'upperarm_'+side,(sign*.43,-.15,-.89));aim(rig,'lowerarm_'+side,(sign*.32,-.76,.55));aim(rig,'hand_'+side,(sign*.32,-.71,.62))
  elif active and gesture==2:
   aim(rig,'upperarm_'+side,(sign*.38,-.08,-.92));aim(rig,'lowerarm_'+side,(sign*.06,-.86,.50));aim(rig,'hand_'+side,(sign*.12,-.92,.37))
  else:
   aim(rig,'upperarm_'+side,(sign*.18,-.03,-.98));aim(rig,'lowerarm_'+side,(sign*.03,-.16,-.98));aim(rig,'hand_'+side,(sign*.02,-.10,-.99))
 # Slight head tilt/turn toward the other person; motion remains a rigged pose.
 b=rig.pose.bones['head'];p=b.head.copy()
 z=.24 if name=='ravi' else -.24
 rot=Matrix.Rotation(z,4,'Z')@Matrix.Rotation((.018 if listener else -.018)+(gesture*.012),4,'X')
 b.matrix=Matrix.Translation(p)@rot@Matrix.Translation(-p)@b.matrix
 if gesture and not listener:
  side='l' if name=='ravi' else 'r'
  for n in ('index','middle','ring','pinky'):
   for k in (1,2,3):
    b=rig.pose.bones.get(f'{n}_{k:02}_{side}')
    if b:b.rotation_mode='XYZ';b.rotation_euler.x=.10 if k==1 else .20
 bpy.context.view_layer.update()
def expression(h,name,shape='X',blink=False,listener=False):
 keys=h.data.shape_keys.key_blocks
 blend=VISEME.get(shape,{})
 for k in UNITS:keys['Face'+k].value=float(blend.get(k,0.))
 keys['SceneSmile'].value=.25 if name=='arjun' else .12
 if shape=='X' and listener:keys['SceneSmile'].value=.36
 if blink:keys['FaceBlinkL'].value=.84;keys['FaceBlinkR'].value=.84
 if name=='ravi' and shape in ('C','D','E'):
  keys['FaceBrowL'].value=.16;keys['FaceBrowR'].value=.13
 bpy.context.view_layer.update()
def setup(name,height,portrait=False):
 # Close-up digital actor, eye-level 3/4 camera and neutral photographic light.
 target=(0,0,height*(.872 if portrait else .784))
 cx=.38 if name=='ravi' else -.38 if name=='arjun' else .05
 loc=Vector((cx,-2.85,target[2]+.065))
 bpy.ops.object.camera_add(location=loc)
 ca=bpy.context.object;ca.rotation_euler=(Vector(target)-loc).to_track_quat('-Z','Y').to_euler();ca.data.type='ORTHO';ca.data.ortho_scale=height*(.39 if portrait else .65);sc.camera=ca
 for n,location,power,size,c in [('Key',(-2,-2.8,2.65),170,2.2,(1,.93,.88)),('Fill',(1.8,-2,1.95),85,2.0,(.86,.94,1)),('Rim',(1.4,1.2,2.45),130,1.7,(.95,1,.94))]:
  bpy.ops.object.light_add(type='AREA',location=location)
  l=bpy.context.object;l.name=n;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.data.color=c;l.rotation_euler=(Vector((0,0,height*.84))-l.location).to_track_quat('-Z','Y').to_euler()
 # EEVEE actual shader/material lighting. Avoid shadows that hide facial features.
 sc.world.color=(.18,.18,.18);sc.render.engine='BLENDER_EEVEE_NEXT';sc.eevee.taa_render_samples=4
 sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.resolution_percentage=100
 sc.render.resolution_x=420 if portrait else 408;sc.render.resolution_y=420 if portrait else 540
 sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.20
 if os.environ.get('ACTOR_RENDER_MODE')=='workbench':
  sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.studio_light='paint.sl';sc.display.shading.color_type='TEXTURE';sc.display.shading.show_specular_highlight=False;sc.display.shading.show_cavity=False;sc.display.render_aa='16';sc.view_settings.view_transform='Standard'
  for o in bpy.data.objects:
   if o.type=='MESH':
    for m in o.data.materials:
     if m and m.use_nodes:
      n=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'diffuse' in n.image.name.lower()),None) or next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image),None)
      if n:m.node_tree.nodes.active=n
 if os.environ.get('ACTOR_RENDER_MODE')=='cycles':
  sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=36;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.transparent_max_bounces=5;sc.render.threads_mode='FIXED';sc.render.threads=4
def render(path):
 sc.render.filepath=str(path);bpy.ops.render.render(write_still=True);print('RENDER',path.name,flush=True)
def clear_shot():
 for o in list(bpy.data.objects):
  if o.type in ('CAMERA','LIGHT'):bpy.data.objects.remove(o,do_unlink=True)
def test():
 clear();h,r=create('ravi');height=h.dimensions.z;pose(r,'ravi',1);setup('ravi',height)
 expression(h,'ravi','D');render(OUT/'ravi-test-D.png')
 expression(h,'ravi','X');render(OUT/'ravi-test-X.png')
def full():
 only=os.environ.get('ACTOR_ONLY','')
 for n in ('ravi','arjun','asha','meera'):
  if only and n not in only.split(','):continue
  clear();h,r=create(n);height=h.dimensions.z
  pose(r,n,0,True);expression(h,n,'X',listener=True);setup(n,height,True);render(OUT/f'{n}-portrait.png')
  if n not in ('ravi','arjun'):continue
  clear_shot();setup(n,height,False)
  # All phonetic mouth shapes have their own real morph; secondary pose frames vary the gesture.
  for shape in VISEME:
   pose(r,n,1);expression(h,n,shape);render(OUT/f'{n}-talk-{shape}-0.png')
  for shape in ('X','B','C','D','E','F'):
   pose(r,n,2);expression(h,n,shape);render(OUT/f'{n}-talk-{shape}-1.png')
  pose(r,n,0,True);expression(h,n,'X',listener=True);render(OUT/f'{n}-listen-0.png')
  pose(r,n,0,True);expression(h,n,'X',blink=True,listener=True);render(OUT/f'{n}-listen-1.png')
if __name__=='__main__':
 if 'test' in sys.argv:test()
 else:full()
