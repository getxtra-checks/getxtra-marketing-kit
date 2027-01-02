import bpy,math,random
from pathlib import Path
from mathutils import Vector
P=Path(__file__).parent
random.seed(18)
def material(n,c,metal=0,rough=.42):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
def noisy(m,strength=.12,scale=90):
 t=m.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3;b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=.015;t.links.new(n.outputs['Fac'],b.inputs['Height']);t.links.new(b.outputs['Normal'],t.nodes.get('Principled BSDF').inputs['Normal'])
 return m
C={}
for k,co in [('tea',(.06,.17,.075)),('rice',(.63,.52,.27)),('coffee',(.16,.068,.036)),('turmeric',(.70,.24,.017)),('masala',(.43,.045,.027)),('oil',(.81,.61,.07)),('cookies',(.03,.12,.34)),('oats',(.65,.50,.26)),('mango',(.97,.43,.025)),('chips',(.04,.19,.54)),('milk',(.80,.88,.96)),('lentils',(.73,.33,.11)),('soap',(.32,.60,.43)),('honey',(.57,.26,.028))]:
 C[k]=material(k+' package',co,.1,.36)
labelmat={}
def getlabel(k):
 if k not in labelmat:
  m=material(k+' printed label',(.4,.4,.4),0,.49);t=m.node_tree;im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(P/'labels'/f'{k}.png'));t.links.new(im.outputs['Color'],t.nodes.get('Principled BSDF').inputs['Base Color']);labelmat[k]=m
 return labelmat[k]
def box(n,pos,dim,m,bev=.006):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bev:
  b=o.modifiers.new('Rounded package','BEVEL');b.width=bev;b.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def jar(n,pos,r,h,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=36,radius=r,depth=h,location=pos);o=bpy.context.object;o.name=n;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 b=o.modifiers.new('Rounded ends','BEVEL');b.width=.005;b.segments=2;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def label(k,x,y,z,w,h,curved=0):
 # UV mapped real printing, either flat package face or curved cylinder waist.
 if curved:
  verts=[];uvs=[];ns=16
  for i in range(ns+1):
   a=(i/ns-.5)*1.65
   for j in (0,1):verts.append((x+math.sin(a)*curved,y-math.cos(a)*curved,z+(j-.5)*h));uvs.append((i/ns,j))
  faces=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(ns)]
 else:
  verts=[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)];uvs=[(0,0),(1,0),(1,1),(0,1)];faces=[(0,1,2,3)]
 me=bpy.data.meshes.new('Printed wrap '+k);me.from_pydata(verts,[],faces);me.update();uv=me.uv_layers.new()
 for po in me.polygons:
  for i in po.loop_indices:uv.data[i].uv=uvs[me.loops[i].vertex_index]
 ob=bpy.data.objects.new('Readable '+k+' label',me);bpy.context.collection.objects.link(ob);ob.data.materials.append(getlabel(k));return ob
cap=material('Black ridged caps',(.035,.03,.023),.1,.35);metalcap=material('Brass foil lids',(.70,.46,.12),.65,.27);milkcap=material('Blue caps',(.025,.09,.28),0,.26)
def product(k,x,y,z,w,h):
 # shaped physical packages: screwcap bottles, tins, spice jars, paper boxes, foil pouches and cartons
 m=C[k]
 if k in ('coffee','turmeric','masala','honey'):
  r=w*.43;body=h*.91;jar(k+' cylindrical jar',(x,y,z+body/2),r,body,m);jar(k+' screw cap',(x,y,z+body+h*.035),r*1.025,h*.105,metalcap if k=='honey' else cap)
  label(k,x,y,z+body*.52,w*.80,body*.79,curved=r+.001)
 elif k in ('oil','mango','milk'):
  r=w*.42;body=h*.72;jar(k+' bottle',(x,y,z+body/2),r,body,m);jar(k+' rounded shoulder',(x,y,z+body+h*.06),r*.80,h*.12,m);jar(k+' neck',(x,y,z+h*.89),r*.45,h*.12,m);jar(k+' cap',(x,y,z+h*.97),r*.50,h*.07,milkcap if k=='milk' else cap)
  label(k,x,y,z+body*.50,w*.82,body*.79,curved=r+.002)
 elif k in ('tea','rice','chips','lentils'):
  d=w*.48;box(k+' flexible pouch',(x,y,z+h/2),(w,d,h),m,min(w*.11,.015))
  seam=box(k+' crimped foil seal',(x,y,z+h-.012),(w*.96,d*.67,.023),m,.005)
  label(k,x,y-d/2-.002,z+h*.51,w*.88,h*.82)
 else:
  d=w*.50;box(k+' retail carton',(x,y,z+h/2),(w,d,h),m,.004);label(k,x,y-d/2-.002,z+h*.5,w*.94,h*.93)
 # product positioned tightly but each label is physically placed on front face.
def shelf_stock(x,z,level):
 sets=[['oil','mango','milk','oil'],['rice','lentils','oats','rice'],['tea','coffee','cookies','tea'],['turmeric','masala','honey','soap'],['chips','cookies','oats','chips']]
 row=sets[level%len(sets)]
 for j,k in enumerate(row):
  w=.20+random.uniform(-.013,.007);h=(.35 if k in ('oil','mango','rice','milk','oats','chips','lentils') else .28)+random.uniform(-.025,.035)
  product(k,x-.35+j*.23,1.565+random.uniform(-.014,.015),z+.038,w,h)
