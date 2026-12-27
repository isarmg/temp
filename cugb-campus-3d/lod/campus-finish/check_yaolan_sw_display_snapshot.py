import bpy, json, hashlib, numpy as np
from pathlib import Path
import sys
from collections import Counter

def flat(obj):
 return [float(x) for row in obj for x in row]
def dig(a):
 return hashlib.sha256(a).hexdigest()
def geom(m):
 co=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get("co",co)
 edges=np.empty(len(m.edges)*2,dtype=np.int32);m.edges.foreach_get("vertices",edges)
 edges=edges.reshape(-1,2);edges.sort(axis=1)
 if len(edges):edges=edges[np.lexsort((edges[:,1],edges[:,0]))]
 loops=np.empty(len(m.loops),dtype=np.int32);m.loops.foreach_get("vertex_index",loops)
 starts=np.empty(len(m.polygons),dtype=np.int32);m.polygons.foreach_get("loop_start",starts)
 totals=np.empty(len(m.polygons),dtype=np.int32);m.polygons.foreach_get("loop_total",totals)
 mats=np.empty(len(m.polygons),dtype=np.int32);m.polygons.foreach_get("material_index",mats)
 # Order of polygons and starting vertices may vary after reopening a save.
 h=hashlib.sha256()
 for n in np.unique(totals):
  idx=np.flatnonzero(totals==n)
  a=loops[starts[idx,None]+np.arange(n)]
  first=a.argmin(axis=1)
  a=a[np.arange(len(a))[:,None],(first[:,None]+np.arange(n))%n]
  data=np.column_stack((a,mats[idx]))
  data=data[np.lexsort(tuple(data[:,i] for i in reversed(range(data.shape[1]))))]
  h.update(data.tobytes())
 return [len(m.vertices),len(m.edges),len(m.polygons),dig(co.tobytes()),dig(edges.tobytes()),h.hexdigest()]
out={}
for o in bpy.data.objects:
 data=o.data
 g=geom(data) if o.type=="MESH" else None
 out[o.name]=[o.type,o.parent.name if o.parent else None,flat(o.matrix_world),flat(o.matrix_local),o.hide_render,o.hide_viewport,[m.name if m else None for m in data.materials] if data is not None and hasattr(data,'materials') else [],g]
res={"objects":out,"materials":{m.name:m.users for m in bpy.data.materials},"scenes":{s.name:len(s.objects) for s in bpy.data.scenes}}
p=Path(sys.argv[sys.argv.index("--")+1]).resolve()
p.write_text(json.dumps(res,ensure_ascii=False,separators=(",",":")))
print(p,len(out),len(res["materials"]),flush=True)

baseline={k:v for k,v in out.items() if not k.startswith("学16北角087 · ")}
assert len(out)==10418 and len(baseline)==10408
def canonical(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
assert canonical(baseline)=="8b10df89f838fd3c43b39b33e6069fb35a979b77105c4ef3a1068c146d6d8496"
assert len(res["materials"])==1850
assert canonical(sorted(res["materials"]))=="962f1e247dfef5e5006683176cab8aa2b2bde4133e9ef057b06e1b3fe49fca77"
scenes=dict(res["scenes"])
assert len(scenes)==22
scenes["主场景 · 国际会议中心及以东"]-=10
assert canonical(scenes)=="b761071a709610b235c4a49a643e15636d94ce5c26a00c4f650b826e4e7e368b"
print("Old 10408 objects, geometry/material-slot/transform digest exact; 1850 original material names; 22 scenes",flush=True)
