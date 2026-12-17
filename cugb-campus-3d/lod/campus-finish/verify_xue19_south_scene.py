"""Independent comparison of baseline and saved Xue19 pavement."""
import hashlib,struct,sys,bpy
from pathlib import Path
from mathutils import Vector
from refine_xue19_south_road import *
def shape(o):
 h=hashlib.sha256()
 for row in o.matrix_world:h.update(struct.pack('<4d',*row))
 for v in o.data.vertices:h.update(struct.pack('<3d',*v.co))
 for f in o.data.polygons:
  h.update(struct.pack('<2I',len(f.vertices),f.material_index))
  h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
 return h.hexdigest()
def scene_state():
 S=bpy.context.scene
 m={o.name:shape(o) for o in S.objects if o.type=='MESH'}
 return m,sorted(o.name for o in S.objects if o.get('档案编号')),set(o.name for o in S.objects if any(k in o.name for k in ('树','枝','叶')) and o.type=='MESH')
m0,b0,trees0=scene_state()
p0=old_polys(bpy.context.scene.objects[OLD])
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+1])
m1,b1,trees1=scene_state()
assert b0==b1 and trees0==trees1
assert set(m0)-set(m1)==set()
changed=[n for n in m0 if m0[n]!=m1[n]]
assert changed==[OLD],changed
orange=bpy.context.scene.objects[OLD]
p1=old_polys(orange)
outside=0
for left,right in ((136,A-.004),(B+.004,344.)):
 for x in seq(left,right,.710):
    a=crosscut(p0,x)
    b=crosscut(p1,x)
    assert max(abs(t-z) for t,z in zip(a,b))<.0001,(x,a,b)
    outside+=1
print('COMPARED',len(m0),len(m1),'BUILDING_RECORDS',len(b0),'TREE_MESHES',len(trees0),
      'UNCHANGED_OUTSIDE_TRANSECTS',outside,'CHANGED',changed,'REOPEN',verify_xue19_south(bpy.context.scene),flush=True)
