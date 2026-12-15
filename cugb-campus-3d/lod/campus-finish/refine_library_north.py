"""B016 north: only the upper 3+2 window group and three lower local axes.
Blender 4.3+, metres. Coordinates and pane details are visual fits, not survey data.
"""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_library_east import FACES, MATS, frame

COL = "B016 · 图书馆 | 北面西段三加二窗组"
PREFIX = "B016北 · "
MASK = "北面局部 · 保留其余示意窗"
SOURCE = "校方全景 002/b+u（6664916）与 074/l（6664844），分组、凹口、上亮；非测绘"
OLD = ("背侧示意暗框", "背侧示意玻璃", "背侧示意窗台")
# Camera-facing left on this wall is EAST; native library u is positive east.
# The observable ratio between group pitch and wider pier is ~1 : 1.67.
PITCH = 1.96
AXES = tuple(-23.39 + k*PITCH for k in (0, 1, 2, 11/3, 14/3))
W = PITCH*2/3
FACE = .204
# top, bottom and indices are constrained by the neighbouring original windows.
# (centre z, opening height, lower band, upper band, first axis, past last)
ROWS = ((13.45,.94,12.365,15.04,0,5),
        (11.28,.96,10.195,12.365,0,5),
        (9.11,1.17,8.025,10.195,0,5),
        (6.94,1.17,5.855,8.025,2,5),
        (4.77,1.19,3.685,5.855,2,5))
# Do not extend this panel system to the rest of the north facade.
BOUNDS = ((-24.40,-12.20),(-21.35,-12.20))


def mask_targets(scene, root, u):
    targets = []
    for label in OLD:
        obj = scene.objects["B016 · "+label]
        assert obj.parent == root and len(obj.data.vertices) == 640
        assert not obj.vertex_groups.get(MASK) and not obj.modifiers.get(MASK)
        keep = []
        for k in range(0,640,8):
            mid = sum((obj.matrix_local @ p.co for p in obj.data.vertices[k:k+8]),Vector())/8
            # The old sill centre is 1.04 m below its corresponding glass centre.
            z = mid.z + (1.04 if label == OLD[-1] else 0.)
            a = u.dot(mid)
            if not ((8.025 < z < 15.04 and BOUNDS[0][0] < a < BOUNDS[0][1])
                    or (3.685 < z < 8.025 and BOUNDS[1][0] < a < BOUNDS[1][1])):
                keep.extend(range(k,k+8))
        assert len(keep) == 69*8
        targets.append((obj,keep))
    # Preserve every full box and the original bevel. The 3 masks stay reversible.
    for obj,keep in targets:
        group = obj.vertex_groups.new(name=MASK)
        group.add(keep,1.0,'REPLACE')
        mod = obj.modifiers.new(MASK,'MASK')
        mod.vertex_group = group.name
        mod.threshold = .5
        if len(obj.modifiers)>1:
            obj.modifiers.move(len(obj.modifiers)-1,0)


class Parts:
    """One object per independently editable window; one stone batch per band."""
    def __init__(self):
        self.verts = []
        self.faces = []
        self.slots = []
        self.indices = []

    def box(self, mat, a,b, d0,d1, z0,z1):
        assert b>a and d1>d0 and z1>z0,(mat,a,b,d0,d1,z0,z1)
        if mat not in self.slots:
            self.slots.append(mat)
        k = len(self.verts)
        self.verts.extend((p,d,z) for z in (z0,z1)
                          for p,d in ((a,d0),(b,d0),(b,d1),(a,d1)))
        self.faces.extend(tuple(k+j for j in f) for f in FACES)
        self.indices.extend([self.slots.index(mat)]*len(FACES))

    def finish(self, col, basis, label, anchor, bevel):
        root,u,v,x,y = basis
        au,az = anchor
        stem = PREFIX + label
        mesh = bpy.data.meshes.new(stem)
        # Local origins at aperture centres so rotations and edits stay local.
        mesh.from_pydata([(a-au,d,h-az) for a,d,h in self.verts],[],self.faces)
        for key in self.slots:
            mesh.materials.append(bpy.data.materials["立面 · "+MATS[key]])
        mesh.polygons.foreach_set('material_index',self.indices)
        assert not mesh.validate()
        mesh.update()
        ob = bpy.data.objects.new(stem,mesh)
        col.objects.link(ob)
        ob.parent = root
        ob.location = au*u + y*v + Vector((0,0,az))
        ob.rotation_euler.z = u.to_2d().angle_signed(Vector((1,0)))
        ob["立面归属"] = "B016"
        ob["判断依据"] = SOURCE
        ob["估测"] = True
        # Retain a very small editable reveal; never smooth the original block.
        if bevel:
            mod = ob.modifiers.new("微倒角",'BEVEL')
            mod.width = bevel
            mod.segments = 2
            mod.limit_method = 'ANGLE'
        return ob


