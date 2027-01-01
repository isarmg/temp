"""Yaolan/Zhongbei southwest corner: evidence-bounded freestanding outdoor display and low garden edge."""
import math, sys
import bpy, bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree

COL="摇篮路口西南 · 学16北角电子屏与低草缘"
P="学16北角087 · "
SRC="校方085/6664833 l、086/6664832 b、087/6664831 f三站；非测绘，不复刻临时画面。"
# Model-local visual fit to B028 northeast corner (114.745,105.754).
CENTER=Vector((113.7,108.7,0.0))
N=Vector((math.sin(math.radians(58)),math.cos(math.radians(58)),0.))
U=Vector((N.y,-N.x,0.))
EDGE=tuple(Vector((x,y,0)) for x,y in ((109.80,110.60),(110.65,110.64),(112.09,110.68),(113.12,110.53),(113.60,110.11),(114.10,109.47),(114.78,108.50)))
B0=-.026
GZ=.12
CZ=.14
WZ=.05
TOP=5.00
BOT=2.12
WIDTH=4.35
MATERIALS={
"grass":"学10西路107 · 连续草地",
"curb":"学10西路107 · 连续低灰石缘",
"wood":"学10西路107 · 透空木栅竖条 · 暖旧木",
"walk":"摇篮路口 · 宣传栏 · 灰青铺面",
"stone":"096转角 · 实石短接板 · 中灰",
"metal":"摇篮路口 · 宣传栏 · 磨砂浅金属边",
"post":"中北 · 浅色拉丝金属",
"red":"摇篮路口 · 宣传栏 · 红底不复刻告示",
"recess":"自助图书馆 · 深色屏幕玻璃",
}
CURB=P+"连续低石缘"
WALK=P+"照片可辨短灰砖走道"
WOOD=P+"透空间隔竖木"
RAIL=P+"两条木横档"
BASE=P+"柱脚浅石座"
POST=P+"单宽金属柱"
FRAME=P+"银灰箱体与边框"
SCREEN=P+"抽象红显示面（不复刻画面）"
VENT=P+"两处窄暗槽"
GROUND=P+"连续草地"
NAMES=(GROUND,CURB,WALK,WOOD,RAIL,BASE,POST,FRAME,SCREEN,VENT)

class Parts:
    def __init__(self):self.v=[];self.f=[]
    def add(self,v,f):
        q=len(self.v);self.v.extend([tuple(z) for z in v]);self.f.extend([tuple(q+i for i in p) for p in f])
    def slab(self,poly,z0,z1):
        # Polygon consists of simple XY contour; tessellate cap and share exact rim vertices.
        if len(poly)<3:raise ValueError("polygon")
        pts=[Vector((p.x,p.y,0.)) for p in poly]
        idx={tuple(p):i for i,p in enumerate(pts)}
        tris=[tuple(p if isinstance(p,int) else idx[tuple(p)] for p in tr) for tr in tessellate_polygon([pts])]
        n=len(pts)
        self.add([(p.x,p.y,z) for z in (z0,z1) for p in pts],
                 [tuple(reversed(t)) for t in tris]+[tuple(i+n for i in t) for t in tris]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    def box(self,p,u,n,w,d,z0,z1):
        self.slab([p+u*x+n*y for x,y in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))],z0,z1)
    def emit(self,c,name,material):
        me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,name
        bm.to_mesh(me);bm.free()
        ob=bpy.data.objects.new(name,me);c.objects.link(ob);me.materials.append(bpy.data.materials[MATERIALS[material]])
        ob["依据"]=SRC;return ob

def left(v):return Vector((-v.y,v.x,0.))
def normal_at(i):
    if i==0:return left((EDGE[1]-EDGE[0]).normalized())
    if i==len(EDGE)-1:return left((EDGE[-1]-EDGE[-2]).normalized())
    a=left((EDGE[i]-EDGE[i-1]).normalized());b=left((EDGE[i+1]-EDGE[i]).normalized());s=(a+b).normalized()
    return s/s.dot(a)
def parallel(d):return [v+normal_at(i)*d for i,v in enumerate(EDGE)]
def ribbon(g,a,b,z0,z1):
    g.slab(parallel(a)+list(reversed(parallel(b))),z0,z1)
def samples():
    seg=[(b-a).length for a,b in zip(EDGE,EDGE[1:])]
    total=sum(seg);N=int(total/.158)+1
    for i in range(N):
        t=.08+(total-.16)*i/(N-1)
        for j,l in enumerate(seg):
            if t<=l:
                u=(EDGE[j+1]-EDGE[j]).normalized()
                # The point is just inside the stone edge.
                yield EDGE[j]+u*t-left(u)*.09,u
                break
            t-=l

