"""External north brick face of B031, bounded by the existing hospital footprint."""
from __future__ import annotations

import bpy
from mathutils import Vector
from refine_health_center import KEY, geometry
from refine_teaching_1 import Front

SCOPE = "57b · 校医院 B031 · 北侧三排红砖窗"
BODY = "校医院 · 原砖翼体量和屋面"
ROOT_ID = "B031"
TAG = "校医院北翼 · "
CUT_SKIN, CUT_WINDOWS = TAG + "原墙浅退刀体", TAG + "窗龛刀体"
SKIN_MOD, WINDOW_MOD = TAG + "浅退可逆", TAG + "窗龛可逆"
START, END = 5.04, 43.57
SKIN_Z0, SKIN_Z1 = .395, 8.452
PANEL_D, POCKET_D = -.238, -.524
# u increases westward along the north edge. Fitted to the existing east
# curtain return and old brick eaves from the actual school panorama.
AXES = (
    (7.24,1.29),(9.97,1.34),(12.79,1.37),(15.56,1.38),
    (18.39,1.42),(21.29,1.48),(24.05,1.38),(26.92,1.39),
    (29.79,1.43),(32.65,1.52),(35.52,1.42),(38.49,1.39),(41.46,1.36),
)
ROWS = ((.54,1.95),(3.06,4.55),(5.79,7.32))
# A branch hides top openings at these positions. Don't stamp the lower pattern over them.
OMIT = {(2, 5), (2, 12)}
PIERS = ((5.24,.42),(10.99,.32),(13.85,.32),(22.77,.31),
         (28.52,.32),(34.42,.42),(37.65,.43),(43.32,.39))
WIRE = {0:{1,2,3,4,5,6,8,9,11,12}, 1:{1,2,4,5,7,8,9,10,11}, 2:set()}
AC = {
    1:(6.13,6.80,7.43,9.81,10.45,12.18,12.95,14.47,18.03,18.74,
       21.78,23.62,29.92,30.64,33.26,35.35,36.05,38.52,41.44,42.08),
    2:(6.37,12.84,17.67,23.72,27.63,33.36,36.24,38.21),
}
EVIDENCE_BASE = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
EVIDENCE = tuple(EVIDENCE_BASE + f"69255117/imgs/mobile_{side}.jpg" for side in "frbl")
OFFICIAL = "https://bm.cugb.edu.cn/xyynew/upload/resources/image/2021/10/11/172666.jpg"


def root_of(scene):
    root, = [o for o in scene.objects if o.get("地图ID") == KEY and o.get("档案编号") == ROOT_ID]
    if not root.get("东区单栋例外"):
        raise RuntimeError("Unexpected B031 archive shape")
    return root


def local(f, p):
    a = p - f.a
    return a.dot(f.v), a.dot(f.n), p.z


def frame(full):
    _, q, _, e = geometry(full)
    f = Front(q[3].xy, q[0].xy)
    w = q[3] - e.n * 4.95
    u, d, _ = local(f, w)
    if not (44.57 < f.w < 44.60 and abs(u-4.95) < .005 and abs(d) < .013):
        raise RuntimeError("B031 north brick/curtain return has moved")
    return f, q


def windows():
    for row, (z0, z1) in enumerate(ROWS):
        for i, (x, width) in enumerate(AXES):
            if (row, i) not in OMIT:
                # The contemporary image resolves the centerlines; dimensions
                # and minor sash proportions are visual fitting.
                dz = ((i % 4) - 1.5) * .017
                dx = (-.028, .014, 0.0)[row]
                yield row, i, x+dx-width/2, x+dx+width/2, z0+dz, z1+dz


def _mat(name, rgb, roughness, metal=0.0):
    ob = bpy.data.materials.new(TAG+name)
    ob.diffuse_color = (*rgb,1)
    ob.use_nodes=True
    no=ob.node_tree.nodes.get("Principled BSDF")
    no.inputs["Base Color"].default_value=ob.diffuse_color
    no.inputs["Roughness"].default_value=roughness
    no.inputs["Metallic"].default_value=metal
    return ob


