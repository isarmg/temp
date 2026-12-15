"""B016. Side stairways, service openings and landings adjacent to the south terrace.
Derived from the CUGB 004/f, 005/l, 008/f,l, 009/b and 010/b panoramas.
Run only after refine_library_returns; the original stair, central doorway and lettering are not edited.
"""
import sys
from pathlib import Path
from math import pi, cos, sin
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_east import FOOT, MATS, FACES, frame
from refine_library_returns import COL as SOUTH

COL="B016 · 图书馆 | 南平台双向侧阶及下层门窗"
SOURCE="西：004/f 6664914、005/l 6664913；东：010/b 6664908、009/b 6664909；平台：008/f,l 6664910"
KEY="B016 · 南平台侧向通行口"
PREFIX="B016台 · "
OLD=("大阶翼墙","石栏压顶")
FLOOR=-.06
DECK=2.16
JAMB=7.10
NORTH=7.43
SOUTH_EDGE=10.50
RUN=.329
STEP=(DECK-FLOOR)/18
TOP=17.56
BREAK=TOP+8*RUN
START=BREAK+1.49
END=START+10*RUN


def open_passage(scene,root,v,y):
    # End only the two side-wall slabs and their caps at the inner cheek.
    # Basis is left intact. Lowering KEY to zero restores the old shape, including bevels.
    for name in OLD:
        ob=scene.objects["B016 · "+name]
        assert ob.parent==root and len(ob.data.vertices)==16 and not ob.data.shape_keys
        assert ob.data.users==1
        basis=ob.shape_key_add(name="Basis",from_mix=False)
        key=ob.shape_key_add(name=KEY,from_mix=False)
        inv=ob.matrix_local.inverted()
        cnt=0
        for i,p in enumerate(basis.data):
            q=ob.matrix_local@p.co
            dist=-q.dot(v)-y
            if dist<.03:continue
            assert abs(dist-10.62)<.001
            key.data[i].co=inv@(q+v*(dist-JAMB))
            cnt+=1
        assert cnt==8
        key.value=1.


class Terrace:
    def __init__(self,scene,col,side,code):
        self.root,self.u,self.v,self.x,self.y=frame(scene)
        self.side,self.col,self.code=side,col,code
        self.edge=.45*self.x+2.775
        self.jobs={}
    def xyz(self,a,d,z):
        return self.u*(self.side*a)-self.v*(self.y+d)+Vector((0,0,z))
    def emit(self,key,mat,verts,faces):
        V,F=self.jobs.setdefault((key,mat),([],[]))
        i=len(V)
        V.extend(verts)
        F.extend(tuple(i+j for j in f) for f in faces)
    def slab(self,key,mat,a,b,d0,d1,z0,z1,z2=None,z3=None):
        # Linear top and bottom slopes, a is always closer to the centre than b.
        if z2 is None:z2=z0
        if z3 is None:z3=z1
        assert a<b and d0<d1 and z0<z1 and z2<z3,(key,a,b,d0,d1,z0,z1)
        points=[self.xyz(x,d,z) for za,zb in ((z0,z2),(z1,z3))
                for x,d,z in ((a,d1,za),(b,d1,zb),(b,d0,zb),(a,d0,za))]
        faces=FACES if self.side==1 else [tuple(reversed(f)) for f in FACES]
        self.emit(key,mat,points,faces)
    def pipe(self,key,a,b,r=.033,n=12):
        p=self.xyz(*a);q=self.xyz(*b)
        w=(q-p).normalized()
        u=w.orthogonal().normalized()
        v=w.cross(u)
        points=[end+r*(cos(j*2*pi/n)*u+sin(j*2*pi/n)*v) for end in (p,q) for j in range(n)]
        faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
        self.emit(key,"steel",points,faces)
    def finish(self):
        out=[0,0,0]
        for (key,mat),(points,polys) in self.jobs.items():
            name=PREFIX+self.code+key
            data=bpy.data.meshes.new(name)
            data.from_pydata(points,[],polys)
            assert not data.validate()
            data.update()
            data.materials.append(bpy.data.materials["立面 · "+MATS[mat]])
            ob=bpy.data.objects.new(name,data)
            ob.parent=self.root
            self.col.objects.link(ob)
            ob["立面归属"]="B016"
            ob["判断依据"]=SOURCE
            ob["估测"]=True
            if key in {"磨石压沿","平台门挑檐","窗洞石框","踏步前沿","上层收边"}:
                bevel=ob.modifiers.new("磨边","BEVEL")
                bevel.width=.004
                bevel.segments=2
                bevel.limit_method="ANGLE"
            out[0]+=1
            out[1]+=len(points)
            out[2]+=len(polys)
        return out