def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SRC
    c["范围"]="只补学16北角同一屏、照片所见短绿边、低木栅、短灰砖带；不补未定位的花池、楼门、乔木、车辆、广告小字或主路。"
    g=Parts();g.slab([*EDGE,Vector((114.93,106.33,0)),Vector((109.80,106.36,0))],B0,GZ);g.emit(c,GROUND,"grass")
    g=Parts();ribbon(g,0,.14,B0,CZ);g.emit(c,CURB,"curb")
    g=Parts();ribbon(g,.14,1.43,B0,WZ);g.emit(c,WALK,"walk")
    g=Parts()
    for p,u in samples():
        n=left(u);w=.058;d=.040
        ring=[(-w/2,GZ-.006),(w/2,GZ-.006),(w/2,.392),(0,.435),(-w/2,.392)]
        vs=[(p+u*x+n*y+Vector((0,0,z))) for y in (-d/2,d/2) for x,z in ring]
        m=len(ring);faces=[tuple(range(m)),tuple(reversed(range(m,2*m)))]+[(i,(i+1)%m,(i+1)%m+m,i+m)for i in range(m)]
        g.add(vs,faces)
    g.emit(c,WOOD,"wood")
    g=Parts()
    for lo,hi in ((.192,.225),(.307,.341)):
        ribbon(g,-.124,-.084,lo,hi)
    g.emit(c,RAIL,"wood")
    # One genuine broad support, not two legs or temporary sign frame.
    g=Parts();g.box(CENTER,U,N,1.27,.90,GZ-.008,.199);g.emit(c,BASE,"stone")
    g=Parts()
    ellipse=[CENTER+U*(.415*math.cos(i*math.tau/32))+N*(.255*math.sin(i*math.tau/32)) for i in range(32)]
    g.slab(ellipse,.191,BOT+.008);g.emit(c,POST,"post")
    # Rear shell and front bezel with two real apertures; screen front is just
    # inside the bezel. The two side strips are separated around the dark ports.
    g=Parts();g.box(CENTER-N*.105,U,N,WIDTH,.16,BOT,TOP)
    for lo,hi in ((BOT,BOT+.145),(TOP-.145,TOP)):
        g.box(CENTER+N*.055,U,N,WIDTH,.16,lo,hi)
    Z0,Z1=BOT+.145,TOP-.145
    for side in (-1,1):
        mid=side*(WIDTH/2-.165)
        for a,b,z0,z1 in ((-.165,.165,Z0,3.24),(-.165,.165,3.81,Z1),(-.165,-.055,3.24,3.81),(.055,.165,3.24,3.81)):
            g.box(CENTER+U*(mid+(a+b)/2)+N*.055,U,N,b-a,.16,z0,z1)
    g.emit(c,FRAME,"metal")
    g=Parts();g.box(CENTER+N*.121,U,N,WIDTH-.66,.023,Z0+.009,Z1-.009);g.emit(c,SCREEN,"red")
    g=Parts()
    for side in (-1,1):
        g.box(CENTER+U*(side*(WIDTH/2-.165))+N*.042,U,N,.109,.025,3.24,3.81)
    g.emit(c,VENT,"recess")
    bpy.context.view_layer.update()
    return check(s)

