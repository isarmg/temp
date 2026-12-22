"""Reopen checks for the scoped B095 replacement."""
import argparse,gzip,json,sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_grandstand import CODE,KEY,GROUP,ROWS,RISE,ROW0,BASE,PLINTH,D0,TREAD,CANOPY_WEIGHTS,CANOPY_SOURCE


def check_grandstand(scene,data,*,scoped=False):
    b=next(x for x in data["buildings"] if x["key"]==KEY)
    ids={o.get("档案编号") for o in scene.objects if o.get("档案编号") and (o.get("校区边界内") or o.get("档案编号")=="B023")}
    if scoped:
        from refine_scope_correction import verify_scope
        assert verify_scope(scene)["campus_buildings"]==46
    else:
        assert len(ids)==57
    assert len(bpy.data.scenes)==22 and scene.get("体育馆室内场景数")==21
    root=next(o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY)
    c=bpy.data.collections[GROUP]
    assert all(o.type=="MESH" and o.parent==root and not o.hide_render for o in c.all_objects)
    p=b["polygon"][0]
    pts=[root.matrix_world@v.co for v in root.data.vertices]
    bottom={(round(v.x,3),round(v.y,3)) for v in pts if abs(v.z-BASE)<.001}
    top={(round(v.x,3),round(v.y,3)) for v in pts if abs(v.z-PLINTH)<.001}
    assert bottom==top==set(map(tuple,p))
    t=[o for o in c.all_objects if o.name.startswith("B095看台实心阶梯")]
    assert len(t)==1
    zs=[(t[0].matrix_world@v.co).z for v in t[0].data.vertices]
    assert all(any(abs(z-(ROW0+i*RISE))<.002 for z in zs) for i in range(ROWS))
    seats=next(x for x in c.children if x.name.startswith("02 ·"))
    assert len(seats.all_objects)==3
    assert {o.data.materials[0].name.split("独立座")[0][0] for o in seats.all_objects}=={"中","端"}
    assert all("红" in o.data.materials[0].name or "黄" in o.data.materials[0].name or "蓝" in o.data.materials[0].name for o in seats.all_objects)
    a=Vector((*p[-1],0))
    end=Vector((*p[-2],0))
    along=(end-a).normalized()
    normal=along.cross(Vector((0,0,1)))
    roofs=next(x for x in c.children if x.name.startswith("03 ·"))
    assert len(roofs.all_objects)==2
    assert c["棚面分跨数"]==25 and c["棚面分跨证据"]==CANOPY_SOURCE
    # Each 13×13 vertex patch is an independent editable membrane span.
    # Read actual mesh topology, not just the metadata or generator list.
    panels=[]
    for o in roofs.all_objects:
        pts=[o.matrix_world@v.co for v in o.data.vertices]
        adjacency=[set() for _ in pts]
        for edge in o.data.edges:
            i,j=edge.vertices
            adjacency[i].add(j);adjacency[j].add(i)
        todo=set(range(len(pts)))
        while todo:
            queue=[todo.pop()]; ids=set(queue)
            while queue:
                i=queue.pop()
                for j in adjacency[i]&todo:
                    todo.remove(j);ids.add(j);queue.append(j)
            assert len(ids)==169
            us=[(pts[i]-a).dot(along) for i in ids]
            ds=[(pts[i]-a).dot(normal) for i in ids]
            panels.append((min(us),max(us),min(ds),max(ds),o))
    panels.sort(key=lambda t:t[0])
    assert len(panels)==len(CANOPY_WEIGHTS)==25
    scale=((end-a).length-.70)/sum(CANOPY_WEIGHTS)
    for i,(u0,u1,d0,d1,o) in enumerate(panels):
        assert abs((u1-u0)-scale*CANOPY_WEIGHTS[i])<.002
        assert abs(d0+15.52)<.002 and abs(d1+.095)<.002
        if i: assert abs(u0-panels[i-1][1])<.002
    assert abs(panels[0][0]-.35)<.002 and abs(panels[-1][1]-((end-a).length-.35))<.002
    max_d=max(((o.matrix_world@v.co)-a).dot(normal) for o in c.all_objects for v in o.data.vertices)
    assert max_d<.005
    assert root["原底图估高 m"]==15.2 and 11.1<root["高度 m"]<11.5
    graph=bpy.context.evaluated_depsgraph_get()
    count=0
    for u in (3.0,18,38,65,90,112,140):
        for d in (-1.21,-7.83,-13.90):
            pt=a+along*u+normal*d+Vector((0,0,16.1))
            hit,_,_,_,obj,_=scene.ray_cast(graph,pt,Vector((0,0,-1)),distance=9.0)
            assert hit and obj in list(roofs.all_objects),(u,d,obj.name if obj else None)
            count+=1
    for u0,u1,d0,d1,o in panels:
        pt=a+along*((u0+u1)/2)+normal*(-3.11)+Vector((0,0,16.1))
        hit,_,_,_,obj,_=scene.ray_cast(graph,pt,Vector((0,0,-1)),distance=9.0)
        assert hit and obj==o
        count+=1
    return {"membrane_spans":len(panels),"root_footprint":len(bottom),"visible_step_levels":ROWS,"seat_color_groups":len(seats.all_objects),"roof_clearance_ray_count":count,"editable_mesh_objects":len(c.all_objects),"east_edge_excess_m":round(max_d,3)}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    print(json.dumps(check_grandstand(bpy.context.scene,json.load(gzip.open(a.layers,"rt"))),ensure_ascii=False))
