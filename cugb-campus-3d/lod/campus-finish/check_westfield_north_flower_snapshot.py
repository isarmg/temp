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
args=sys.argv[sys.argv.index("--")+1:]
p=Path(args[0]).resolve()
p.write_text(json.dumps(res,ensure_ascii=False,separators=(",",":")))
print(p,len(out),len(res["materials"]),flush=True)

baseline=json.loads(Path(args[1]).read_text())
old={k:v for k,v in out.items() if not k.startswith("西场北口086 · ")}
assert len(out)==10432 and len(old)==10418
assert set(old)==set(baseline["objects"])
bad=[n for n in old if old[n]!=baseline["objects"][n]]
assert not bad,bad[:30]
assert set(res["materials"])==set(baseline["materials"]) and len(res["materials"])==1850
scenes=dict(res["scenes"])
assert len(scenes)==22
scenes["主场景 · 国际会议中心及以东"]-=14
assert scenes==baseline["scenes"]
def canon(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
print("Formal 151 all old 10418 objects exact",canon(old),flush=True)
print("1850 material names and 22 scenes unchanged; added exactly 14 exterior meshes",flush=True)
