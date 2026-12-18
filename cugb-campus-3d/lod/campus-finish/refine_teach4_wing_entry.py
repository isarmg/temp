"""B029 north recess: reversible east-facing side entrance on the west wing."""
import gzip
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach4_north import F, Meshes, root_of

COL = "B029 · 教4楼 | 西翼朝东侧门"
KEY = "西翼入口实景"
DOOR = (1.40, 2.83, .53, 3.11)
LAND = (1.20, 2.98, .02, 1.43)
STEPS = ((2.98, 3.29, .39), (3.29, 3.60, .25), (3.60, 3.91, .11))
MARK = "教4西翼侧门 · "

def material(name, rgb, roughness, metallic=0):
    m=bpy.data.materials.new(MARK+name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value=(*rgb,1)
    p["Roughness"].default_value=roughness
    p["Metallic"].default_value=metallic
    return m


def frame(layers):
    rec, = (b for b in layers["buildings"] if b["archive_code"] == "B029")
    p = rec["polygon"][0]
    assert rec["key"] == "w381398540" and len(p) == 12
    f = F(p[0], p[1])
    f.n = -f.n
    assert 9.29 < f.w < 9.32 and f.n.x > .999 and f.u.y < -.999
    return f

class WingMeshes(Meshes):
    def box(self, name, mat, a,b,p,q,z,h):
        assert a<b and p<q and z<h
        verts=[(x,d,k) for k in (z,h) for x,d in ((a,p),(b,p),(b,q),(a,q))]
        self.shape(name,mat,verts,((3,2,1,0),(4,5,6,7),(0,1,5,4),
                                  (1,2,6,5),(2,3,7,6),(3,0,4,7)))


def apply(scene, parent, layers):
    f, root = frame(layers), root_of(scene)
    assert COL not in bpy.data.collections and not any(o.get(KEY) for o in root.children)
    c = bpy.data.collections.new(COL)
    parent.children.link(c)
    c["照片"] = "校方全景 012/6664906 f+l（雨棚、平台和顺墙台阶），013/6664905 r（门面），f（庭院定位）"
    c["说明"] = "按红砖转角、石腰线、台阶和栏杆对照估配；浅龛只塑外观，不建未证室内。"
    c["面向"] = "西翼内侧朝东；平台南端沿墙下台阶"
    west="教4西面 · "
    m={key:bpy.data.materials[west+name] for key,name in {
        "inset":"浅米灰内嵌石板","shadow":"凹窗止口","frame":"炭青灰金属窗框",
        "glass":"蓝灰反光玻璃","iron":"旧灰落水铁管"}.items()}
    m["plinth"]=scene.objects["教4临路西端 · 炭灰石基"].active_material
    m["lime"]=scene.objects["教4临路西端 · 连续石腰带"].active_material
    m["brick"]=material("返墙红砖",(.305,.117,.078),.85)
    g = WingMeshes(f,c,root)
    def box(name,mat,a,b,p,q,z,h):
        g.box(MARK+name,m[mat],a,b,p,q,z,h)
    def rod(name,mat,p,q,r):
        p,q=Vector(p),Vector(q)
        w=(q-p).normalized()
        t=w.cross(Vector((0,1,0)) if abs(w.y)<.9 else Vector((1,0,0))).normalized()
        u=w.cross(t).normalized()
        from math import cos,sin,tau
        verts=[v+r*(t*cos(tau*i/12)+u*sin(tau*i/12)) for v in (p,q) for i in range(12)]
        sides=[(i,(i+1)%12,(i+1)%12+12,i+12) for i in range(12)]
        g.shape(MARK+name,m[mat],verts,[tuple(reversed(range(12))),tuple(range(12,24)),*sides])
    def patch(name,mat,verts,faces):
        g.shape(MARK+name,m[mat],verts,faces)
    lo,hi,bottom,head=DOOR
    # New surface breaks only at the door; the original building footprint and shell stay as source geometry.
    for a,b in ((.025,lo),(hi,f.w-.025)):
        box("暖红砖返墙","brick",a,b,-.024,.036,.03,4.10)
        box("深灰石基","plinth",a,b,-.012,.121,-.026,1.31)
        box("石基上沿","plinth",a,b,.090,.153,1.265,1.322)
    box("门上砖面","brick",lo,hi,-.014,.036,head,4.10)
    box("连续浅色石腰带","lime",.025,f.w-.025,-.015,.157,3.20,3.99)
    box("腰带上沿","lime",.025,f.w-.025,.128,.182,3.89,4.03)
    box("开口下石基","plinth",lo,hi,-.015,.121,-.026,bottom)
    g.box(MARK+"浅龛刀体",None,lo,hi,-.215,.16,bottom,head)
    box("凹口背板","shadow",lo+.008,hi-.008,-.221,-.208,bottom+.010,head-.010)
    for a,b in ((lo,lo+.057),(hi-.057,hi)):
        box("门洞侧壁","shadow",a if a==lo else b-.018,a+.018 if a==lo else b,-.209,.041,bottom,head)
        box("深灰门框","frame",a,b,-.092,-.012,bottom,head)
    for z in (bottom,2.56,head-.052):
        box("深灰横框","frame",lo,hi,-.092,-.012,z,z+.052)
    mid=(lo+hi)/2
    for a,b in ((lo+.060,mid-.019),(mid+.019,hi-.060)):
        box("双扇门玻璃","glass",a,b,-.083,-.064,bottom+.054,2.556)
        box("双扇门中段横边","frame",a,b,-.071,-.039,1.59,1.65)
    box("独立上亮玻璃","glass",lo+.057,hi-.057,-.083,-.064,2.615,head-.055)
    box("门中合缝","frame",mid-.019,mid+.019,-.098,-.010,bottom+.025,2.582)
    for u in (mid-.077,mid+.077):
        rod("门把","iron",(u,.012,1.46),(u,.012,1.81),.013)
        for z in (1.46,1.81):
            rod("把手底脚","iron",(u,-.065,z),(u,.012,z),.010)
    # Treads go south along the wall, not east across the footpath.
    a,b,p,q=LAND
    box("浅石平台","inset",a,b,-.018,q,-.022,bottom)
    for l,h,z in STEPS:
        box("浅石踏步","inset",l,h,.025,q,-.024,z)
        box("踏沿","lime",h-.021,h+.009,.031,q,z-.037,z)
    box("石质门槛","lime",lo-.028,hi+.028,-.17,.071,bottom-.035,bottom+.013)
    m["rail"]=material("西翼不锈钢扶手",(.46,.49,.50),.27,.8)
    out=q-.058
    def rail(name,p,q,r):
        rod(name,"rail",p,q,r)
    rail("平台直扶手",(a+.05,out,1.45),(b,out,1.45),.025)
    rail("顺墙斜扶手",(b,out,1.45),(3.93,out,.99),.025)
    rail("平台北端回接",(a+.05,out,1.45),(a+.05,.012,1.45),.025)
    for u in (1.25,1.59,1.94,2.29,2.64,2.98,3.29,3.60,3.90):
        z=.53 if u<=b else (.25 if u<3.6 else .11)
        top=1.45 if u<b else 1.45-(u-b)/(.95)*.46
        rail("栏杆及立柱",(u,out,z-.016),(u,out,top),.018 if u not in (1.25,2.98,3.90) else .027)
    # Glass canopy and three visible dark support bars. Fixes here are visual rather than construction detail.
    m["clear"]=material("西翼淡青透明棚",(.47,.65,.65),.22)
    glass=m["clear"].node_tree.nodes["Principled BSDF"].inputs
    glass["Transmission Weight"].default_value=.69
    glass["IOR"].default_value=1.46
    near,far=.042,1.13
    zz=3.225
    patch("浅灰玻璃雨棚","clear",[(u,d,zz-.067*(d-near)) for u,d in
           ((lo-.20,near),(lo-.20,far),(hi+.19,far),(hi+.19,near))],
          [(3,2,1,0)])
    # Closed perimeter trim; dark support steel is modeled behind rather than painted onto the glazing.
    for d in (near,far):
        rod("棚边窄钢条","frame",(lo-.20,d,zz-.067*(d-near)),(hi+.19,d,zz-.067*(d-near)),.015)
    for u in (lo+.020,mid,hi-.020):
        rod("斜棚下悬臂","frame",(u,.036,zz-.025),(u,far-.025,zz-.10),.033)
        rod("棚下斜拉杆","iron",(u,.045,zz-.36),(u,far-.09,zz-.104),.015)
        box("棚架墙脚","frame",u-.042,u+.042,.026,.084,zz-.402,zz-.31)
    objs=g.flush()
    for o in objs.values(): o[KEY]=True
    cut=objs[MARK+"浅龛刀体"]
    cut.hide_render=True; cut.hide_set(True); cut.display_type="WIRE"
    mod=root.modifiers.new(MARK+"只切外墙浅龛","BOOLEAN")
    mod.operation="DIFFERENCE"; mod.solver="EXACT"; mod.object=cut
    return objs

def check(scene,layers):
    f,root=frame(layers),root_of(scene)
    col=bpy.data.collections[COL]
    assert all(o.parent==root and o.get(KEY) for o in col.objects)
    assert sum(o.hide_render for o in col.objects)==1
    u0,u1,z0,z1=DOOR
    deps=bpy.context.evaluated_depsgraph_get()
    def cast(x,d,z,v,step=4):
        hit,p,_,_,o,_=scene.ray_cast(deps,f.world(x,d,z),v,distance=step)
        return f.local(p) if hit else None,o.name if hit else ""
    n=0
    for u in (u0+.23,u1-.23):
        for z in (.92,1.31,2.23,2.89):
            p,k=cast(u,2.16,z,-f.n)
            assert "玻璃" in k and p[1]<-.048,(p,k)
            n+=1
    for u,z in ((u0+.025,1.10),((u0+u1)/2,1.8),(u1-.025,1.10)):
        k=cast(u,2.16,z,-f.n)[1]
        assert "框" in k or "合缝" in k,(u,z,k)
        n+=1
    for a,b,z in ((1.26,2.91,.53),*STEPS):
        for i in range(1,6):
            u=a+(b-a)*i/6
            for d in (.24,.57,.93,1.22):
                p,k=cast(u,d,1.065,Vector((0,0,-1)))
                assert k.startswith(MARK) and abs(p[2]-z)<.003,(u,d,p,k)
                n+=1
    for u,d in ((.48,.75),(.84,.75),(4.02,.86),(4.16,1.60),(2.38,1.53),(3.64,1.58)):
        p,k=cast(u,d,1.09,Vector((0,0,-1)))
        assert k and not k.startswith(MARK) and p[2]<.06,(u,d,p,k)
        n+=1
    for u,d in ((1.58,.35),(1.87,.7),(2.32,1.02),(2.72,.92)):
        p,k=cast(u,d,3.60,Vector((0,0,-1)))
        assert "玻璃雨棚" in k and abs(p[2]-(3.225-.067*(d-.042)))<.01,(u,p,k)
        n+=1
    for u,z in ((.7,.68),(3.84,1.11),(6.2,1.15),(8.51,1.17)):
        assert "石基" in cast(u,2.06,z,-f.n)[1]
        n+=1
    return {"meshes":len(col.objects),"probes":n}

if __name__=="__main__":
    _,mode,manifest,*tail=sys.argv[sys.argv.index("--"):]
    layers=json.load(gzip.open(manifest,"rt",encoding="utf8"))
    scene=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B029" for o in s.objects))
    bpy.context.window.scene=scene
    if mode=="apply":
        apply(scene,scene.collection,layers)
        bpy.context.view_layer.update()
    print("B029 WEST WING",check(scene,layers))
    if mode=="apply":
        bpy.ops.wm.save_as_mainfile(filepath=tail[0])
