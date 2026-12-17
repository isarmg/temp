"""B066 east service wall, built from CUGB panorama 058/b & 059/b+l (+ upper tile)."""
from math import cos, sin, tau

import bpy
from mathutils import Vector

from refine_b066_south_facade import Meshes, target

SCOPE = "B066 · 东巷 · 检修门、开口百叶与外机"
MARK = "B066东面实景"
A = Vector((172.141, 204.840, 0))
B = Vector((171.105, 261.112, 0))
T = (B-A).normalized()
N = Vector((T.y, -T.x, 0))
L = (B-A).length
FLOOR, ROOF = -.027, 15.24
WALL_START, WALL_END = .003, L-.004
SUBSTRATE, TILE_D = .058, .175
BELTS = (3.91, 6.35, 8.83, 11.94)
BELT_RUNS = ((-.251, 24.71), (25.87, WALL_END))
ROWS = ((5.11, 6.23), (7.20, 8.02), (9.10, 10.36))
# South (0–6) / central blank seam / north. Units are local meters along the original wall.
BAYS = ((3.44, 1.66), (6.05, 1.58), (10.05, 1.68), (12.65, 1.65),
        (16.85, 1.70), (19.60, 1.66), (26.70, 1.44), (29.51, 1.42),
        (32.53, 1.44), (35.39, 1.41), (38.65, 1.48), (41.56, 1.39),
        (44.70, 1.46), (47.55, 1.45), (51.08, 1.39), (53.88, 1.32))
GROUND = ((3.60, 1.65, False), (6.20, 1.52, False), (10.16, 1.60, False),
          (12.85, 1.65, False), (16.91, 1.58, False), (19.60, 1.60, True),
          (23.20, 1.42, True), (32.47, 1.39, False), (35.35, 1.42, False),
          (38.45, 1.45, False), (41.11, 1.42, False))
GROUND_Z = (.91, 3.14)
DOORS = ((21.58, 1.06, 2.225), (29.48, 2.07, 3.13), (44.76, 1.39, 2.79))
DOOR_SILLS = (.081, .129, .092)
SILL_FRONTS = (.29, .62, .43)
# Existing service paving is Z=.0493 along all three noses in the released model.
SILL_NOSE_Z = .055
SILL_BACK_D = .065
TALL_VENT = (46.80, 1.35, .46, 3.01)
CANOPIES = ((21.55, 1.46, 2.37, .49), (29.48, 3.94, 3.36, 1.24),
            (45.65, 4.32, 3.15, .86))
UNITS = ((2.92, .74), (9.55, .74), (16.60, .76), (23.63, .73), (34.32, .77), (46.83, .72))
PIPES = ((4.63, 12.37, .093), (18.02, 12.45, .082), (24.82, 14.99, .090),
         (31.32, 13.54, .072), (43.37, 13.59, .093))
# Tags are the native assembly collection's mesh object properties and verification keys.
BED = "不透明贴砖找平基底"
SKIN = "瓷砖实墙与洞口侧壁"
EDGE = "原南角瓷砖回接与北口封边"
BELT = "四条浅灰通长压带"
BELT_S = "楼层压带下缘"
PLINTH = "贴砖墙脚"
FRAMES = "浅灰窗框、分格与窗台"
MID_GLASS = "下排双扇玻璃"
TOP_GLASS = "上排双扇玻璃"
GROUND_GLASS = "首层十一个十字高窗"
SCREEN = "两扇高窗铁丝防护网"
VENT = "真实开缝的水平百叶"
VENT_DARK = "通风百叶暗腔"
DOOR = "三处浅色检修门"
DOOR_METAL = "门框、拉手与下通风格"
CANOPY = "三处独立浅雨篷"
SILLS = "独立门槛与浅坡"
A_C = "六个外机与壁托"
A_C_FAN = "外机格栅与风扇"
PIPE = "雨水管、旧铁管与抱箍"
JOINT = "中段错带竖缝与小排风口"
VISIBLE = frozenset((BED,SKIN,EDGE,BELT,BELT_S,PLINTH,FRAMES,MID_GLASS,TOP_GLASS,
                     GROUND_GLASS,SCREEN,VENT,VENT_DARK,DOOR,DOOR_METAL,CANOPY,
                     SILLS,A_C,A_C_FAN,PIPE,JOINT))


