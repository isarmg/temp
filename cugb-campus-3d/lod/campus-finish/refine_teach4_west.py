"""B029 / 教4楼: complete west wall only, with six evidenced axes and three visible stories.
The existing building, entry, north recess and south/east skin stay intact. No photo is embedded.
"""
import sys
from math import atan2, cos, radians, sin
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_east_gate import Batches
from refine_teaching_east import Edge

COL = "B029 · 教4楼 | 西端整面"
MARK = "B029西脸全景实证"
SOURCE = "校方全景 010/6664908 l+f+u 正视拼接，009/6664909 l 从西南角核对。"
LIMIT = "两窄端、四宽轴、三排可见窗。贴壁构造尺寸是视觉估配；不改变真实高度测绘、南门、北院、原屋顶或外部地物。"
WINDOW_X = (.113,.276,.426,.575,.724,.886)
WINDOW_W = (1.093,2.255,2.255,2.255,2.255,1.093)
ROWS = ((2.457,2.014),(6.592,2.163),(11.462,2.269))
PIPES = (.061,.351,.649,.945)
BELT_Z,BELT_H = 3.83,.520
PLINTH_TOP = 1.36
EAVE_Z,EAVE_H = 14.69,.610


def frame(scene,layers):
    b, = (r for r in layers["buildings"] if r["archive_code"]=="B029")
    owner, = (o for o in scene.objects if o.get("档案编号")=="B029")
    assert b["key"] == owner["地图ID"] == "w381398540"
    p = b["polygon"][0]
    assert len(p)==12
    e = Edge(p[11],p[10],-1)
    assert 20.24<e.l<20.30 and e.nx<-.99 and e.y<-.99
    assert b["height"]>EAVE_Z+EAVE_H/2
    return owner,e


def material(name,colour,rough,metallic=0):
    key = "教4西面 · "+name
    m=bpy.data.materials.get(key)
    if m is not None:
        return m
    m=bpy.data.materials.new(key)
    m.diffuse_color=(*colour,1)
    m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value=(*colour,1)
    p["Roughness"].default_value=rough
    p["Metallic"].default_value=metallic
    return m


def brick(e):
    m=material("暖红细砖",(.305,.117,.078),.85)
    nodes,links=m.node_tree.nodes,m.node_tree.links
    if nodes.get("西面砖纹"):return m
    geometry=nodes.new("ShaderNodeNewGeometry")
    along=nodes.new("ShaderNodeVectorMath");along.operation="DOT_PRODUCT"
    along.inputs[1].default_value=(e.x,e.y,0)
    split=nodes.new("ShaderNodeSeparateXYZ")
    merge=nodes.new("ShaderNodeCombineXYZ")
    tile=nodes.new("ShaderNodeTexBrick");tile.name="西面砖纹";tile.offset=.5;tile.offset_frequency=2
    for k,v in {"Scale":1.,"Brick Width":.243,"Row Height":.072,"Mortar Size":.0029,
                "Mortar Smooth":.0011,"Color1":(.238,.080,.055,1),
                "Color2":(.361,.140,.088,1),"Mortar":(.291,.202,.16,1),"Bias":.045}.items():
        tile.inputs[k].default_value=v
    for a,b in ((geometry.outputs["Position"],along.inputs[0]),
                (geometry.outputs["Position"],split.inputs["Vector"]),
                (along.outputs["Value"],merge.inputs["X"]),(split.outputs["Z"],merge.inputs["Y"]),
                (merge.outputs["Vector"],tile.inputs["Vector"]),
                (tile.outputs["Color"],nodes["Principled BSDF"].inputs["Base Color"])):
        links.new(a,b)
    bump=nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=.24
    bump.inputs["Distance"].default_value=.011
    links.new(tile.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs["Normal"],nodes["Principled BSDF"].inputs["Normal"])
    return m


def palette(scene,e):
    # Match the already reproduced south-west short return's actual installed trim.
    near = "教4临路西端 · "
    return {
        "brick":brick(e),
        "plinth":scene.objects[near+"炭灰石基"].active_material,
        "lime":scene.objects[near+"连续石腰带"].active_material,
        "inset":material("浅米灰内嵌石板",(.555,.56,.49),.72),
        "shadow":material("凹窗止口",(.099,.097,.075),.79),
        "frame":material("炭青灰金属窗框",(.063,.083,.08),.45,.26),
        "glass":material("蓝灰反光玻璃",(.109,.186,.209),.245,.16),
        "glass2":material("偏蓝活动扇玻璃",(.142,.225,.256),.235,.14),
        "joint":material("近接深石灰缝",(.095,.112,.119),.81),
        "iron":material("旧灰落水铁管",(.17,.178,.169),.55,.28),
    }


