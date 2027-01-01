"""B025 testing building: evidence-limited northern/western shallow facade skins.

Only observed upper windows are constructed; the underlying archive building,
window template, east-side Boolean and masks, and roof equipment remain intact.
Recesses are physically formed in the new external skin, not holes through
the original archive building. Dimensions are visual registration estimates.
"""
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy

COL = "B025 · 测试楼 | 西北可辨实景墙窗"
MARK = "B025西北墙窗实证"
PREFIX = "B025 西北实景 · "
ARCH, MAP = "B025", "w338591561"
PHOTO_A = "https://ser.cugb.edu.cn/upload/resources/image/2025/04/21/263760.jpeg?r=1745250541616"
PHOTO_B = "https://ser.cugb.edu.cn/upload/resources/image/2025/04/21/263759.jpeg?r=1745250506133"
PHOTO_C = "https://bm.cugb.edu.cn/kxyjy/upload/resources/image/2026/11/27/320538.png"

# Local s starts at the visible northern/eastern corner in each panel.
# (window centre, width, sill height, height), no guessed lower floors.
ELEV = (7.46, 10.72, 13.98, 17.24)
SECTIONS = (
    ("东翼西面低三排", "east_leg", .63, 13.05, 6.82, 16.42,
     tuple((u,w,z,1.56) for z in ELEV[:3] for u,w in ((3.60,2.32),(8.20,2.28),(11.27,2.18)))),
    ("东翼西面顶排", "east_leg", .63, 17.28, 16.42, 19.08,
     tuple((u,w,ELEV[3],1.25) for u,w in ((3.60,2.20),(8.20,2.10),(11.27,2.05),(15.83,1.98)))),
    ("南翼北面交角上窗", "north_long", .90, 18.38, 13.30, 19.08,
     tuple((u,w,z,h) for z,h in ((13.98,1.52),(17.24,1.25)) for u,w in
           ((3.38,1.68),(7.92,1.75),(12.04,1.83),(16.16,1.73)))),
    ("南翼西端窄窗", "west_end", .28, 16.56, 6.82, 19.08,
     tuple((7.46,.76,z,1.28 if z<16 else 1.10) for z in ELEV)),
)
# Brown overhanging fascia is visible in 263760. Only the three observed
# ranges receive a new outer-edge band; no rooftop footprint or equipment changes.
EAVES = (("east_leg",.15,23.65), ("north_long",.18,19.10), ("west_end",.15,16.71))
MATS = {
    "wall": "测试楼 · 暖白浅板饰面",
    "sill": "测试楼 · 浅灰露窗台",
    "brown": "测试楼 · 门浅褐檐带",
    "dark": "测试楼 · 入口背后暗沟",
    "glass": "测试楼 · 墨绿色低反玻璃",
    "glass2": "测试楼 · 浅绿铝窗反射玻璃",
    "frame": "测试楼 · 淡灰窗框合金",
}
CUBE=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

class Face:
    def __init__(self,a,b):
        self.a=Vector((*a,0))
        v=Vector((*b,0))-self.a
        self.w=v.length; self.t=v.normalized()
        self.n=Vector((self.t.y,-self.t.x,0))
    def p(self,s,d,z):return self.a+self.t*s+self.n*d+Vector((0,0,z))
    def loc(self,p):
        v=p-self.a
        return v.dot(self.t),v.dot(self.n),p.z

def frames(scene,layers):
    row,=[i for i in layers["buildings"] if i["archive_code"]==ARCH]
    assert row["key"]==MAP and row["name"]=="教11楼" and len(row["polygon"][0])==8
    q=row["polygon"][0]
    root,=[o for o in scene.objects if o.get("档案编号")==ARCH and o.get("地图ID")==MAP]
    assert root.type=="MESH" and len(root.data.vertices)==16 and abs(root["高度 m"]-19.55)<.01
    pts=[root.matrix_world@v.co for v in root.data.vertices]
    assert all(min((Vector((*p,0))-Vector((v.x,v.y,0))).length for v in pts)<.002 for p in q)
    f={"east_leg":Face(q[7],q[6]),"north_long":Face(q[6],q[5]),"west_end":Face(q[5],q[4])}
    assert 23.8<f["east_leg"].w<23.9 and f["east_leg"].n.x<-.999
    assert 48.4<f["north_long"].w<48.6 and f["north_long"].n.y>.999
    assert 16.8<f["west_end"].w<16.9 and f["west_end"].n.x<-.999
    return root,f

