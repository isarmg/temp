"""B016 NW: five stone folds facing west, with windows on the NORTH returns.
After the original side and north assemblies. All offsets in metres are visual fits.
No base mesh changes, material replacement, new masks, downloads or camera edits.
"""
import sys
from math import atan2
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_east import frame, MATS, OLD
from refine_library_north import COL as NORTH, Parts

COL = "B016 · 图书馆 | 西北角五道石肋"
PREFIX = "B016肋 · "
SOURCE = "校方 002/b+u，001/f+r 核对南端，003/f+r 只界定转折。肋宽面朝西，窄窗位于北向短折面。"
# Use positive d out WEST, positive s from the NW corner to the SOUTH. Never mirror meshes.
BASE, TOP = 3.30, 15.16
FIRST, PITCH, WIDTH = 2.265, 2.846, 1.864
STARTS = tuple(FIRST+i*PITCH for i in range(5))
END = STARTS[-1]+WIDTH
WALL, RISE = .49,.873
FRONT = WALL+RISE
OUTER = WALL+.467
SLOTS = ((12.88,14.50),(10.84,12.43),(8.48,10.45),(6.17,8.06),(3.82,5.82))
# Only #2 has a clearly localised extra dark opening below course 4.
COUNTS = (4,5,4,0,0)


class Layer(Parts):
    """Same closed-box topology as the north module. Separate, positively oriented origins."""
    def stone(self,front,w0,w1,a,b,z0,z1,n):
        # If front, coordinates are (depth, along face); otherwise (along face, depth).
        assert b>a and z1>z0
        m = max(1,round((z1-z0)/.62))
        for j in range(n):
            left,right = a+j*(b-a)/n+.0025, a+(j+1)*(b-a)/n-.0025
            for k in range(m):
                lo,hi = z0+k*(z1-z0)/m+.0025,z0+(k+1)*(z1-z0)/m-.0025
                if front:
                    self.box("ivory",w0,w1,left,right,lo,hi)
                else:
                    self.box("ivory",left,right,w0,w1,lo,hi)

    def mount(self,col,basis,label,d,s,z,bevel=.0015):
        root,u,v,x,y = basis
        stem = PREFIX+label
        mesh = bpy.data.meshes.new(stem)
        mesh.from_pydata([(p-d,t-s,h-z) for p,t,h in self.verts],[],self.faces)
        for key in self.slots:
            mesh.materials.append(bpy.data.materials["立面 · "+MATS[key]])
        mesh.polygons.foreach_set("material_index",self.indices)
        assert not mesh.validate()
        mesh.update()
        ob = bpy.data.objects.new(stem,mesh)
        col.objects.link(ob)
        ob.parent = root
        ob.location = -(x+d)*u + (y-s)*v + Vector((0,0,z))
        ob.rotation_euler.z = atan2(-u.y,-u.x)
        ob["立面归属"] = "B016"
        ob["判断依据"] = SOURCE
        ob["估测"] = True
        if bevel:
            mod = ob.modifiers.new("板缘倒角","BEVEL")
            mod.width = bevel
            mod.segments = 2
            mod.limit_method = "ANGLE"
        return ob


def backing(col,basis):
    # The old maximum sill projection is 445 mm, under the 460 mm continuous backing.
    # Original SW/SE masks remain untouched, as do all lower and southern windows.
    g = Layer()
    g.box("sill",-.011,.460,.012,END-.012,BASE+.012,TOP-.012)
    g.box("ivory",-.014,WALL,0,END,BASE,BASE+.027)
    g.box("ivory",-.014,WALL,0,END,TOP-.027,TOP)
    g.box("ivory",-.012,WALL,.000,.027,BASE+.027,TOP-.027)
    g.box("ivory",-.012,WALL,END-.027,END,BASE+.027,TOP-.027)
    end = .027
    for i,start in enumerate(STARTS):
        g.stone(True,.454,WALL,end,start,BASE+.027,TOP-.027,5 if i==0 else 2)
        end = start+WIDTH
    g.mount(col,basis,"角墙与肋间石面",.232,END*.5,(TOP+BASE)*.5)


