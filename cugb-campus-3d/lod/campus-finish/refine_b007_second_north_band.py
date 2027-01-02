"""B007: six second-row windows in photographed west part of recessed north wall."""
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from refine_b007_north_top import setup,AXES,MARK as OLD_MARK,ZMIN as OLD_ZMIN
from refine_teaching_1 import deps,glass_panel
COL="B007 · 北中西段次排"
MARK="B007北中次排西段实见"
SOURCE="2019-02-08 独立街景站8/10/11/12，沿凹墙顶排既有分轴配准；仅西侧三个可辨窗组，不推测低窗裙、整排或实测楼层。"
US=AXES[:4]
ZMIN,ZMAX,ZGLASS,WW,WH=7.18,OLD_ZMIN-.001,8.09,2.03,1.53

def apply(scene,parent,layers):
    root,f,top,origin=setup(scene,layers)
    assert not bpy.data.collections.get(COL)
    c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
    c["关联楼体"]="B007 / w171762553";c["证据"]=SOURCE
    _,Batches,_=deps();g=Batches(c)
    named={"brick":"教1旧暖红砖","cement":"教1浅青灰窗框","cement_light":"教1浅灰嵌板","shadow":"教1压花浅板暗边","glass":"低对比青蓝反射","opening":"窗口旧槽阴影","frame":"铝窗扇与雨管"}
    m={k:bpy.data.materials[v] for k,v in named.items()}
    l,r=origin-US[-1],origin-US[0]
    f.box(g,"北次窗 · 保守暖砖面",m["brick"],(l+r)/2,.025,(ZMIN+ZMAX)/2,r-l+.40,.065,ZMAX-ZMIN)
    for a,b in zip(US,US[1:]):
        l,r=origin-b,origin-a;u=(l+r)/2
        f.box(g,"北次窗 · 成对浅青灰窗带",m["cement"],u,.103,(ZMIN+ZMAX)/2,r-l-.47,.112,ZMAX-ZMIN)
        for x in (u-(r-l)*.23,u+(r-l)*.23):
            glass_panel(f,g,m,"北次窗 · 实见第二排",x,ZGLASS,WW,WH,.22)
    for p in g.flush():p[MARK]=True;p["关联楼体"]="B007";p["证据"]=SOURCE
    bpy.context.view_layer.update()
    return check(scene,layers)

def check(scene,layers):
    root,f,top,origin=setup(scene,layers)
    parts=list(bpy.data.collections[COL].objects)
    assert len(parts)==7 and all(o.type=="MESH" and o.get(MARK) and not o.parent and not o.hide_render and not o.hide_viewport for o in parts)
    bpy.context.view_layer.update()
    l,r=origin-US[-1],origin-US[0]
    vv=[];ff=[];names=[]
    for o in parts:
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>0
        finally:bm.free()
        k=len(vv)
        for v in o.data.vertices:
            p=o.matrix_world@v.co;delta=p-f.a
            assert l-.201<delta.dot(f.v)<r+.201 and ZMIN-.002<p.z<ZMAX+.0005,(o.name,tuple(p))
            vv.append(p)
        for p in o.data.polygons:ff.append(tuple(k+i for i in p.vertices));names.append(o.name)
    tree=BVHTree.FromPolygons(vv,ff);dg=bpy.context.evaluated_depsgraph_get()
    hits=prior=neg=0
    def probe(x,z,label):
        nonlocal hits
        p=f.p(x,.9,z)
        hit,_,i,_=tree.ray_cast(p,-f.n,.96)
        assert hit and label in names[i],(x,z,label,names[i] if hit else None)
        ok,_,_,_,ob,_=scene.ray_cast(dg,p,-f.n,distance=.96)
        assert ok and ob.get(MARK) and label in ob.name,(x,z,label,ob.name if ob else None)
        hits+=1
    for a,b in zip(US,US[1:]):
        ll,rr=origin-b,origin-a;u=(ll+rr)/2
        for x in (u-(rr-ll)*.23,u+(rr-ll)*.23):
            for dx in (-.41,.41):
                for dz in (-.25,.30):probe(x+dx,ZGLASS+dz,"窗面玻璃")
            probe(x,ZGLASS,"铝合金竖分格")
            probe(x+.35,ZGLASS+WH*.27,"三横窗梃")
            p=f.p(x-.41,.9,11.10)
            ok,_,_,_,o,_=scene.ray_cast(dg,p,-f.n,distance=.96)
            assert ok and o.get(OLD_MARK) and "窗面玻璃" in o.name
            prior+=1
        probe(ll,ZGLASS,"暖砖面")
    probe(r,ZGLASS,"暖砖面")
    for u in (1,5,12,20,30,40,50,60,63,l+.5,r-.5):
        for z in (3,6,7.10,9.351,11.1,12.6,top+.1):
            assert tree.ray_cast(f.p(u,.9,z),-f.n,.97)[0] is None,(u,z)
            neg+=1
    for u in (l-.4,r+.4):
        assert tree.ray_cast(f.p(u,.9,ZGLASS),-f.n,.97)[0] is None
        neg+=1
    return {"editable_meshes":len(parts),"observed_pairs":3,"visible_windows":6,"horizontal_extent_m":round(US[-1]-US[0],3),"actual_surface_probes":hits,"old_top_probes":prior,"negative_scope_probes":neg}
