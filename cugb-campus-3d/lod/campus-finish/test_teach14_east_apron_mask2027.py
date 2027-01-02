import bpy,sys
from pathlib import Path
P=Path.cwd();S=P.parents[1]/'campus-recover-0102/stage88-90/cugb-campus-3d/lod/campus-finish';sys.path[:0]=[str(P),str(S)]
from refine_teach14_east_apron2027 import *
t=bpy.context.scene.objects[R].data.materials[0].node_tree;mix=t.nodes[P+'原沥青保留外层']
assert exact_mask(t,mix).node.name==P+'限域'
for label in ('南界','北界'):
 n=t.nodes[P+label];a=n.inputs[1].default_value;n.inputs[1].default_value=a+.02
 try:exact_mask(t,mix)
 except AssertionError:print('wrong exact boundary rejected',label,flush=True)
 else:raise AssertionError('accepted changed boundary')
 finally:n.inputs[1].default_value=a
assert exact_mask(t,mix).node.name==P+'限域'
print('EXACT SAVED NODE MASK PASS',flush=True)
