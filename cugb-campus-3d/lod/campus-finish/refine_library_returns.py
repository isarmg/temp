"""B016 library south wing plinths only. No original geometry or material slots changed.
The low dark facing wraps onto each side base, matching 010/b and 004/f.
"""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_east import frame, FOOT, WALL, COL as EAST_COL
from refine_library_west import COL as WEST_COL

COL="B016 · 图书馆 | 南翼石基转折"
PREFIX="B016南 · "
SOURCE="校方全景 010/b 6664908、004/f,l 6664914；辅以 005/l 6664913、007/b 6664911"
FACES=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))


def apply_library_returns(scene,data=None):
    root,u,v,x,y=frame(scene)
    if COL in bpy.data.collections:
        col=bpy.data.collections[COL]
        assert col.get("批次")=="B016-S-1" and all(o.name in scene.objects for o in col.objects)
        return dict(existing=True,objects=len(col.objects))
    assert bpy.data.collections[EAST_COL].get("完工批次")=="B016-SE-1"
    assert bpy.data.collections[WEST_COL].get("批次")=="B016-SW-1"
    parent=scene.objects["B016 · 翼墙石材凹窗"].users_collection[0]
    col=bpy.data.collections.new(COL)
    parent.children.link(col)
    col["校方全景"]="https://www.cugb.edu.cn/pano/qjxy/b/"
    col["判断依据"]=SOURCE
    col["范围"]="南面东西翼下部至两端转角。非南门整修，不动原窗、入口、周年阶、主平台、文字及道路。"
    col["拟合"]="承接旧窗洞宽、参考体量和两侧腰线；石材分板、挂深、压顶与接脚为近似。"
    brown=bpy.data.materials["立面 · 褐色花岗岩"]
    dark=bpy.data.materials["立面 · 深褐花岗岩"]
    cut=.45*x
    pitch=.55*x/8
    # Wrap around existing eight apertures per wing; the inner pair partly abuts the entrance platform.
    low=1.145
    high=3.175
    edge=cut+2.731
    stats={"objects":0,"faces":0,"vertices":0}
    for side,code in ((-1,"西"),(1,"东")):
        jobs={}
        def slab(key,material,l,r,d0,d1,z0,z1):
            assert l<r and d0<d1 and z0<z1,(key,l,r,d0,d1,z0,z1)
            verts,faces=jobs.setdefault((key,material),([],[]))
            idx=len(verts)
            a,b=sorted((side*l,side*r))
            verts.extend(tuple(u*q + v*(-y-d) + Vector((0,0,z))) for z in (z0,z1)
                         for q,d in ((a,d1),(b,d1),(b,d0),(a,d0)))
            faces.extend(tuple(idx+j for j in f) for f in FACES)

        # Ends touch the two existing side courses. The top and bottom of each course
        # are distinct: no face is pasted flush across the ivory window or the stairs.
        slab("接地踢脚",brown,edge,x+WALL,.618,.936,FOOT,.508)
        slab("接地踢脚",brown,edge,x-.012,.018,.618,FOOT,.14)
        slab("南翼腰线",dark,cut+.492,x+.455,.087,.986,3.46,3.61)
        slab("转角压边",dark,x-.01,x+.455,0,.087,3.46,3.61)
        slab("转角端石",brown,x-.012,x+WALL,0,.618,FOOT,3.46)
        # Short stone liners stop short of each existing glazing plane.
        def panel(a,b):
            if b-a<.003:return
            left=max(edge,a)
            if b-left>.003:
                for bot,top in ((.508,1.13),(1.133,2.125),(2.128,2.746)):
                    slab("窗间褐石",brown,left,b,.618,.865,bot,top)
            slab("窗间褐石",brown,a,b,.618,.865,2.747,3.459)
        prev=cut+.492
        for j in range(8):
            m=cut+(j+.5)*pitch
            l=m-.29*pitch+.018
            r=m+.29*pitch-.018
            if prev<l:panel(prev,l-.0015)
            slab("石质窗楣",brown,l,r,.616,.867,high,3.458)
            if r>edge:
                slab("窗下板",brown,max(edge,l),r,.616,.867,.508,low)
                slab("窗台内返",brown,max(edge,l),r,.279,.616,low-.033,low)
            slab("上口内返",brown,l,r,.279,.616,high,high+.035)
            for p in (l,r-.016):
                start=.0 if p>edge else 2.748
                slab("褐石内口",brown,p,p+.016,.279,.861,max(low,start),high)
            prev=r+.0015
        panel(prev,x+WALL)
        for (label,mat),(verts,faces) in jobs.items():
            name=PREFIX+code+label
            mesh=bpy.data.meshes.new(name)
            mesh.from_pydata(verts,[],faces)
            assert not mesh.validate()
            mesh.materials.append(mat)
            mesh.update()
            ob=bpy.data.objects.new(name,mesh)
            col.objects.link(ob)
            ob.parent=root
            ob["立面归属"]="B016"
            ob["判断依据"]=SOURCE
            ob["估测"]=True
            stats["objects"]+=1
            stats["faces"]+=len(faces)
            stats["vertices"]+=len(verts)
    col["批次"]="B016-S-1"
    return stats


if __name__=="__main__":
    target=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    assert target!=Path(bpy.data.filepath).resolve()
    print("B016-S",apply_library_returns(bpy.context.scene))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
