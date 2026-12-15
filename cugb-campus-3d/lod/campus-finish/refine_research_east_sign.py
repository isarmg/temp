"""Replace only B010's eastern south-facing blue sign; preserve the co-batched western sign."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

CODE,KEY="B010","w244249220"
GROUP="B010 · 南面东侧 · 综合科研楼蓝牌"
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/"
CAPTURE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820791/imgs/mobile_b.jpg"
NAME="综合科研楼"
FONT="B010ResearchPlacardSans.otf"
A="蓝牌 · 衬板"
B="蓝牌 · 靛蓝底"
C="蓝牌 · 综合科研楼"
WIDTH,HEIGHT=1.552,.493
U,Z,D=28.213,7.105,1.166


def archive_parts(scene):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY]
    assert root["校方平面图别名"]==NAME
    found={n:[] for n in (A,B,C)}
    for obj in root.children_recursive:
        for n in found:
            if obj.type=="MESH" and obj.name==f"{CODE} · {n}":
                found[n].append(obj)
    assert all(len(v)==1 for v in found.values()),{k:len(v) for k,v in found.items()}
    return root,{n:o[0] for n,o in found.items()}


def signature(ob,side,center,u):
    # Includes vertex positions and per-polygon winding/connectivity; insensitive to BMesh indexing.
    coords=[ob.matrix_world@v.co for v in ob.data.vertices]
    slct=[(p-center).dot(u)*side>.01 for p in coords]
    norm=[tuple(round(v,6) for v in p) for p in coords]
    verts=sorted(v for v,keep in zip(norm,slct) if keep)
    faces=[]
    for face in ob.data.polygons:
        f=list(face.vertices)
        state=[slct[j] for j in f]
        assert all(state) or not any(state), "Expected separated east/west plate geometry"
        if all(state):
            ring=tuple(norm[j] for j in f)
            faces.append(min(ring[i:]+ring[:i] for i in range(len(ring))))
    value=hashlib.sha256(repr((verts,sorted(faces),tuple(m.name for m in ob.data.materials))).encode()).hexdigest()
    return {"verts":len(verts),"faces":len(faces),"sha256":value}


def cut_only_east(ob,center,u):
    bm=bmesh.new()
    try:
        bm.from_mesh(ob.data)
        east=[p for p in bm.verts if (ob.matrix_world@p.co-center).dot(u)>.01]
        west_count=len(bm.verts)-len(east)
        if not east or not west_count:
            raise ValueError("Missing one of the two original blue plates")
        bmesh.ops.delete(bm,geom=east,context="VERTS")
        assert len(bm.verts)==west_count
        bm.to_mesh(ob.data)
        ob.data.update()
    finally:
        bm.free()


def attach(o,root):
    mw=o.matrix_world.copy()
    o.parent=root
    o.matrix_parent_inverse=root.matrix_world.inverted()
    o.matrix_world=mw


def apply_research_east_sign(scene,data,asset_dir=None):
    from refine_research import frame
    from refine_east_signs import basis,box,metal,text
    from campus_crest import add_crest
    if bpy.data.collections.get(GROUP):
        raise ValueError("B010 east sign already applied")
    font_path=(Path(asset_dir) if asset_dir else Path(__file__).resolve().parent)/FONT
    if not font_path.exists():
        raise FileNotFoundError(font_path)
    font=bpy.data.fonts.load(str(font_path),check_existing=True)
    if not font.packed_file:
        font.pack()
    root,arch=archive_parts(scene)
    center,u,v,_,_=frame(data)
    bpy.context.view_layer.update()
    before={n:{str(s):signature(ob,s,center,u) for s in (-1,1)} for n,ob in arch.items()}
    assert all(a["1"]["verts"]>0 and a["-1"]["verts"]>0 for a in before.values())
    c=bpy.data.collections.new(GROUP)
    arch[B].users_collection[0].children.link(c)
    c["改动前东西件签名"]=json.dumps(before,ensure_ascii=False,sort_keys=True)
    c["依据"]=SOURCE+" 072/6664846 b：南主墙东柱的「科研楼」后缀、右端圆角和白色徽位；073/6664845 与校方平面图补全名称。"
    c["先前版本"]="保留原白衬板和整组西牌，既有东块原位更新为蓝圆角、白中文字及白色徽位；不重建极细下排。"
    c["徽位可信限度"]="照片可辨白色徽位/形态，轮廓采用现行盾形规范反白，不声称近照辨认微字或内部全部笔画。"
    base=arch[B].data.materials[0]
    assert base is not None
    P=basis(center+U*u-D*v+Vector((0,0,Z)),u)
    cut_only_east(arch[B],center,u)
    cut_only_east(arch[C],center,u)
    box(c,"B010 东侧 · 原位蓝色圆角前板",base,P,WIDTH,HEIGHT,.088,rounded=True)
    white=metal("B010 东侧 · 楼牌米白字漆",(.91,.93,.88),.04,.56)
    inscription=text(c,"B010 东侧 · 综合科研楼（活字）",NAME,font,white,P,.233,-.121,.063,.0892,maxw=1.102)
    inscription.data.extrude=.00016
    inscription.data.bevel_depth=.00008
    add_crest(c,"B010 东侧 · 正面规范反白校徽",P@Matrix.Translation((.529,.061,.0895)),.196,white,base)
    bpy.context.view_layer.update()
    for ob in c.objects:
        attach(ob,root)
    root["东南蓝牌"]=c["依据"]+" 圆角蓝板、中文活字与规范反白徽；西面原牌不动，不补小字。"
    check_research_east_sign(scene,data)
    return c


def check_research_east_sign(scene,data):
    from refine_research import frame
    root,arch=archive_parts(scene)
    center,u,v,_,_=frame(data)
    c=bpy.data.collections[GROUP]
    before=json.loads(c["改动前东西件签名"])
    for n,ob in arch.items():
        assert not ob.hide_render
        assert signature(ob,-1,center,u)==before[n]["-1"],n
        a=signature(ob,1,center,u)
        if n==A:
            assert a==before[n]["1"],n
        else:
            assert a["verts"]==a["faces"]==0,n
    new=list(c.objects)
    assert len(new)==4 and all(o.parent==root and not o.hide_render for o in new)
    face,=[o for o in new if "圆角前板" in o.name]
    lettering,=[o for o in new if o.type=="FONT"]
    crest=[o for o in new if "反白校徽" in o.name]
    assert lettering.data.body==NAME and lettering.data.font.packed_file and len(crest)==2
    for ob in [face]+crest:
        pts=[ob.matrix_world@x.co for x in ob.data.vertices]
        assert len(pts)>15 if ob in crest else len(pts)>=14
        assert all(U-WIDTH/2-.005<(p-center).dot(u)<U+WIDTH/2+.005 for p in pts)
        assert all(-D-.10<(p-center).dot(v)<-D+.005 for p in pts)
    assert (lettering.matrix_world.to_3x3()@Vector((0,0,1))).normalized().dot(-v)>.999
    assert all(o.matrix_world.to_3x3().determinant()>0 for o in crest)
    dg=bpy.context.evaluated_depsgraph_get()
    pt=center+U*u+Vector((0,0,Z-.156))-v*(D+.31)
    hit,loc,_,_,ob,_=scene.ray_cast(dg,pt,v,distance=.33)
    assert hit and ob==face,(ob.name if ob else None,loc)
    return {"building":CODE,"only_east":True,"west_meshes_identical":3,
            "original_backing_both_kept":True,"editable_text":lettering.data.body,
            "crest_meshes":len(crest),"sign_total":2,"front_ray_visible":True}


if __name__=="__main__":
    par=argparse.ArgumentParser()
    par.add_argument("--helper-dir",type=Path)
    par.add_argument("--assets",type=Path)
    par.add_argument("--layers",type=Path,required=True)
    par.add_argument("--out",type=Path)
    par.add_argument("--check",action="store_true")
    args=par.parse_args(sys.argv[sys.argv.index("--")+1:])
    if args.helper_dir:
        sys.path.insert(0,str(args.helper_dir.resolve()))
    data=json.load(gzip.open(args.layers,"rt"))
    scene=bpy.context.scene
    if not args.check:
        apply_research_east_sign(scene,data,args.assets)
    print(json.dumps(check_research_east_sign(scene,data),ensure_ascii=False))
    if args.out:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.out.resolve()),compress=True,relative_remap=False)