def _brick():
    b=_mat("北向细缝旧烧结砖",(.30,.106,.079),.79)
    nt=b.node_tree
    n=nt.nodes.new("ShaderNodeTexCoord")
    q=nt.nodes.new("ShaderNodeTexBrick")
    q.inputs["Scale"].default_value=1.0
    q.inputs["Color1"].default_value=(.27,.090,.066,1)
    q.inputs["Color2"].default_value=(.36,.137,.105,1)
    q.inputs["Mortar"].default_value=(.181,.125,.105,1)
    q.inputs["Mortar Size"].default_value=.0032
    q.inputs["Mortar Smooth"].default_value=.0016
    q.inputs["Brick Width"].default_value=.238
    q.inputs["Row Height"].default_value=.067
    nt.links.new(n.outputs["UV"],q.inputs["Vector"])
    p=nt.nodes.get("Principled BSDF")
    nt.links.new(q.outputs["Color"],p.inputs["Base Color"])
    bump=nt.nodes.new("ShaderNodeBump")
    bump.invert=True
    bump.inputs["Strength"].default_value=.34
    bump.inputs["Distance"].default_value=.0038
    nt.links.new(q.outputs["Fac"],bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"],p.inputs["Normal"])
    return b


class Meshes:
    def __init__(self, col, root, f):
        self.col,self.root,self.f=col,root,f
        self.batches={}

    def shape(self, name, mat, vert, faces):
        vs, uv, fs, m = self.batches.setdefault(name, ([],[],[],mat))
        assert m == mat
        n=len(vs)
        vs.extend(self.f.p(u,d,z) for u,d,z in vert)
        uv.extend((u,z) for u,_,z in vert)
        fs.extend(tuple(n+i for i in face) for face in faces)

    def box(self,name,mat,a,b,c,d,z,h):
        assert (a < b and c < d and z < h)
        # The (u, outward, z) frame is left-handed.
        v=[(u,y,q) for q in (z,h) for u,y in ((a,c),(a,d),(b,d),(b,c))]
        fs=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
        self.shape(name,mat,v,fs)

    def line(self,name,mat,a,b,rad,sides=6):
        # 3D rod in the local facade frame; all coordinates remain on/in the footprint.
        from math import cos,pi,sin
        A,B=(Vector(q) for q in (a,b))
        tangent=(B-A).normalized()
        n=tangent.cross(Vector((0,1,0)))
        if n.length < .01:
            n=tangent.cross(Vector((0,0,1)))
        n.normalize()
        m=n.cross(tangent)
        verts=[tuple(o+rad*(cos(i*2*pi/sides)*n+sin(i*2*pi/sides)*m))
               for o in (A,B) for i in range(sides)]
        faces=[tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))]
        faces.extend((i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides))
        self.shape(name,mat,verts,faces)

    def flush(self):
        result={}
        for name,(vs,uv,fs,mat) in self.batches.items():
            mesh=bpy.data.meshes.new(name)
            mesh.from_pydata(vs,[],fs)
            mesh.update()
            ob=bpy.data.objects.new(name,mesh)
            self.col.objects.link(ob)
            if mat:
                mesh.materials.append(mat)
                if name == TAG+"分缝砖墙":
                    layer=mesh.uv_layers.new(name="北墙砖线 · 米制")
                    for loop in mesh.loops:
                        layer.data[loop.index].uv=uv[loop.vertex_index]
            ob.parent=self.root
            ob.matrix_parent_inverse=self.root.matrix_world.inverted()
            ob["建筑档案编号"]=ROOT_ID
            result[name]=ob
        return result


