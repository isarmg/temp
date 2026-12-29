"""B012 recessed north wing returns i0/i2: red brick and glazed corner returns above z=6.44."""
from __future__ import annotations
import bpy,bmesh,hashlib,struct,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL="23g · 学19楼 · 成府路北凹部双回墙"
PREFIX="学19北凹部 · "
VG="B012 · 北内回墙上段旧窗遮罩"
MOD="B012 · 北内回墙上部旧示意窗停显"
Z0,ZTOP=6.44,44.75
SOURCE=("校方089/l与先前东墙模块已实取冬照从两向配准；"
        "红砖回墙、临外侧北翼的窄玻璃转角；下部受围墙树遮，不推测门、窗、地下附属。")

class Frame:
    def __init__(self,a,b):
        self.a=Vector((*a,0));self.v=Vector((*b,0))-self.a
        self.w=self.v.length;self.v.normalize();self.n=self.v.cross(Vector((0,0,1)))
    def p(self,u,d,z):return self.a+u*self.v+d*self.n+Vector((0,0,z))

def setup(scene,data):
    row=next(r for r in data["buildings"] if r.get("archive_code")=="B012");assert row["key"]=="w244249222"
    ring=row["polygon"][0];assert len(ring)==12
    fs=[Frame(v,u) for u,v in zip(ring,ring[1:]+ring[:1])]
    assert fs[0].n.x>.999 and fs[2].n.x<-.999
    assert 9.20<fs[0].w<9.24 and 7.73<fs[2].w<7.77
    r=next(o for o in scene.objects if o.get("档案编号")=="B012" and o.get("地图ID")==row["key"])
    return r,fs

def signature(o):
    raw=b"".join(struct.pack("<fff",*v.co) for v in o.data.vertices)+b"".join(
      struct.pack("<"+"i"*len(p.vertices),*p.vertices) for p in o.data.polygons)
    return hashlib.sha256(raw).hexdigest()
def material(name,c,existing):
    m=bpy.data.materials.get(existing)
    if m:return m
    m=bpy.data.materials.new(PREFIX+name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*c,1);p.inputs["Roughness"].default_value=.8
    return m

def mask_old(root,fs):
    old=next((o for o in root.children if "示意门窗" in o.name and o.type=="MESH"),None)
    if old is None:return 0
    assert not old.vertex_groups.get(VG) and not old.modifiers.get(MOD)
    pts=[old.matrix_world@v.co for v in old.data.vertices]
    def metric(pt,f):
        u=max(0.,min(f.w,(pt-f.a).dot(f.v)));q=f.p(u,0,0)
        return (pt.x-q.x)**2+(pt.y-q.y)**2
    sel=set();count=0
    for p in old.data.polygons:
        vs=[pts[j] for j in p.vertices]
        if min(v.z for v in vs)<Z0:continue
        c=sum(vs[1:],vs[0].copy())/len(vs)
        i=min(range(12),key=lambda k:metric(c,fs[k]))
        if i not in (0,2):continue
        f=fs[i];u=(c-f.a).dot(f.v)
        if not .035<u<f.w-.035 or not all(abs((v-f.a).dot(f.n))<.185 for v in vs):continue
        sel.update(p.vertices);count+=1
    if sel:
        existing={g.index for g in old.vertex_groups}
        assert not any(g.group in existing for i in sel for g in old.data.vertices[i].groups),"north return mask overlaps an existing face mask"
        g=old.vertex_groups.new(name=VG);g.add(sorted(sel),1.,"REPLACE")
        mod=old.modifiers.new(MOD,"MASK");mod.vertex_group=g.name;mod.invert_vertex_group=True;mod.use_smooth=False
    return count