def stair(g):
    S=g.slab
    # Walk uphill from the end of the lower flight towards the existing platform.
    S("上平台接板","sill",g.edge,TOP,NORTH,SOUTH_EDGE,FOOT,DECK)
    for label,start,count,z in (("上段踏步",TOP,8,DECK),("下段踏步",START,10,FLOOR+STEP*10)):
        for i in range(count):
            a=start+i*RUN
            b=a+RUN
            h=z-i*STEP
            S(label,"sill",a,b-.019,NORTH,SOUTH_EDGE,FOOT,h)
            S(label,"sill",b-.019,b,NORTH,SOUTH_EDGE,FOOT,h-.026)
            S("踏步前沿","ivory",b-.019,b,NORTH,SOUTH_EDGE,h-.026,h)
    S("中段休息台","sill",BREAK,START,NORTH,SOUTH_EDGE,FOOT,FLOOR+10*STEP)
    mid=FLOOR+10*STEP
    for d0,d1,start in ((JAMB,NORTH,g.edge),(SOUTH_EDGE,10.83,g.edge-2.55)):
        L=((start,DECK),(TOP,DECK),(BREAK,mid),(START,mid),(END,FLOOR))
        d=(d0+d1)*.5
        for (a,z1),(b,z2) in zip(L,L[1:]):
            S("梯侧石墙","brown",a,b,d0,d1,FOOT,z1+.548,FOOT,z2+.548)
            S("磨石压沿","basalt",a,b,d0-.008,d1+.008,z1+.548,z1+.614,z2+.548,z2+.614)
            g.pipe("侧阶扶手",(a,d,z1+.889),(b,d,z2+.889),.041)
            n=max(1,round((b-a)/1.14))
            for j in range(n):
                t=(j+.22)/n
                x=a+t*(b-a)
                h=z1+t*(z2-z1)
                g.pipe("扶手支撑",(x,d,h+.596),(x,d,h+.89),.024)
        g.pipe("扶手支撑",(END-.077,d,FLOOR+.607),(END-.077,d,FLOOR+.92),.024)
    # At the inner end finish the narrow stone connection to the parapet.
    S("平台内接石","brown",g.edge-.08,g.edge,JAMB,NORTH,DECK,DECK+.548)


def service(g):
    S=g.slab
    x=g.edge
    # The service returns face outward, not forward. Keep the southern stair risers free.
    a,b=x+.077,x+.317
    left=.865
    top=2.623
    for d0,d1 in ((left,1.764),(2.605,3.042),(3.883,4.81),(6.08,6.24)):
        S("平台褐石幕面","brown",x,b,d0,d1,FOOT,top)
    for j,(d0,d1) in enumerate(((1.764,2.605),(3.042,3.883))):
        S("窗下裙板","brown",x,b,d0,d1,FOOT,.744)
        S("窗上砌板","brown",x,b,d0,d1,1.601,top)
        S("窗洞石框","basalt",x,a,d0,d1,.744,1.601)
        S("小窗深色边框","frame",a,a+.015,d0+.031,d1-.031,.775,1.566)
        S("下层小窗"+str(j+1),"g"+str((j+(1 if g.side==1 else 2))%4),a+.015,a+.037,d0+.068,d1-.068,.81,1.531)
        S("窗洞石框","basalt",a,b+.018,d0,d1,.744,.776)
    S("平台门上墙","brown",x,b,4.81,6.08,1.927,top)
    S("平台门暗部","shadow",x,a,4.81,6.08,FOOT,1.927)
    S("平台门玻璃","g5",a,a+.039,4.883,6.007,FLOOR+.042,1.872)
    for d in (4.851,6.039):
        S("平台门框","steel",a,a+.078,d-.039,d+.039,FLOOR,1.927)
    S("平台门框","steel",a,a+.078,4.81,6.08,1.867,1.927)
    S("平台门槛","sill",x,b+.043,4.81,6.08,FOOT,FLOOR+.042)
    S("平台门挑檐","brown",b-.025,b+.631,4.536,6.234,1.96,2.246)
    S("挑檐滴水","basalt",b+.608,b+.658,4.528,6.236,1.944,1.994)
    S("格栅暗衬","shadow",x,a,6.24,JAMB,FOOT,2.424)
    S("格栅过梁","brown",x,b,6.24,JAMB,2.424,top)
    for j in range(9):
        d=6.281+j*.096
        S("浅灰竖栅","light",b-.046,b+.024,d-.018,d+.018,FOOT,2.426)
    for z in (.20,.831,1.462,2.093,2.403):
        S("竖栅横档","steel",b-.083,b-.038,6.243,JAMB,z-.021,z+.021)
    S("上层收边","brown",x-.05,b+.026,left,JAMB,top,2.745)
    for d in (left+.08,2.429,3.853,5.283,6.975):
        g.pipe("平台短栏支点",(b-.124,d,2.725),(b-.124,d,2.993),.026)
    g.pipe("平台短栏",(b-.124,left,2.991),(b-.124,JAMB,2.991),.04)


def apply_library_terrace(scene,data=None):
    root,u,v,x,y=frame(scene)
    if COL in bpy.data.collections:
        c=bpy.data.collections[COL]
        assert c["批次"]=="B016-T-1" and all(o.name in scene.objects for o in c.objects)
        return dict(existing=True,objects=len(c.objects))
    assert bpy.data.collections[SOUTH]["批次"]=="B016-S-1"
    parent=scene.objects["B016 · 一层平台"].users_collection[0]
    c=bpy.data.collections.new(COL)
    parent.children.link(c)
    c["判断依据"]=SOURCE
    c["范围"]="南平台两侧短阶、扶手、上下接面和下层小窗/门/栅；不改中轴彩绘大阶及正门。"
    c["估测"]="按既有平台高度拟合，分级、尺寸、石材及格栅数量非测绘值；不补小字、标识或营业用途。"
    c["回退"]="隐藏本集合，将原大阶翼墙、石栏压顶上的“"+KEY+"”两个形态键值置零。"
    open_passage(scene,root,v,y)
    total=[0,0,0]
    for side,code in ((-1,"西"),(1,"东")):
        g=Terrace(scene,c,side,code)
        service(g)
        stair(g)
        total=[a+b for a,b in zip(total,g.finish())]
    c["批次"]="B016-T-1"
    return dict(zip(("objects","vertices","faces"),total))


if __name__=="__main__":
    out=Path(sys.argv[sys.argv.index("--")+1]).resolve()
    assert out!=Path(bpy.data.filepath).resolve()
    print("B016-T",apply_library_terrace(bpy.context.scene))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
