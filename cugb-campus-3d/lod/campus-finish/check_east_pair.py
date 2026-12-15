"""Readback for the edited 2026 east passage, protected scope and building roots."""
import argparse,gzip,json,sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_east_pair import IDS,GROUP,LANE,HEIGHT,BASE,PHOTO


def check_east_pair(scene,data):
    main_ids={o.get("档案编号") for o in scene.objects
              if o.get("档案编号") and (o.get("校区边界内") or o.get("档案编号")=="B023")}
    assert len(main_ids)==57 and "B105" in main_ids and "B013" in main_ids
    assert len(bpy.data.scenes)==22 and scene.get("体育馆室内场景数")==21
    c=bpy.data.collections[GROUP]
    assert c["主证据"]==PHOTO
    assert "2026" in c["时相与限制"]
    graph=bpy.context.evaluated_depsgraph_get()
    specs={"B059":(4,3),"B064":(5,3)}
    out={}
    for code,key in IDS.items():
        roots=[o for o in scene.objects if o.get("档案编号")==code and o.get("地图ID")==key]
        assert len(roots)==1
        root=roots[0]
        assert root["现状立面证据"]==PHOTO
        data_poly=next(i["polygon"][0] for i in data["buildings"] if i["key"]==key)
        low,high=set(),set()
        pts=[root.matrix_world@v.co for v in root.data.vertices]
        z0=min(v.z for v in pts)
        assert abs(z0-BASE)<.001
        for p in pts:
            assert abs(p.z-z0)<.001 or abs(p.z-HEIGHT-.04)<.003
            (low if p.z<1 else high).add((round(p.x,3),round(p.y,3)))
        assert low==high==set(map(tuple,data_poly))
        g=next(x for x in c.children if x.name.startswith(code+" ·"))
        assert len(g.all_objects)>=10
        assert all(o.type=="MESH" and o.parent==root and not o.hide_render for o in g.all_objects)
        a,b=(Vector((*data_poly[i],0)) for i in specs[code])
        d=b-a
        v=d.normalized()
        n=v.cross(Vector((0,0,1)))
        cols=max(2,round(d.length/3.18))
        across=[2,5,cols-3]
        ray_count=0
        for j in across:
            x=.28+(j+.5)*(d.length-.56)/cols
            for z in (2.11,5.0,7.87):
                pos=a+v*(x-.30)+Vector((0,0,z))
                hit,*_,obj,_=scene.ray_cast(graph,pos+n*.29,-n,distance=.30)
                assert hit and obj.parent==root and "灰蓝玻璃" in obj.name,(code,j,z,obj.name if obj else None)
                ray_count+=1
        out[code]={"footprint_points":len(low),"meshes":len(g.all_objects),"window_rays":ray_count}
    route=next(x for x in c.children if x.name.startswith("新东西"))
    objects=set(route.all_objects)
    assert len(objects)>=5 and all(o.type=="MESH" for o in objects)
    for name,top in (("基础浅灰铺装",.0925),("浅灰路缘",.198),
                     ("窄绿化带",.1345),("乔木岛",.1005)):
        o,=[o for o in objects if name in o.name]
        vs=[(o.matrix_world@v.co).z for v in o.data.vertices]
        assert abs(min(vs)-BASE)<.001 and abs(max(vs)-top)<.001,name
    a,b=(Vector((*i,0)) for i in LANE)
    samples=[]
    side=(b-a).normalized().cross(Vector((0,0,1)))
    for r in range(2,19):
        for d in (-1.42,0,1.42):
            p=a.lerp(b,r/20)+side*d
            hit,loc,_,_,obj,_=scene.ray_cast(graph,p+Vector((0,0,1.03)),Vector((0,0,-1)),distance=.99)
            if not hit or obj not in objects:
                samples.append((r,d,obj.name if obj else None))
    assert not samples,samples
    out["walkway_paving_rays"]=51
    trees=next(x for x in c.children if x.name.startswith("绿带乔木"))
    assert len(trees.all_objects)>=6 and all(o.type=="MESH" for o in trees.all_objects)
    trunk,=[o for o in trees.all_objects if "· 主干" in o.name]
    assert BASE-.025<min((trunk.matrix_world@v.co).z for v in trunk.data.vertices)<BASE+.003
    out["supported_route_base_meshes"]=4
    out["editable_plant_groups"]=len(trees.all_objects)
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    print(json.dumps(check_east_pair(bpy.context.scene,json.load(gzip.open(a.layers,"rt"))),ensure_ascii=False))
