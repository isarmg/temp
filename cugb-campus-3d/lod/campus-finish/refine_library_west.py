"""B016 southwest return from public CUGB 003/r and 004/l; run after refine_library_east.
The repeated limestone cadence is fitted within the original OSM mass, not a survey.
"""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_east import (Wing, OLD, MASK as EAST_MASK, COL as EAST_COL,
                                 DOOR, DECK, FOOT, JOINT, arc, frame, skin, hoods, glass_joint)

COL="B016 · 图书馆 | 西南翼及金属竖屏"
PREFIX="B016西 · "
SOURCE="校方全景 003/r 6664915；004/l 6664914；004/f 和 005/l 辅助定位南角"
MASK="西南翼 · 保留原窗其余各组"
SCREEN=-21.21


class West(Wing):
    def __init__(self,scene,col):
        super().__init__(scene,col)
        self.u=-self.u

    def emit(self,label,mat,points,faces):
        # The west coordinate map is left handed; reverse winding, do not use negative scale.
        super().emit(label.replace("东翼压顶","西翼压顶"),mat,points,[tuple(reversed(f)) for f in faces])

    def finish(self):
        for (label,mat),(verts,polys) in self.batches.items():
            stem=PREFIX+label+(" "+mat[1:] if mat.startswith("g") else "")
            mesh=bpy.data.meshes.new(stem)
            mesh.from_pydata(verts,[],polys)
            assert not mesh.validate()
            mesh.update()
            mesh.materials.append(self.materials[mat])
            ob=bpy.data.objects.new(stem,mesh)
            self.col.objects.link(ob)
            ob.parent=self.root
            ob["立面归属"]="B016"
            ob["判断依据"]=SOURCE
            ob["估测"]=True
            if label in {"侧门平台","短踏步","石栏顶盖","窗台滴水","基座腰线","西翼压顶","屏顶边框"}:
                bevel=ob.modifiers.new("磨边","BEVEL")
                bevel.width=.007
                bevel.segments=2
                bevel.limit_method="ANGLE"
                bevel.angle_limit=.72
        return dict(objects=len(self.batches),vertices=sum(len(v) for v,f in self.batches.values()),
                    faces=sum(len(f) for v,f in self.batches.values()))


def screen(g):
    """Outboard dark vertical fins with spaced open ends and a raised header, visible from 003/r."""
    a,b=SCREEN-.855,SCREEN+.855
    B=g.box
    B("屏座","frame",.308,1.155,a,b,3.609,3.70)
    # Leave the space between bars genuinely open. The dark backing stops at the old eave.
    B("竖屏背衬","frame",.312,.353,a,b,3.67,15.064)
    for side in (a,b):
        for j in range(6):
            p=.338+.153*j
            B("竖屏侧向开缝","frame",p-.025,p+.025,side-.022,side+.022,3.679,15.974)
        for z in (5.69,8.56,11.35,14.18):
            B("侧向横档","frame",.312,1.12,side-.02,side+.02,z-.035,z+.035)
        B("屏顶边框","frame",.308,1.157,side-.033,side+.033,15.939,16.012)
    for j in range(16):
        p=a+(j+.5)*(b-a)/16
        B("金属竖格片","frame",1.047,1.175,p-.022,p+.022,3.674,15.994)
    for z in (5.69,8.56,11.35,14.18):
        B("屏内横档","frame",.957,1.081,a,b,z-.037,z+.037)
    B("屏顶边框","frame",1.055,1.195,a-.03,b+.03,15.941,16.012)
    B("屏顶边框","frame",.306,.367,a-.03,b+.03,15.941,16.012)


def west_door(g):
    # Only a shadowed recess, canopy and low stone stair cheeks are unambiguous.
    # Do not clone the eastern door pulls, transom markings, signage or leaf count.
    B=g.box
    m=DOOR
    B("西门暗口","shadow",.018,.056,m-.84,m+.84,DECK,2.694)
    for s in (-1,1):
        p=m+s*.81
        B("门侧包边","frame",.045,.125,p-.03,p+.03,DECK,2.694)
        p=m+s*1.17
        B("侧门石栏","brown",.288,1.973,p-.139,p+.139,FOOT,.598)
        B("石栏顶盖","basalt",.286,1.982,p-.147,p+.147,.591,.637)
    g.prism("西门褐石弧罩","brown",arc(m,.304,.956,1.066),2.68,3.215)
    g.prism("弧罩底压边","basalt",arc(m,.30,.965,1.07),2.645,2.688)
    B("侧门平台","sill",.022,1.036,m-1.03,m+1.03,FOOT,DECK)
    for i in range(3):
        a=1.034+.308*i
        B("短踏步","sill",a,a+.31,m-1.03,m+1.03,FOOT,DECK-.12*(i+1))


def suppress_west(scene,root,u,v):
    counts=[]
    for key in OLD:
        ob=scene.objects["B016 · "+key]
        assert ob.parent==root and ob.modifiers[0].name==EAST_MASK
        assert not ob.vertex_groups.get(MASK) and not ob.modifiers.get(MASK)
        assert len(ob.data.vertices)%8==0
        keep=[]
        for k in range(0,len(ob.data.vertices),8):
            p=sum((ob.matrix_local @ q.co for q in ob.data.vertices[k:k+8]),Vector())/8
            if p.dot(u)>0 or p.dot(v)>0:
                keep.extend(range(k,k+8))
        counts.append((len(ob.data.vertices)-len(keep))//8)
        group=ob.vertex_groups.new(name=MASK)
        group.add(keep,1.,'REPLACE')
        mod=ob.modifiers.new(MASK,'MASK')
        mod.vertex_group=group.name
        mod.threshold=.5
        # Group membership is carried along on the retained vertices by the first mask.
        if len(ob.modifiers)>2: ob.modifiers.move(len(ob.modifiers)-1,1)
    assert counts[0]==sum(counts[1:4])==counts[4]==counts[5]==28
    return counts[0]


def apply_library_west(scene,data=None):
    if COL in bpy.data.collections:
        col=bpy.data.collections[COL]
        assert col.get("批次")=="B016-SW-1" and all(o.name in scene.objects for o in col.objects)
        return dict(existing=True,objects=len(col.objects))
    assert bpy.data.collections[EAST_COL].get("完工批次")=="B016-SE-1"
    root,u,v,_,_=frame(scene)
    parent=scene.objects["B016 · 侧墙窗洞"].users_collection[0]
    col=bpy.data.collections.new(COL)
    parent.children.link(col)
    col["校方全景"]="https://www.cugb.edu.cn/pano/qjxy/b/"
    col["证据"]=SOURCE
    col["边界"]="西南角至玻璃转角。仅隐藏原西侧南半段示意窗；西北、北面及南门保持原状。"
    col["拟合"]="竖屏不推定用途。开间、深度、格片数、踏步和遮挡窗格按照片形态及原有体量拟合。"
    w=West(scene,col)
    skin(w); hoods(w); screen(w); west_door(w); glass_joint(w)
    n=suppress_west(scene,root,u,v)
    stats=w.finish()
    col["替换原西窗"]=n
    col["批次"]="B016-SW-1"
    root["西南翼校对"]=SOURCE+"；仅西南段，未定窗后用途。"
    return dict(stats,masked=n)


if __name__=="__main__":
    dst=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    assert dst!=Path(bpy.data.filepath).resolve()
    print("B016-SW",apply_library_west(bpy.context.scene))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
