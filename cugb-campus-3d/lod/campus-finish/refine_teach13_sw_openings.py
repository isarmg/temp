"""B011 SW exterior only: two separately evidenced openings and three small west pairs.
No booleans, no texture photos, no additions above the original roof or edits to any prior object.
"""
import sys
from math import atan2, cos, sin, sqrt, tau
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_teaching13_west import west_edge
from refine_teaching_east import Edge

COL = "B011 · 综合教学楼 | 西南角圆口与小窗"
MARK = "B011西南角图证"
WEST, SOUTH = "西", "南"
Z_ROUND = 31.55
RADIUS, INNER = 1.042, .893
# Near the common SW corner. Center distances are measured along each face away from the corner.
W_CIRCLE_FROM_CORNER, S_CIRCLE_FROM_CORNER = 1.515, 1.605
W_SLOT_FROM_CORNER = .897
WEST_SLOTS = (22.74, 25.94, 29.14)
SOUTH_PRIOR_BANDS = (20.65, 23.86, 27.07)  # do not duplicate refine_teach13_south.
SOUTH_JOINTS = (30.28,)
WEST_JOINTS = (*SOUTH_PRIOR_BANDS, *SOUTH_JOINTS)
RAILS = (-.625, -.445, -.257, -.065)
STILES = (-.455, 0, .455)

TRACE = {
    WEST: "校方全景 002/b，西墙南端，圆口与其下三道双格；2017 校方账号近图可见栏杆。",
    SOUTH: "校方全景 012/u+b，同一个转角的独立南向圆口；其下横线接既有南窗区。",
}
LIMIT = "开口及缝型按图，尺寸是现有模型坐标估配；暗处仅外观示意，不挖原墙、不建室内，不改屋顶。"


def reference(scene,layers):
    row, = [b for b in layers["buildings"] if b["archive_code"] == "B011"]
    root, = [o for o in scene.objects if o.get("档案编号") == "B011"]
    assert root["地图ID"] == row["key"] == "w244249221" and root.type=="MESH"
    poly = row["polygon"][0]
    assert len(poly) == 4
    w, s = west_edge(row), Edge(poly[2], poly[1], -1)
    assert w.nx < -.99 and s.ny < -.99
    assert abs(w.nx*s.nx+w.ny*s.ny) < .01
    assert all(abs(x-y)<.00001 for x,y in zip(w.p(w.l,0,0),s.p(0,0,0)))
    assert Z_ROUND+RADIUS+.02 < row["height"]-.5
    assert w.l-W_CIRCLE_FROM_CORNER-RADIUS-.016 > 27.8
    assert S_CIRCLE_FROM_CORNER+RADIUS+.016 < 3.20
    return root, {WEST:(w,w.l-W_CIRCLE_FROM_CORNER), SOUTH:(s,S_CIRCLE_FROM_CORNER)}


def material(key, colour, rough, metallic=0.):
    label = "教13西南角 · "+key
    mat = bpy.data.materials.get(label)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(label)
    mat.diffuse_color = (*colour,1.)
    mat.use_nodes = True
    p = mat.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value = (*colour,1.)
    p["Roughness"].default_value = rough
    p["Metallic"].default_value = metallic
    return mat


class Shape:
    """Local right handed depth–along–up mesh, with individual object pivot."""
    def __init__(self):
        self.vertices, self.faces, self.smooth = [], [], []

    def prism(self, polygon,d0,d1):
        assert d1 > d0 and len(polygon)>=3
        i,n = len(self.vertices),len(polygon)
        self.vertices += [(d,u,z) for d in (d0,d1) for u,z in polygon]
        self.faces += [tuple(range(i+n-1,i-1,-1)),tuple(range(i+n,i+2*n))]
        self.faces += [(i+k,i+(k+1)%n,i+(k+1)%n+n,i+k+n) for k in range(n)]

    def box(self,d0,d1,u0,u1,z0,z1):
        assert u1 > u0 and z1 > z0
        self.prism(((u0,z0),(u1,z0),(u1,z1),(u0,z1)),d0,d1)

    def round_frame(self,profile,count=80):
        self.vertices = [(d,r*cos(tau*j/count),r*sin(tau*j/count))
                         for d,r in profile for j in range(count)]
        for r in range(len(profile)):
            a,b = r*count, ((r+1)%len(profile))*count
            flat = abs(profile[r][0]-profile[(r+1)%len(profile)][0]) < .0001
            for i in range(count):
                j = (i+1)%count
                if not flat: self.smooth.append(len(self.faces))
                self.faces.append((a+i,a+j,b+j,b+i))

    def place(self,col,root,e,side,label,material,u,z):
        stem = f"教13西南角{side} · {label}"
        assert stem not in bpy.data.objects
        data = bpy.data.meshes.new(stem)
        data.from_pydata(self.vertices,[],self.faces)
        assert not data.validate()
        data.materials.append(material)
        data.update()
        for i in self.smooth:
            data.polygons[i].use_smooth = True
        o = bpy.data.objects.new(stem,data)
        col.objects.link(o)
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
        o.location = e.p(u,0,z)
        o.rotation_euler.z = atan2(e.ny,e.nx)
        o[MARK],o["档案归属"] = side,"B011"
        o["影像依据"] = TRACE[side]
        o["模型取舍"] = LIMIT
        return o


