"""B095 west wall: first three roof bays from the north end, observable openings only."""
from collections import defaultdict
import bmesh
import bpy
from mathutils import Vector

COL="B095 · 西墙北端门窗实景"
PREFIX="B095 西墙北端 · "
WALL="B095 西侧浅色连续墙"
POST="B095 西侧落地管柱 · 模型估设"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
MATS={
    "wall":"看台台基浅米灰墙",
    "opening":"窗口旧槽阴影",
    "glass":"低对比青蓝反射",
    "door":"窗口旧槽阴影",
    "frame":"铝窗扇与雨管",
    "rail":"看台银白护栏",
    "threshold":"看台灰预制阶梯",
}
CUBE=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

# Bay index from north; relative centre within consecutive original posting stations.
# A narrow fixed pane is included where visible, not a simulated room behind the wall.
UPPER=((0,.25,.95,1.08),(0,.69,1.55,1.14),(1,.31,1.35,1.12),
       (1,.71,.78,1.08),(2,.23,1.35,1.12),(2,.69,1.40,1.12))
LOWER=((0,.71,1.35,1.19),(1,.31,1.37,1.18),(1,.72,.91,1.15),
       (2,.22,1.35,1.18),(2,.69,1.32,1.18))

def frame(scene):
    roots=[o for o in scene.objects if o.get("档案编号")=="B095" and o.get("地图ID")=="w1046049776"]
    assert len(roots)==1,"B095 original root required"
    wall=bpy.data.objects.get(WALL);post=bpy.data.objects.get(POST)
    assert wall and post and wall.parent==roots[0] and post.parent==roots[0]
    w=[wall.matrix_world@v.co for v in wall.data.vertices]
    # Derive the west-plane length and outward direction from the actual native closed shell.
    bottom=[v for v in w if abs(v.z-min(p.z for p in w))<.01]
    assert len(bottom)==4
    npoints=sorted(bottom,key=lambda v:v.y)[-2:]
    spoints=sorted(bottom,key=lambda v:v.y)[:2]
    nw=min(npoints,key=lambda v:v.x);sw=min(spoints,key=lambda v:v.x)
    axis=(Vector((sw.x,sw.y,0))-Vector((nw.x,nw.y,0))).normalized()
    west=Vector((axis.y,-axis.x,0))
    assert axis.y<-.99 and west.x<-.99
    origin=Vector((nw.x,nw.y,0))
    assert abs((sw-nw).length-150.9)<.6
    # The previous pipe counts represent 26 roof stations; use their actual fitted centres.
    coords=sorted((post.matrix_world@v.co-origin).dot(axis) for v in post.data.vertices)
    groups=[[coords[0]]]
    for x in coords[1:]:
        if x-groups[-1][-1]>.7:groups.append([x])
        else:groups[-1].append(x)
    assert len(groups)==26,len(groups)
    stations=[(min(a)+max(a))/2 for a in groups]
    assert -.6<stations[0]<.6 and 18<stations[3]<24
    return roots[0],origin,axis,west,stations

