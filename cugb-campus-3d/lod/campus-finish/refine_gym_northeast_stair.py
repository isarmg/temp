"""B005 north-east entry, reconstructed from school panoramas 113 and 115."""
import math

import bmesh
import bpy
from mathutils import Vector

COLLECTION = "B005 · 东北二层入口 | 实景贴墙梯"
PREFIX = "B005 · 实景东北梯 · "
SOURCES = "校方学院路全景 113/6664805 f+r、115/6664803 f+r；校方公告 48444"
LEGACY = tuple("B005 · " + x for x in (
    "东北侧厅平台", "东北侧厅落地窗", "东北侧厅门扇", "东北侧厅门框",
    "东北侧厅门框.001", "东北出入口直梯", "东北悬挑雨棚",
    "东北梯扶手", "东北梯混凝土石栏", "东北梯金属立柱", "直梯踏步收边",
))
TOE, NSTEP, TREAD, RISE = 1.18, 21, .275, 3.38
LANDING = TOE + NSTEP*TREAD
LAND_END = 9.23
WALL_GAP, STAIR_NORTH, CHEEK_OUT = .016, 4.09, 4.54
PORTAL, DOOR_Q = 6.92, 8.81

STONE = "立面 · 防滑条石"
SILVER = "立面 · 铝镁檐口"
STEEL = "立面 · 拉丝钢"
EDGE = "立面 · 亮铝板收边"
FRAME = "立面 · 深灰窗框"
GLASS = "立面 · 镀膜反射玻璃 5"
DARK = "立面 · 入口暗衬"

def frame(scene):
    """Use the real B005 ground ring, east-to-west along its north wall."""
    roots = [o for o in scene.objects if o.get("档案编号") == "B005" and
             o.get("地图ID") == "w171762248" and o.type == "MESH"]
    if len(roots) != 1:
        raise ValueError("B005 not uniquely found")
    root = roots[0]
    pts = [root.matrix_world @ v.co for v in root.data.vertices]
    floor = min(p.z for p in pts)
    edge = sorted((p for p in pts if p.z-floor < .005), key=lambda p: p.y)[-2:]
    if len(edge) != 2:
        raise ValueError("B005 north edge not found")
    west, east = sorted(edge, key=lambda p:p.x)
    east.z = floor
    u = (west-east).normalized()
    v = Vector((u.y,-u.x,0))
    if (west-east).length < 120 or not -.05 < u.y < -.025 or v.y < .99:
        raise ValueError("Unexpected B005 north wall alignment")
    def pt(q,n,z):
        return east+q*u+n*v+Vector((0,0,z))
    return root,pt,u,v