def window(col, basis, i,j):
    centre = AXES[j]
    h0,dh,*_ = ROWS[i]
    a,b = centre-W/2,centre+W/2
    lo,hi = h0-dh/2,h0+dh/2
    split = hi - .285*dh
    mid = centre + (.074 if j%2 == 0 else -.074)
    parts = Parts()
    B = parts.box
    # Charcoal backing, four jambs, continuous transom and an off-centre stile below.
    B("shadow",a,b,.018,.044,lo,hi)
    for d in (a,b-.044):
        B("frame",d,d+.044,.040,.098,lo,hi)
    for z in (lo+.022,hi-.022):
        B("frame",a+.044,b-.044,.041,.095,z-.022,z+.022)
    corner_only = i==4 and j==4
    if corner_only:
        # 074/l, upper right corner only. Retain a plain dark infill, no guessed bars.
        B("g3",a+.044,b-.044,.041,.068,lo+.044,hi-.044)
    else:
        B("frame",a+.044,b-.044,.041,.095,split-.022,split+.022)
        B("frame",mid-.017,mid+.017,.042,.092,lo+.044,split-.022)
        B("g4",a+.044,b-.044,.041,.064,split+.022,hi-.044)
        for k,(l,r) in enumerate(((a+.044,mid-.017),(mid+.017,b-.044))):
            tint = ("g1","g2","g0","g2","g3")[(j+2*i+k)%5]
            B(tint,l,r,.042,.068,lo+.044,split-.022)
    # Short return under the header and a fine metal drip at the sill.
    B("sill",a,b,.097,FACE-.001,hi-.023,hi+.005)
    B("trim",a,b,.086,FACE+.021,lo-.018,lo+.013)
    ob = parts.finish(col,basis,f"窗 轴{j+1}·自顶{1+i}",(centre,h0),.002)
    if corner_only:
        ob["判断依据"] = "074/l 原图约 (386,1075) 仅见西上角，按上排同轴落位。其余被树遮挡，素玻璃占位。"
        ob["仅窗角"] = True
    ob["北面窗轴"] = j+1
    ob["自上排号"] = i+1
    ob["口宽"] = W
    ob["口高"] = dh


def band(col,basis,i):
    z,h,lo,hi,first,stop = ROWS[i]
    left,right = BOUNDS[int(i>=3)]
    wall = Parts()
    B = wall.box
    # Backing touches the original wall. A narrow joint is visible between panels.
    B("sill",left,right,-.009,.024,lo,hi)
    a,b = z-h/2,z+h/2
    pier = (AXES[2]+AXES[3])*.5
    def stone(l,r,bottom,top):
        if l < pier < r:
            stone(l,pier-.014,bottom,top)
            stone(pier+.014,r,bottom,top)
            return
        nx = max(1,round((r-l)/(PITCH/3)))
        nz = max(1,round((top-bottom)/.565))
        for j in range(nx):
            for k in range(nz):
                B("ivory",l+(r-l)*j/nx+.002,r-(r-l)*(nx-1-j)/nx-.002,
                  .019,FACE,bottom+(top-bottom)*k/nz+.002,top-(top-bottom)*(nz-1-k)/nz-.002)
    edge = left
    for j in range(first,stop):
        x = AXES[j]
        stone(edge,x-W/2,lo,hi)
        stone(x-W/2,x+W/2,lo,a)
        stone(x-W/2,x+W/2,b,hi)
        edge = x+W/2
        window(col,basis,i,j)
    stone(edge,right,lo,hi)
    B("sill",pier-.016,pier+.016,.021,FACE-.029,lo,hi)
    wall.finish(col,basis,"分板及中缝 · "+str(1+i),((left+right)*.5,z),.0015)


def apply_library_north(scene,data=None):
    if COL in bpy.data.collections:
        col = bpy.data.collections[COL]
        if (col.get("批次") != "B016-N-1" or len(col.objects)!=26
                or not all(ob.name in scene.objects for ob in col.objects)):
            raise RuntimeError("Unexpected pre-existing library north collection")
        return {"objects":len(col.objects),"existing":True}
    basis = frame(scene)
    root,u,v,x,y = basis
    parent = scene.objects["B016 · "+OLD[0]].users_collection[0]
    col = bpy.data.collections.new(COL)
    parent.children.link(col)
    col["校方全景"] = "https://www.cugb.edu.cn/pano/qjxy/b/"
    col["依据"] = SOURCE
    col["范围"] = "北面西段五轴上三排及第3至5轴下两排，21樘。轴5第5排仅凭露出的窗角定位，无分扇。其余北面和屋面不动。"
    col["回退"] = "隐藏此集合，停用三个背侧示意窗对象上的“"+MASK+"”修改器。"
    col["估测"] = "沿用15.2米旧体量。窗格、分缝、开间、标高和深度为目测配准，排号不代表建筑层数。"
    for i in range(len(ROWS)):
        band(col,basis,i)
    mask_targets(scene,root,u)
    col["批次"] = "B016-N-1"
    return {"objects":len(col.objects),"windows":21,"old_masked":11,"old_kept":69,
            "faces":sum(len(o.data.polygons) for o in col.objects)}


if __name__=="__main__":
    dst = Path(sys.argv[sys.argv.index("--")+1]).resolve()
    assert dst!=Path(bpy.data.filepath).resolve() and not dst.exists(), "Use a new destination"
    print("B016-N",apply_library_north(bpy.context.scene))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