def round_opening(col,root,edge,side,uc,material):
    ring = Shape()
    # Slope on both inside/outside perimeter; body is open through the ring itself.
    ring.round_frame(((-.018,RADIUS-.012),(.052,RADIUS),(.116,RADIUS),
                      (.181,RADIUS-.028),(.181,INNER+.025),
                      (.142,INNER),(.059,INNER),(-.018,INNER+.011)))
    ring.place(col,root,edge,side,"浅色圆框",material["stone"],uc,Z_ROUND)
    dark = Shape()
    r = INNER+.018
    dark.prism([(r*cos(tau*i/80),r*sin(tau*i/80)) for i in range(80)],.004,.024)
    dark.place(col,root,edge,side,"开口暗衬",material["depth"],uc,Z_ROUND)

    bar = Shape()
    r = INNER+.010
    for j,h in enumerate(RAILS):
        size = .015 if j==len(RAILS)-1 else .012
        span = sqrt(r*r-(abs(h)+size)**2)
        bar.box(.094,.128,-span,span,h-size,h+size)
    for u in STILES:
        h = -sqrt(r*r-(abs(u)+.017)**2)
        bar.box(.101,.129,u-.012,u+.012,h,RAILS[-1]+.009)
    bar.place(col,root,edge,side,"圆口内栏",material["metal"],uc,Z_ROUND)


def west_slots(col,root,edge,mats):
    u = edge.l-W_SLOT_FROM_CORNER
    for i,z in enumerate(WEST_SLOTS,1):
        name = f"小双格 {i}"
        frame = Shape()
        for lo,hi in ((-.196,-.148),(.148,.196)):
            frame.box(-.015,.086,-.372,.372,lo,hi)
        for left,right in ((-.372,-.326),(-.023,.023),(.326,.372)):
            frame.box(-.015,.085,left,right,-.148,.148)
        frame.place(col,root,edge,WEST,name+" · 浅框",mats["stone"],u,z)
        backing = Shape()
        for left,right in ((-.338,-.015),(.015,.338)):
            backing.box(.004,.023,left,right,-.156,.156)
        backing.place(col,root,edge,WEST,name+" · 两格深底",mats["depth"],u,z)
        sill = Shape()
        sill.box(.011,.119,-.409,.409,-.216,-.192)
        sill.place(col,root,edge,WEST,name+" · 细窗沿",mats["stone"],u,z)


def layer_joints(col,root,faces,mats):
    for side, zs in ((WEST,WEST_JOINTS),(SOUTH,SOUTH_JOINTS)):
        e,_ = faces[side]
        u,v = ((e.l-3.03,e.l-.009) if side==WEST else (.009,3.19))
        mesh = Shape()
        for z in zs:
            mesh.box(-.008,.012,u,v,z-.032,z+.032)
        mesh.place(col,root,e,side,"短水平分缝",mats["joint"],0,0)


def apply_teach13_sw_openings(scene,parent,layers):
    bpy.context.view_layer.update()
    root,faces = reference(scene,layers)
    assert COL not in bpy.data.collections and not any(o.get(MARK) for o in root.children)
    c = bpy.data.collections.new(COL)
    parent.children.link(c)
    c["西面证据"],c["南面证据"] = TRACE[WEST],TRACE[SOUTH]
    c["边界"] = LIMIT
    mats = {
        "stone":material("灰白石窗边",(.689,.738,.734),.67),
        "metal":material("浅冷灰圆栏",(.546,.61,.619),.44,.32),
        "depth":material("凹进暗部",(.051,.077,.086),.86),
        "joint":material("浅蓝灰分缝",(.455,.539,.569),.76),
    }
    for side,(e,u) in faces.items():
        round_opening(c,root,e,side,u,mats)
    west_slots(c,root,faces[WEST][0],mats)
    layer_joints(c,root,faces,mats)
    bpy.context.view_layer.update()
    return {"outlined_apertures":2,"west_double_slits":3,
            "round_guard_sets":2,"joint_bands":len(WEST_JOINTS)+len(SOUTH_JOINTS),"editable_meshes":len(c.objects)}


def read_layers(file):
    import gzip,json
    with gzip.open(file,"rt",encoding="utf-8") as f:
        return json.load(f)


if __name__=="__main__":
    src,dest = sys.argv[sys.argv.index("--")+1:]
    path = Path(dest).resolve()
    if path.exists() or path.suffix!=".blend":
        raise ValueError("Use a new .blend target; the original will not be overwritten.")
    sc = bpy.context.scene
    rows = read_layers(src)
    print("SW_OPENINGS",apply_teach13_sw_openings(sc,sc.collection,rows))
    from check_teach13_sw_openings import check_teach13_sw_openings
    print("SW_OPENINGS_QA",check_teach13_sw_openings(sc,rows))
    assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
