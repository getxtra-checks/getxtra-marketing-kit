import bpy, math, random
from mathutils import Vector
from pathlib import Path
rng=random.Random(45)
def hair_mat(n,c,rough=.63):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;return m
def makecurves(n,paths,radius,mat):
 if not paths:return
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=radius;cu.bevel_resolution=0
 for pts in paths:
  s=cu.splines.new('POLY');s.points.add(len(pts)-1)
  for i,p in enumerate(pts):s.points[i].co=(*p,1);s.points[i].radius=1.0-i*.64/(len(pts)-1)
 o=bpy.data.objects.new(n,cu);bpy.context.scene.collection.objects.link(o);o.data.materials.append(mat);return o
def sample_mesh(ob,selector,number):
 deps=bpy.context.evaluated_depsgraph_get();eo=ob.evaluated_get(deps);me=eo.to_mesh();me.calc_loop_triangles()
 triangles=[];weights=[]
 for tr in me.loop_triangles:
  pts=[me.vertices[i].co.copy() for i in tr.vertices];center=sum(pts,Vector())/3
  if selector(center,tr.normal):
   triangles.append((pts,tr.normal.copy()));weights.append(tr.area)
 if not triangles:eo.to_mesh_clear();return []
 picked=rng.choices(triangles,weights=weights,k=number);out=[]
 M=eo.matrix_world.copy();normalmat=M.to_3x3()
 for vs,no in picked:
  a,b=rng.random(),rng.random()
  if a+b>1:a,b=1-a,1-b
  pos=(1-a-b)*vs[0]+a*vs[1]+b*vs[2];out.append((M@pos,(normalmat@no).normalized()))
 eo.to_mesh_clear();return out
def hair_details(people):
 # Actual tapered micro-strands sampled on each evaluated hair mesh; no fake text overlay.
 mats=[hair_mat('Dark individual hair',(.022,.012,.009),.55),hair_mat('Brown hair glints',(.060,.037,.025),.62)]
 for n,(h,r,root) in people.items():
  descendants=list(root.children_recursive)
  hair=next((x for x in descendants if x.type=='MESH' and ('short01' in x.name or 'short04' in x.name)),None)
  if not hair:print('hair missing',n,flush=True);continue
  dense=sample_mesh(hair,lambda p,no:True,5600);paths=[[],[]]
  for pos,no in dense:
   # short groom follows scalp with a backward sweep, believable taper
   forward=Vector((.15 if n=='ravi' else -.14,.38,.25));t=(forward-no*forward.dot(no))
   if t.length<.05:t=Vector((1,0,0))
   t.normalize();length=rng.uniform(.005,.012);lift=rng.uniform(.0004,.0018)
   pts=[pos+no*.0004,pos+t*length*.35+no*lift,pos+t*length*.75+no*lift*.7,pos+t*length+no*.0006]
   paths[1 if rng.random()<.17 else 0].append(pts)
  for i in range(2):makecurves(n+' groom strand '+str(i),paths[i],.00012,mats[i])
  print('GROOM',n,len(dense),flush=True)
def beard_details(n,h,root):
 # Short subtle facial stubble under jaw and on cheeks, not a flat painted-on beard.
 deps=bpy.context.evaluated_depsgraph_get();eo=h.evaluated_get(deps);me=eo.to_mesh()
 pts=[v.co for v in me.vertices if v.co.z>0];top=max(v.z for v in pts);bottom=min(v.z for v in pts);H=top-bottom;eo.to_mesh_clear()
 # Local mesh z may use feet-on-ground absolute scale. Identify face front by its local y.
 # Restrict near jaw, with a tapered jawline and no mouth/eye hairs.
 def select(p,no):
  f=(p.z-bottom)/H
  if f<.845 or f>.913:return False
  if p.y>-.023 or no.y>-.24:return False
  if .877<f<.915 and abs(p.x)<.025:return False
  if abs(p.x)>.100:return False
  return True
 hairs=sample_mesh(h,select,1050 if n=='arjun' else 650)
 mat=hair_mat(n+' subtle beard stubble',(.033,.018,.012),.68)
 paths=[]
 for pos,no in hairs:
  length=rng.uniform(.0006,.0019 if n=='arjun' else .00135);t=Vector((0,0,-1));t=t-no*t.dot(no)
  paths.append([pos+no*.00012,pos+no*length*.65+t*.0004,pos+no*length+t*.0007])
 makecurves(n+' beard stubble',paths,.00008,mat);print('STUBBLE',n,len(hairs),flush=True)