class Mesh:
    def __init__(self):self.v=[];self.faces=[];self.ids=[]
    def box(self,f,u0,u1,d0,d1,z0,z1,mat):
        assert u0<u1 and d0<d1 and z0<z1
        assert -.02<=u0<u1<=f.w+.02,(u0,u1,f.w)
        i=len(self.v)
        self.v.extend(f.p(u,d,z) for z in (z0,z1) for u,d in ((u0,d0),(u1,d0),(u1,d1),(u0,d1)))
        self.faces.extend(tuple(i+j for j in reversed(face)) for face in CUBE)
        self.ids.extend([mat]*6)
    def finish(self,name,col,root,mats,kind,face):
        name=PREFIX+name
        p=sum(self.v,Vector())/len(self.v)
        m=bpy.data.meshes.new(name);m.from_pydata([v-p for v in self.v],[],self.faces);m.update()
        ks=list(dict.fromkeys(self.ids))
        for k in ks:m.materials.append(mats[k])
        for i,k in enumerate(self.ids):m.polygons[i].material_index=ks.index(k)
        o=bpy.data.objects.new(name,m);col.objects.link(o)
        o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o.location=p
        o[MARK]=True;o["范围类别"]=kind;o["立面方向"]=face
        return o

def panel(f,s0,s1,z0,z1,windows):
    m=Mesh()
    zs=sorted({z0,z1}|{v for _,_,z,h in windows for v in (z,z+h)})
    for za,zb in zip(zs,zs[1:]):
        x=s0
        for u,w,z,h in sorted(windows):
            if not z-.001<(za+zb)/2<z+h+.001:continue
            a,b=u-w/2,u+w/2
            assert a>x and b<s1
            m.box(f,x,a,-.014,.215,za,zb,"wall");x=b
        m.box(f,x,s1,-.014,.215,za,zb,"wall")
    return m

def window_mesh(f,u,w,z,h):
    m=Mesh();a,b=u-w/2,u+w/2
    m.box(f,a,b,.052,.065,z,z+h,"dark") # beyond original schematic depth .042
    # Real stone returns in the projected shell.
    m.box(f,a,a+.038,.067,.215,z,z+h,"wall")
    m.box(f,b-.038,b,.067,.215,z,z+h,"wall")
    m.box(f,a+.038,b-.038,.067,.215,z+h-.045,z+h,"wall")
    m.box(f,a-.055,b+.055,.038,.294,z-.073,z,"sill")
    aa,bb=a+.041,b-.041
    fw=.045 if w>.9 else .032
    for x in (aa+fw/2,u,bb-fw/2):
        m.box(f,x-fw/2,x+fw/2,.143,.189,z+.015,z+h-.048,"frame")
    for zl,zh in ((z+.015,z+.060),(z+h-.093,z+h-.048)):
        for l,r in ((aa+fw,u-fw/2),(u+fw/2,bb-fw)):
            m.box(f,l,r,.143,.189,zl,zh,"frame")
    for l,r,k in ((aa+fw,u-fw/2,"glass"),(u+fw/2,bb-fw,"glass2")):
        m.box(f,l,r,.098,.126,z+.060,z+h-.093,k)
    return m

def apply_testing_nw_2027(scene,layers):
    if bpy.data.collections.get(COL):return check_testing_nw_2027(scene,layers)
    root,f=frames(scene,layers)
    mats={k:bpy.data.materials.get(v) for k,v in MATS.items()}
    assert all(mats.values()),"B025 existing materials must precede NW skin"
    col=bpy.data.collections.new(COL);root.users_collection[0].children.link(col)
    col["照片"]=PHOTO_A+" | "+PHOTO_B+" | "+PHOTO_C
    col["范围"]="2025年4月15日东操场实摄：东翼西面三轴低三排及四轴顶排、南翼北面内角四轴两排、西端单轴四窗。2026年11月19日远观复核L形体量。"
    col["不确定性"]="以现有L形脚印/六楼层节奏视觉配准估形。只建清楚上窗与可辨檐线；被树、网和人群遮挡下部/管线不补。"
    col["可恢复性"]="仅增加几何外皮与独立窗，原始建筑、先前东墙布尔/遮罩、原示意、原屋面和设备不改。关闭本集合即可恢复基线。"
    for name,key,s0,s1,z0,z1,ww in SECTIONS:
        face=f[key]
        assert s1<face.w
        panel(face,s0,s1,z0,z1,ww).finish(name+" · 实体浅米墙",col,root,mats,"墙板",key)
        for i,(u,w,z,h) in enumerate(ww):
            window_mesh(face,u,w,z,h).finish(name+f" · 可辨窗{i+1:02}",col,root,mats,"凹窗",key)
        if key=="west_end":continue # end face is visibly plain and sparse
        # Paired tan belt courses, kept inside their documented patch span.
        belts=Mesh()
        for z in sorted(set(j[2] for j in ww)):
            for offset,hh in ((-.19,.075),(-.40,.062)):
                a=z+offset
                assert a>z0 and a+hh<z1
                belts.box(face,s0,s1,.215,.272,a,a+hh,"brown")
        belts.finish(name+" · 双浅棕横腰线",col,root,mats,"腰线",key)
    for key,s0,s1 in EAVES:
        m=Mesh()
        m.box(f[key],s0,s1,-.017,.38,19.09,19.33,"brown")
        m.box(f[key],s0,s1,-.018,.48,19.33,19.53,"sill")
        m.finish(key+" · 可辨棕檐肩浅滴水",col,root,mats,"檐边",key)
    scene.view_layers[0].update()
    return check_testing_nw_2027(scene,layers)

