"""Re-open B017, verify aperture placement/silhouette/legibility and unchanged mass."""
import gzip,json,math,sys
from pathlib import Path
from mathutils import Vector
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_yifu_roundel import MARKER,NAMES,RADIUS,axes

def check_yifu_roundel(scene,layers):
    from check_yifu import check_yifu
    old=check_yifu(scene,layers)
    assert old["meshes"]==242 and old["silver_letters"]==5
    center,u,n=axes(layers);up=Vector((0,0,1))
    root,=[o for o in scene.objects if o.get("档案编号")=="B017"]
    assert root["地图ID"]=="w244249228" and n.y<-.99
    parts=sorted((o for o in root.children if o.get(MARKER)),key=lambda o:o[MARKER])
    assert tuple(o.name for o in parts)==NAMES
    assert all(o.type=="MESH" and not o.library and not o.animation_data and
               o.get("立面归属")=="B017" and len(o.data.polygons)>0 for o in parts)
    assert not any(("仅示意环形" in o.name or "圆徽折线简化" in o.name) for o in root.children)
    assert not any(o.type=="FONT" for o in parts)
    b,=[o for o in root.children if "圆徽背板" in o.name]
    def local(x):
        r=x-center
        return r.dot(u),r.z,r.dot(n)
    foot=[local(parts[0].matrix_world@v.co) for v in parts[0].data.vertices]
    assert all(abs(math.hypot(x,z)-RADIUS)<.001 for x,z,d in foot)
    assert abs(min(d for x,z,d in foot)+.005)<.0015
    assert abs(max(local(b.matrix_world@v.co)[2] for v in b.data.vertices)+.001)<.002
    dg=bpy.context.evaluated_depsgraph_get()
    eye=center+n*37+u*3-up*13
    def hit(x,y,expected,front=False):
        target=center+(u*x+up*y)*RADIUS+n*.11
        src=(target+n*3) if front else eye
        delta=target-src
        ok,pos,_,_,o,_=scene.ray_cast(dg,src,delta.normalized(),distance=delta.length+.10)
        assert ok and o==expected,(x,y,o.name if o else None)
        return pos
    for angle in (0,.74,1.4,2.7,3.8,4.6,5.7):
        hit(.966*math.cos(angle),.966*math.sin(angle),parts[1])
        hit(.846*math.cos(angle),.846*math.sin(angle),parts[0],True)
    for x,y in ((0,-.28),(-.207,.352),(-.24,.018),(.24,-.018)):
        hit(x,y,parts[4])
    hit(.69,0.,parts[3])
    hit(.732,0.,parts[2])
    return {"legacy_mount_center_m":[round(v,3) for v in center],"outer_diameter_m":round(2*RADIUS,3),
            "native_parts":len(parts),"blank_legend_probes":7,"outer_rim_probes":7,"upright_hammer_compass_probes":4,
            "globe_probes":2,"host_original_mesh_count":old["meshes"],"original_title_unchanged":old["silver_letters"]}

if __name__=="__main__":
    p=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    r=p.parents[2];sys.path[:0]=[str(r),str(r/"lod"),str(r/"lod/campus-finish")]
    with gzip.open(p,"rt") as f:scoped=json.load(f)
    print("YIFU_ROUNDEL_QA",json.dumps(check_yifu_roundel(bpy.context.scene,scoped),ensure_ascii=False))