class Batch:
    def __init__(self):self.parts={}
    def box(self,f,k,m,u,d,z,w,dep,h):
        v,faces,_=self.parts.setdefault(k,([],[],m));a=len(v)
        v.extend(tuple(f.p(u+x*w/2,d+y*dep/2,z+zz*h/2)) for zz in (-1,1) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)))
        faces.extend(tuple(a+i for i in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def finish(self,c,r):
        for k,(v,fs,m) in self.parts.items():
            me=bpy.data.meshes.new(PREFIX+k);me.from_pydata(v,[],fs);me.update();me.materials.append(m)
            bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
            o=bpy.data.objects.new(PREFIX+k,me);c.objects.link(o)
            mx=o.matrix_world.copy();o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();o.matrix_world=mx
            o["依据"]=SOURCE

def range_for(i,f):
    # The northern/outer wing corner is u=f.w for i0 and u=0 for i2.
    return (f.w-2.26,f.w-.10) if i==0 else (.10,2.43)
def build_face(i,f,g,m):
    a,b=range_for(i,f);w=b-a;u=(a+b)/2
    prefix="西翼回墙 i0 · " if i==0 else "东翼回墙 i2 · "
    box=lambda k,mat,*args:g.box(f,prefix+k,m[mat],*args)
    box("暖红砖整面","brick",f.w/2,.059,(Z0+ZTOP)/2,f.w-.045,.124,ZTOP-Z0)
    # Narrow glass return follows the corner only, leaving the larger brick slab plain.
    box("转角玻璃深灰背衬","bar",u,.142,(Z0+44.42)/2,w+.05,.274,44.42-Z0)
    for x in (a,b):box("深灰侧框","bar",x,.365,(Z0+44.42)/2,.12,.178,44.42-Z0)
    floors=[6.44,9.66,12.88,16.10,19.32,22.54,25.76,28.98,32.20,35.42,38.64,41.86,44.42]
    for k,(lo,hi) in enumerate(zip(floors,floors[1:])):
        mid=lo+.49*(hi-lo);p=w/2
        for j in range(2):
            x=a+(j+.5)*p
            for seg,(bot,top) in enumerate(((lo+.06,mid),(mid,hi-.13))):
                box("独立蓝灰转角玻璃","glass2" if (j+2*k+seg)%7==1 else "glass",
                    x,.335,(bot+top)/2,p-.052,.047,top-bot)
            box("银白细横梃","frame",x,.368,mid,p-.015,.035,.044)
        box("银白细竖梃","frame",u,.369,(lo+hi-.07)/2,.050,.042,hi-lo-.07)
        box("深灰楼际压边","bar",u,.392,hi-.075,w+.08,.257,.115)
    box("上端浅灰薄边","slab",f.w/2,.142,44.58,f.w-.14,.235,.104)

def apply_dorm19_north_returns(scene,parent,data):
    assert not bpy.data.collections.get(COL)
    r,fs=setup(scene,data);c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
    c["证据"]=SOURCE;c["原体量签名"]=signature(r);c["遮罩的原上层示意窗面"]=mask_old(r,fs)
    m={
      "brick":material("暖砖",(.45,.17,.105),"学19 暖红细砖"),
      "bar":material("暗灰",(.16,.17,.18),"学19 暗灰栏杆"),
      "slab":material("灰边",(.57,.57,.54),"学19 浅色水平带"),
      "frame":material("银白",(.73,.77,.76),"学19 白色铝窗框"),
      "glass":material("深青灰玻璃",(.17,.30,.36),"学19 阳台蓝灰窗玻璃"),
      "glass2":material("浅青灰玻璃",(.23,.36,.40),"学19 浅青变化玻璃")
    }
    g=Batch()
    for i in (0,2):build_face(i,fs[i],g,m)
    g.finish(c,r);scene.view_layers[0].update()
    return c

def check_dorm19_north_returns(scene,data):
    r,fs=setup(scene,data);c=bpy.data.collections[COL]
    assert signature(r)==c["原体量签名"] and len(r.data.vertices)==24
    assert all(o.type=="MESH" and o.parent==r for o in c.objects)
    old=next(o for o in r.children if "示意门窗" in o.name and o.type=="MESH")
    grp=old.vertex_groups.get(VG)
    if grp:
        sel={v.index for v in old.data.vertices if any(g.group==grp.index for g in v.groups)}
        assert all(not any(g.group!=grp.index for g in old.data.vertices[i].groups) for i in sel)
        assert len(sel)==4*c["遮罩的原上层示意窗面"]
    else:
        assert c["遮罩的原上层示意窗面"]==0
    bvh={o.name:BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                     [tuple(p.vertices) for p in o.data.polygons],all_triangles=False) for o in c.objects}
    def hit(i,u,z):
        f=fs[i];a,b=f.p(u,1,z),f.p(u,-.035,z);result=[]
        for n,t in bvh.items():
            q=t.ray_cast(a,(b-a).normalized(),(b-a).length)
            if q[0] is not None:result.append((q[3],n))
        return min(result)[1] if result else ""
    for i in (0,2):
        f=fs[i];a,b=range_for(i,f)
        for z in (7.22,17.,30.0,42.4):
            for u in (a+(b-a)*.22,a+(b-a)*.72):
                assert "独立蓝灰转角玻璃" in hit(i,u,z),(i,u,z,hit(i,u,z))
        for z in (10.,20.,33.,43.):
            assert "暖红砖整面" in hit(i,f.w/2,z),(i,z,hit(i,f.w/2,z))
        for z in (1.,4.,5.9):assert not hit(i,(a+b)/2,z)
    return {"editable_mesh_groups":len(c.objects),"glass_probes":16,"red_wall_probes":8,
            "preserved_lower_probes":6,"masked_old_quads":c["遮罩的原上层示意窗面"]}
