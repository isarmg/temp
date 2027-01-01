import bpy,os,sys,json
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
sys.path.insert(0,'/workspace/scratch/43774610e530/campus-root-0101c/fourth-source/cugb-campus-3d/lod')
from refine_b064_east_low_trees import apply_b064_east_low_trees,check_b064_east_low_trees,COL
s=bpy.context.scene
if COL not in bpy.data.collections:
 before={o.name:(len(o.data.vertices),len(o.data.polygons),tuple(o.matrix_world.translation)) for o in s.objects if o.type=='MESH'}
 result=apply_b064_east_low_trees(s,s.collection,{})
 for name,value in before.items():
  o=s.objects[name];assert (len(o.data.vertices),len(o.data.polygons),tuple(o.matrix_world.translation))==value
 print('old signatures preserved',len(before),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'b064-east-tested.blend'))
else:result=check_b064_east_low_trees(s,{})
print(json.dumps(result,ensure_ascii=False),flush=True)