def check_testing_nw_2027(scene,layers):
    root,frames0=frames(scene,layers)
    col=bpy.data.collections[COL];obs=list(col.objects)
    nwin=sum(len(x[-1]) for x in SECTIONS)
    assert nwin==25
    assert len(obs)==len(SECTIONS)+nwin+3+len(EAVES)
    vs=[];fs=[];material=[]
    for ob in obs:
        assert ob.type=="MESH" and ob.parent==root and ob.get(MARK) and not ob.hide_render
        idx=len(vs)
        vs.extend(ob.matrix_world@p.co for p in ob.data.vertices)
        edgecounts=defaultdict(int)
        for p in ob.data.polygons:
            fs.append(tuple(idx+i for i in p.vertices))
            material.append((ob.name,ob.data.materials[p.material_index].name))
            for e in p.edge_keys:edgecounts[tuple(sorted(e))]+=1
        assert all(n==2 for n in edgecounts.values()),ob.name
    bvh=BVHTree.FromPolygons(vs,fs,all_triangles=False)
    def hit(f,u,z,wanted):
        point=f.p(u,.80,z)
        p,n,idx,dist=bvh.ray_cast(point,-f.n,.80)
        assert p is not None and material[idx][1]==MATS[wanted],(u,z,wanted,material[idx] if idx is not None else None)
        return f.loc(p)[1]
    count=0;wall=0
    for name,k,s0,s1,z0,z1,ww in SECTIONS:
        f=frames0[k]
        for u,w,z,h in ww:
            for q,mat in ((u-w*.24,"glass"),(u+w*.24,"glass2")):
                d=hit(f,q,z+h*.49,mat);assert .124<d<.128;count+=1
            assert .186<hit(f,u,z+h*.49,"frame")<.192;count+=1
            # Verify exterior solid strip both below and to the side of openings
            # (below is chosen inside each wall panel but clear of waist strips).
            d=hit(f,u-w/2-.05,z+h*.49,"wall");assert .213<d<.217;wall+=1
    # Roof mass/footprint support for the patch, using the *actual source*
    # building root as it was evaluated with already-existing east Booleans.
    with bpy.context.temp_override(scene=scene,view_layer=scene.view_layers[0]):
        dep=bpy.context.evaluated_depsgraph_get()
        owner=root.evaluated_get(dep); inv=owner.matrix_world.inverted()
        root_probes=0; scene_probes=0
        for name,k,s0,s1,z0,z1,ww in SECTIONS:
            f=frames0[k]
            # Start in the near facade clearance, outside the skin.
            for u,w,z,h in ww:
                ok,p,no,poly,obj,matrix=scene.ray_cast(dep,f.p(u-w*.24,.31,z+h*.49),-f.n,distance=.31)
                assert ok and obj.get(MARK) and obj.get("范围类别")=="凹窗" and .124<f.loc(p)[1]<.128,(k,u,z,p,obj)
                scene_probes+=1
            for s in (s0+.09,(s0+s1)/2,s1-.09):
                for z in (z0+.12,(z0+z1)/2,z1-.12):
                    ok,p,no,poly=owner.ray_cast(inv@f.p(s,.50,z),inv.to_3x3()@(-f.n),distance=.8)
                    assert ok and abs(f.loc(owner.matrix_world@p)[1])<.005,(k,s,z,p)
                    root_probes+=1
    eaves=0
    for key,s0,s1 in EAVES:
        f=frames0[key]
        for u in (s0+.10,(s0+s1)/2,s1-.10):
            assert .377<hit(f,u,19.20,"brown")<.383
            assert .477<hit(f,u,19.43,"sill")<.483
            eaves+=2
    return {"new_editable_meshes":len(obs),"observed_windows":nwin,"glass_and_frame_probes":count,
            "opaque_wall_probes":wall,"native_scene_glass_probes":scene_probes,"source_building_support_probes":root_probes,"eave_probes":eaves,
            "estimated_face_lengths_m":[round(frames0[k].w,3) for k in ("east_leg","north_long","west_end")]}