def check(s):
    c=bpy.data.collections[COL]
    assert set(o.name for o in c.objects)==set(NAMES)
    assert c["依据"]==SRC
    for o in c.objects:
        assert o.type=="MESH" and not o.hide_render and not o.library and o["依据"]==SRC
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        bm.free()
        assert all(109.3<=v.co.x<=116.8 and 106.1<=v.co.y<=112.4 for v in o.data.vertices),o.name
    bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
    bv={n:BVHTree.FromObject(s.objects[n],d) for n in NAMES}
    rays=0
    def own(n,p,dir,dist):
        nonlocal rays
        hit,_,_,_=bv[n].ray_cast(p,dir,dist);assert hit is not None,(n,tuple(p));rays+=1;return hit
    def scene_hit(p,z,expected):
        nonlocal rays
        a,t,_,_,o,_=s.ray_cast(d,Vector((p.x,p.y,z)),Vector((0,0,-1)),distance=z+.1)
        assert a and o.name==expected,(tuple(p),o.name if a else None);rays+=1;return t
    for p,u in samples():
        n=left(u)
        assert abs(own(WOOD,p+Vector((0,0,.7)),Vector((0,0,-1)),.6).z-.435)<.001
        for z in (.207,.325):own(RAIL,p+n*.15+Vector((0,0,z)),-n,.3)
    ps=list(samples());gaps=0
    for (a,ua),(b,ub) in zip(ps,ps[1:]):
        p=(a+b)/2;n=left((ua+ub).normalized())
        hit,_,_,_=bv[WOOD].ray_cast(p+n*.15+Vector((0,0,.375)),-n,.3)
        assert hit is None,(tuple(p),hit);gaps+=1
    for i,(p,q) in enumerate(zip(EDGE,EDGE[1:])):
        t=(p+q)/2;n=left((q-p).normalized())
        for name,a,z in ((GROUND,-.24,GZ),(CURB,.07,CZ),(WALK,.65,WZ)):
            v=t+n*a
            k=own(name,v+Vector((0,0,.8)),Vector((0,0,-1)),1.)
            assert abs(k.z-z)<.001,(name,k.z)
    # Screen normal probes: visible face is independent of metal shell.
    for u in (-1.63,0.,1.63):
        for z in (2.45,3.55,4.75):
            p=CENTER+U*u+N*.65+Vector((0,0,z))
            a,t,_,_,ob,_=s.ray_cast(d,p,-N,distance=1.1)
            assert a and ob.name==SCREEN,(u,z,ob.name if a else None);rays+=1
    for sd in (-1,1):
        p=CENTER+U*(sd*(WIDTH/2-.165))+N*.65+Vector((0,0,3.53))
        a,t,_,_,ob,_=s.ray_cast(d,p,-N,distance=1.1)
        assert a and ob.name==VENT,(sd,ob.name if a else None);rays+=1
    # Three independently anchored approximate model camera positions verify actual
    # overall-scene line-of-sight, not only the new collection in isolation.
    view_rays=0
    for eye in ((130.4,118.8,1.60),(115.6,112.0,1.65),(121.0,130.1,1.60)):
        eye=Vector(eye)
        for u in (-1.5,0,1.5):
            p=CENTER+U*u+N*.14+Vector((0,0,3.55));delta=p-eye
            a,t,_,_,o,_=s.ray_cast(d,eye,delta.normalized(),distance=delta.length+.04)
            assert a and o.name==SCREEN,(tuple(eye),u,o.name if a else None)
            view_rays+=1
    # One solid post sits on stone, touches rear body.
    for u in (-.20,0,.20):
        p=CENTER+U*u
        own(POST,p+Vector((0,0,2.45)),Vector((0,0,-1)),.5)
        own(BASE,p+Vector((0,0,.4)),Vector((0,0,-1)),.4)
    # Keep old public travel lanes, old building and around the short boundary.
    for x,y in ((126,112),(132,111),(133,118),(125,120),(119,115),(111,114),(112,104),(109,106.1),(116.9,108.4)):
        a,t,_,_,ob,_=s.ray_cast(d,Vector((x,y,1)),Vector((0,0,-1)),distance=1.1)
        assert a and ob.name not in NAMES,(x,y,ob.name if a else None);rays+=1
    # Full-scene neighbouring BVH comparison. Two explicitly named lower/reference
    # layers are non-obstacles: the supporting ground and satellite aligned sheet.
    excluded={"OSM 校园地表","S2B_50TMK_20260923_0_L2A"}
    candidate_pairs=0
    for new in c.objects:
        pts=[new.matrix_world@Vector(v) for v in new.bound_box]
        lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)]
        for old in s.objects:
            if old.type!="MESH" or old.name in NAMES or old.name in excluded or old.hide_render:continue
            bb=[old.matrix_world@Vector(v) for v in old.bound_box]
            if any(max(v[i] for v in bb)<lo[i] or min(v[i] for v in bb)>hi[i] for i in range(3)):continue
            eo=old.evaluated_get(d)
            if not eo.data.polygons:continue
            other=BVHTree.FromPolygons([eo.matrix_world@v.co for v in eo.data.vertices],[tuple(p.vertices) for p in eo.data.polygons])
            overlap=bv[new.name].overlap(other)
            if overlap and new.name==GROUND and old.name in (
                "学16北角花池087 · 北石池四边","学16北角花池087 · 两池深栽培面"):
                # Only the later, exact 0.5mm planter-to-previous-grass
                # supporting contact is physical and intended. Never exclude
                # arbitrary planter entities or the previous screen structure.
                from refine_dorm16_ne_planters087 import display_support_contact
                assert display_support_contact(s,new,old),(new.name,old.name)
            else:
                assert not overlap,(new.name,old.name)
            candidate_pairs+=1
    return dict(editable_closed_meshes=len(NAMES),single_support=1,real_pickets=len(ps),real_open_gap_probes=gaps,physical_probes=rays,independent_view_rays=view_rays,nearby_old_bvh_pairs=candidate_pairs,unknown_display_content_omitted=True,old_road_and_building_untouched=True,material_reuse=True)

if __name__=="__main__":
    sc=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args and args[0]!="verify":
        print(apply(sc));bpy.ops.wm.save_as_mainfile(filepath=args[0],compress=True)
    else:print(check(sc))
