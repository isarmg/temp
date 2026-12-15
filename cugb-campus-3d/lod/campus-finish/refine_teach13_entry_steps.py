"""Replace only two existing B011 stair systems; no additional exterior objects."""
from dataclasses import dataclass
import bmesh
import bpy
from mathutils import Vector
from build_east_gate import Batches
from refine_teaching_east import Edge

MARK="B011出入口踏步校正"
BOTTOM=-.027


@dataclass(frozen=True)
class Entry:
    tag: str
    apron: str
    glass: str
    jamb: str
    width: float
    hand_inset: float
    base: float
    rise: float
    landing: float
    going: float
    rail: str=""
    count: int=8
    @property
    def top(self):return self.base+self.rise*self.count
    @property
    def nose(self):return self.landing+(self.count-1)*self.going
    def leading(self,k):return self.nose-(k-1)*self.going
    def top_at(self,k):return self.base+self.rise*k
    @property
    def landing_front(self):return self.leading(self.count)


NORTH=Entry("北大堂入口","北侧门前短灰石平台","北面：大堂连续落地玻璃","北面：大堂玻璃金属梃",
            28.58,.13,.2485,.155,.84,.30)
EAST=Entry("东侧侧门","东侧入口局部灰石前场","东侧阶上双开 玻璃门组","东侧玻璃门扇铝竖梃",
           6.70,.18,.182,.164,1.04,.295,"东侧阶梯斜扶手")


def placements(layers):
    b,=[x for x in layers["buildings"] if x["archive_code"]=="B011"]
    source=b["polygon"][0]
    n=Edge(source[3],source[0],1)
    e=Edge(source[1],source[0],-1)
    return ((NORTH,n,n.l/2),(EAST,e,e.l*.51))


def find(root,key):
    results=[o for o in root.children if o.name==key]
    assert len(results)==1,(key,len(results))
    return results[0]


def prism(e,b,key,material,x0,x1,section):
    # Extruded one-piece profile with continuous overlaps; normals are recalculated below.
    n=len(section)
    points=[e.p(x,d,z) for x in (x0,x1) for d,z in section]
    faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    b.surf(key,material,points,faces)


def set_mesh(o,b):
    vs=[]; fs=[]; mtls=[]; styles=[]
    inv=o.matrix_world.inverted()
    for (_,mat),(v,f) in b.registry.items():
        base=len(vs);vs.extend(inv@Vector(p) for p in v)
        fs.extend(tuple(base+j for j in p) for p in f)
        if mat not in mtls:mtls.append(mat)
        styles.extend([mtls.index(mat)]*len(f))
    m=bpy.data.meshes.new(o.name+" · 八级修订");m.from_pydata(vs,[],fs);m.update()
    for mat in mtls:m.materials.append(mat)
    for i,p in zip(styles,m.polygons):p.material_index=i
    bm=bmesh.new()
    try:
        bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m)
    finally:bm.free()
    m.update()
    o.data=m
    o[MARK]=True


def profile(p, bottom, shift=0):
    line=[(-.015,bottom),(p.nose,bottom),(p.nose,p.base+shift)]
    for k in range(1,p.count+1):
        v=p.leading(k); z=p.top_at(k)+shift
        line.append((v,z))
        if k<p.count:line.append((p.leading(k+1),z))
    line.append((-.015,p.top+shift))
    return line


def feet(p):
    yield p.nose+.15,p.base
    for k in range(1,p.count):
        yield p.leading(k)-p.going*.51,p.top_at(k)
    yield p.landing*.81,p.top
    yield p.landing*.43,p.top


def seat_apron(ob,base):
    mat=ob.matrix_world.copy();inv=mat.inverted()
    lo=min((mat@v.co).z for v in ob.data.vertices)
    hi=max((mat@v.co).z for v in ob.data.vertices)
    assert abs(hi-base)<.002
    for v in ob.data.vertices:
        pt=mat@v.co
        if pt.z<lo+.002: pt.z=BOTTOM; v.co=inv@pt
    ob.data.update()


def seat_door(ob,threshold):
    m=ob.matrix_world.copy();inv=m.inverted()
    levels=[(m@v.co).z for v in ob.data.vertices]
    oldbottom,head=min(levels),max(levels)
    assert head>threshold+1.8
    for v in ob.data.vertices:
        world=m@v.co
        f=(world.z-oldbottom)/(head-oldbottom)
        world.z=threshold+f*(head-threshold)
        v.co=inv@world
    ob.data.update()


def apply_teach13_entry_steps(scene,parent,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B011"]
    assert root["地图ID"]=="w244249221" and not root.get(MARK)
    bpy.context.view_layer.update()
    silver=find(root,"西入口 · 门扇金属竖梃").data.materials[0]
    navy=find(root,"东侧阶梯斜扶手").data.materials[0]
    for spec,e,center in placements(layers):
        body=find(root,spec.tag+" · 台阶")
        trim=find(root,spec.tag+" · 踏沿")
        rail=find(root,spec.rail) if spec.rail else None
        stone=body.data.materials[0];tread=trim.data.materials[0]
        left,right=center-spec.width*.5,center+spec.width*.5
        shell=Batches(None);details=Batches(None);rail_mesh=Batches(None) if rail else details
        prism(e,shell,"monolith",stone,left,right,profile(spec,BOTTOM))
        # The stair edges are dark cheek strips in both opposite photo sides.
        for x0,x1 in ((left-.008,left+.185),(right-.185,right+.008)):
            prism(e,details,"cheek",navy,x0,x1,profile(spec,spec.base-.007,.002))
        for k in range(1,spec.count+1):
            e.box(details,"nosing",tread,center,spec.leading(k)-.028,spec.top_at(k)-.012,
                  spec.width-.390,.060,.024)
        for x in (left+spec.hand_inset,right-spec.hand_inset):
            stations=list(feet(spec))
            d1,z1=stations[0]; d2,z2=stations[-2]
            points=[]
            for i,(d,z) in enumerate(stations):
                a=min(1,max(0,(d1-d)/(d1-d2)))
                rail_z=z1+(z2-z1)*a+.875
                e.tube(rail_mesh,"upright",silver,(x,d,z-.006),(x,d,rail_z),.015,.015,10)
                points.append((x,d,rail_z))
            e.tube(rail_mesh,"sloping",silver,points[0],points[-2],.028,.028,12)
            e.tube(rail_mesh,"upper",silver,points[-2],points[-1],.028,.028,12)
        set_mesh(body,shell);set_mesh(trim,details)
        if rail:set_mesh(rail,rail_mesh)
        seat_apron(find(root,spec.apron),spec.base)
        for k in (spec.glass,spec.jamb):seat_door(find(root,k),spec.top)
    root[MARK]="校方064东侧门和072北大堂均为八个可数踏步；高差、级高为视觉估设。西侧入口和南面未改。"
    return {"north_risers":NORTH.count,"east_risers":EAST.count,"north_top":NORTH.top,"east_top":EAST.top}
