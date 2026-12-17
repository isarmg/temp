"""B028: evidence-backed windows on the road-facing north face and east return."""
from collections import defaultdict
from math import cos, pi, sin
import bpy
from mathutils import Vector

COL = "B028 · 学16楼 | 摇篮路北立面"
VIEWS = {
    "dorm16-road-north": ("学16楼 · 摇篮路北面", (83.7,123.8,3.0), (102.0,105.8,8.3), 29),
    "dorm16-road-turn": ("学16楼 · 道路东北角", (137.3,126.8,11.1), (110.1,102.5,9.1), 31),
}
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/"
# All dimensions are relative to the retained six-storey mass and traced by sight.
# s along each face; d is positive outside the mass.
BANDS = {
    "北面": (.17, 12.80, .292, 9),
    "东侧转角": (.10, 17.60, .376, 12),
    "西端回片": (.145, 1.25, .292, 1),
}
SHAFT = (13.84, 15.10)
ROW_Z = tuple(1.035 + 3.045*i for i in range(6))
SASH = 1.750
MATS = {
    "wall": "学16 · 暖玫红砖墙",
    "skirt": "学16 · 玫红窗裙",
    "base": "学16 · 深棕石脚",
    "frame": "学16 · 浅灰白铝窗框",
    "glass": "学16 · 青灰窗玻璃",
    "glass_light": "学16 · 薄雾青灰窗玻璃",
    "compressor": "学16 · 暖白空调罩",
}
CUBE = ((3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7))

class Face:
    def __init__(self, a, b, side, z):
        self.a = a
        self.u = (b-a).normalized()
        self.length = (b-a).length
        self.out = Vector((-self.u.y, self.u.x, 0)) * side
        self.z = z
        self.flipped = self.u.cross(self.out).z < 0

    def point(self, s, d, z):
        return self.a + s*self.u + d*self.out + Vector((0,0,z+self.z))

    def box(self, batch, label, mat, s0, s1, d0, d1, z0, z1):
        if not (s0 < s1 and d0 < d1 and z0 < z1):
            raise ValueError((label,s0,s1,d0,d1,z0,z1))
        corners = ((s0,d0),(s1,d0),(s1,d1),(s0,d1))
        pts = [self.point(s,d,z) for z in (z0,z1) for s,d in corners]
        batch.add(label,mat,pts,[tuple(reversed(f)) if self.flipped else f for f in CUBE])

    def face_disc(self, batch, label, mat, s, d, z, radius):
        loop = [self.point(s+radius*cos(2*pi*i/16),d,z+radius*sin(2*pi*i/16))
                for i in range(16)]
        batch.add(label,mat,loop,[tuple(range(16)) if self.flipped else tuple(reversed(range(16)))])

class Batch:
    def __init__(self, col, root, materials):
        self.col, self.root, self.mat = col, root, materials
        self.groups = defaultdict(lambda: ([],[]))

    def add(self, name, mat, points, faces):
        v, f = self.groups[(name,mat)]
        at = len(v)
        v.extend(points)
        f.extend(tuple(at+i for i in p) for p in faces)

    def finish(self):
        inv = self.root.matrix_world.inverted()
        for (name,mat), (v,f) in sorted(self.groups.items()):
            full = "B028 北立面 · "+name
            origin = sum(v, Vector((0,0,0)))/len(v)
            geom = bpy.data.meshes.new(full)
            geom.from_pydata([tuple(p-origin) for p in v],[],f)
            geom.update()
            ob = bpy.data.objects.new(full,geom)
            self.col.objects.link(ob)
            ob.parent = self.root
            ob.matrix_parent_inverse = inv
            ob.location = origin
            geom.materials.append(self.mat[mat])

def frame(scene):
    roots = [o for o in scene.objects if o.get("档案编号")=="B028" and o.get("地图ID")=="w361378723"]
    if len(roots)!=1 or abs(roots[0].get("高度 m",0)-18.91) > .15:
        raise ValueError("B028 requires the verified six-storey main assembly")
    root = roots[0]
    vs = [root.matrix_world @ v.co for v in root.data.vertices]
    floor = min(p.z for p in vs)
    points = [Vector((v.x,v.y,0)) for v in vs if abs(v.z-floor)<.005]
    def corner(x,y):
        anchor = Vector((x,y,0))
        point = min(points, key=lambda q:(q-anchor).length)
        if (point-anchor).length > .55:
            raise ValueError("B028 road-facing footprint changed")
        return point
    nw, ne = corner(89.516,105.829), corner(114.745,105.754)
    se, west = corner(115.890,43.376), corner(89.581,84.528)
    z = floor-.04
    return root, {
        "北面": Face(nw, ne, 1, z),
        "东侧转角": Face(ne, se, 1, z),
        "西端回片": Face(nw, west, -1, z),
    }

