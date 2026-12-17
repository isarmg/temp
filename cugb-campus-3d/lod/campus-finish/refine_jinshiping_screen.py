"""金石坪051/049所见操场围网：只补短段，不改终端道路。"""
import math
import sys
import bpy
from mathutils import Vector

COL="金石坪 · 操场侧绿色透空围网"
RAW="https://www.cugb.edu.cn/pano/qjxy/b/"
A=239.90
B=258.30
Y=107.87
ANGLE=.034   # the observed lawn edge runs in the direction of Yaolan
HEIGHT=3.11  # estimated image proportion


def q(x,y,z):
    return (x, y+ANGLE*(x-247.50),z)


class Batch:
    def __init__(self,collection,root):
        self.v=[];self.f=[]
        self.c=collection;self.root=root
    def box(self,a,b,c,d,z0,z1):
        points=[q(x,y,z) for z in (z0,z1) for x,y in ((a,c),(b,c),(b,d),(a,d))]
        self.push(points,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def push(self,v,f):
        t=len(self.v);self.v.extend(v);self.f.extend(tuple(t+i for i in row) for row in f)
    def object(self,name,mat,radius=0):
        d=bpy.data.meshes.new(name);d.from_pydata(self.v,[],self.f);d.update();d.materials.append(mat)
        ob=bpy.data.objects.new(name,d);self.c.objects.link(ob);ob.parent=self.root
        if radius:
            m=ob.modifiers.new("栏杆钢件圆角","BEVEL");m.width=radius;m.segments=2
            ob.modifiers.new("栏杆面法线","WEIGHTED_NORMAL")
        return ob


def metal(name,color,r,m):
    out=bpy.data.materials.new(name);out.use_nodes=True;out.diffuse_color=(*color,1)
    b=out.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value=(*color,1)
    b.inputs["Roughness"].default_value=r;b.inputs["Metallic"].default_value=m
    return out


def apply_jinshiping_screen(scene,parent=None):
    if bpy.data.collections.get(COL):raise ValueError("Field screen already exists")
    c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
    o=bpy.data.objects.new("操场围网 · 051及相邻视野内六跨",None);c.objects.link(o)
    o["来源"]=RAW+" · 051/6664867 f/l，及 050/6664868、049/6664869 同向画面"
    o["坐标"]="与051低篱平行，设在草带和操场之间。围网高度、钢丝间距、跨宽依影像比例估设。"
    posts=Batch(c,o);rails=Batch(c,o);wire=Batch(c,o)
    for i in range(7):
        x=A+i*(B-A)/6
        posts.box(x-.035,x+.035,Y-.034,Y+.034,-.027,HEIGHT)
        posts.box(x-.037,x+.037,Y-.036,Y+.036,HEIGHT-.022,HEIGHT+.013)
    for i in range(6):
        a=A+i*(B-A)/6+.035;b=A+(i+1)*(B-A)/6-.035
        for z in (.145,1.588,HEIGHT-.04):
            rails.box(a,b,Y-.018,Y+.018,z-.015,z+.015)
        for z0,z1 in ((.148,1.573),(1.603,HEIGHT-.057)):
            nx=math.ceil((b-a)/.128);nz=math.ceil((z1-z0)/.113)
            for j in range(1,nx):
                x=a+(b-a)*j/nx
                wire.box(x-.0038,x+.0038,Y-.004,Y+.004,z0,z1)
            for j in range(1,nz):
                z=z0+(z1-z0)*j/nz
                wire.box(a,b,Y-.005,Y+.004,z-.0038,z+.0038)
    blackgreen=metal("操场围网 · 旧墨绿钢架",(.030,.055,.030),.75,.33)
    litegreen=metal("操场围网 · 暗绿细丝",(.043,.070,.043),.67,.31)
    posts.object("操场围网 · 七立柱",blackgreen,.008)
    rails.object("操场围网 · 横向框梁",blackgreen,.004)
    wire.object("操场围网 · 双层透空钢网丝",litegreen)
    bpy.context.view_layer.update()
    return check_jinshiping_screen(scene)


def check_jinshiping_screen(scene):
    c=bpy.data.collections[COL]
    d=bpy.context.evaluated_depsgraph_get()
    passed=0
    for i in range(7):
        x=A+i*(B-A)/6
        hit,p,n,f,o,m=scene.ray_cast(d,Vector(q(x,Y+.50,2.01)),Vector((0,-1,0)),distance=.60)
        assert hit and o.name=="操场围网 · 七立柱",(i,hit,o)
        passed+=1
    # Keep perforations physically open, not a transparent material placed in the path.
    a=A+.035;b=A+(B-A)/6-.035
    nx=math.ceil((b-a)/.128)
    nz=math.ceil((1.573-.148)/.113)
    for i in (3,8,14):
        for j in (1,5,9):
            hit,p,n,f,obj,m=scene.ray_cast(d,Vector(q(a+(b-a)*(i+.5)/nx,Y+.350,.148+(1.573-.148)*(j+.5)/nz)),Vector((0,-1,0)),distance=.55)
            assert not hit or obj.name not in c.objects,(i,j,obj)
            passed+=1
    return {"physical_bays":6, "mesh_objects":len([o for o in c.objects if o.type=="MESH"]), "rays":passed}


if __name__=="__main__":
    out=sys.argv[sys.argv.index("--")+1];scene=bpy.context.scene
    print("CUGB Jinshiping screen",check_jinshiping_screen(scene) if out=="verify" else apply_jinshiping_screen(scene),flush=True)
    if out!="verify":
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
