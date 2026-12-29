"""B059 east outer short wall: visible 2026 brick finish and anchored window groups."""
import math,hashlib,struct
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL="学2楼 B059 · 东端临中北路外墙"
PREFIX="学2东外墙 · "
EDGE=((113.828,239.402),(113.132,261.928))  # South to north, outward +X
# From south toward north: only old visual windows available across two angles;
# the 2026 view confirms near-end cladding and updated frame character.
WINDOWS=((8.45,(2.18,5.12)),(13.10,(2.18,5.12,8.19)),(18.25,(2.18,5.12,8.19)))
SOURCE=("2026学校照片314450东端近角可见红砖、灰脚、檐与白窗；"
        "078/b、079/b及079/r旧实景辅助东面窗口相对位置，不核被树覆盖或后改开口。")

def root_for(scene,data):
    r=next(b for b in data["buildings"] if b.get("archive_code")=="B059");assert r["key"]=="w743552440"
    p=r["polygon"][0];assert (tuple(p[1]),tuple(p[0]))==EDGE
    root=next(o for o in scene.objects if o.get("档案编号")=="B059" and o.get("地图ID")==r["key"])
    h=max((root.matrix_world@v.co).z for v in root.data.vertices)
    assert 9.65<h<9.90
    return root,h

def signature(o):
    return hashlib.sha256(b"".join(struct.pack("<fff",*v.co) for v in o.data.vertices)+
                          b"".join(struct.pack("<"+"i"*len(f.vertices),*f.vertices) for f in o.data.polygons)).hexdigest()
A=Vector((*EDGE[0],0));V=Vector((*EDGE[1],0))-A;LEN=V.length;V.normalize();N=V.cross(Vector((0,0,1)))
def point(u,d,z):return A+V*u+N*d+Vector((0,0,z))
def material(name,c,existing=None):
    if existing and bpy.data.materials.get(existing):return bpy.data.materials[existing]
    m=bpy.data.materials.new(PREFIX+name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*c,1);p.inputs["Roughness"].default_value=.82
    return m