def band(e,g,m):
    tag="教4西 · "
    L=e.l
    def s(k,mat,d,z,w,deep,h):
        e.box(g,tag+k,m[mat],L/2,d,z,w,deep,h)
    s("整面砖衬","brick",.025,7.31,L-.024,.093,14.66)
    s("连续石质勒脚","plinth",.103,(PLINTH_TOP-.027)/2,L-.030,.243,PLINTH_TOP+.027)
    s("勒脚盖口","plinth",.118,PLINTH_TOP,L-.028,.277,.079)
    s("沿南面原高度的米灰腰线","lime",.137,BELT_Z,L-.028,.299,BELT_H)
    s("腰线明边","lime",.208,BELT_Z+BELT_H/2-.021,L-.031,.170,.071)
    s("浅色檐下连续带","lime",.120,13.789,L-.033,.251,.775)
    s("连接旧南檐的挑檐面","lime",.168,EAVE_Z,L-.036,.36,EAVE_H)
    s("挑檐下压线","inset",.233,EAVE_Z-EAVE_H/2+.026,L-.037,.226,.044)
    for j,h in enumerate((.417,.845)):
        s("勒脚细水平接缝","joint",.226,h,L-.035,.012,.010)
    for row in range(3):
        y = .208+.429*row
        for j in range(1,23):
            u=.884*j+(.436 if row%2 else 0)
            if u>=L-.06:continue
            e.box(g,tag+"砌块交错缝",m["joint"],u,.226,y,.011,.012,.419)
    for a,b in zip(WINDOW_X[1:4],WINDOW_X[2:5]):
        u=L*(a+b)*.5
        e.box(g,tag+"窗间外凸砖肋",m["brick"],u,.127,8.966,.672,.265,9.75)
    for frac in (.218,.784):
        e.box(g,tag+"宽窄窗组边墩",m["brick"],L*frac,.108,8.970,.411,.225,9.75)


def outline(e,g,k,m,u,z,w,h,deep,small):
    # Lower inset panel has indented step shoulders; the upper one has round-cut corners.
    turn = min(.105,h*.289)
    notch = min(.043,h*.092) if small else .004
    def loop(a,b):
        return [(-a+turn,-b),(a-turn,-b),(a-turn,-b+notch),(a,-b+turn),
                (a,b-turn),(a-turn,b-notch),(a-turn,b),(-a+turn,b),
                (-a+turn,b-notch),(-a,b-turn),(-a,-b+turn),(-a+turn,-b+notch)]
    ring_a,ring_b = loop(w/2,h/2),loop(w/2-.052,h/2-.043)
    count = len(ring_a)
    v = [e.p(u+x,d,z+y) for d,ring in ((deep,ring_a),(deep+.025,ring_b),
                                      (deep-.029,ring_b),(deep-.029,ring_a)) for x,y in ring]
    faces=[]
    for a in range(4):
        b=(a+1)%4
        for i in range(count):
            j=(i+1)%count
            faces.append((a*count+i,a*count+j,b*count+j,b*count+i))
    g.surf(k,m,v,faces)


def opening_casement(tag,e,b,m,u,z,w,h):
    angle = radians(35)
    p = Vector(e.p(u,.250,z))
    q = p + Vector((e.x*cos(angle)+e.nx*sin(angle),
                    e.y*cos(angle)+e.ny*sin(angle),0))*w
    tilt = atan2((q-p).y,(q-p).x)
    def piece(k,mat,x,f,width,thick,height):
        loc=p+(q-p)*x+Vector((0,0,f))
        b.box(tag+k,m[mat],*loc,width,thick,height,tilt)
    piece(" · 可见外开扇玻璃","glass2",.5,0,w-.066,.021,h-.076)
    for a in (.037,.963):
        piece(" · 外开扇四边框","frame",a,0,.040,.040,h)
    for a in (-1,1):
        piece(" · 外开扇四边框","frame",.5,a*(h/2-.021),w,.041,.043)


