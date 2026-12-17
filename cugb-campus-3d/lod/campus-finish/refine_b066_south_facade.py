"""B066 south service front, surveyed visually from opposite 058/b and 082/l faces."""
from collections import defaultdict
from math import cos, sin, tau

import bpy
from mathutils import Vector

CODE = "B066"
KEY = "w980542747"
SCOPE = "B066 · 校史馆巷南面 · 瓷砖、竖槽与后勤门"
MARK = "B066南面实景"
MASK = "B066 · 只遮原南墙示意窗"
A = Vector((142.998, 204.311, 0))
B = Vector((172.141, 204.840, 0))
T = (B - A).normalized()
N = Vector((T.y, -T.x, 0))
LENGTH = (B - A).length
BOTTOM, ROOF = -.027, 15.24
SKIN_DEPTH = .142
BAY_U = (13.78, 17.08, 20.42, 23.78)
BAYS = tuple((u - .91, u + .91, 4.72, 11.63) for u in BAY_U)
LOW_WINDOWS = ((14.22, .99, .88, 2.74), (16.36, 1.00, .88, 2.74))
WEST_U = 6.83
WEST_ROWS = (4.24, 6.43, 8.62, 10.81, 13.00)
WEST_DOOR = (5.87, 2.34, .038, 2.23)
EAST_DOOR = (22.28, 1.51, .038, 2.23)
UPPER_SILL = 5.04
UPPER_HEAD = 6.22
VENT_BOTTOM = 8.54
VENT_TOP = 9.20
BELTS = (3.91, 6.35, 8.83, 11.94)
SKIN = "贴瓷空心面板"
RECESSES = "四道实墙竖槽背板"
BELT = "水平压带"
JAMB = "竖槽窄边和窗楣"
RIB = "低层青灰护边"
WEST_GLASS = "西叠窗玻璃"
BAY_GLASS = "竖槽下窗玻璃"
GROUND_GLASS = "首层双列高窗玻璃"
FRAMES = "窗框、分格与窗台"
VENT = "四处通风百叶"
VENT_SHADOW = "百叶后暗槽"
DOOR_W = "西扇玻璃门"
DOOR_E = "东端闭合钢门"
DOOR_FRAMES = "门框与拉手"
CANOPY_W = "西门雨篷与踏面"
CANOPY_E = "东门雨篷与踏面"
UNITS = "见光空调机体和壁托"
GRILLES = "外机格栅与叶盘"
PIPES = "落水细管和固定脚"
VISIBLE = frozenset((SKIN, RECESSES, BELT, JAMB, RIB, WEST_GLASS,
                     BAY_GLASS, GROUND_GLASS, FRAMES, VENT, VENT_SHADOW,
                     DOOR_W, DOOR_E, DOOR_FRAMES, CANOPY_W, CANOPY_E,
                     UNITS, GRILLES, PIPES))


def point(u, z, d=0):
    return A + u*T + d*N + Vector((0, 0, z))


def old_south(world):
    p = world - A
    return .001 < p.dot(T) < LENGTH-.001 and -.160 < p.dot(N) < .160


def target(scene):
    root, = [o for o in scene.objects if o.get("档案编号") == CODE]
    assert root.get("地图ID") == KEY and root.type == "MESH"
    old, = [c for c in root.children if "示意门窗" in c.name]
    hull = [root.matrix_world@q.co for q in root.data.vertices]
    assert len(hull) == 8 and abs(min(p.z for p in hull)-BOTTOM) < .0002
    assert abs(max(p.z for p in hull)-ROOF) < .0002
    for p in (A, B):
        assert min((Vector((q.x, q.y, 0))-p).length for q in hull) < .002
    return root, old


