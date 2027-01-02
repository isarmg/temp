"""Read-only official15 B013 recessed north shell registration and existing objects."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B013" and o.get("地图ID")=="w244249223" for o in s.objects))
bpy.context.window.scene=s;bpy.context.view_layer.update()
r=next(o for o in s.objects if o.get("档案编号")=="B013" and o.get("地图ID")=="w244249223")
d=bpy.context.evaluated_depsgraph_get()
p=[r.matrix_world@q.co for q in r.data.vertices]
print("ROOT",r.name,r.get("档案檐高 m"),r.get("档案檐口目标Z m"),flush=True)
for i,v in enumerate(p):print("RAW VERTEX",i,tuple(round(x,6) for x in v),flush=True)
for q in r.data.polygons:print("ROOT POLY",q.index,list(q.vertices),tuple(round(x,4) for x in q.normal),r.data.materials[q.material_index].name,flush=True)
e=r.evaluated_get(d);w=[e.matrix_world@q.co for q in e.data.vertices]
print("EVAL HEIGHT",min(q.z for q in w),max(q.z for q in w),flush=True)
for c in bpy.data.collections:
 if "B013" in c.name or "学18" in c.name:
  for o in c.objects:
   if o.type=="MESH":
    print("OLD OBJ",c.name,o.name,len(o.data.vertices),tuple(round(x,5) for x in o.location),flush=True)
# use root edges in existing convex/concave octagon, ray across each outward plane
# skip roof and floor polygons. use polygon normal in world coordinates.
for f in r.data.polygons:
 points=[p[i] for i in f.vertices]
 if len(points)!=4 or max(q.z for q in points)-min(q.z for q in points)<10:continue
 n=(r.matrix_world.to_3x3()@f.normal).normalized()
 if n.y<.9:continue
 bot=[q for q in points if q.z<1]
 if len(bot)!=2:continue
 a,z=bot;L=(z-a).length
 print("NORTH FACE",f.index,"L",L,"A",tuple(a),"B",tuple(z),"N",tuple(n),flush=True)
 for t in (.2,.5,.8):
  for h in (6,14,22,30,38,46,53):
   c=a+(z-a)*t;c.z=h
   hit,loc,_,i,obj,_=s.ray_cast(d,c+n*.42,-n,distance=.65)
   print("NORTH HIT",f.index,t,h,obj.name if hit else "-",round((loc-c).dot(n),5) if hit else None,flush=True)
print("READ ONLY PROBE COMPLETE",flush=True)
