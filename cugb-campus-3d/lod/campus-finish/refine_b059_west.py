"""B059 west gable geometry: observed upper stacked windows and restrained trim."""
from __future__ import annotations
import bpy
from refine_dorm19_arcades import geometry_signature, _surface

GROUP="学2楼 B059 · 西端短墙"
EDGE=((58.333,260.257),(58.794,245.18))
WINDOW_U=8.85
WINDOWS=((5.16,2.05,1.70),(8.18,2.05,1.65))
SOURCE=(
    "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820813/imgs/mobile_b.jpg",
    "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820816/imgs/mobile_f.jpg",
    "https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml",
    "https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314450.jpg",
    "https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314475.jpg"
)

def setup(scene,data):
    from refine_teaching_1 import Front
    entry=next(b for b in data["buildings"] if b.get("archive_code")=="B059")
    assert entry["key"]=="w743552440"
    ring=entry["polygon"][0]
    # Front direction north-to-south on the actual i4 west-return edge.
    assert (tuple(ring[5]),tuple(ring[4]))==EDGE
    f=Front(*EDGE)
    assert f.n.x<-.999 and 15.07<f.w<15.10,(f.w,f.n)
    root=next(o for o in scene.objects if o.get("档案编号")=="B059" and o.get("地图ID")==entry["key"])
    h=max((root.matrix_world@v.co).z for v in root.data.vertices)
    assert 9.65<h<9.90
    return root,f,h

def apply_b059_west(scene,parent,data):
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    from refine_east_pair import attach,materials
    assert GROUP not in bpy.data.collections
    root,f,h=setup(scene,data)
    c=collection(GROUP,parent or scene.collection)
    c["证据链接"]="\n".join(SOURCE)
    c["说明"]="旧全景双方向确认灰白短端墙+中部两组上下窗。2026照片仅证相邻新刷墙和银白窗框，西涂层现状未直接拍到。灰米饰壳保留旧影像色调作可编辑估配，不复制旧室外机台、警牌、电缆或地面设施。"
    c["原体量签名"]=geometry_signature(root)
    g=Batches(c);m=materials(noise_mat)
    m["shell_west"]=noise_mat("学2西端旧影像灰米色估配","969286","b2ac9d",.88,10,145,.003)
    m["spandrel"]=noise_mat("学2西端窗间旧影像灰色嵌面","6b6f70","83898a",.84,10,150,.002)
    def b(n,mat,u,d,z,w,dep,h):
        f.box(g,"西短墙 · "+n,m[mat],u,d,z,w,dep,h)
    # Stay inside the run, abut but do not overlap the north and south facade skins.
    b("灰米色饰壳","shell_west",f.w/2,.039,(h+.01)/2,f.w-.055,.082,h-.025)
    b("灰石勒脚","edges",f.w/2,.109,.34,f.w-.05,.144,.68)
    b("浅檐底","eaves",f.w/2,.21,h-.145,f.w-.035,.49,.17)
    b("深灰檐边","roof",f.w/2,.27,h-.013,f.w-.025,.57,.113)
    # Distinct central narrow stacked stairwell-like exterior glazing; function is not inferred.
    b("窗间灰色竖向嵌板","spandrel",WINDOW_U,.089,6.65,2.16,.105,4.52)
    for z,w,ht in WINDOWS:
        b("深窗口","opening",WINDOW_U,.159,z,w+.11,.048,ht+.10)
        b("灰蓝玻璃","glass",WINDOW_U,.197,z,w,.032,ht)
        for dx in (-w/2,-w/6,w/6,w/2):
            b("银白竖窗框","frame",WINDOW_U+dx,.224,z,.06,.069,ht+.06)
        for dz in (-ht/2,ht*.24,ht/2):
            b("银白横窗框","frame",WINDOW_U,.226,z+dz,w+.08,.070,.052)
        b("浅灰窗台","eaves",WINDOW_U,.228,z-ht/2-.073,w+.19,.20,.11)
    # Only the north corner drain shown in the two older images and the new north-wall drain system.
    f.tube(g,"西短墙 · 北角雨落管",m["frame"],(.31,.22,.36),(.31,.22,h-1.0),.039)
    f.tube(g,"西短墙 · 接檐斜弯",m["frame"],(.31,.22,h-1.0),(.31,.39,h-.20),.039)
    attach(g,root)
    return c

def check_b059_west(scene,data):
    root,f,h=setup(scene,data);c=bpy.data.collections[GROUP]
    assert geometry_signature(root)==c["原体量签名"]
    v=scene.view_layers[0];v.update();dg=v.depsgraph
    assert all(o.type=="MESH" and o.parent==root for o in c.objects)
    bvhs={o.name:_surface(o,dg) for o in c.objects}
    def hit(u,z):
        a,b=f.p(u,1.,z),f.p(u,-.035,z); out=[]
        for name,bvh in bvhs.items():
            if bvh:
                q=bvh.ray_cast(a,(b-a).normalized(),(b-a).length)
                if q[0] is not None:out.append((q[3],name))
        return min(out)[1] if out else ""
    for z,w,ht in WINDOWS:
        for du in (-.68,0,.69):
            assert hit(WINDOW_U+du,z).startswith("西短墙 · 灰蓝玻璃"),(z,du,hit(WINDOW_U+du,z))
    for x in (2.1,5.3,12.5):
        for z in (1.7,4.4,7.8):
            assert hit(x,z).startswith("西短墙 · 灰米色饰壳"),(x,z,hit(x,z))
    for x in (-.25,f.w+.25):
        assert not hit(x,5.16)
    return {"editable_mesh_groups":len(c.objects),"window_probes":6,"solid_wall_probes":9,
            "outside_control_probes":2,"site_edge_m":f.w}
