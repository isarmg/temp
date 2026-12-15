"""B025 / w338591561: evidence-limited lower east front of the Testing Building."""
from pathlib import Path
import argparse,gzip,json,sys
from mathutils import Vector
import bpy

KEY="w338591561"
SCOPE="B025 · 测试楼（教11楼）· 东侧低部"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
SCHOOL="https://bm.cugb.edu.cn/yjsyzsb/upload/resources/file/2026/03/20/301194.pdf#page=3"
VIEW=("测试楼 · 东侧入口和低部立面",(414.8,-66.9,2.47),(400.7,-79.6,4.02),31)
ENTRY=20.38
BAYS=(25.31,29.47,32.18)

def face(layers):
    from refine_teaching_1 import Front
    r,=[x for x in layers["buildings"] if x["archive_code"]=="B025"]
    assert r["key"]==KEY and r["name"]=="教11楼" and r["levels"]==6
    q=r["polygon"][0]
    e=Front(q[1],q[0])
    assert e.n.x>.99 and 33.9<e.w<34.3
    return e

def trim_template(o,e):
    """Remove only the old schematic panes at the photographed lower east stretch."""
    data=o.data
    inv=o.matrix_world.inverted()
    vs=[]; polys=[];removed=0
    for poly in data.polygons:
        xyz=[o.matrix_world@data.vertices[i].co for i in poly.vertices]
        c=sum(xyz,Vector())/len(xyz)
        along=(c-e.a).dot(e.v)
        depth=(c-e.a).dot(e.n)
        if 15.8<along<e.w-.19 and -.03<depth<.11 and c.z<6.0:
            removed+=1
            continue
        i=len(vs)
        vs.extend(inv@p for p in xyz)
        polys.append(tuple(i+j for j in range(len(xyz))))
    assert 2 <= removed <= 16,removed
    m=bpy.data.meshes.new(data.name+" · 留存未查证面")
    m.from_pydata(vs,[],polys);m.update()
    for mat in data.materials:m.materials.append(mat)
    o.data=m
    if not data.users:bpy.data.meshes.remove(data)
    return removed,len(polys)

def palette():
    from build_east_gate import noise_mat
    from refine_east_signs import metal
    return {
        "cream":noise_mat("测试楼 · 暖白浅板饰面","bebdb1","dddac9",.89,9,147,.004),
        "sill":noise_mat("测试楼 · 浅灰露窗台","8e9388","b6b9aa",.83,9,143,.004),
        "base":noise_mat("测试楼 · 浅灰底层脚边","9b9e88","b9bda9",.84,9,130,.005),
        "sand":noise_mat("测试楼 · 门浅褐檐带","77705e","b5a68a",.78,12,125,.005),
        "shadow":metal("测试楼 · 入口背后暗沟",(.053,.063,.051),.0,.78),
        "glass":metal("测试楼 · 墨绿色低反玻璃",(.095,.16,.149),.15,.28),
        "top":metal("测试楼 · 浅绿铝窗反射玻璃",(.188,.27,.25),.19,.23),
        "steel":metal("测试楼 · 淡灰窗框合金",(.43,.46,.404),.47,.36),
        "bar":metal("测试楼 · 钝灰窗护网",(.277,.297,.266),.28,.56),
        "blue":metal("测试楼 · 未清晰正字的小型蓝牌",(.028,.14,.262),.09,.38),
        "white":metal("测试楼 · 牌右缘浅色底",(.73,.75,.69),.10,.52),
    }

def sill_window(e,g,m,u,z,barred):
    width=2.49
    e.box(g,"测试楼东面 · 深色窗槽",m["shadow"],u,.121,z,width+.185,.129,1.59)
    e.box(g,"测试楼东面 · 苔青玻璃",m["glass"],u,.206,z,width,.047,1.38)
    for du in (-width/2,0.,width/2):
        e.box(g,"测试楼东面 · 银灰窗梃",m["steel"],u+du,.252,z,.067,.073,1.45)
    for dz in (-.72,0.39,.71):
        e.box(g,"测试楼东面 · 银灰横框",m["steel"],u,.252,z+dz,width+.068,.073,.064)
    e.box(g,"测试楼东面 · 厚灰浅挑窗沿",m["sill"],u,.259,z-.800,width+.33,.354,.107)
    if not barred:return
    # Diagonal meshes wrap the visible ground windows, not a structural strength model.
    w,h=2.38,1.30
    for sign in (-1,1):
        for off in range(-7,11):
            k=off*.202
            # y progression along each diagonal: x = slope*y + k.
            a,b=sorted(((-w/2-k)/sign,(w/2-k)/sign))
            lo,hi=max(-h/2,a),min(h/2,b)
            if hi<=lo+.01:continue
            e.tube(g,"测试楼东面 · 底层菱格护网",m["bar"],(u+lo*sign+k,.311,z+lo),(u+hi*sign+k,.312,z+hi),.010)
    e.box(g,"测试楼东面 · 护网薄压边",m["bar"],u,.315,z-.692,w+.135,.041,.058)
    e.box(g,"测试楼东面 · 护网薄压边",m["bar"],u,.315,z+.692,w+.135,.041,.058)

