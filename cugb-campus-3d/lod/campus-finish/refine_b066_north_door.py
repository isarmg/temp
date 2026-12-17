"""B066: one north doorway from university panoramas 077/f and 078/r."""
import bpy
from mathutils import Vector
from refine_b066_west import CODE, KEY, N as NW, material

COL = "B066 · 北回墙 | 西端单门"
MARK = "B066北回墙西端单门"
REMOVED = MARK + "取代示意窗"
A = Vector((*NW, 0))
T = Vector((171.105 - NW[0], 261.112 - NW[1], 0)).normalized()
N = Vector((-T.y, T.x, 0))

def xyz(u, z, d):
    return A + u*T + Vector((0,0,z)) + d*N

def old_face(v):
    q = v-A
    return abs(q.dot(N)) < .135 and .15 < q.dot(T) < 7.10 and .1 < q.z < 3.0

def apply_b066_north_door(scene, parent):
    root, = [o for o in scene.objects if o.get("档案编号") == CODE]
    assert root.get("地图ID") == KEY and not root.get(MARK)
    bpy.context.view_layer.update()
    old, = [o for o in root.children if "示意门窗" in o.name]
    src = old.data
    keep = [p for p in src.polygons if not old_face(old.matrix_world@p.center)]
    removed = len(src.polygons)-len(keep)
    if removed:
        used = sorted({i for p in keep for i in p.vertices})
        ids = {j:i for i,j in enumerate(used)}
        me = bpy.data.meshes.new(src.name+" · 北门局部")
        me.from_pydata([src.vertices[j].co[:] for j in used], [],
                       [tuple(ids[j] for j in p.vertices) for p in keep])
        me.update()
        for m in src.materials: me.materials.append(m)
        for p,q in zip(me.polygons,keep): p.material_index=q.material_index
        old.data=me
    root[REMOVED]=removed
    root[MARK]="校方 077/f 与 078/r；近西端门/篷/低踏面，尺寸目测"
    col = bpy.data.collections.new(COL)
    parent.children.link(col)
    inv=root.matrix_world.inverted()
    def group(tag, boxes):
        vs, fs, mats, mi = [], [], [], []
        for m,u0,u1,z0,z1,d0,d1 in boxes:
            assert u0<u1 and z0<z1 and d0<d1
            k=len(vs)
            for d in (d0,d1):
                vs.extend(inv@xyz(u,z,d) for u,z in ((u0,z0),(u1,z0),(u1,z1),(u0,z1)))
            fs.extend(tuple(k+j for j in f) for f in ((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)))
            if m not in mats: mats.append(m)
            mi.extend([mats.index(m)]*6)
        me=bpy.data.meshes.new("B066北门 · "+tag)
        me.from_pydata(vs,[],fs)
        me.update()
        for m in mats: me.materials.append(m)
        for p,i in zip(me.polygons,mi): p.material_index=i
        ob=bpy.data.objects.new(me.name,me)
        col.objects.link(ob)
        ob.parent=root
        ob[MARK]=tag
    steel=material("北门灰金属",(.20,.22,.21),.55,.38)
    glass=material("北门暗玻璃",(.045,.059,.061),.28,.15)
    concrete=material("北门踏面灰石",(.30,.29,.27),.82)
    pale=material("北门雨檐淡灰",(.55,.53,.48),.77)
    group("门框与灰金属扇", [(steel,3.68,4.98,.088,1.23,.006,.061),
          (steel,3.68,3.741,.088,2.19,.008,.089),
          (steel,4.92,4.98,.088,2.19,.008,.089),
          (steel,3.68,4.98,2.13,2.19,.008,.089),
          (steel,4.53,4.58,.088,2.14,.014,.089)])
    group("双扇上部暗窗", [(glass,3.754,4.52,1.23,2.123,.005,.049),
          (glass,4.593,4.909,1.23,2.123,.005,.049)])
    group("浅挑檐", [(pale,3.45,5.18,2.32,2.49,-.014,.410)])
    group("单级踏面", [(concrete,3.55,5.10,-.027,.088,-.015,.239)])
    return col

def check_b066_north_door(scene):
    root, = [o for o in scene.objects if o.get("档案编号")==CODE]
    c=bpy.data.collections[COL]
    assert root.get(MARK) and len(c.objects)==4
    assert all(o.parent==root and o.type=="MESH" and o.library is None for o in c.objects)
    assert 0<=root[REMOVED]<=4
    old,=[o for o in root.children if "示意门窗" in o.name]
    assert not any(old_face(old.matrix_world@p.center) for p in old.data.polygons)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    rays=((4.1,1.78,"双扇上部暗窗"),(4.75,1.78,"双扇上部暗窗"),
          (4.55,1.78,"门框与灰金属扇"),(4.21,.44,"门框与灰金属扇"),
          (4.36,2.42,"浅挑檐"),(4.33,.038,"单级踏面"),
          (6.6,1.56,None),(8.7,1.78,None))
    for u,z,tag in rays:
        hit,_,_,_,obj,_=scene.ray_cast(dg,xyz(u,z,.58),-N,distance=.70)
        assert hit and obj,(u,z,tag)
        if tag is None: assert obj==root or (obj.parent==root and not obj.get(MARK))
        else: assert obj.get(MARK)==tag,(u,z,tag,obj.name)
    return {"editable_meshes":len(c.objects),"positive_rays":6,"untouched_rays":2,"replaced_rough_faces":root[REMOVED]}
