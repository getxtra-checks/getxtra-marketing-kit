import bpy, math, random
from mathutils import Vector
from pathlib import Path
def wood_grain(mat,light=.32,dark=.11,orientation='X'):
 t=mat.node_tree;p=t.nodes.get('Principled BSDF');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=6;n.inputs['Detail'].default_value=5;n.inputs['Roughness'].default_value=.69
 coord=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeVectorMath');mp.operation='MULTIPLY';mp.inputs[1].default_value=(.45,7.,37.) if orientation=='X' else (14.,7.,.45);t.links.new(coord.outputs['Generated'],mp.inputs[0]);t.links.new(mp.outputs['Vector'],n.inputs['Vector'])
 ramp=t.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.15;ramp.color_ramp.elements[0].color=(dark,dark*.55,dark*.28,1);ramp.color_ramp.elements[1].position=.83;ramp.color_ramp.elements[1].color=(light,light*.62,light*.36,1)
 t.links.new(n.outputs['Fac'],ramp.inputs[0]);t.links.new(ramp.outputs[0],p.inputs['Base Color'])
 bump=t.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.008;t.links.new(n.outputs['Fac'],bump.inputs['Height']);t.links.new(bump.outputs['Normal'],p.inputs['Normal'])
 p.inputs['Roughness'].default_value=.49
def tile_surface(mat):
 t=mat.node_tree;p=t.nodes.get('Principled BSDF');coord=t.nodes.new('ShaderNodeTexCoord');m=t.nodes.new('ShaderNodeVectorMath');m.operation='MULTIPLY';m.inputs[1].default_value=(15,15,1);t.links.new(coord.outputs['Generated'],m.inputs[0]);b=t.nodes.new('ShaderNodeTexBrick');b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=.5;b.inputs['Row Height'].default_value=.5;b.inputs['Mortar Size'].default_value=.018;b.inputs['Color1'].default_value=(.29,.27,.23,1);b.inputs['Color2'].default_value=(.235,.225,.19,1);b.inputs['Mortar'].default_value=(.10,.095,.085,1);t.links.new(m.outputs['Vector'],b.inputs['Vector']);t.links.new(b.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.42