def apply(scene):
    root,a,u,n,stations=frame(scene)
    old=bpy.data.collections.get(COL)
    if old:
        check(scene);return old
    mats={k:bpy.data.materials.get(v) for k,v in MATS.items()}
    assert all(mats.values())
    c=bpy.data.collections.new(COL);root.users_collection[0].children.link(c)
    c["主证据"]="；".join(PANO+f"{i}/imgs/mobile_{d}.jpg" for i,d in ((69066646,"b"),(69064699,"r"),(69064699,"b")))
    c["范围"]="原西墙北端前三棚跨，仅模型估设门窗位置；北端门及高低两排可辨窗，不外推实拍未配准的保卫处入口和阶梯，不推整墙。"
    c["精度"]="原西侧连续墙、管架、北端斜顶墙和外梯不切割。窗及门为可编辑立面表皮表达，非穿墙实体开洞/现场尺寸。"
    g=defaultdict(lambda:([],[]))
    def point(s,d,z):return a+s*u+d*n+Vector((0,0,z))
    def box(label,mat,s0,s1,d0,d1,z0,z1):
        assert s0<s1 and d0<d1 and z0<z1
        v,f=g[(label,mat)];off=len(v)
        v.extend(point(s,d,z) for z in (z0,z1) for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1)))
        f.extend(tuple(off+i for i in reversed(face)) for face in CUBE)
    def center(bay,frac):return stations[bay]+frac*(stations[bay+1]-stations[bay])
    def window(bay,frac,width,height,z,lower):
        x=center(bay,frac);l=x-width/2;r=x+width/2
        label="首层" if lower else "上层"
        box(label+"窗洞暗面","opening",l-.04,r+.04,.003,.036,z-.039,z+height+.039)
        box(label+"双格深灰玻璃","glass",l+.052,x-.027,.037,.048,z+.052,z+height-.052)
        box(label+"双格深灰玻璃","glass",x+.027,r-.052,.037,.048,z+.052,z+height-.052)
        for s in (l,x,r):
            box(label+"深窗立框","opening",s-.027,s+.027,.031,.069,z,z+height)
        for h in (z,z+height):
            box(label+"深窗横框","opening",l,r,.031,.069,h-.027,h+.027)
        if lower:
            # Projected rectangular guard cage visible on the photo.
            for i in range(1,9):
                s=l+width*i/9
                box("首层竖格栅","rail",s-.011,s+.011,.152,.181,z+.035,z+height-.035)
            for h in (z+.02,z+height-.02):
                box("首层格栅横沿","rail",l,r,.148,.184,h-.018,h+.018)
                for s in (l,r):
                    box("首层格栅回边","rail",s-.018,s+.018,.054,.183,h-.019,h+.019)
            for s in (l,r):
                box("首层格栅外竖边","rail",s-.018,s+.018,.15,.184,z,z+height)
    for b,f,w,h in UPPER:window(b,f,w,h,3.24,False)
    for b,f,w,h in LOWER:window(b,f,w,h,1.05,True)
    # North door seen below the first upper pane; display closed, do not infer interior.
    x=center(0,.25);l=x-.56;r=x+.56
    box("北端门暗面","opening",l-.05,r+.05,.003,.040,.56,2.53)
    box("北端灰门扇","door",l+.035,r-.035,.043,.067,.57,2.48)
    for s in (l,r):
        box("北端门套","frame",s-.034,s+.034,.039,.082,.55,2.52)
    box("北端门套","frame",l,r,.039,.082,2.49,2.55)
    box("北端门槛","threshold",l-.05,r+.05,.005,.165,.55,.60)
    # Narrow upper wall ledge visible in both views; do not duplicate the steel roof lattice.
    box("浅墙上缘短挑带","wall",.55,stations[3]-.2,.004,.123,5.25,5.48)
    for (label,mat),(v,f) in sorted(g.items()):
        origin=sum(v,Vector())/len(v);name=PREFIX+label
        geo=bpy.data.meshes.new(name);geo.from_pydata([tuple(q-origin) for q in v],[],f);geo.update()
        obj=bpy.data.objects.new(name,geo);c.objects.link(obj);obj.parent=root
        obj.matrix_parent_inverse=root.matrix_world.inverted();obj.location=origin
        geo.materials.append(mats[mat])
    check(scene)
    return c

def check(scene):
    root,a,u,n,stations=frame(scene);c=bpy.data.collections.get(COL)
    assert c and len(c.objects)==17,len(c.objects) if c else None
    bpy.context.view_layer.update()
    counts={}
    for o in c.objects:
        assert o.type=="MESH" and o.parent==root and not o.hide_render and not o.library
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        counts[o.name.removeprefix(PREFIX)]=len(bm.verts)//8;bm.free()
        for vtx in o.data.vertices:
            q=o.matrix_world@vtx.co-a
            s,d,z=q.dot(u),q.dot(n),q.z
            assert .48<s<stations[3] and -.005<d<.19 and .54<z<5.49,(o.name,s,d,z)
    assert counts["上层双格深灰玻璃"]==12 and counts["首层双格深灰玻璃"]==10
    assert counts["首层竖格栅"]==40 and counts["北端灰门扇"]==1
    return c