def veneer(g,m):
    zs=sorted({SKIN_Z0,SKIN_Z1,*[z for r in windows() for z in r[-2:]]})
    all_w=list(windows())
    for z0,z1 in zip(zs,zs[1:]):
        z=(z0+z1)/2
        xs=sorted((a,b) for _,_,a,b,l,h in all_w if l<z<h)
        x=START
        for a,b in xs:
            g.box(TAG+"分缝砖墙",m,x,a,PANEL_D-.006,-.224,z0,z1)
            x=b
        if x<END:
            g.box(TAG+"分缝砖墙",m,x,END,PANEL_D-.006,-.224,z0,z1)


def _wire(g,m,a,b,z,h):
    pitch=.173
    for k in range(-round((b-a)/pitch)-2, round((h-z+b-a)/pitch)+2):
        o=k*pitch+z
        for sign in (-1,1):
            u=[max(a,min(b,a+(t-o)/sign)) for t in (z,h)]
            x0,x1=sorted(u)
            if x1-x0>.040:
                g.line(TAG+"低反光菱网",m,(x0,-.211,o+sign*(x0-a)),
                       (x1,-.211,o+sign*(x1-a)),.0065,4)


def window_models(g,m):
    for row,i,a,b,z,h in windows():
        x=(a+b)/2
        cap=(.32,.33,.29)[row]
        for u0,u1 in ((a,a+.047),(b-.047,b)):
            g.box(TAG+"石面浅窗龛收口",m["plaster"],u0,u1,-.468,-.221,z-.002,h+.002)
        for za,zb in ((z,z+.045),(h-.043,h)):
            g.box(TAG+"石面浅窗龛收口",m["plaster"],a,b,-.468,-.221,za,zb)
        g.box(TAG+"窗后深色衬底",m["shield"],a+.047,b-.047,-.510,-.487,z+.046,h-.047)
        g.box(TAG+"窗后灰青玻璃",m["glass"],a+.049,b-.049,-.394,-.369,z+.049,h-.050)
        for u in (a+.068,x,b-.068):
            g.box(TAG+"细灰白活窗铝框",m["sash"],u-.022,u+.022,-.387,-.337,z+.044,h-.044)
        for v in (z+.064,h-cap,h-.063):
            g.box(TAG+"细灰白活窗铝框",m["sash"],a+.051,b-.051,-.387,-.337,v-.022,v+.022)
        if row==1 and i in (0,2,3,5,7,8,9,10,11,12):
            g.box(TAG+"中排薄遮雨眉板",m["stone"],a-.057,b+.041,-.258,-.112,h+.058,h+.113)
        g.box(TAG+"窗脚旧灰石窗台",m["stone"],a-.063,b+.067,-.299,-.166,z-.079,z-.023)
        if i in WIRE[row]:
            _wire(g,m["wire"],a+.062,b-.062,z+.064,h-.062)


def bands_and_machines(g,m):
    for z in (2.268,4.952):
        g.box(TAG+"灰白层间石带",m["stone"],START,END,-.264,-.031,z-.092,z+.130)
        g.box(TAG+"石带底窄阴槽",m["shield"],START,END,-.255,-.068,z-.128,z-.092)
    g.box(TAG+"浅灰连续檐底",m["stone"],START,END,-.300,-.025,8.260,8.432)
    g.box(TAG+"灰绿旧檐薄收边",m["gutter"],START,END,-.146,-.011,8.437,8.503)
    for u,w in PIERS:
        a,b=u-w/2,u+w/2
        g.box(TAG+"照片定位的灰色壁柱",m["stone"],a,b,-.272,-.016,.387,8.359)
        g.box(TAG+"宽壁柱窄灰脚",m["stone"],a+.020,b-.020,-.251,-.010,.387,.510)
    for row,xs in AC.items():
        for i,x in enumerate(xs):
            z={1:2.750,2:5.337}[row]+(.028,-.006,.014)[i%3]
            w=.60+(.035,0,-.040,.012)[i%4]
            lo,hi=x-w/2,x+w/2
            g.box(TAG+"淡米灰室外机",m["case"],lo,hi,-.282,-.020,z-.198,z+.198)
            for u in (lo+.080,hi-.085):
                g.box(TAG+"贴墙机托",m["frame"],u-.022,u+.022,-.294,-.018,z-.243,z-.198)
            g.box(TAG+"外机风口深色底",m["frame"],lo+.059,lo+w*.665,-.027,-.017,z-.142,z+.138)
            for j in range(6):
                h=z-.115+j*.045
                g.box(TAG+"外机浅砂横格",m["case"],lo+.060,lo+w*.661,-.025,-.012,h-.005,h+.005)
    for x in (16.71,37.61):
        # Two visible existing rain leaders. Their small apron is already in the campus model.
        coords=((x,-.130,8.382),(x+.151,-.132,8.163),(x+.147,-.131,7.77),(x+.143,-.128,.473))
        for a,b in zip(coords,coords[1:]):
            g.line(TAG+"檐口浅色落水管",m["drain"],a,b,.034,8)


