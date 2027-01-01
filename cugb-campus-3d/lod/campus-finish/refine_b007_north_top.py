"""B007 observed topmost paired-window band along the recessed north face.
No extrapolation to unseen lower storeys, transverse returns, or interiors.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b007_roof import frame
from refine_b007_north_recess import A,B,V,MOD
from refine_teaching_1 import Front,deps,glass_panel

COL="B007 · 教1楼 · 北中段最高窗带"
MARK="B007北中顶窗街景实证"
# Photographic independent station 4/8 normalization, not surveyed axis spacing.
AXES=(18.3,24.8,31.0,36.9,43.5,49.6,56.0,62.0,68.2,74.1)
ZMIN=9.35;ZGLASS=11.10;WH=1.53;WW=2.03
PHOTO="https://mapsv0.bdimg.com/?qt=pr3d&fovy=48&quality=90&panoid=09002200121902081309372927N&heading=185&pitch=8&width=1024&height=768"
PHOTO8="https://mapsv0.bdimg.com/?qt=pr3d&fovy=48&quality=90&panoid=09002200121902081309415347N&heading=155&pitch=8&width=1024&height=768"
def setup(scene,layers):
    root,sw,east,north,top=frame(scene,layers)
    assert MOD in root.modifiers
    f=Front((sw+B*east+V*north).xy,(sw+A*east+V*north).xy)
    assert 64.5<f.w<64.6 and f.n.y>.99 and 13.24<top<13.36
    return root,f,top,B*east.length

def apply_b007_north_top(scene,parent,layers):
    bpy.context.view_layer.update();root,f,top,origin=setup(scene,layers)
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
    c["关联楼体"]="B007 / w171762553";c["来源"]=PHOTO+" ; "+PHOTO8
    c["范围"]="北中退进长面64.57m最高一排，9对浅灰窗及红墙分隔轴；9.35m以下及其他立面保留。"
    c["尺寸性质"]="2019成府路三个独立机位目视估配，2026北院近照仅材料辅助；非现场测绘。"
    _,Batches,_=deps();g=Batches(c)
    names={"brick":"教1旧暖红砖","cement":"教1浅青灰窗框","cement_light":"教1浅灰嵌板","shadow":"教1压花浅板暗边","glass":"低对比青蓝反射","opening":"窗口旧槽阴影","frame":"铝窗扇与雨管"}
    m={k:bpy.data.materials[v] for k,v in names.items()}
    # Independent face envelope: backed by the existing evaluated Boolean face.
    f.box(g,"北顶窗 · 暖砖背面",m["brick"],f.w/2,.025,(top+ZMIN)/2,f.w-.11,.065,top-ZMIN)
    window_centres=[]
    for a,b in zip(AXES,AXES[1:]):
        l=origin-b;r=origin-a;u=(l+r)/2
        f.box(g,"北顶窗 · 成对浅青灰窗带",m["cement"],u,.103,10.76,r-l-.47,.112,2.80)
        for x in (u-(r-l)*.23,u+(r-l)*.23):
            window_centres.append(x)
            glass_panel(f,g,m,"北顶窗 · 独立可辨窗",x,ZGLASS,WW,WH,.22)
            f.capsule(g,"北顶窗 · 圆角窗裙暗边",m["shadow"],x,.174,9.92,WW,.62,.035)
            f.capsule(g,"北顶窗 · 浅色圆角窗裙",m["cement_light"],x,.198,9.92,WW-.13,.51,.027)
    # Existing outer roof remains at same top, this is a facade cornice, not added floor.
    f.box(g,"北顶窗 · 浅灰连续檐下带",m["cement"],f.w/2,.095,12.54,f.w-.11,.126,.65)
    f.box(g,"北顶窗 · 浅灰檐沿",m["cement_light"],f.w/2,.15,top-.125,f.w-.11,.246,.22)
    parts=g.flush()
    for p in parts:
        p[MARK]=True;p["关联楼体"]="B007";p["证据"]=PHOTO+" ; "+PHOTO8
    bpy.context.view_layer.update()
    return {"editable_meshes":len(parts),"length_m":f.w,"nominal_pairs":9,"upper_visible_windows":18}

def check_b007_north_top(scene,layers):
    root,f,top,origin=setup(scene,layers)
    parts=list(bpy.data.collections[COL].objects)
    assert len(parts)==11 and all(p.type=="MESH" and p.get(MARK) and not p.parent and not p.hide_render and not p.hide_viewport for p in parts)
    bpy.context.view_layer.update()
    verts=[];polys=[];names=[]
    for o in parts:
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>0,(o.name,"solid")
        bm.free()
        k=len(verts)
        for v in o.data.vertices:
            p=o.matrix_world@v.co;d=p-f.a
            assert .03<d.dot(f.v)<f.w-.03 and ZMIN-.002<p.z<top+.002,(o.name,tuple(p))
            verts.append(p)
        for p in o.data.polygons:
            polys.append(tuple(k+i for i in p.vertices));names.append(o.name)
    tree=BVHTree.FromPolygons(verts,polys);dg=bpy.context.evaluated_depsgraph_get()
    probes=scene_probes=0
    def probe(x,z,label,actual=False):
        nonlocal probes,scene_probes
        p=f.p(x,.9,z)
        hit,_,i,_=tree.ray_cast(p,-f.n,.96)
        assert hit and label in names[i],(x,z,label,names[i] if hit else None)
        if actual:
            ok,loc,_,_,ob,_=scene.ray_cast(dg,p,-f.n,distance=.96)
            assert ok and ob.get(MARK) and label in ob.name,(x,z,label,ob.name if ob else None)
            scene_probes+=1
        probes+=1
    for a,b in zip(AXES,AXES[1:]):
        l=origin-b;r=origin-a;u=(l+r)/2
        for x in (u-(r-l)*.23,u+(r-l)*.23):
            for dx in (-.41,.41):
                for dz in (-.25,.30):probe(x+dx,ZGLASS+dz,"窗面玻璃",True)
            probe(x,9.92,"浅色圆角窗裙",True)
            probe(x,ZGLASS,"铝合金竖分格",True)
            probe(x+.35,ZGLASS+WH*.27,"三横窗梃")
        probe(u,12.54,"浅灰连续檐下带",True)
        probe(l,ZGLASS,"暖砖背面",True)
    probe(origin-AXES[-1],ZGLASS,"暖砖背面",True)
    neg=0
    for u in (1,5,12,20,30,40,50,60,63):
        for z in (3,6,8.5,9.2,top+.2):
            q,*_=tree.ray_cast(f.p(u,.9,z),-f.n,.97)
            assert q is None,(u,z)
            neg+=1
    return {"editable_meshes":len(parts),"length_m":f.w,"nominal_pairs":9,"upper_visible_windows":18,
            "surface_probes":probes,"actual_scene_probes":scene_probes,"negative_scope_probes":neg}
