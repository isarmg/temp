"""B032 Academy Road east short wall: upper three confirmed groups only.
No reconstruction of historic commercial fronts, signage or doors.
"""
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from refine_b032_street_two_storeys import axes,point,make_boxes,objects,TOP,Z0,Z1,MARK as OLD_MARK
COL='B032 · 海业楼 | 学院路东短面上层'
MARK='B032东短面实景'
P=((507.428,309.976),(506.817,326.796))
GROUPS=((8.65,9.75,1),(11.35,12.90,2),(14.45,16.35,3))
LOW=4.75
def apply_b032_east_upper_2027(scene):
    root,templ,roof,label=objects(scene)
    assert abs(max((root.matrix_world@v.co).z for v in root.data.vertices)-TOP)<.001
    assert COL not in bpy.data.collections
    L=axes(P)[-1];assert 16.82<L<16.85
    c=bpy.data.collections.new(COL);root.users_collection[0].children.link(c)
    c['证据']='2020-03-11及2023-01-06学院路独立站位，非2026现测；只复原实见上层三组窗；底部历史门面未知不改'
    c['精度']='与原蓝色北街及东北切角同高，原足迹及屋面不变；窗宽/分格为视觉估计'
    blue=bpy.data.materials['B032街面实景 · 蓝色外墙']
    glass=bpy.data.materials['B032街面实景 · 灰蓝玻璃']
    white=bpy.data.materials.new('海业东短面 · 米白铝框');white.diffuse_color=(.72,.75,.73,1);white.use_nodes=True;white.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=white.diffuse_color
    dark=bpy.data.materials['B032街面实景 · 深灰窗框']
    a=.02;b=L-.02
    skin=[(a,b,LOW,Z0,-.015,.16),(a,b,Z1,TOP,-.015,.16)]
    last=a
    back=[];glz=[];frames=[]
    for u,v,k in GROUPS:
        skin.append((last,u,Z0,Z1,-.015,.16));last=v
        back.append((u,v,Z0,Z1,.07,.115))
        glz.append((u+.04,v-.04,Z0+.045,Z1-.045,.12,.146))
        for x in [u+.028,v-.028]+[u+(v-u)*j/k for j in range(1,k)]:
            frames.append((x-.025,x+.025,Z0,Z1,.146,.18))
        for z in (Z0+.026,Z1-.026,(Z0+Z1)/2+.10):
            frames.append((u,v,z-.025,z+.025,.146,.18))
    skin.append((last,b,Z0,Z1,-.015,.16))
    for label,mat,parts in [('蓝色连续实墙',blue,skin),('窗洞暗止口',dark,back),('退窗玻璃',glass,glz),('米白窗框与梃',white,frames)]:
        ob=make_boxes(c,'B032东短面 · '+label,P,parts,mat);del ob[OLD_MARK];ob[MARK]=label
    bpy.context.view_layer.update()
    return check_b032_east_upper_2027(scene)
def check_b032_east_upper_2027(scene):
    bpy.context.view_layer.update()
    root,templ,roof,label=objects(scene);c=bpy.data.collections[COL];objs=list(c.objects);assert len(objs)==4
    _,_,n,L=axes(P)
    old=BVHTree.FromPolygons([root.matrix_world@v.co for v in root.data.vertices],[tuple(p.vertices)for p in root.data.polygons])
    vv=[];ff=[];supports=0
    for o in objs:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=False)>0;bm.free()
        off=len(vv);vs=[o.matrix_world@v.co for v in o.data.vertices];vv.extend(vs)
        for p in o.data.polygons:ff.append(tuple(off+i for i in p.vertices))
        a,t,n,L=axes(P)
        for v in vs:
            q=v-a;u=q.dot(t);d=q.dot(n);z=q.z;assert -.005<u<L+.005 and -.02<d<.19 and LOW-.002<z<TOP+.002
            if z<TOP-.003:
                p,*_=old.ray_cast(point(P,u,z,.6),-n);assert p is not None and abs((p-a).dot(n))<.006
                supports+=1
    new=BVHTree.FromPolygons(vv,ff);dg=bpy.context.evaluated_depsgraph_get()
    def hit(u,z,key):
        ok,q,_,_,o,_=scene.ray_cast(dg,point(P,u,z,.55),-n,distance=.65)
        assert ok and o.get(MARK)==key,(u,z,key,o.name if o else None)
    rays=0
    for a,b,k in GROUPS:
        for j in range(k):
            u=a+(b-a)*(j+.5)/k
            for z in(Z0+.30,Z1-.22):hit(u,z,'退窗玻璃');rays+=1
        for u,z in((a+.03,(Z0+Z1)/2),((a+b)/2,Z1-.025)):hit(u,z,'米白窗框与梃');rays+=1
    for u in(1,3,5,7,10.5,13.7):
        for z in(5.1,6.9,8.8):hit(u,z,'蓝色连续实墙');rays+=1
    for u in(1,5,9,13,16):assert new.ray_cast(point(P,u,3.7,.55),-n)[0]is None
    return dict(editable_meshes=len(objs),upper_window_groups=len(GROUPS),wall_area_m2=round(L*(TOP-LOW),2),support=supports,world_rays=rays,lower_unchanged=5)