def point(u, z, d=0):
    return A + u*T + d*N + Vector((0,0,z))


def template_faces(old, dg):
    computed = old.evaluated_get(dg)
    mesh = computed.to_mesh()
    try:
        result = []
        for f in mesh.polygons:
            center = old.matrix_world @ f.center
            p = center - A
            u,d = p.dot(T),p.dot(N)
            if .015 < u < L-.015 and .038 < d < .046:
                result.append((u,center.z,d))
        return result
    finally:
        computed.to_mesh_clear()


class EastMeshes(Meshes):
    def part(self, tag, mat, verts, fs):
        v,f,mats,mids = self.groups[tag]
        k = len(v)
        v.extend(self.inverse@point(u,z,d) for u,z,d in verts)
        f.extend(tuple(k+i for i in face) for face in fs)
        if mat not in mats:
            mats.append(mat)
        mids.extend([mats.index(mat)]*len(fs))

    def install(self):
        assert set(self.groups)==VISIBLE
        for tag,(v,f,mats,mids) in self.groups.items():
            name = "B066 东 · "+tag
            assert name not in bpy.data.objects
            data = bpy.data.meshes.new(name)
            data.from_pydata(v,[],f)
            data.update()
            for material in mats:
                data.materials.append(material)
            for p,i in zip(data.polygons,mids):
                p.material_index = i
            obj = bpy.data.objects.new(name,data)
            self.col.objects.link(obj)
            obj.parent = self.root
            obj[MARK] = tag

    def tube(self,tag,mat,start,end,r,n=10):
        a,b = Vector(start),Vector(end)
        axis = (b-a).normalized()
        q = axis.cross(Vector((0,0,1)))
        if q.length < 1e-5:
            q = axis.cross(Vector((0,1,0)))
        q.normalize()
        s = axis.cross(q)
        v = [center + r*(q*cos(tau*i/n)+s*sin(tau*i/n)) for center in (a,b) for i in range(n)]
        f = [tuple(reversed(range(n))),tuple(range(n,2*n))]
        f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.part(tag,mat,v,f)

    def sill(self, tag, mat, a, b, back, front, back_top, front_top, base):
        """Wedge, falling away from the door; each explicit surface is closed."""
        v=[(a,base,back),(b,base,back),(b,back_top,back),(a,back_top,back),
           (a,base,front),(b,base,front),(b,front_top,front),(a,front_top,front)]
        self.part(tag,mat,v,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))