def _mask_old_windows(old):
    """Delete just the evaluated south template faces. Raw legacy mesh stays editable."""
    g = bpy.data.node_groups.new(MASK, 'GeometryNodeTree')
    g.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    nodes, links = g.nodes, g.links
    source = nodes.new('NodeGroupInput')
    sink = nodes.new('NodeGroupOutput')
    pos = nodes.new('GeometryNodeInputPosition')

    def world_component(axis):
        dot = nodes.new('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        links.new(pos.outputs[0], dot.inputs[0])
        dot.inputs[1].default_value = old.matrix_world.to_3x3().transposed()@axis
        add = nodes.new('ShaderNodeMath')
        add.operation = 'ADD'
        links.new(dot.outputs["Value"], add.inputs[0])
        add.inputs[1].default_value = (old.matrix_world.translation-A).dot(axis)
        return add.outputs[0]

    def between(value, lo, hi):
        def cmp(op, limit):
            node = nodes.new('ShaderNodeMath')
            node.operation = op
            links.new(value, node.inputs[0])
            node.inputs[1].default_value = limit
            return node.outputs[0]
        return both(cmp('GREATER_THAN', lo), cmp('LESS_THAN', hi))

    def both(a, b):
        node = nodes.new('FunctionNodeBooleanMath')
        node.operation = 'AND'
        links.new(a, node.inputs[0])
        links.new(b, node.inputs[1])
        return node.outputs[0]

    southern = both(between(world_component(T), .001, LENGTH-.001),
                    between(world_component(N), -.160, .160))
    delete = nodes.new('GeometryNodeDeleteGeometry')
    delete.domain = 'FACE'
    delete.mode = 'ALL'
    links.new(source.outputs[0], delete.inputs["Geometry"])
    links.new(southern, delete.inputs["Selection"])
    links.new(delete.outputs["Geometry"], sink.inputs[0])
    modifier = old.modifiers.new(MASK, 'NODES')
    modifier.node_group = g


def _material(name, color, rough=.62, metallic=0):
    mat = bpy.data.materials.new("B066 南 · "+name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    props = mat.node_tree.nodes['Principled BSDF'].inputs
    props['Base Color'].default_value = (*color, 1)
    props['Roughness'].default_value = rough
    props['Metallic'].default_value = metallic
    return mat


def _small_tile():
    m = _material("浅灰白小方瓷", (.59, .626, .640), .73)
    ns, ls = m.node_tree.nodes, m.node_tree.links
    geo = ns.new('ShaderNodeNewGeometry')
    dot = ns.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = T
    split = ns.new('ShaderNodeSeparateXYZ')
    co = ns.new('ShaderNodeCombineXYZ')
    grid = ns.new('ShaderNodeTexBrick')
    grid.offset = 0
    grid.squash = 1
    for k,v in {'Scale':1, 'Brick Width':.119, 'Row Height':.119, 'Mortar Size':.0028,
                'Mortar Smooth':.0012, 'Color1':(.608,.652,.667,1),
                'Color2':(.554,.599,.615,1),'Mortar':(.415,.451,.462,1)}.items():
        grid.inputs[k].default_value = v
    ls.new(geo.outputs["Position"], dot.inputs[0])
    ls.new(geo.outputs["Position"], split.inputs[0])
    ls.new(dot.outputs["Value"], co.inputs["X"])
    ls.new(split.outputs["Z"], co.inputs["Y"])
    ls.new(co.outputs[0], grid.inputs["Vector"])
    ls.new(grid.outputs["Color"], ns['Principled BSDF'].inputs['Base Color'])
    bump = ns.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .38
    bump.inputs['Distance'].default_value = .0028
    ls.new(grid.outputs["Fac"], bump.inputs['Height'])
    ls.new(bump.outputs[0], ns['Principled BSDF'].inputs['Normal'])
    return m


class Meshes:
    def __init__(self, root, col):
        self.root, self.col = root, col
        self.inverse = root.matrix_world.inverted()
        self.groups = defaultdict(lambda: ([], [], [], []))

    def part(self, tag, mat, verts, fs):
        v, f, mats, mids = self.groups[tag]
        k = len(v)
        v.extend(self.inverse@point(u,z,d) for u,z,d in verts)
        f.extend(tuple(k+i for i in face) for face in fs)
        if mat not in mats:
            mats.append(mat)
        mids.extend([mats.index(mat)]*len(fs))

    def box(self, tag, mat, u0, u1, z0, z1, d0, d1):
        assert u0 < u1 and z0 < z1 and d0 < d1, (tag, u0,u1,z0,z1,d0,d1)
        p = [(x,y,d) for d in (d0,d1) for x,y in ((u0,z0),(u1,z0),(u1,z1),(u0,z1))]
        self.part(tag,mat,p,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

    def panel(self, tag, mat, bounds, d0, d1, holes=()):
        """Continuous fascia with closed jambs: grid interior faces are not duplicated."""
        u0,u1,z0,z1 = bounds
        xs = sorted({u0,u1,*[x for h in holes for x in h[:2]]})
        zs = sorted({z0,z1,*[z for h in holes for z in h[2:]]})
        assert xs[0] == u0 and xs[-1] == u1 and zs[0] == z0 and zs[-1] == z1
        verts, faces, idx, fill = [], [], {}, set()
        for i,(a,b) in enumerate(zip(xs,xs[1:])):
            for j,(c,d) in enumerate(zip(zs,zs[1:])):
                x,z = (a+b)/2,(c+d)/2
                if not any(h[0] < x < h[1] and h[2] < z < h[3] for h in holes):
                    fill.add((i,j))
        def v(i,j,k):
            if (i,j,k) not in idx:
                idx[i,j,k] = len(verts)
                verts.append((xs[i],zs[j],(d0,d1)[k]))
            return idx[i,j,k]
        for i,j in sorted(fill):
            loops = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            low = [v(*q,0) for q in loops]
            high = [v(*q,1) for q in loops]
            faces.extend((tuple(reversed(low)),tuple(high)))
            for p,off in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
                if (i+off[0],j+off[1]) not in fill:
                    q = (p+1)%4
                    faces.append((low[p],low[q],high[q],high[p]))
        self.part(tag,mat,verts,faces)

    def disc(self, tag, mat, u,z,r,d0,d1, n=20):
        p = [(u+r*cos(tau*i/n),z+r*sin(tau*i/n),d) for d in (d0,d1) for i in range(n)]
        f = [tuple(reversed(range(n))), tuple(range(n,2*n))]
        f.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.part(tag,mat,p,f)

    def install(self):
        assert set(self.groups) == VISIBLE
        for tag,(vs,fs,mats,mids) in self.groups.items():
            name = "B066 南 · "+tag
            assert name not in bpy.data.objects
            data = bpy.data.meshes.new(name)
            data.from_pydata(vs, [], fs);data.update()
            for m in mats:
                data.materials.append(m)
            for p,i in zip(data.polygons,mids):
                p.material_index=i
            obj=bpy.data.objects.new(name,data)
            self.col.objects.link(obj)
            obj.parent=self.root
            obj[MARK]=tag


def apply_b066_south_facade(scene, parent=None):
    root, old = target(scene)
    assert old.modifiers.get(MASK) is None and SCOPE not in bpy.data.collections
    bpy.context.view_layer.update()
    if parent is None:
        prior = bpy.data.collections["B066 · 西南角短玻璃及檐口返折"]
        parent, = [c for c in (scene.collection,*bpy.data.collections) if c.children.get(prior.name)]
    col=bpy.data.collections.new(SCOPE);parent.children.link(col)
    col["原照"] = "校方 058/6664860 b 面与 082/6664836 l 面；共用两端和四竖槽定位"
    col["复原范围"] = "校史馆巷南面；保留西南玻璃短返折、原高度与屋面。无内场和活动物件。"
    col["尺寸"] = "建模估设，按原足迹和对照画面，不是测绘"
    col["遮蔽的原示意窗面"] = sum(old_south(old.matrix_world@p.center) for p in old.data.polygons)
    assert 0 < col["遮蔽的原示意窗面"] < len(old.data.polygons)
    _mask_old_windows(old)

    m = Meshes(root,col)
    tile = _small_tile()
    pale = _material("冷白边与小挑檐",(.64,.668,.665),.63)
    grey = _material("灰绿窄铝型材",(.50,.533,.516),.41,.26)
    under = _material("背阴细缝",(.245,.300,.313),.76)
    dark = _material("深百叶背槽",(.063,.085,.091),.84)
    glass = [_material("青灰外窗"+str(i),value,.295,.12) for i,value in enumerate(
        ((.125,.190,.207),(.194,.257,.268),(.147,.213,.216),(.105,.149,.155)))]
    paint = _material("灰白检修门",(.53,.55,.505),.63)
    door_glass = _material("灰绿入户玻璃",(.110,.169,.165),.33,.17)
    stone = _material("浅灰砂浆步石",(.410,.432,.431),.79)
    ac_case = _material("温灰机壳",(.521,.535,.511),.65)
    grille = _material("浅灰罩网",(.355,.386,.364),.59,.21)
    pipe = _material("旧灰管与卡箍",(.444,.454,.425),.65,.12)

    def rect(spec, pad=0):
        u,w,z,h=spec
        return (u-w/2-pad,u+w/2+pad,z-pad,h+pad)

    wall_holes = [*BAYS,*[rect(x,.018) for x in (*LOW_WINDOWS,WEST_DOOR,EAST_DOOR)],
                  *[rect((WEST_U,1.14,z,z+1.06),.019) for z in WEST_ROWS]]
    m.panel(SKIN,tile,(.025,LENGTH-.017,3.867,ROOF-.016),-.009,SKIN_DEPTH,
            [r for r in wall_holes if r[2]>3.867])
    m.panel(SKIN,tile,(3.169,LENGTH-.017,BOTTOM,3.867),-.009,SKIN_DEPTH,
            [r for r in wall_holes if r[3]<3.867])
    m.box(RIB,pale,.029,3.19,3.838,3.875,-.007,.175)

    def split_box(tag,mat,u0,u1,z0,z1,d0,d1,holes):
        last=u0
        for a,b in sorted(holes):
            if last<a:
                m.box(tag,mat,last,a,z0,z1,d0,d1)
            last=max(last,b)
        if last<u1:
            m.box(tag,mat,last,u1,z0,z1,d0,d1)

    for j,z in enumerate(BELTS):
        spans=[(a,b) for a,b,_,_ in BAYS] if j in (1,2) else []
        spans += [(WEST_U-.602,WEST_U+.602) for vz in WEST_ROWS
                  if vz < z+.112 and vz+1.06 > z-.033]
        split_box(BELT,pale,.026,LENGTH-.018,z,z+.112,.124,.254,spans)
        split_box(BELT,under,.026,LENGTH-.018,z-.033,z+.004,.137,.199,spans)
    split_box(BELT,pale,.029,LENGTH-.019,13.86,13.987,.128,.233,[(WEST_U-.602,WEST_U+.602)])

    def window(tag,u,width,z,hi,front,idx,transom=False):
        a,b=u-width*.5,u+width*.5
        m.box(tag,glass[idx % len(glass)],a+.050,u-.020,z+.057,hi-.048,front-.022,front)
        m.box(tag,glass[(idx+1)%len(glass)],u+.020,b-.049,z+.057,hi-.048,front-.022,front)
        for x,y in ((a,a+.056),(u-.019,u+.019),(b-.056,b)):
            m.box(FRAMES,grey,x,y,z,hi,front-.020,front+.028)
        for x,y in ((z,z+.065),(hi-.053,hi)):
            m.box(FRAMES,grey,a,b,x,y,front-.022,front+.030)
        if transom:
            zz=z+(hi-z)*.51
            m.box(FRAMES,grey,a,b,zz-.025,zz+.025,front-.021,front+.029)
        m.box(JAMB,pale,a-.063,b+.063,z-.066,z-.005,front-.042,front+.078)

    for j,z in enumerate(WEST_ROWS):
        window(WEST_GLASS,WEST_U,1.14,z,z+1.06,.061,j)
    for j,(u,w,z,h) in enumerate(LOW_WINDOWS):
        window(GROUND_GLASS,u,w,z,h,.060,j+2,True)

    for j,(a,b,z0,z1) in enumerate(BAYS):
        u = BAY_U[j]
        holes = ((u-.62,u+.62,UPPER_SILL,UPPER_HEAD),
                 (u-.64,u+.64,VENT_BOTTOM,VENT_TOP))
        m.panel(RECESSES,tile,(a+.008,b-.008,z0+.009,z1-.009),-.003,.037,holes)
        m.box(JAMB,pale,a+.003,a+.102,z0,z1,.036,.183)
        m.box(JAMB,pale,b-.104,b-.003,z0,z1,.036,.183)
        m.box(JAMB,pale,a,b,z1-.106,z1+.016,.039,.203)
        m.box(JAMB,under,a+.105,b-.105,z1-.148,z1-.105,.033,.102)
        window(BAY_GLASS,u,1.24,UPPER_SILL,UPPER_HEAD,.039,j)
        m.box(VENT_SHADOW,dark,u-.639,u+.639,VENT_BOTTOM+.004,VENT_TOP-.004,.003,.019)
        for x,y in ((u-.648,u-.597),(u-.025,u+.025),(u+.597,u+.648)):
            m.box(VENT,grey,x,y,VENT_BOTTOM,VENT_TOP,.054,.114)
        for k in range(5):
            z = VENT_BOTTOM+.043+.117*k
            m.box(VENT,pale,u-.645,u+.645,z,z+.049,.052,.127)

    # The western service opening is glazed; the independent east pair is opaque.
    for (u,w,z,h),g,canopy in ((WEST_DOOR,DOOR_W,CANOPY_W),(EAST_DOOR,DOOR_E,CANOPY_E)):
        a,b=u-w*.5,u+w*.5
        iswest=g==DOOR_W
        for x,y in ((a,a+.062),(u-.021,u+.021),(b-.062,b)):
            m.box(DOOR_FRAMES,grey,x,y,z,h,.038,.110)
        for lo,hi in ((z,z+.06),(h-.052,h)):
            m.box(DOOR_FRAMES,grey,a,b,lo,hi,.038,.111)
        if iswest:
            for lo,hi in ((a+.067,u-.025),(u+.025,b-.067)):
                m.box(g,door_glass,lo,hi,z+.065,h-.058,.023,.064)
            m.box(DOOR_FRAMES,grey,a,b,1.740,1.798,.046,.105)
            for x in (u-.514,u+.568):
                m.box(DOOR_FRAMES,grey,x-.016,x+.016,z,h,.044,.099)
        else:
            for lo,hi in ((a+.068,u-.026),(u+.026,b-.068)):
                m.box(g,paint,lo,hi,z+.06,h-.057,.031,.092)
        for x in (u-.082,u+.075):
            m.box(DOOR_FRAMES,grey,x-.019,x+.019,.94,1.15,.102,.151)
        extension=.70 if iswest else .58
        m.box(canopy,pale,a-.20,b+.20,2.37,2.51,.102,extension)
        m.box(canopy,stone,a-.12,b+.12,BOTTOM,.036,.0,.405 if iswest else .24)
        m.box(canopy,under,a+.016,b-.016,2.347,2.373,.127,extension-.018)
        if iswest:
            for x in (a-.11,b+.08):
                m.box(canopy,grey,x,x+.035,.034,2.378,.590,.627)
        else:
            # The tiled cantilever has a short upright rail, not an enclosing vestibule.
            for k in range(13):
                x=a-.126+(w+.24)*k/12
                m.box(canopy,grey,x,x+.017,2.502,2.649,.505,.523)
            m.box(canopy,grey,a-.126,b+.143,2.627,2.650,.503,.525)

    for index,(u,z,w) in enumerate(((4.58,2.61,.68),(6.05,7.38,.73),
                                    (7.54,7.77,.72),(6.67,10.16,.70),(7.23,12.87,.70))):
        a,b=u-w/2,u+w/2
        m.box(UNITS,ac_case,a,b,z,z+.484,.204,.496)
        m.box(UNITS,pale,a-.067,b+.074,z-.092,z-.041,.145,.574)
        for x in (a+.042,b-.087):
            m.box(UNITS,under,x,x+.041,z-.285,z-.040,.136,.337)
        m.disc(GRILLES,dark,u-.082,z+.243,.179,.495,.506)
        m.disc(GRILLES,grille,u-.082,z+.243,.042,.508,.528,n=16)
        for k in range(-4,5):
            dx=k*.037
            rr=(.172*.172-dx*dx)**.5
            m.box(GRILLES,grille,u-.082+dx-.006,u-.082+dx+.006,z+.243-rr,z+.243+rr,.507,.518)
        for k in range(5):
            zz=z+.09+.059*k
            m.box(GRILLES,grille,b-.14,b-.052,zz,zz+.016,.496,.511)
    for u,lo,hi in ((7.14,2.42,3.83),(9.98,8.89,13.67),(25.31,.025,3.07)):
        m.box(PIPES,pipe,u-.034,u+.034,lo,hi,.156,.228)
        for z in (lo+.14,(lo+hi)/2,hi-.12):
            m.box(PIPES,grille,u-.070,u+.070,z-.027,z+.027,.138,.244)
    m.install()
    bpy.context.view_layer.update()
    return {"editable_meshes": len(col.objects), "replaced_south_template_faces": col["遮蔽的原示意窗面"]}
