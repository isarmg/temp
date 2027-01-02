"""B012 south wing outer face i5 visible paved band; draft until fixture cold-open verified."""
import math,bpy,bmesh
from mathutils import Vector
COL="B012 · 南外东翼i5实景浅石步道"
P="学19南外东翼步道 · "
BASE=P+"连续基层"; PAVE=P+"浅石步行面"; CURB=P+"分段低石缘"
GROUND="OSM 校园地表"; ROAD="residential · w437731462"
SRC=("校方075/b显近端i5内南转角与右侧向东浅石步道及石缘，075/l同站见i5远端外东南角，076/r另一站沿南外翼确认蓝格/道路与远角位置。"
     "东路2020-12-29校方整治文字仅作修缮事实旁证；原生Wayback34007显示连续硬地、41468/49999/12718受高楼投影视差及树遮。"
     "尺寸为原建筑边和相机名义高度保守模型拟合，未知道路边、远端与新时相不改。")
A=(206.849,281.572); B=(227.915,282.005)
X0=207.22; X1=218.84
IN=.25; C=.84; OUT=.98
BOTTOM=-.020; MID=.104; TOP=.115
J=.006
def wall(x):return A[1]+(B[1]-A[1])*(x-A[0])/(B[0]-A[0])
def pos(x,d,z):return (x,wall(x)-d,z)
def ray(s,y,d):
    ok,q,_,_,ob,_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(pos(y,d,.7)),Vector((0,0,-1)),distance=1.)
    assert ok,(y,d);return ob.name,q.z
def local_geom(s):
    root,=[o for o in s.objects if o.get("档案编号")=="B012" and o.get("地图ID")=="w244249222"]
    p=[root.matrix_world@v.co for v in root.data.vertices]
    assert any(math.dist(v[:2],A)<.001 for v in p) and any(math.dist(v[:2],B)<.001 for v in p)
    assert GROUND in s.objects
    return root
def make(c,n,parts,material):
    vs=[];fs=[]
    for ya,yb,da,db,z0,z1 in parts:
        i=len(vs)
        vs.extend(pos(y,d,z) for z in (z0,z1) for y,d in ((ya,da),(ya,db),(yb,db),(yb,da)))
        fs.extend(tuple(i+k for k in p)for p in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    m=bpy.data.meshes.new(n);m.from_pydata(vs,[],fs);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.to_mesh(m);bm.free()
    o=bpy.data.objects.new(n,m);c.objects.link(o);m.materials.append(material);o["证据"]=SRC;return o
def material(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1.);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.88
    return m
def parts(a,b,p):
    n=math.ceil((b-a)/p)
    return [(a+(b-a)*i/n+J/2,a+(b-a)*(i+1)/n-J/2)for i in range(n)]
def locations():
    for a,b in parts(X0,X1,.36):
        for d in (IN+.012,(IN+C)/2,C-.012,C+.012,(C+OUT)/2,OUT-.012):yield (a+b)/2,d
def old_controls(s):
    # The actual original road can be beyond 3 m and is NOT resized.
    # Sample known uncovered ground beside the proposed strip, plus exact old road
    # when it exists, selecting a top hit from the measured original geometry.
    rows=[]
    for y in (X0+.25,X0+3,X1-.25):
        for d in (1.25,2.,3.,4.,5.,6.,7.):
            k,z=ray(s,y,d)
            rows.append([y,d,k,round(z,6)])
    return rows
def preflight(s):
    local_geom(s);n=0
    for y,d in locations():
        ob,z=ray(s,y,d);assert ob==GROUND and abs(z-BOTTOM)<.002,(y,d,ob,z);n+=1
    return n
def apply(s):
    assert not bpy.data.collections.get(COL)
    n=preflight(s);import json;ctrl=old_controls(s)
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["证据"]=SRC;c["旧支承射线"]=n;c["旧侧边探针"]=json.dumps(ctrl)
    make(c,BASE,[(X0,X1,IN,C,BOTTOM,MID)],material(P+"灰色接缝层",(.57,.57,.53)))
    make(c,PAVE,[(a,b,IN,C,MID,TOP)for a,b in parts(X0,X1,.60)],material(P+"浅灰石板",(.72,.71,.66)))
    make(c,CURB,[(a,b,C,OUT,BOTTOM,TOP)for a,b in parts(X0,X1,.60)],material(P+"浅灰石缘",(.57,.56,.51)))
    bpy.context.view_layer.update();return check(s)
def check(s):
    import json
    local_geom(s);c=bpy.data.collections[COL];o={o.name:o for o in c.objects};assert set(o)=={BASE,PAVE,CURB}
    for q in o.values():
        bm=bmesh.new();bm.from_mesh(q.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
    n=0
    for a,b in parts(X0,X1,.60):
        for d,k in ((IN+.012,PAVE),((IN+C)/2,PAVE),(C-.012,PAVE),(C+.012,CURB),(OUT-.012,CURB)):
            ob,z=ray(s,(a+b)/2,d);assert ob==k and abs(z-TOP)<.002,((a+b)/2,d,ob,z);n+=1
    assert old_controls(s)==json.loads(c["旧侧边探针"])
    for y,d in ((X0-.04,.5),(X1+.04,.5),(X0+1,OUT+.03),(X1-1,OUT+.03)):
        ob,z=ray(s,y,d);assert ob not in o,(y,d,ob)
    return {"closed_meshes":3,"estimated_length_m":X1-X0,"conservative_width_m":OUT-IN,"estimated_area_m2":round((X1-X0)*(OUT-IN),3),
            "new_face_rays":n,"old_support_rays":int(c["旧支承射线"]),"old_side_controls":21,"outside_controls":4}