def slots(face, batch, prefix, lo, hi, d, bottom, count, row, grate=False):
    B = face.box
    top, transom = bottom+SASH, bottom+1.21
    B(batch,prefix+" · 暗槽","base",lo,hi,d-.049,d-.026,bottom,top)
    for k in range(count):
        a=lo+(hi-lo)*k/count
        b=lo+(hi-lo)*(k+1)/count
        tint = "glass_light" if (row*5+k*7)%9 in (0,1,4) else "glass"
        B(batch,prefix+" · 上亮窗",tint,a+.034,b-.034,d-.026,d-.013,transom+.016,top-.032)
        B(batch,prefix+" · 玻璃扇",tint,a+.034,b-.034,d-.026,d-.013,bottom+.037,transom-.016)
        B(batch,prefix+" · 细竖框","frame",a-.030,a+.028,d-.026,d+.017,bottom,top)
        if grate:
            for j in range(1,7):
                at=a+(b-a)*j/7
                B(batch,prefix+" · 首层防护栏","frame",at-.010,at+.010,d+.028,d+.047,bottom+.07,transom-.04)
    B(batch,prefix+" · 细竖框","frame",hi-.028,hi+.027,d-.026,d+.017,bottom,top)
    for z,half in ((bottom+.016,.019),(transom,.018),(top-.019,.020)):
        B(batch,prefix+" · 白铝横框","frame",lo,hi,d-.023,d+.016,z-half,z+half)
    if grate:
        B(batch,prefix+" · 首层防护栏","frame",lo,hi,d+.023,d+.050,bottom+.54,bottom+.575)

def equipment(face, batch, name, s, d, z):
    B = face.box
    B(batch,name+" · 可见外机","compressor",s-.315,s+.315,d-.08,d+.245,z-.215,z+.215)
    face.face_disc(batch,name+" · 外机通风面","base",s-.030,d+.246,z,.151)
    for dy, width in ((-.090,.115),(-.050,.142),(0,.150),(.050,.142),(.090,.115)):
        B(batch,name+" · 外机通风面","compressor",s-.030-width,s-.030+width,d+.248,d+.259,z+dy-.009,z+dy+.009)

def band(face, batch, name, span):
    lo, hi, d, n = span
    B = face.box
    B(batch,name+" · 石基脚","base",lo,hi,-.022,d+.045,.028,.61)
    for row,z in enumerate(ROW_Z):
        # Projected red aprons and side reveals hold the window band against the original mass.
        B(batch,name+" · 玫红窗裙","skirt",lo,hi,-.012,d+.023,z-.695,z-.025)
        B(batch,name+" · 窗底短沿","wall",lo-.035,hi+.035,-.015,d+.058,z-.038,z+.035)
        for x in (lo,hi):
            B(batch,name+" · 红砖侧返","wall",x-.039,x+.040,-.018,d+.012,z,z+SASH)
        slots(face,batch,name,lo,hi,d,z,n,row,not row)
        loc=(3.8,4.49,9.1,9.79) if name=="北面" else (3.0,6.8,10.6,11.3)
        for s in (loc if row and name!="西端回片" else ()):
            equipment(face,batch,name,s,d+.035,z-.278)
    B(batch,name+" · 上檐收边","skirt",lo,hi,-.012,d+.078,18.713,18.897)

def apply_dorm16_north(scene):
    root, faces = frame(scene)
    existing = bpy.data.collections.get(COL)
    if existing:
        if len(existing.objects) > 20 and all(o.parent==root for o in existing.objects):
            return existing
        raise ValueError("B028 north detail is partly present; not overwriting author edits")
    mats = {key:bpy.data.materials.get(name) for key,name in MATS.items()}
    if not all(mats.values()):
        raise ValueError("B028 prior façade materials are missing")
    col = bpy.data.collections.new(COL)
    root.users_collection[0].children.link(col)
    col["主证据"] = PANO+"；119/6664799/f（由西看北面），085/6664833/l（由东看北面与东侧），086/6664832/l（路边旁证）"
    col["核对"] = "两幅全景基于摇篮路及同一北面轮廓近似校直：约半墙长连续封窗、一列窄窗、仍有整段素红墙。东侧只补拍到的近端。"
    col["精度"] = "沿用原六层标高和同色材料；宽度、窗格、外机间距为实景比例估形，地面遮挡处不立门或台阶。"
    batch=Batch(col,root,mats)
    for name,span in BANDS.items():
        band(faces[name],batch,name,span)
    # The visible projected west end turns through one narrow pane, not a disconnected ribbon.
    north=faces["北面"]
    for row,z in enumerate(ROW_Z):
        north.box(batch,"西北拼角 · 连续窗裙","skirt",-.290,.14,-.136,.314,z-.695,z-.024)
        north.box(batch,"西北拼角 · 转角玻璃","glass",-.281,.170,-.145,.281,z,z+SASH)
        north.box(batch,"西北拼角 · 铝合金转角柱","frame",-.296,-.252,.252,.310,z-.025,z+SASH)
        for h in (z+.018,z+1.208,z+SASH-.018):
            north.box(batch,"西北拼角 · 连续横框","frame",-.294,.14,-.137,.315,h-.018,h+.018)
    for row,z in enumerate(ROW_Z[1:],1):
        slots(north,batch,"北面窄窗",*SHAFT,.055,z+.21,2,row)
    batch.finish()
    return col
