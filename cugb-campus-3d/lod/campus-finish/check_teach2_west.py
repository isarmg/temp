"""B009 west production readback and comparison against the original v52."""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_teaching_lane import core_signature
from refine_dorm19_arcades import _surface
from refine_teach2_west import (
    AXES,BASE_AXES,LOW,MARK,PLATE_CN,PLATE_NO,ROOF,SCOPE,SIGN,SIGN_U,SIGN_Z,SOUTH_RED,TOP_WINDOW_Z,
    apply_teach2_west,axes,frame,read_layers,root_of,
)


def vols(obs,dep,fonts=False):
    out={}
    for o in obs:
        if o.type!="MESH" and not (fonts and o.type=="FONT"):continue
        if o.hide_render or o.hide_viewport:continue
        t=_surface(o,dep)
        if t:out[o.name]=t
    return out


def sight(index,f,u,z,start=.936,end=-.022):
    start,end=f.p(u,start,z),f.p(u,end,z)
    axis=end-start
    hits=[]
    for k,t in index.items():
        h=t.ray_cast(start,axis.normalized(),axis.length)
        if h[0] is not None:hits.append((round(h[3],6),k))
    return min(hits) if hits else (None,"")


def check_teach2_west(scene,layers):
    r=root_of(scene)
    f,fs=frame(layers)
    c=bpy.data.collections[SCOPE]
    assert len(c.children)==1 and c.children[0].name==SIGN
    sign=c.children[0]
    assert len(sign.objects)==7 and all(o.parent==r and o[MARK] for o in c.all_objects)
    v=scene.view_layers[0]
    v.update()
    dp=v.depsgraph
    bvh=vols(c.objects,dp)
    assert len(bvh)==len(c.objects)>=25
    coords=[]
    for o in c.objects:
        assert o.type=="MESH" and len(o.data.materials)==1 and not o.library and not o.data.library
        assert not o.hide_viewport and not o.hide_render and not o.modifiers
        assert "入口" not in o.name and "停车" not in o.name
        for p in (o.matrix_world@vv.co for vv in o.data.vertices):
            u=(p-f.a).dot(f.v)
            d=(p-f.a).dot(f.n)
            assert -.004<u<f.w+.004 and -.050<d<.669 and LOW-.002<p.z<ROOF,(o.name,u,d,p.z)
            coords.append((u,d,p.z))
    assert abs(min(z for u,d,z in coords)-LOW)<.002
    hits=skirt=red_floor=0
    for i,(a,b) in enumerate(axes()):
        u=a+(b-a)*.40
        for j,z in enumerate(TOP_WINDOW_Z):
            _,name=sight(bvh,f,u,z+.060)
            assert name.startswith("西端 · 浅石竖带内三排高窗"),(i,j,name)
            hits+=1
            h=1.574 if j<2 else 1.468
            _,name=sight(bvh,f,u,z-h*.5-(.449 if j==0 else .676))
            assert name=="西端 · 独立圆角浅石窗裙",(i,j,name)
            skirt+=1
        if i in BASE_AXES:
            _,name=sight(bvh,f,u,2.38)
            assert name.startswith("西端 · 红基座内已见低窗"),(i,name)
            red_floor+=1
    for u in (SOUTH_RED+.6,27.41,29.28,f.w-.213):
        for z in (6.81,9.22,12.47):
            assert sight(bvh,f,u,z)[1]=="西端 · 南端宽实红砖墩",(u,z,sight(bvh,f,u,z))
    cn,no=(sign.objects[n] for n in (PLATE_CN,PLATE_NO))
    assert (cn.data.body,no.data.body)==("教2楼","2")
    for o in (cn,no):
        assert o.type=="FONT" and o.data.font.packed_file and o.data.font==cn.data.font
        assert o.matrix_world.to_3x3().col[0].normalized().dot(f.v)>.999
        assert o.matrix_world.to_3x3().col[2].normalized().dot(f.n)>.999
        assert abs(o.matrix_world.to_translation().z-SIGN_Z)<.13
    def xspan(o):
        u=[(o.matrix_world@Vector(p)-f.a).dot(f.v) for p in o.bound_box]
        return min(u),max(u)
    a,b=xspan(cn);p,q=xspan(no)
    assert SIGN_U-.744<a<b<p<q<SIGN_U+.747
    for name,obj in ((PLATE_CN,cn),(PLATE_NO,no)):
        mesh=obj.evaluated_get(dp).to_mesh()
        try:assert len(mesh.polygons)>40,(name,len(mesh.polygons))
        finally:obj.evaluated_get(dp).to_mesh_clear()
    sgeo=vols(sign.objects,dp,True)
    assert all(sgeo.get(o.name) for o in (cn,no))
    assert sight(sgeo,f,SIGN_U-.652,SIGN_Z+.14)[1]=="教2西端楼牌 · 左伸蓝弧角板"
    assert sight(sgeo,f,SIGN_U+.681,SIGN_Z-.186)[1]=="教2西端楼牌 · 下衬银白整片"
    assert sight(bvh,f,SIGN_U,SIGN_Z)[1]=="西端 · 南端宽实红砖墩"
    grounded=0
    soil=scene.objects.get("OSM 校园地表")
    if soil:
        g=_surface(soil,dp)
        for u in (1.6,7.71,14.53,21.21,27.33):
            q=g.ray_cast(f.p(u,.216,.12),(0,0,-1),.31)[0]
            assert q is not None and LOW<q.z<.07,(u,q)
            grounded+=1
    return dict(west_width_m=round(f.w,3),native_meshes=len(bvh)+len(sign.objects)-2,
                live_text_runs=2,visible_window_axes=AXES,tested_upper_panes=hits,
                tested_relief_panels=skirt,tested_low_red_plinth_windows=red_floor,
                actual_ground_probes=grounded,room_pier_applied_as_seen=True)


