"""Remove the two exterior areas identified on the owner's screenshots.

Build-time operation on the delivered assembly only; the geographic inputs
and earlier .blend versions are not written. Boundary below is a display
crop fitted to the preserved streets, not a parcel or legal survey.
"""
import json
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

EXCLUDED={
 "B034":"w609321887","B035":"w609321889","B045":"w658100013","B046":"w658100014",
 "B047":"w658100015","B049":"w658100022","B050":"w658100023","B051":"w658100024",
 "B052":"w658100025","B053":"w658100026","B054":"w658100027",
 "X001":"r13981193","X006":"w1046049765","X007":"w1046073072","X008":"w1046073074",
 "X009":"w1046073077","X010":"w1046073097",
}
DROP_FEATURES={
 "w1046049760","w1046073096",
 "w609319220","w1474762167","w1474762168","w1478721504","w1478721505","w1478721506",
 "w1481016174","w550878980","w1478721485",
}
# Keep y >= south and the union (north of gym-side cut OR east of central route-side cut).
N=( -.030,1.,-26.18 )
E=(1.,.02285,-127.55)
S=(-.019,1.,135.027)
MARK="校外范围校正"

def distance(v,eq):
    a,b,c=eq
    return a*v[0]+b*v[1]+c

def inverse(eq):
    return tuple(-v for v in eq)

def clip(points,eq,eps=1e-7):
    if not points:return []
    result=[]
    for a,b in zip(points[-1:]+points[:-1],points):
        da,db=distance(a,eq),distance(b,eq)
        ia,ib=da>=-eps,db>=-eps
        if ia!=ib and abs(da-db)>1e-10:
            p=a+(b-a)*(da/(da-db))
            if not result or (result[-1]-p).length>eps:result.append(p)
        if ib and (not result or (result[-1]-b).length>eps):result.append(b)
    if len(result)>1 and (result[-1]-result[0]).length<eps:result.pop()
    return result

def inside(v):
    return distance(v,S)>=-2e-4 and (distance(v,N)>=-2e-4 or distance(v,E)>=-2e-4)

def planar_crop(o):
    """Two disjoint half-plane pieces; preserve original material assignments."""
    old=o.data; old.calc_loop_triangles()
    mat=o.matrix_world.copy(); inv=mat.inverted()
    coords=[mat@v.co for v in old.vertices]
    if all(map(inside,coords)):return False
    vs=[];fs=[];materials=[]
    for t in old.loop_triangles:
        p=clip([coords[i] for i in t.vertices],S)
        for q in (clip(p,E),clip(clip(p,inverse(E)),N)):
            if len(q)<3:continue
            area=sum((q[j]-q[0]).cross(q[j+1]-q[0]).length for j in range(1,len(q)-1))
            if area<1e-9:continue
            off=len(vs);vs.extend(inv@v for v in q);fs.append(tuple(range(off,len(vs))))
            materials.append(t.material_index)
    if not fs:
        bpy.data.objects.remove(o,do_unlink=True)
        return True
    new=bpy.data.meshes.new(old.name+" · 校界裁切")
    new.from_pydata(vs,[],fs);new.update()
    for m in old.materials:new.materials.append(m)
    for face,index in zip(new.polygons,materials):face.material_index=index
    o.data=new
    return True

def solid_cut(scene,base,eqs,label):
    q=[Vector((-370,-380,0)),Vector((690,-380,0)),Vector((690,590,0)),Vector((-370,590,0))]
    for e in eqs:q=clip(q,e)
    assert len(q)>=3
    n=len(q);f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    f.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    mesh=bpy.data.meshes.new("临时校外裁切体")
    mesh.from_pydata([(v.x,v.y,z) for z in (-60,15) for v in q],[],f);mesh.update()
    knife=bpy.data.objects.new("临时校外裁切体",mesh);scene.collection.objects.link(knife)
    mod=base.modifiers.new(label,'BOOLEAN');mod.operation="DIFFERENCE";mod.solver="EXACT";mod.object=knife
    scene.view_layers[0].update()
    dg=scene.view_layers[0].depsgraph
    copy=bpy.data.meshes.new_from_object(base.evaluated_get(dg),depsgraph=dg)
    bad=[(tuple(v),tuple(round(distance(v,k),7) for k in (N,E,S))) for v in (base.matrix_world@q.co for q in copy.vertices) if not inside(v)]
    print("TRIM",label,len(copy.polygons),len(bad),bad[:20],flush=True)
    assert len(copy.polygons)>10 and (not bad or label=="南界"),label
    base.modifiers.remove(mod)
    base.data=copy
    bpy.data.objects.remove(knife,do_unlink=True)
    bpy.data.meshes.remove(mesh)