class Batch:
    def __init__(self):self.parts={}
    def geom(self,k,m,vs,fs):
        v,f,_=self.parts.setdefault(k,([],[],m));n=len(v);v.extend(vs);f.extend(tuple(i+n for i in q) for q in fs)
    def box(self,k,m,u,d,z,w,dep,h):
        vs=[tuple(point(u+a*w/2,d+b*dep/2,z+c*h/2)) for c in (-1,1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.geom(k,m,vs,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def tube(self,k,m,p0,p1,r):
        a,b=point(*p0),point(*p1);d=(b-a).normalized();x=d.cross(N if abs(d.dot(N))<.98 else V).normalized();y=d.cross(x).normalized()
        n=12;vs=[tuple(p+r*(x*math.cos(2*math.pi*i/n)+y*math.sin(2*math.pi*i/n))) for p in (a,b) for i in range(n)]
        fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.geom(k,m,vs,fs)
    def finish(self,c,r):
        for k,(v,f,m) in self.parts.items():
            me=bpy.data.meshes.new(PREFIX+k);me.from_pydata(v,[],f);me.update();me.materials.append(m)
            bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
            o=bpy.data.objects.new(PREFIX+k,me);c.objects.link(o)
            mx=o.matrix_world.copy();o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();o.matrix_world=mx
            o["依据"]=SOURCE

def apply_b059_east(scene,parent,data):
    assert not bpy.data.collections.get(COL)
    r,h=root_for(scene,data);col=bpy.data.collections.new(COL);(parent or scene.collection).children.link(col)
    col["图证"]=SOURCE;col["原体量签名"]=signature(r)
    m={
      "brick":material("暖红饰墙",(.44,.115,.065),"学2北墙 · 暖深红新漆"),
      "base":material("灰蓝勒脚",(.39,.41,.43),"廊道新灰蓝勒脚"),
      "eave":material("浅灰檐底",(.68,.67,.63),"浅色檐底"),
      "roof":material("深灰檐边",(.12,.14,.15),"薄深灰檐面"),
      "frame":material("银白更新框",(.75,.77,.73),"银白更新窗框"),
      "recess":material("暗槽",(.16,.12,.11),"廊道窗沿暗口"),
      "glass":material("灰蓝窗玻璃",(.20,.33,.38),"新窗灰蓝玻璃"),
      "blue":material("蓝色楼牌",(.045,.20,.39)),
      "white":material("楼牌浅底",(.82,.83,.78))
    }
    q=Batch();box=lambda n,mat,*args:q.box(n,m[mat],*args)
    box("暖红砖饰壳","brick",LEN/2,.039,(h+.01)/2,LEN-.06,.082,h-.025)
    box("灰蓝勒脚","base",LEN/2,.105,.34,LEN-.055,.15,.68)
    box("浅檐底","eave",LEN/2,.21,h-.145,LEN-.05,.49,.170)
    box("深灰檐边","roof",LEN/2,.27,h-.013,LEN-.035,.57,.113)
    for i,(u,zs) in enumerate(WINDOWS):
        for z in zs:
            w=1.63 if i<2 else 1.48;ht=1.62 if z>8 else 1.71
            box("可辨暗窗沿","recess",u,.086,z,w+.12,.074,ht+.11)
            box("可辨灰蓝玻璃","glass",u,.135,z,w,.034,ht)
            for d in (-w/2,.045,w/2):box("银白竖窗框","frame",u+d,.160,z,.058,.068,ht+.055)
            for d in (-ht/2,ht*.25,ht/2):box("银白横窗框","frame",u,.162,z+d,w+.075,.071,.052)
            box("浅灰窗台","eave",u,.175,z-ht/2-.08,w+.18,.19,.105)
            box("浅灰窗眉","eave",u,.169,z+ht/2+.08,w+.17,.18,.095)
    # The near northeast corner's blue/white plaque visibly reads number 2.
    # Text on blue portion is covered by tree; do not invent a literal label.
    u=LEN-1.47;z=6.68
    box("楼牌蓝底","blue",u,.094,z,1.12,.09,.43)
    box("楼牌右浅底","white",u+.35,.151,z,.38,.038,.39)
    pts=((.22,.105),(.27,.147),(.37,.147),(.43,.107),(.43,.044),
         (.39,-.005),(.24,-.112),(.24,-.132),(.45,-.132))
    for a,b in zip(pts,pts[1:]):
        q.tube("楼牌可辨数字2",m["blue"],(u+a[0],.180,z+a[1]),(u+b[0],.180,z+b[1]),.018)
    # The clear white downpipe at the photographed corner; do not reproduce security fixtures.
    x=LEN-.25
    q.tube("近角白色落水管",m["frame"],(x,.24,.36),(x,.24,h-1.26),.040)
    q.tube("近角白色落水管",m["frame"],(x,.24,h-1.26),(x,.43,h-.20),.040)
    q.finish(col,r);scene.view_layers[0].update()
    return col

def check_b059_east(scene,data):
    r,h=root_for(scene,data);c=bpy.data.collections[COL]
    assert signature(r)==c["原体量签名"] and all(o.type=="MESH" and o.parent==r for o in c.objects)
    bvh={o.name:BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                      [tuple(f.vertices) for f in o.data.polygons],all_triangles=False) for o in c.objects}
    def hit(u,z):
        a=point(u,1,z);b=point(u,-.03,z);out=[]
        for n,t in bvh.items():
            q=t.ray_cast(a,(b-a).normalized(),(b-a).length)
            if q[0] is not None:out.append((q[3],n))
        return min(out)[1] if out else ""
    count=0
    for u,zs in WINDOWS:
        for z in zs:
            assert hit(u+.24,z).startswith(PREFIX+"可辨灰蓝玻璃"),(u,z,hit(u+.24,z))
            count+=1
    for u in (2.2,5.,10.6,15.55):
        assert hit(u,4.2)==PREFIX+"暖红砖饰壳",(u,hit(u,4.2))
    for u in (-.4,LEN+.4):
        assert not hit(u,5.)
    return {"editable_mesh_groups":len(c.objects),"visible_window_probes":count,
            "solid_unconfirmed_wall_probes":4,"outside_probes":2,"east_edge_m":LEN}