def scene_profile(geometry,fs):
    seen={}
    for i,f in enumerate(fs):
        if i==10:continue
        for u in (.15,.32,.53,.72,.86):
            for z in (.34,1.76,3.67,4.45,6.27,8.80,12.55,14.79):
                seen[(i,u,z)]=sight(geometry,f,u*f.w,z,1.45,-.05)
    return seen


def compare_v52(scene,layers):
    r=root_of(scene)
    v=scene.view_layers[0];v.update();dp=v.depsgraph
    old=[r,*r.children]
    ids={o.get("档案编号") for o in scene.objects if o.get("档案编号")}
    pins={o.name:core_signature(o) for o in old}
    _,fs=frame(layers)
    before=scene_profile(vols(old,dp,True),fs)
    park=[o for o in scene.objects if "教2东" in o.name and ("车位" in o.name or "停车" in o.name or "步道" in o.name)]
    assert park or any(c.name.startswith(("教2东","B009 · 教2楼东")) for c in scene.collection.children_recursive)
    park_hashes={o.name:core_signature(o) for o in park}
    apply_teach2_west(scene,None,layers)
    v.update()
    out=check_teach2_west(scene,layers)
    assert pins=={o.name:core_signature(o) for o in old}
    assert park_hashes=={o.name:core_signature(o) for o in park}
    assert ids=={o.get("档案编号") for o in scene.objects if o.get("档案编号")}
    current=scene_profile(vols((r,*r.children),dp,True),fs)
    wrong={str(k):(before[k],current[k]) for k in before if before[k]!=current[k]}
    assert not wrong,wrong
    out.update(unchanged_old_b009_objs=len(old),unchanged_other_face_points=len(before),
               unchanged_archival_ids=len(ids),unchanged_east_parking_pieces=len(park_hashes))
    return out


if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:]
    assert len(a) in (1,2) and (len(a)==1 or a[1]=="--baseline")
    fn=compare_v52 if len(a)==2 else check_teach2_west
    print("TEACH2_WEST_READBACK",json.dumps(fn(bpy.context.scene,read_layers(a[0])),ensure_ascii=False))