def entrance(e,g,m):
    u=ENTRY
    e.box(g,"测试楼东面 · 浅褐入口体量后板",m["sand"],u,.476,3.45,4.49,.945,6.14)
    e.box(g,"测试楼东面 · 入口前浅色踏缘",m["sill"],u,.865,.112,4.70,1.77,.295)
    e.box(g,"测试楼东面 · 下部门影凹槽",m["shadow"],u,1.009,1.49,3.26,.134,2.73)
    e.box(g,"测试楼东面 · 上部浅青高玻璃",m["top"],u,.996,4.72,4.07,.064,2.43)
    for j in (-1.,1.):
        e.box(g,"测试楼东面 · 门厅固定深色玻璃",m["glass"],u+j*.74,1.078,1.575,1.33,.055,2.179)
    for j in (-1.49,-.077,.077,1.49):
        e.box(g,"测试楼东面 · 旧厅门框",m["steel"],u+j,1.126,1.5,.074,.114,2.519)
    for z in (.395,2.079,2.75):
        e.box(g,"测试楼东面 · 门框浅色横梃",m["steel"],u,1.119,z,3.17,.097,.073)
    for j in (-.225,.225):
        e.box(g,"测试楼东面 · 门拉手",m["steel"],u+j,1.186,1.36,.037,.071,.255)
    for j in (-2.09,-.71,.71,2.09):
        e.box(g,"测试楼东面 · 门上高窗浅竖梃",m["steel"],u+j,1.047,4.74,.080,.102,2.53)
    for z in (3.48,5.98):
        e.box(g,"测试楼东面 · 门上高窗横压框",m["steel"],u,1.044,z,4.18,.103,.068)
    e.box(g,"测试楼东面 · 浅赭门头投影",m["sand"],u,1.122,3.152,4.48,.589,.426)
    e.box(g,"测试楼东面 · 浅灰挑檐板",m["cream"],u,.847,6.151,4.94,1.59,.179)
    # Visible light panel only; the photo cannot establish the lettering.
    e.box(g,"测试楼东面 · 未辨字牌空白留样",m["sill"],u,1.402,3.171,3.03,.028,.248)

def ground_original_footprint(owner):
    """Drop only the old base vertices through the terrain datum; preserve xy and roof."""
    old=owner.data
    world=owner.matrix_world.copy()
    inv=world.inverted()
    p=[world@v.co for v in old.vertices]
    lo=min(x.z for x in p)
    assert abs(lo-.040)<.001
    data=old.copy()
    n=0
    for v,pt in zip(data.vertices,p):
        if abs(pt.z-lo)<.001:
            pt.z=-.027
            v.co=inv@pt
            n+=1
    assert n==8,n
    data.update()
    owner.data=data
    if not old.users:bpy.data.meshes.remove(old)
    return n

def apply_testing_east(scene,parent,layers):
    from build_blender import collection
    from build_east_gate import Batches
    e=face(layers)
    o,=[ob for ob in scene.objects if ob.get("档案编号")=="B025" and ob.get("地图ID")==KEY]
    child,=[x for x in o.children if "示意门窗" in x.name]
    assert not bpy.data.collections.get(SCOPE)
    removed,remaining=trim_template(child,e)
    root=collection(SCOPE,parent)
    root["照片范围"]=PANO+" 035/6664883 l、036/6664882 l。东向低部由035路口、教10蓝牌及w338591561相对位置交叉识别；位置是视觉近似。"
    root["校方命名"]=SCHOOL+" 校方明确测试楼即教11楼；旧蓝牌、小门额照片不清，不做猜测字形。"
    root["其他立面"]="上部、南、西、北保留原示意和原六层体量。只替换东向靠北能核实的一段。"
    root["原体量落地顶点"]=ground_original_footprint(o)
    root["替换旧示意窗"]=removed
    root["保留旧示意窗"]=remaining
    m=palette()
    g=Batches(root)
    lo,hi=15.88,e.w-.22
    e.box(g,"测试楼东面 · 已见低部米白外墙",m["cream"],(lo+hi)/2,.071,2.872,hi-lo,.161,5.745)
    e.box(g,"测试楼东面 · 柔灰低脚带",m["base"],(lo+hi)/2,.155,.291,hi-lo,.185,.609)
    e.box(g,"测试楼东面 · 其余窗组间浅腰线",m["sill"],27.62,.168,3.159,11.92,.234,.128)
    for u in BAYS:
        sill_window(e,g,m,u,1.851,True)
        sill_window(e,g,m,u,4.672,False)
    entrance(e,g,m)
    # Form and blue/cream arrangement only, as foliage conceals the tiny words.
    e.box(g,"测试楼东面 · 实景蓝底空牌",m["blue"],28.49,.171,3.244,1.04,.092,.31)
    e.box(g,"测试楼东面 · 蓝牌浅色尾部",m["white"],28.91,.227,3.244,.20,.042,.31)
    for x in g.flush():
        w=x.matrix_world.copy()
        x.parent=o
        x.matrix_parent_inverse=o.matrix_world.inverted()
        x.matrix_world=w
    return root

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--project",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    sys.path[:0]=[str(a.project),str(a.project/"lod"),str(a.project/"lod/campus-finish")]
    with gzip.open(a.project/"lod/conference-east/scope-layers.json.gz","rt") as f:layers=json.load(f)
    scene=bpy.context.scene
    root=apply_testing_east(scene,scene.collection,layers)
    print("B025_BUILD",len(root.objects),root["替换旧示意窗"],root["保留旧示意窗"])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