def windows(e,g,m):
    for i,frac in enumerate(WINDOW_X):
        u,w=e.l*frac,WINDOW_W[i]
        wide=(0<i<len(WINDOW_X)-1)
        for j,(z,h) in enumerate(ROWS):
            k=f"教4西 · 轴{i+1:02d}层{j+1}"
            low,hi=z-h/2,z+h/2
            opened=i==5 and j>0
            def box(s,mat,x,d,zz,ww,dp,hh):
                e.box(g,k+s,m[mat],x,d,zz,ww,dp,hh)
            reveal=.155 if wide else .112
            box(" · 暗色窗洞止口","shadow",u,.074,z,w+.092,.066,h+.090)
            for dx in (-w*.5-.036,w*.5+.036):
                box(" · 砖灰侧壁","brick",u+dx,(reveal+.08)*.5,z,.076,reveal-.08,h+.082)
            if not opened:
                box(" · 窗玻璃","glass",u,reveal-.013,z,w-.053,.028,h-.057)
            else:
                box(" · 窗玻璃","glass",u-w*.262,reveal-.013,z-h*.145,w*.477,.028,h*.646)
                box(" · 窗玻璃","glass",u,reveal-.013,hi-h*.151,w-.049,.028,h*.28)
                opening_casement(k,e,g,m,u+.025,z-h*.140,w*.431,h*.651)
                box(" · 侧铰接短颈","frame",u+.025,(.250+reveal)*.5,z-h*.14,.038,.250-reveal+.01,h*.615)
            for x in (-w*.5,0,w*.5) if not wide else (-w*.5,-w*.166,w*.166,w*.5):
                box(" · 深灰竖梃","frame",u+x,reveal+.036,z,.052,.092,h+.060)
            for zz in (low,z+h*.18,hi):
                box(" · 深灰横梃","frame",u,reveal+.039,zz,w+.059,.090,.057)
            box(" · 石窗台","lime",u,reveal+.057,low-.046,w+.142,.202,.071)
            if j==0 or not wide:continue
            below = (BELT_Z+BELT_H/2+.025) if j==1 else ROWS[1][0]+ROWS[1][1]*.5+.034
            top=low-.066
            box(" · 整片浅石窗裙","inset",u,.144,(top+below)/2,w+.119,.188,top-below)
            inset_h=(top-below)*(.425 if j==1 else .751)
            inset_z=(top+below)/2
            outline(e,g,k+" · 凹线浅石边",m["lime"],u,inset_z,w-.225,inset_h,.253,j==1)
            # At the tall third-row openings the square inset runs deeper than the lower thin plaques.


def rainspouts(e,g,m):
    for f in PIPES:
        u=e.l*f
        stem="教4西 · 深灰落水管"
        e.tube(g,stem,m["iron"],(u,.252,.098),(u,.252,14.50),.041,.041,12)
        e.tube(g,stem,m["iron"],(u,.252,14.50),(u,.312,14.70),.041,.041,12)
        for z in (1.23,4.27,8.12,11.06,13.48):
            e.box(g,"教4西 · 水管固定扣",m["iron"],u,.179,z,.135,.145,.059)
            e.tube(g,"教4西 · 水管固定扣",m["iron"],(u,.252,z-.022),(u,.252,z+.022),.062,.062,12)


def apply_teach4_west(scene,parent,layers):
    bpy.context.view_layer.update()
    root,e=frame(scene,layers)
    assert COL not in bpy.data.collections and not any(o.get(MARK) for o in root.children)
    # No instance on an existing verified face is modified or hidden.
    col=bpy.data.collections.new(COL);parent.children.link(col)
    col["证据"],col["取舍"]=SOURCE,LIMIT
    g=Batches(col)
    m=palette(scene,e)
    band(e,g,m);windows(e,g,m);rainspouts(e,g,m)
    objs = g.flush()
    inverse = root.matrix_world.inverted()
    for o in objs:
        pos=o.matrix_world.copy()
        o.parent=root;o.matrix_parent_inverse=inverse;o.matrix_world=pos
        o[MARK]=True;o["立面归属"]="B029"
    bpy.context.view_layer.update()
    return {"west_axes":len(WINDOW_X),"three_visible_window_rows":len(ROWS),
            "editable_objects":len(objs),"recreated_old_windows":0}


def read_layers(path):
    import gzip,json
    with gzip.open(path,"rt",encoding="utf-8") as s:
        return json.load(s)


if __name__=="__main__":
    src,dest=sys.argv[sys.argv.index("--")+1:]
    out=Path(dest).resolve()
    if out.exists() or out.suffix!=".blend":
        raise ValueError("Use a new .blend destination; the existing model is not overwritten.")
    s=bpy.context.scene
    layers=read_layers(src)
    print("TEACH4_WEST",apply_teach4_west(s,s.collection,layers))
    from check_teach4_west import check_teach4_west
    print("TEACH4_WEST_QA",check_teach4_west(s,layers))
    assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
