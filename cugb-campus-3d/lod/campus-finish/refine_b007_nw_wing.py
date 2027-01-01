"""B007 west projecting wing: north-facing isolated band, not west short face."""
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from refine_b007_roof import frame
from refine_b007_north_recess import A,MOD
from refine_teaching_1 import Front,deps,glass_panel
COL="B007 · 教1楼 · 西凸翼独立北墙"
MARK="B007西凸翼北面街景实证"
# SW-origin eastward local coordinates; all dimensions are nominal.
US=(5.05,6.90,8.75);ROWS=(5.10,8.09,11.10)
ZMIN=4.20;W=1.42;H=1.53
PHOTO10="https://mapsv0.bdimg.com/?qt=pr3d&fovy=35&quality=100&panoid=09002200121902081309440727N&heading=166&pitch=7&width=1024&height=768"
PHOTO11="https://mapsv0.bdimg.com/?qt=pr3d&fovy=35&quality=100&panoid=09002200121902081309445727N&heading=160&pitch=7&width=1024&height=768"
PHOTO12="https://mapsv0.bdimg.com/?qt=pr3d&fovy=35&quality=100&panoid=09002200121902081309456117N&heading=155&pitch=7&width=1024&height=768"
def setup(scene,layers):
    root,sw,east,north,top=frame(scene,layers)
    assert MOD in root.modifiers
    f=Front((sw+A*east+north).xy,(sw+north).xy)
    assert 13.8<f.w<13.9 and f.n.y>.99
    return root,f,top
def apply_b007_nw_wing(scene,parent,layers):
    bpy.context.view_layer.update()
    root,f,top=setup(scene,layers)
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
    c["关联楼体"]="B007 / w171762553";c["来源"]=PHOTO10+" ; "+PHOTO11+" ; "+PHOTO12
    c["范围"]="西凸翼独立正北面，三个名义窗轴、三排街景可见窗；4.20m以下、其余墙面与低裙未见部位保留。"
    c["尺寸性质"]="2019成府路独立站10/11/12与8；轴线视觉估配，不是测绘。"
    _,Batches,_=deps();g=Batches(c)
    names={"brick":"教1旧暖红砖","cement":"教1浅青灰窗框","cement_light":"教1浅灰嵌板","shadow":"教1压花浅板暗边","glass":"低对比青蓝反射","opening":"窗口旧槽阴影","frame":"铝窗扇与雨管"}
    m={k:bpy.data.materials[v] for k,v in names.items()}
    f.box(g,"西凸翼北墙 · 暖砖背面",m["brick"],f.w/2,.025,(top+ZMIN)/2,f.w-.11,.065,top-ZMIN)
    # Continuous narrow grey central band, flanked by distinctly broad brick piers.
    f.box(g,"西凸翼北墙 · 浅青灰竖窗带",m["cement"],f.w-6.9,.10,(12.14+ZMIN)/2,5.54,.12,12.14-ZMIN)
    for z in ROWS:
        for uu in US:
            x=f.w-uu
            glass_panel(f,g,m,"西凸翼北墙 · 实景窗",x,z,W,H,.22)
            if z>6: # below lowest visible window obscured by low buildings/columns
                f.capsule(g,"西凸翼北墙 · 圆角窗裙暗边",m["shadow"],x,.174,z-1.18,W+.03,.60,.035)
                f.capsule(g,"西凸翼北墙 · 浅色圆角窗裙",m["cement_light"],x,.198,z-1.18,W-.09,.49,.027)
    f.box(g,"西凸翼北墙 · 檐下灰带",m["cement"],f.w/2,.095,12.54,f.w-.11,.126,.65)
    f.box(g,"西凸翼北墙 · 浅灰檐沿",m["cement_light"],f.w/2,.15,top-.125,f.w-.11,.246,.22)
    parts=g.flush()
    for p in parts:
        p[MARK]=True;p["关联楼体"]="B007";p["证据"]=PHOTO10+" ; "+PHOTO11+" ; "+PHOTO12
    bpy.context.view_layer.update()
    return {"editable_meshes":len(parts),"north_width_m":f.w,"window_axes":3,"visible_rows":3,"window_total":9}
def check_b007_nw_wing(scene,layers):
    root,f,top=setup(scene,layers);parts=list(bpy.data.collections[COL].objects)
    assert len(parts)==11 and all(p.type=="MESH" and p.get(MARK) and not p.parent and not p.hide_render and not p.hide_viewport for p in parts)
    bpy.context.view_layer.update();vv=[];ff=[];names=[]
    for o in parts:
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>0
        bm.free();k=len(vv)
        for v in o.data.vertices:
            p=o.matrix_world@v.co;d=p-f.a
            assert .03<d.dot(f.v)<f.w-.03 and ZMIN-.002<p.z<top+.002,(o.name,tuple(p))
            vv.append(p)
        for p in o.data.polygons:
            ff.append(tuple(k+i for i in p.vertices));names.append(o.name)
    tree=BVHTree.FromPolygons(vv,ff);dg=bpy.context.evaluated_depsgraph_get()
    hits=0
    def probe(x,z,tag):
        nonlocal hits
        pt=f.p(x,.9,z)
        q,_,i,_=tree.ray_cast(pt,-f.n,.96)
        assert q and tag in names[i],(x,z,tag,names[i] if q else None)
        ok,_,_,_,o,_=scene.ray_cast(dg,pt,-f.n,distance=.96)
        assert ok and o.get(MARK) and tag in o.name,(x,z,o.name if o else None)
        hits+=1
    for u in US:
        x=f.w-u
        for z in ROWS:
            for dx in (-.28,.28):
                for dz in (-.25,.30):probe(x+dx,z+dz,"窗面玻璃")
            probe(x,z,"铝合金竖分格");probe(x+.29,z+H*.27,"三横窗梃")
            if z>6:probe(x,z-1.18,"浅色圆角窗裙")
    for x in (.4,2,11,13):probe(x,8.1,"暖砖背面")
    for x in (1,5,9,12):probe(x,12.54,"檐下灰带")
    neg=0
    for x in (1,3,5,7,9,11,13):
        for z in (1,2,3,4.10,top+.2):
            q,*_=tree.ray_cast(f.p(x,.9,z),-f.n,.97)
            assert q is None,(x,z);neg+=1
    return {"editable_meshes":len(parts),"north_width_m":f.w,"window_axes":3,"visible_rows":3,
            "window_total":9,"surface_and_scene_probes":hits,"negative_scope_probes":neg}
