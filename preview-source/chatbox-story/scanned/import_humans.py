import bpy,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).parent
def import_asset(n,path,x,y,rot,gesture=False):
 old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(P/path));new=set(bpy.data.objects)-old
 r=next(o for o in new if o.type=='ARMATURE')
 r.animation_data_clear()
 for b in r.pose.bones:b.matrix_basis=Matrix.Identity(4)
 # Pose from accurate source skeleton rather than old MakeHuman mesh.
 def bone(name):return r.pose.bones.get(name) or r.pose.bones.get('mixamorig_'+name)
 def aim(name,d):
  b=bone(name)
  if b is None:return
  # Actual skeletal child head direction is robust even on FBX-derived bones with long helper tails.
  if len(b.children)>0:direction=(b.children[0].head-b.head).normalized()
  else:direction=(b.tail-b.head).normalized()
  target=(r.matrix_world.to_3x3().inverted()@Vector(d)).normalized()
  q=direction.rotation_difference(target);p=b.head.copy()
  b.matrix=Matrix.Translation(p)@q.to_matrix().to_4x4()@Matrix.Translation(-p)@b.matrix
  bpy.context.view_layer.update()
 bpy.context.view_layer.update()
 for side,sign in [('Left',1),('Right',-1)]:
  active=gesture and side=='Right'
  if active:
   aim(side+'Arm',(sign*.31,-.13,-.94));aim(side+'ForeArm',(sign*.22,-.85,.38));aim(side+'Hand',(sign*.12,-.93,.29))
  else:
   aim(side+'Arm',(sign*.18,-.02,-.98));aim(side+'ForeArm',(sign*.02,-.09,-.99));aim(side+'Hand',(sign*.02,-.12,-.99))
 # Small yaw into conversation.
 b=bone('Head')
 if b:
  p=b.head.copy();ax=(r.matrix_world.to_3x3().inverted()@Vector((0,0,1))).normalized()
  b.matrix=Matrix.Translation(p)@Matrix.Rotation(.08 if x<0 else -.07,4,ax)@Matrix.Translation(-p)@b.matrix
 bpy.context.view_layer.update()
 # remove exporter helper shapes not belonging to skin hierarchy
 meshes=[o for o in r.children_recursive if o.type=='MESH']
 for o in new:
  if o.type=='MESH' and o not in meshes:
   bpy.data.objects.remove(o,do_unlink=True)
 d=bpy.context.evaluated_depsgraph_get();pts=[]
 for o in meshes:
  ev=o.evaluated_get(d);pts.extend(ev.matrix_world@Vector(v) for v in ev.bound_box)
 floor=min(p.z for p in pts);cx=(min(p.x for p in pts)+max(p.x for p in pts))/2
 root=bpy.data.objects.new(n+' actor',None);bpy.context.scene.collection.objects.link(root);mw=r.matrix_world.copy();r.parent=root;r.matrix_world=mw
 root.location=(x,y,-floor);root.rotation_euler.z=rot
 for o in meshes:
  for po in o.data.polygons:po.use_smooth=True
  if n=='Scanned model':
   for m in o.data.materials:
    if not m or not m.use_nodes:continue
    p=next((a for a in m.node_tree.nodes if a.type=='BSDF_PRINCIPLED'),None)
    if p is None:continue
    # Real photo texture retained; neutral PBR roughness and slight physical skin SSS.
    if 'Skin' in m.name:
     p.inputs['Roughness'].default_value=.52;p.inputs['Subsurface Weight'].default_value=.026
    elif 'Hair' in m.name:p.inputs['Roughness'].default_value=.57
 bpy.context.view_layer.update()
 print('IMPORTED',n,'meshes',len(meshes),'bones',len(r.pose.bones),'height',max(p.z for p in pts)-floor,'floor',floor,flush=True)
 return r