def material(name,color,rough=.62,metal=0.0):
    mat=bpy.data.materials.new("B066 东 · "+name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    inputs=mat.node_tree.nodes["Principled BSDF"].inputs
    inputs['Base Color'].default_value=(*color,1)
    inputs['Roughness'].default_value=rough
    inputs['Metallic'].default_value=metal
    return mat


def tile_material():
    mat=material("冷灰小方砖",(.542,.582,.592),.72)
    ns,ls=mat.node_tree.nodes,mat.node_tree.links
    geom=ns.new('ShaderNodeNewGeometry')
    dot=ns.new('ShaderNodeVectorMath')
    dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=T
    split=ns.new('ShaderNodeSeparateXYZ')
    coords=ns.new('ShaderNodeCombineXYZ')
    brick=ns.new('ShaderNodeTexBrick')
    brick.offset=0
    brick.squash=1
    for name,val in {'Scale':1,'Brick Width':.105,'Row Height':.105,
                     'Mortar Size':.0023,'Mortar Smooth':.0009,
                     'Color1':(.574,.614,.625,1),'Color2':(.519,.555,.574,1),
                     'Mortar':(.373,.403,.414,1)}.items():
        brick.inputs[name].default_value=val
    ls.new(geom.outputs["Position"],dot.inputs[0]);ls.new(geom.outputs["Position"],split.inputs[0])
    ls.new(dot.outputs["Value"],coords.inputs["X"]);ls.new(split.outputs["Z"],coords.inputs["Y"])
    ls.new(coords.outputs[0],brick.inputs["Vector"])
    ls.new(brick.outputs["Color"],ns['Principled BSDF'].inputs['Base Color'])
    bump=ns.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.36
    bump.inputs['Distance'].default_value=.0025
    ls.new(brick.outputs["Fac"],bump.inputs["Height"])
    ls.new(bump.outputs[0],ns['Principled BSDF'].inputs['Normal'])
    return mat


def rectangle(u,w,low,high,pad=.015):
    return (u-w/2-pad,u+w/2+pad,low-pad,high+pad)


def apply_b066_east_facade(scene,parent=None):
    root,old = target(scene)
    assert SCOPE not in bpy.data.collections
    assert min((Vector(tuple((root.matrix_world@v.co)[:2])+(0,))-B).length
               for v in root.data.vertices) < .002
    bpy.context.view_layer.update()
    template = template_faces(old,bpy.context.evaluated_depsgraph_get())
    assert len(template) == 60 and max(d for _,_,d in template) < SUBSTRATE-.015, template
    if parent is None:
        prior=bpy.data.collections["B066 · 校史馆巷南面 · 瓷砖、竖槽与后勤门"]
        parent,=[c for c in (scene.collection,*bpy.data.collections) if c.children.get(prior.name)]
    col=bpy.data.collections.new(SCOPE)
    parent.children.link(col)
    col["原照"] = "校方 058/6664860 b 与 059/6664859 b、l；三处设施口按近景核，u面补高处"
    col["尺寸"] = "两机位对齐旧足迹，建模估设，不是现场测绘"
    col["复原范围"] = "东外墙；保持南、西、北和屋面，不推断遮挡的下段及连廊。"
    col["保留的旧东示意平面"] = len(template)
    m=EastMeshes(root,col)
    tile=tile_material()
    bed=material("坡灰水泥背层",(.257,.285,.299),.86)
    pale=material("浅灰石瓷边与雨篷",(.577,.621,.618),.67)
    shadow=material("层带冷灰下缘",(.303,.358,.372),.76)
    basal=material("踏石砂浆与墙脚",(.395,.427,.424),.86)
    aluminum=material("氧化浅灰铝",(.526,.565,.547),.43,.28)
    mesh=material("防护网锌丝",(.46,.49,.45),.46,.34)
    black=material("百叶暗槽",(.033,.048,.058),.91)
    vents=material("浅灰多折百叶",(.568,.594,.553),.61,.14)
    door=(material("浅灰绿窄门",(.471,.524,.484),.60,.11),
          material("灰白微暖钢门",(.568,.602,.556),.61,.11),
          material("浅灰旧门",(.515,.549,.501),.68,.10))
    glasses=[material("青灰片状玻璃 "+str(i),c,.315,.12) for i,c in enumerate(
        ((.123,.193,.198),(.173,.253,.262),(.108,.148,.150),(.212,.304,.314),(.144,.206,.213)))]
    case=material("浅灰带污机壳",(.522,.538,.488),.66)
    grille=material("金属风栅",(.414,.444,.420),.53,.29)
    pipe=material("旧灰雨落管",(.585,.621,.600),.60,.12)
    oxidized=material("旧锈蚀管弯",(.224,.166,.104),.68,.17)
    seam=material("两段墙过渡灰瓷",(.471,.521,.528),.76)
    
    # Recessed openings have real sidewalls. The opaque backing hides only the
    # old schematic pane shapes visually, so the published legacy mesh/mask stays intact.
    m.box(BED,bed,WALL_START,WALL_END,FLOOR,ROOF-.011,.037,SUBSTRATE)
    holes=[rectangle(u,w,*GROUND_Z) for u,w,_ in GROUND]
    holes.extend(rectangle(u,w,sill,h) for (u,w,h),sill in zip(DOORS,DOOR_SILLS))
    holes.append(rectangle(*TALL_VENT))
    m.panel(SKIN,tile,(WALL_START,WALL_END,FLOOR,3.85),.050,TILE_D,holes)
    for i,(lo,hi) in enumerate(((3.85,6.56),(6.56,8.99),(8.99,11.84),(11.84,ROOF-.011))):
        holes=tuple(rectangle(u,w,*ROWS[i]) for u,w in BAYS) if i<3 else ()
        m.panel(SKIN,tile,(WALL_START,WALL_END,lo,hi),.050,TILE_D,holes)
    # Short return mates with the already-built south finish; no old south object is changed.
    m.box(EDGE,tile,-.141,WALL_START,FLOOR,ROOF-.011,.035,TILE_D)
    m.box(EDGE,tile,-.141,-.126,FLOOR,ROOF-.011,-.020,.035)
    m.box(EDGE,tile,WALL_END,L+.009,FLOOR,ROOF-.011,-.004,TILE_D)
    for z in BELTS:
        for lo,hi in BELT_RUNS:
            m.box(BELT,pale,lo,hi,z,z+.111,.170,.254)
            m.box(BELT_S,shadow,lo+.004,hi-.004,z-.027,z-.001,.174,.215)
        m.box(BELT,pale,-.251,-.233,z,z+.111,-.020,.170)
    m.box(PLINTH,basal,WALL_START,WALL_END,FLOOR,.048,.171,.204)
    m.box(JOINT,seam,24.946,25.139,FLOOR,14.97,.171,.199)
    m.box(JOINT,shadow,25.132,25.164,FLOOR,14.87,.175,.208)
    m.box(JOINT,pale,22.785,23.221,3.247,3.617,.170,.230)
    m.disc(JOINT,shadow,23.0,3.43,.092,.228,.242,n=16)

    def window(tag,u,w,lo,hi,idx,tall=False):
        a,b=u-w/2,u+w/2
        zcross=lo+(hi-lo)*.49
        zs=((lo+.052,zcross-.028),(zcross+.028,hi-.054)) if tall else ((lo+.052,hi-.054),)
        for j,(x,y) in enumerate(((a+.061,u-.028),(u+.028,b-.061))):
            for k,(z,h) in enumerate(zs):
                m.box(tag,glasses[(idx+j+k)%len(glasses)],x,y,z,h,.060,.074)
        for x,y in ((a,a+.062),(u-.028,u+.028),(b-.062,b)):
            m.box(FRAMES,aluminum,x,y,lo,hi,.066,.123)
        zframes=((lo,lo+.054),(hi-.055,hi)) + (((zcross-.027,zcross+.027),) if tall else ())
        for x,y in ((a+.062,u-.028),(u+.028,b-.062)):
            for z,h in zframes:
                m.box(FRAMES,aluminum,x,y,z,h,.071,.123)
        m.box(FRAMES,pale,a-.042,b+.042,lo-.058,lo-.004,.103,.211)

    def screen(u,w,lo,hi):
        a,b = u-w/2+.075, u+w/2-.075
        c,d = lo+.075, hi-.075
        for x in (a,b):
            m.tube(SCREEN,mesh,(x,c,.150),(x,d,.150),.018,8)
        for z in (c,d):
            m.tube(SCREEN,mesh,(a,z,.150),(b,z,.150),.018,8)
        span=b-a+d-c
        for sign in (-1,1):
            start=min(c-sign*a,c-sign*b)+.028
            for j in range(int(span/.138)+1):
                offset=start+j*.138
                p=[(x,sign*x+offset) for x in (a,b) if c-1e-7 <= sign*x+offset <= d+1e-7]
                p += [((z-offset)/sign,z) for z in (c,d) if a+1e-7 < (z-offset)/sign < b-1e-7]
                if len(p)==2 and (Vector(p[0])-Vector(p[1])).length > .025:
                    k=.151 if sign==1 else .161
                    m.tube(SCREEN,mesh,(*p[0],k),(*p[1],k),.007,6)

    def vent(u,w,lo,hi,count,center=True):
        a,b=u-w/2,u+w/2
        m.box(VENT_DARK,black,a,b,lo,hi,.051,.064)
        for c,d in [(a,a+.050),(b-.050,b)]+([(u-.024,u+.024)] if center else []):
            m.box(VENT,aluminum,c,d,lo,hi,.073,.155)
        pitch=(hi-lo-.054)/count
        for i in range(count):
            z=lo+.028+pitch*i
            m.box(VENT,vents,a+.051,b-.051,z,z+.45*pitch,.105,.168)
    
    for i,(u,w) in enumerate(BAYS):
        window(MID_GLASS,u,w,*ROWS[0],i+1)
        vent(u,w,*ROWS[1],7)
        window(TOP_GLASS,u,w,*ROWS[2],i+2)
    for i,(u,w,screened) in enumerate(GROUND):
        window(GROUND_GLASS,u,w,*GROUND_Z,i+1,True)
        if screened:
            screen(u,w,*GROUND_Z)
    vent(*TALL_VENT,18,False)

    for i,(u,w,h) in enumerate(DOORS):
        a,b=u-w/2,u+w/2
        sill=DOOR_SILLS[i]
        leaves=((a+.067,u-.016),(u+.016,b-.067)) if i==1 else ((a+.067,b-.067),)
        for x,y in ((a,a+.067),(b-.067,b)):
            m.box(DOOR_METAL,aluminum,x,y,sill,h,.063,.143)
        m.box(DOOR_METAL,aluminum,a+.067,b-.067,h-.063,h,.068,.143)
        for x,y in leaves:
            m.box(DOOR,door[i],x,y,sill+.008,h-.067,.060,.113)
            m.box(DOOR_METAL,aluminum,x+.009,y-.009,sill+.011,sill+.046,.111,.124)
        if i==1:
            m.box(DOOR_METAL,shadow,u-.016,u+.016,sill+.007,h-.067,.059,.108)
        for x in ((u-.104,u+.104) if i==1 else (b-.145,)):
            m.tube(DOOR_METAL,aluminum,(x,1.08,.132),(x,1.20,.132),.021,8)
        if i==0:
            m.box(DOOR_METAL,shadow,u-.306,u+.306,.198,.503,.111,.126)
            for j in range(7):
                z=.221+.037*j
                m.box(DOOR_METAL,aluminum,u-.296,u+.296,z,z+.009,.124,.141)
        m.sill(SILLS,basal,a-.061,b+.061,SILL_BACK_D,SILL_FRONTS[i],sill+.006,SILL_NOSE_Z,FLOOR)
    for u,w,z,d in CANOPIES:
        a,b=u-w/2,u+w/2
        m.box(CANOPY,pale,a,b,z,z+.134,.151,d)
        m.box(CANOPY,shadow,a+.028,b-.028,z-.050,z-.002,.164,d-.023)
        m.box(CANOPY,pale,a+.016,b-.017,z-.027,z+.131,d-.029,d)
    
    for i,(u,w) in enumerate(UNITS):
        a,b=u-w/2,u+w/2
        z=10.93+(.00,.035,-.04,.04,.006,-.021)[i]
        m.box(A_C,case,a,b,z,z+.486,.175,.483)
        m.box(A_C,pale,a-.068,b+.065,z-.075,z-.026,.163,.531)
        for x in (a+.062,b-.100):
            m.box(A_C,shadow,x,x+.038,z-.271,z-.074,.169,.365)
            m.tube(A_C,aluminum,(x+.017,z-.253,.184),(x+.017,z-.055,.420),.021,8)
        m.disc(A_C_FAN,shadow,u-.062,z+.244,.177,.481,.499,n=28)
        m.disc(A_C_FAN,grille,u-.062,z+.244,.045,.502,.527,n=20)
        for k in range(-4,5):
            dx=k*.036
            zz=(.170**2-dx**2)**.5
            m.box(A_C_FAN,grille,u-.062+dx-.006,u-.062+dx+.006,z+.244-zz,z+.244+zz,.497,.518)
        for k in range(5):
            zz=z+.105+k*.055
            m.box(A_C_FAN,grille,b-.130,b-.036,zz,zz+.012,.484,.504)
    for u,hi,r in PIPES:
        center=.183+r+.018
        m.tube(PIPE,pipe,(u,.119,center),(u,hi-.11,center),r,12)
        m.tube(PIPE,pipe,(u,hi-.11,center),(u+.12,hi,.181),r,12)
        for z in (.62,3.50,6.76,8.64,10.52,hi-.38):
            m.tube(PIPE,aluminum,(u-.143,z,.177),(u+.141,z,.177),.021,8)
            m.tube(PIPE,aluminum,(u,z-.025,center),(u,z+.026,center),r+.013,14)
    for u,z,h in ((24.32,3.87,9.04),(24.51,3.53,8.95),(31.07,7.83,9.72)):
        m.tube(PIPE,oxidized,(u,z,.235),(u,h-.40,.235),.027,10)
        m.tube(PIPE,oxidized,(u,h-.40,.235),(u+.112,h-.183,.268),.027,10)
        m.tube(PIPE,oxidized,(u+.112,h-.183,.268),(u+.112,h,.175),.027,10)
    m.install()
    bpy.context.view_layer.update()
    return {"editable_meshes":len(col.objects),"legacy_east_template_planes_kept":len(template)}