def apply_gym_northeast_stair(scene):
    if (prior:=scene.collection.children.get(COLLECTION)) or (
        prior:=bpy.data.collections.get(COLLECTION)):
        if prior.objects and all(o.name in scene.objects for o in prior.objects):
            return {"groups":len(prior.objects), "reused":True}
        raise ValueError("Orphaned B005 north-east stair collection")
    root,p,_,_ = frame(scene)
    old = [scene.objects.get(label) for label in LEGACY]
    if any(o is None or o.parent!=root or o.hide_render or o.hide_viewport for o in old):
        raise ValueError("B005 historical stair parts not in expected state")
    parents = set(old[0].users_collection)
    for o in old[1:]:
        parents.intersection_update(o.users_collection)
    if len(parents)!=1:
        raise ValueError("B005 local facade collection not unique")
    dark_existing = scene.objects.get("B005 · 北厅暗底")
    if not dark_existing or not dark_existing.data.materials:
        raise ValueError("Gym dark entrance finish not present")
    materials = {k:bpy.data.materials.get(k) for k in (STONE,SILVER,STEEL,EDGE,FRAME,GLASS)}
    materials[DARK] = dark_existing.data.materials[0]
    if any(m is None for m in materials.values()):
        raise ValueError("B005 exterior material library incomplete")
    col = bpy.data.collections.new(COLLECTION)
    parents.pop().children.link(col)
    col["实景依据"] = SOURCES
    col["工程拟合"] = "靠北山墙，东起西上；沿用二层标高，尺寸和级数为模型拟合，不作实测"
    inv = root.matrix_world.inverted()

    def mesh(label,material,v,f):
        name = PREFIX+label
        data = bpy.data.meshes.new(name)
        data.from_pydata([inv@p(*q) for q in v],[],f)
        bm = bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
        data.update()
        data.materials.append(materials[material])
        o=bpy.data.objects.new(name,data)
        col.objects.link(o)
        o.parent=root
        o["立面归属"]="B005"
        o["依据"]=SOURCES
        return o

    def profile(label,material,poly,n0,n1):
        l=len(poly)
        v=[(q,n,z) for n in (n0,n1) for q,z in poly]
        f=[tuple(range(l)),tuple(range(l,2*l))]
        f.extend((i,(i+1)%l,(i+1)%l+l,i+l) for i in range(l))
        return mesh(label,material,v,f)

    def box(label,material,q0,q1,n0,n1,z0,z1):
        return profile(label,material,[(q0,z0),(q1,z0),(q1,z1),(q0,z1)],n0,n1)
    
    def tubes(label, material, spans, radius, nside=12):
        vv=[]; ff=[]
        for start,end in spans:
            a,b=Vector(start),Vector(end)
            axis=(b-a).normalized()
            e=axis.cross(Vector((0,1,0))).normalized()
            f=axis.cross(e)
            k=len(vv)
            vv.extend(tuple(c+radius*(math.cos(i*2*math.pi/nside)*e+
                     math.sin(i*2*math.pi/nside)*f)) for c in (a,b) for i in range(nside))
            ff.extend((k+i,k+(i+1)%nside,k+(i+1)%nside+nside,k+i+nside) for i in range(nside))
            ff.extend([tuple(k+i for i in range(nside)),tuple(k+nside+i for i in range(nside))])
        return mesh(label,material,vv,ff)

    # Walking surface: the treads span n, so their heading is perpendicular
    # to the north wall.  Ascent is westward (increasing q), not into the wall.
    stair=[(TOE,0),(LANDING,0)]
    for j in range(NSTEP-1,-1,-1):
        z=RISE*(j+1)/NSTEP
        stair.extend(((TOE+TREAD*(j+1),z),(TOE+TREAD*j,z)))
    profile("21级防滑石阶",STONE,stair,WALL_GAP,STAIR_NORTH)
    box("二层转接平台",STONE,LANDING,LAND_END,WALL_GAP,STAIR_NORTH,0,RISE)

    # The gable is the inner wall. Only the outer edge has a solid cheek.
    z0,z1=.47,RISE+.48
    profile("外侧连续斜石栏",STONE,[(TOE,0),(LAND_END,0),(LAND_END,z1),
            (LANDING,z1),(TOE,z0)],STAIR_NORTH,CHEEK_OUT)
    profile("斜石栏浅色压顶",SILVER,[(TOE,z0-.035),(LANDING,z1-.035),
            (LAND_END,z1-.035),(LAND_END,z1+.035),(LANDING,z1+.035),
            (TOE,z0+.035)],STAIR_NORTH-.016,CHEEK_OUT+.016)
    for i,q0 in enumerate((TOE+1.45,TOE+2.93,TOE+4.39,LANDING+.52),1):
        z1=.47+(RISE+.01)*min(1,(q0-TOE)/(LANDING-TOE))-.065
        box(f"石栏分板窄缝{i}",FRAME,q0,q0+.015,CHEEK_OUT+.002,
            CHEEK_OUT+.006,.055,z1)

    mid=(WALL_GAP+STAIR_NORTH)*.5
    def rail_z(q):
        return .91+RISE*min(1,(q-TOE)/(LANDING-TOE))
    a,b=TOE+.42,LANDING+.33
    tubes("梯内单排不锈钢扶手",STEEL,
          [((a,mid,rail_z(a)),(LANDING,mid,rail_z(LANDING))),
           ((LANDING,mid,rail_z(LANDING)),(b,mid,rail_z(b)))],.026)
    posts=[]
    for q in (a,TOE+1.61,TOE+2.81,TOE+4.02,TOE+5.25,b-.04):
        zz=RISE*min(NSTEP,math.floor((q-TOE)/TREAD)+1)/NSTEP
        posts.append(((q,mid,zz-.012),(q,mid,rail_z(q))))
    tubes("中扶手细立杆",STEEL,posts,.016)

    # A deep silver perimeter and a shadowed soffit precede the glass doors;
    # no full-height flat pane in the front plane.
    box("银灰入口横梁",SILVER,PORTAL-.14,PORTAL+.43,.012,CHEEK_OUT+.10,7.76,8.27)
    box("入口顶部回折",SILVER,PORTAL+.43,LAND_END,.012,CHEEK_OUT+.10,7.86,8.26)
    box("深色门斗顶板",DARK,PORTAL+.06,LAND_END,.018,STAIR_NORTH,7.70,7.87)
    box("外侧银灰立框",SILVER,PORTAL-.14,PORTAL+.39,STAIR_NORTH-.03,CHEEK_OUT+.10,
        RISE+.41,7.80)
    box("外侧浅色回边",SILVER,PORTAL+.39,LAND_END,STAIR_NORTH+.02,CHEEK_OUT+.09,
        7.48,7.86)
    box("门斗后部暗墙",DARK,8.99,9.22,.015,STAIR_NORTH,RISE,7.73)
    box("门斗暗横窗背衬",FRAME,8.92,9.09,.47,3.85,5.68,7.62)
    for i,n in enumerate((.50,1.55,2.60,3.65),1):
        box(f"玻璃门银框{i}",STEEL,DOOR_Q-.075,DOOR_Q+.074,n-.033,n+.033,RISE,5.66)
    for i,n in enumerate((1.025,2.075,3.125),1):
        box(f"后退玻璃门扇{i}",GLASS,DOOR_Q-.024,DOOR_Q+.014,n-.49,n+.49,RISE+.043,5.59)
    box("玻璃门上横框",STEEL,DOOR_Q-.073,DOOR_Q+.072,.467,3.69,5.60,5.68)
    box("银框接石门槛",STEEL,DOOR_Q-.14,DOOR_Q+.08,.467,3.69,RISE-.005,RISE+.025)
    tubes("两对竖门拉手",STEEL,
          [((DOOR_Q-.067,n,4.37),(DOOR_Q-.067,n,4.75)) for n in (1.43,1.66,2.47,2.72)],.019)
    for o in old:
        o.hide_render=True
        o.hide_viewport=True
    return {"groups":len(col.objects),"hidden":len(old),"flight":NSTEP,"rise":RISE}
