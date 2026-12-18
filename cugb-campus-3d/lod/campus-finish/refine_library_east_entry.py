"""Local B016 glazed entrance under a thin hanging canopy, east of library."""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from refine_library_east import OLD, Wing, frame

COL = "B016 · 图书馆 | 东侧玻璃雨棚与凹入口"
PREFIX = "B016东入口 · "
MASK = "东侧凹入口 · 仅遮两列底层旧窗"
CUT = "东侧凹入口 · 局部削入"
CUTTER = PREFIX + "局部切型"
SOURCE = "校方全景 011/6664907/f；012/6664906/r"
N0, N1, BACK, TOP = .13, 6.70, -.66, 3.56
FLOOR, HOOD = .12, 3.04


def entry_removes(mid, u, v, x):
    """Exactly the two east-side schematic first-storey positions."""
    return mid.dot(u) > x-.40 and .85 < mid.dot(v) < 6.0 and .95 < mid.z < 2.30


class Entry(Wing):
    def Rod(self, label, A, B, width):
        start, end = Vector(A), Vector(B)
        axis = (end-start).normalized()
        w = axis.cross(Vector((0,1,0))).normalized() * (width/2)
        h = axis.cross(w).normalized() * (width/2)
        self.emit(label, "steel",
                  [tuple(p+s*w+t*h) for p in (start,end)
                   for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))],
                  [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

    def finish(self):
        stats = super().finish()
        for obj in tuple(self.col.objects):
            obj.name = obj.name.replace("B016东 · ",PREFIX,1)
            obj.data.name = obj.name
            obj["判断依据"] = SOURCE
        return stats


def apply_library_east_entry(scene):
    if COL in bpy.data.collections:
        col = bpy.data.collections[COL]
        assert col["批次"] == "B016-E-ENTRY-1" and CUTTER in col.objects
        assert all(o.name in scene.objects for o in col.objects)
        return {"existing":True,"objects":len(col.objects)}
    root,u,v,x,_ = frame(scene)
    assert root.type=="MESH" and root.modifiers.get(CUT) is None
    parent=scene.objects["B016 · "+OLD[0]].users_collection[0]
    col=bpy.data.collections.new(COL)
    parent.children.link(col)
    g=Entry(scene,col)
    B=g.box
    # First-storey recess only; preserve roof, above-floor stone, upper placeholder
    # windows and the nearby blue-green spine. Cut is reversible on original shell.
    B("局部切型","shadow",BACK,1.82,N0,N1,FLOOR,TOP)
    B("入口浅石门槛","sill",BACK-.015,.31,.23,4.54,-.066,FLOOR+.009)
    B("浅石上沿","basalt",BACK-.015,.055,N0,N1,3.38,3.52)
    B("深灰石基座","brown",BACK-.013,BACK+.085,4.50,N1,FLOOR,3.39)
    B("深灰石立边","brown",BACK-.013,BACK+.09,.135,.30,FLOOR,3.39)
    B("深灰石顶梁","brown",BACK-.013,BACK+.09,.30,4.50,2.77,3.39)
    # Keep the view behind glass undivided rather than inventing door hardware.
    for a,b in ((.32,1.63),(1.70,3.01),(3.08,4.48)):
        B("退后玻璃面","g3",BACK+.025,BACK+.05,a,b,.22,2.73)
    for n in (.315,1.665,3.045,4.485):
        B("玻璃窄竖框","frame",BACK+.013,BACK+.091,n-.027,n+.027,FLOOR,2.78)
    for z in (.21,2.13,2.74):
        B("玻璃窄横框","frame",BACK+.013,BACK+.09,.32,4.49,z-.026,z+.026)
    # Glass pane edges rest on the long rails; rods land at the visible mounts.
    for a,b in ((.24,1.59),(1.61,3.02),(3.04,4.40)):
        B("雨棚薄玻璃","g1",BACK+.09,1.02,a,b,HOOD,HOOD+.025)
    for d in (BACK+.08,.99):
        B("雨棚横向收边","steel",d-.027,d+.027,.20,4.44,HOOD-.028,HOOD+.002)
    for n in (.21,1.60,3.03,4.42):
        B("雨棚纵向托条","steel",BACK+.07,1.035,n-.022,n+.022,HOOD-.042,HOOD+.003)
    for n in (.58,3.91):
        g.Rod("斜拉撑",(1.005,n,HOOD+.015),(.06,n,4.42),.047)
        B("上端安装座","steel",-.017,.092,n-.058,n+.058,4.34,4.48)
        B("下端安装座","steel",.947,1.034,n-.047,n+.047,HOOD-.018,HOOD+.045)

    stats=g.finish()
    cutter=col.objects[CUTTER]
    cutter.display_type="WIRE"
    cutter.hide_render=True
    cutter.hide_set(True)
    cut=root.modifiers.new(CUT,"BOOLEAN")
    cut.operation="DIFFERENCE"; cut.solver="EXACT"; cut.object=cutter
    counts=[]
    for label in OLD:
        ob=scene.objects["B016 · "+label]
        keep=[]; removed=0
        assert not ob.modifiers.get(MASK) and len(ob.data.vertices)%8==0
        for k in range(0,len(ob.data.vertices),8):
            mid=sum((ob.matrix_local@ob.data.vertices[j].co for j in range(k,k+8)),Vector())/8
            if entry_removes(mid,u,v,x):
                removed+=1
            else:
                keep.extend(range(k,k+8))
        if removed:
            group=ob.vertex_groups.new(name=MASK)
            group.add(keep,1.0,"REPLACE")
            mod=ob.modifiers.new(MASK,"MASK")
            mod.vertex_group=group.name; mod.threshold=.5
            # Directly after the other corner masks, before sill chamfers.
            index=next((i for i,m in enumerate(ob.modifiers) if m.type!="MASK"),len(ob.modifiers))
            ob.modifiers.move(len(ob.modifiers)-1,min(index,len(ob.modifiers)-1))
        counts.append(removed)
    assert counts==[2,0,1,1,2,2],counts
    col["批次"]="B016-E-ENTRY-1"
    col["证据"]=SOURCE
    col["估测"]="仅玻璃转角北侧首层凹口。深度、宽度、标高和支撑位置按照片相对模型估测。"
    col["隐藏旧窗构件"]=counts
    return dict(stats,masked=counts)


if __name__=="__main__":
    dst=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    assert dst!=Path(bpy.data.filepath).resolve()
    print(apply_library_east_entry(bpy.context.scene),flush=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