def remove_exterior(scene):
    if scene.get(MARK):raise RuntimeError("范围已经校正")
    targets={o["档案编号"]:o for o in scene.objects if o.get("档案编号") in EXCLUDED}
    assert {i:o.get("地图ID") for i,o in targets.items()}==EXCLUDED
    keep={o["档案编号"]:o["地图ID"] for o in scene.objects
          if o.get("档案编号") and (o.get("校区边界内") or o.get("档案编号")=="B023")
          and o.get("档案编号") not in EXCLUDED}
    assert len(keep)==46 and set(keep)>=set(("B005","B006","B025","B028","B033","B095"))
    clips=[];additional=[]
    for o in list(targets.values()):
        for child in reversed(o.children_recursive):bpy.data.objects.remove(child,do_unlink=True)
        label=scene.objects.get(o["档案编号"]+" · 屋顶编号")
        if label:bpy.data.objects.remove(label,do_unlink=True)
        bpy.data.objects.remove(o,do_unlink=True)
    lands={"04 · 道路、运动场与广场","05 · 绿地与示意乔木"}
    for o in list(scene.objects):
        if o.type!="MESH":continue
        n=o.name
        if any(w in n for w in DROP_FEATURES) or n.startswith("B047 · 北立面"):
            bpy.data.objects.remove(o,do_unlink=True);additional.append(n);continue
        if n in ("OSM 校园地表","校区参考边界") or any(g.name in lands for g in o.users_collection):
            if planar_crop(o):clips.append(n)
    c=bpy.data.collections.get("B047 · 学16南侧匿名楼 · 可见北段")
    if c is not None:
        for o in list(c.all_objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.collections.remove(c)
    base=scene.objects["校园与街区模型底板"]
    solid_cut(scene,base,(inverse(S),),"南界")
    solid_cut(scene,base,(inverse(N),inverse(E)),"体育馆南侧")
    scene[MARK]="用户两张范围图；移除11个误归校园建筑与6个南街区背景。保留原 GIS，地台为显示裁边而非法定界址。"
    scene["原范围移除档案"]=json.dumps(EXCLUDED,ensure_ascii=False,sort_keys=True)
    scene["剩余校园档案"]=json.dumps(keep,ensure_ascii=False,sort_keys=True)
    scene["裁切平面层"]=json.dumps(clips,ensure_ascii=False)
    scene["移除校外道路和场地"]=json.dumps(additional,ensure_ascii=False)
    index=bpy.data.texts.get("北地东段 · 场景和楼栋索引")
    if index:
        t=index.as_string().replace("21栋尚未精修的粗模","11栋尚未精修的粗模")
        index.clear()
        index.write("v37 范围校正：依两张截图删除体育馆南侧、操场西南及南侧的校外背景。现保留 46 个校内模型楼栋和 21 个体育馆室内视图。原 GIS 不改写。\n"+t)
    return keep

def verify_scope(scene):
    assert scene.get(MARK)
    assert json.loads(scene["原范围移除档案"])==EXCLUDED
    kept={o["档案编号"]:o["地图ID"] for o in scene.objects
          if o.get("档案编号") and (o.get("校区边界内") or o.get("档案编号")=="B023")}
    assert kept==json.loads(scene["剩余校园档案"]) and len(kept)==46
    assert not ({o.get("档案编号") for o in scene.objects}&EXCLUDED.keys())
    for n in DROP_FEATURES:assert not any(n in o.name for o in scene.objects)
    labels={o.name for o in scene.objects if o.type=="FONT"}
    assert not (labels & {k+" · 屋顶编号" for k in EXCLUDED})
    assert len(bpy.data.scenes)==22 and not bpy.data.actions and not bpy.data.libraries
    assert all(s.camera and s.get("室外对应楼栋","").startswith("B005") for s in bpy.data.scenes if s!=scene)
    for name in ("中北路","地大南路.001","西场 · 不压原球场的连续橡胶跑道","摇篮路"):
        assert name in scene.objects and not scene.objects[name].hide_render
    for n in ("校园与街区模型底板","OSM 校园地表","校区参考边界"):
        o=scene.objects[n]
        assert all(inside(o.matrix_world@v.co) for v in o.data.vertices),n
    terrain=scene.objects["OSM 校园地表"]
    tree=BVHTree.FromPolygons([terrain.matrix_world@v.co for v in terrain.data.vertices],[tuple(p.vertices) for p in terrain.data.polygons])
    for x,y in ((-80,0),(0,-50),(109,-95),(200,-151),(350,-148)):
        assert tree.ray_cast(Vector((x,y,5)),Vector((0,0,-1)),20)[0] is None,(x,y)
    for x,y in ((-54,55),(90,71),(220,20),(350,-78),(135,-100)):
        assert tree.ray_cast(Vector((x,y,5)),Vector((0,0,-1)),20)[0] is not None,(x,y)
    nonbuilding=sorted(o["档案编号"] for o in scene.objects if o.get("档案编号") in {"B101","B104"} and o.get("当前形态") and o.hide_render)
    return {"campus_buildings":len(kept),"scope_archive_records":len(kept),"corrected_nonbuilding_records":nonbuilding,"removed_outside_buildings":len(EXCLUDED),"gym_views":21,
            "outside_ground_probes":5,"protected_ground_probes":5,
            "clipped_layers":json.loads(scene["裁切平面层"])}


if __name__=="__main__":
    import sys
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    print(verify_scope(scene) if scene.get(MARK) else remove_exterior(scene),flush=True)
    out=sys.argv[sys.argv.index("--")+1:]
    if out:bpy.ops.wm.save_as_mainfile(filepath=out[0],compress=True,relative_remap=False)