def light(col,basis,i,j):
    # Glazing recedes along s (south), not through the broad west face.
    g = Layer()
    s = STARTS[i]
    lo,hi = SLOTS[j]
    a,b = WALL,OUTER
    B = g.box
    B("shadow",a,b,s+.105,s+.136,lo,hi)
    if j==4:
        # Observed shadow on #2; not enough detail for sash reconstruction.
        B("g5",a,b,s+.091,s+.108,lo,hi)
    else:
        for d in (a,b-.028):
            B("frame",d,d+.028,s+.072,s+.109,lo,hi)
        rails = (lo+.017,lo+.263*(hi-lo),hi-.263*(hi-lo),hi-.017)
        for z in rails:
            B("frame",a+.028,b-.028,s+.076,s+.109,z-.017,z+.017)
        for k,(z0,z1) in enumerate(zip(rails,rails[1:])):
            B(("g0","g3","g1")[k],a+.028,b-.028,s+.094,s+.109,z0+.017,z1-.017)
    B("sill",a,b,s-.006,s+.083,lo-.012,lo+.003)
    B("sill",a,b,s+.001,s+.083,hi-.013,hi+.006)
    ob = g.mount(col,basis,f"第{i+1}肋 · 北向"+("暗口" if j==4 else f"窗{j+1}"),
                 (a+b)*.5,s+.098,(lo+hi)*.5,bevel=.001)
    ob["石肋序号"] = i+1
    ob["自顶排号"] = j+1
    if j==4:
        ob["仅暗口"] = True


def fold(col,basis,i):
    s = STARTS[i]
    end = s+WIDTH
    g = Layer()
    B = g.box
    # Solid central stem attached to the continuous backing; the north return
    # stops behind the glazing. Each 1.864 m west-facing stone panel stays blind.
    B("sill",.452,FRONT-.035,s+.126,end-.029,BASE,TOP)
    g.stone(True,FRONT-.041,FRONT,s,end,BASE,TOP,4)
    g.stone(False,end-.035,end,WALL,FRONT-.037,BASE,TOP,2)
    B("sill",OUTER,FRONT-.036,s+.032,s+.134,BASE,TOP)
    g.stone(False,s,s+.038,OUTER,FRONT-.037,BASE,TOP,1)
    # The leaves and adjacent pier obscure the last two valleys. Model the
    # exposed stone, not extra guessed rows of panes, signs or a ground entry.
    top = TOP
    for j in range(COUNTS[i]):
        lo,hi = SLOTS[j]
        B("sill",.451,OUTER,s+.032,s+.13,hi,top)
        g.stone(False,s,s+.038,WALL,OUTER,hi,top,1)
        light(col,basis,i,j)
        top = lo
    B("sill",.451,OUTER,s+.032,s+.13,BASE,top)
    g.stone(False,s,s+.038,WALL,OUTER,BASE,top,1)
    # Thin underside and lip terminate the projection above the dark storey.
    B("ivory",.454,FRONT,s,end,BASE-.012,BASE+.008)
    B("ivory",.454,FRONT,s,end,TOP-.008,TOP+.012)
    ob = g.mount(col,basis,f"第{i+1}肋 · 西面石板及两侧返边",
                 (WALL+FRONT)*.5,(s+end)*.5,(BASE+TOP)*.5)
    ob["石肋序号"] = i+1
    ob["窗格依据"] = "短折面可辨局部" if i<3 else "只标示肋面，不据此判定转折后有无窗"


def apply_library_ribs(scene,data=None):
    if COL in bpy.data.collections:
        col = bpy.data.collections[COL]
        if (col.get("批次")!="B016-NW-1" or len(col.objects)!=19 or
                not all(o.name in scene.objects for o in col.objects)):
            raise RuntimeError("Unexpected pre-existing library rib group")
        return dict(objects=len(col.objects),existing=True)
    assert bpy.data.collections[NORTH].get("批次")=="B016-N-1"
    basis = frame(scene)
    parent = scene.objects["B016 · "+OLD[0]].users_collection[0]
    col = bpy.data.collections.new(COL)
    parent.children.link(col)
    col["校方全景"] = "https://www.cugb.edu.cn/pano/qjxy/b/"
    col["判断依据"] = SOURCE
    col["界限"] = "西北角以南15.513米上段。仅5道石肋、前3肋每肋4个可辨窗，另第2肋下方一暗口。首层及再往南均不改。"
    col["拟合"] = "依旧主体估高拟合轴距、宽度、投影和板缝，非实测。后两肋的遮挡面不推断窗数。"
    col["回退"] = "只隐藏此集合即可；未改变既有对象及修改器。"
    backing(col,basis)
    for i in range(len(STARTS)):
        fold(col,basis,i)
    col["批次"] = "B016-NW-1"
    return dict(objects=len(col.objects),folds=5,lights=12,shadow_only=1,
                faces=sum(len(o.data.polygons) for o in col.objects))


if __name__=="__main__":
    out = Path(sys.argv[sys.argv.index("--")+1]).resolve()
    assert out!=Path(bpy.data.filepath).resolve() and not out.exists(), "Use a new destination"
    print("B016-NW",apply_library_ribs(bpy.context.scene))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