def apply_health_north(scene,parent,full):
    if bpy.data.collections.get(SCOPE):
        raise RuntimeError("B031 north segment already applied")
    scene.view_layers[0].update()
    f,_=frame(full)
    root=root_of(scene)
    old,=[o for o in root.children if o.name==BODY]
    if old.type!="MESH" or len(old.data.vertices)!=8 or len(old.data.polygons)!=6 or old.modifiers:
        raise RuntimeError("B031 brick core no longer matches the original stage")
    c=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(c)
    c["证据"] = "\n".join((*EVIDENCE,OFFICIAL))
    c["精度"] = "同一学18南门机位两向组成北面；校医院官照仅互证玻璃转角与材料，不计北面轴数。宽度及窗间距是原轮廓内的视觉拟配。"
    c["范围"] = "只做现体量北边照片可见窗/砖柱；树后两上窗与西尾居原状。保留旧门牌、东幕墙、南翼、学18、地坪，不建室内。"
    m = {
        "brick":_brick(),
        "stone":bpy.data.materials["校医院 · 旧翼浅石窗带"],
        "frame":bpy.data.materials["校医院 · 暖灰色幕墙梃"],
        "shield":_mat("北窗高反差衬底",(.052,.061,.053),.83),
        "glass":_mat("北窗灰蓝绿旧玻璃",(.102,.175,.182),.255,.16),
        "sash":_mat("北向细灰暖铝框",(.44,.460,.421),.46,.33),
        "plaster":_mat("北窗暗浅灰侧壁",(.259,.272,.245),.79),
        "wire":_mat("未上光的细钢丝",(.240,.248,.221),.69,.22),
        "case":_mat("旧外机浅米灰壳",(.438,.427,.383),.69,.12),
        "gutter":_mat("北檐灰绿回折",(.081,.132,.113),.71,.26),
        "drain":_mat("落水管旧米色",( .48,.446,.335),.79,.04),
    }
    n=m["glass"].node_tree.nodes.get("Principled BSDF")
    n.inputs["Coat Weight"].default_value=.43
    n.inputs["Coat Roughness"].default_value=.132
    n.inputs["Transmission Weight"].default_value=.11
    g=Meshes(c,root,f)
    g.box(CUT_SKIN,None,START,END,PANEL_D,.074,SKIN_Z0,SKIN_Z1)
    for _,_,a,b,z,h in windows():
        g.box(CUT_WINDOWS,None,a,b,POCKET_D,.074,z,h)
    veneer(g,m["brick"])
    window_models(g,m)
    bands_and_machines(g,m)
    parts=g.flush()
    for nm,mn in ((CUT_SKIN,SKIN_MOD),(CUT_WINDOWS,WINDOW_MOD)):
        blade=parts[nm]
        blade.display_type="WIRE"
        blade.hide_render=True
        blade.hide_set(True,view_layer=scene.view_layers[0])
        blade["作用"]="仅校医院北墙的可关闭浅退/窗龛；本对象不渲染"
        mod=old.modifiers.new(mn,"BOOLEAN")
        mod.object=blade
        mod.operation="DIFFERENCE"
        mod.solver="EXACT"
    c["已核窗数"]=sum(1 for w in windows())
    return c
