"""B009 north-facing western head i11: only five independently resolved upper windows.
2022 sign ceremony, campus pano 065/r and 068/b; no highest row guess.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teach2_nw_wing import edge,LOW_WINDOWS
from refine_teach10_north_upper import CUBE
COL='B009 · 西短翼朝北实景中上两排'
MARK='B009西短翼朝北上部实景'
LO,HI=3.797,10.72
PALE0,PALE1=.94,8.58
ROWS=((5.88,LOW_WINDOWS),(9.08,LOW_WINDOWS[:2]))
WINW,WINH=1.84,1.57
def apply_teach2_nw_upper_2027(scene,layers):
    r,=[o for o in scene.objects if o.get('档案编号')=='B009'];assert r.get('地图ID')=='w171762556'
    e=edge(layers);assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);r.users_collection[0].children.link(c)
    c['证据']='2022淼园揭牌212400；2023索引065/r和068/b独立机位；西口题石、道路与原i11锚定'
    c['精度']='仅两排可辨五窗及灰中板红端墙、两个可辨削角窗裙。最高排、遮挡轴、其余面及全部旧低窗不改'
    mats={
       'red':bpy.data.materials['教2西翼北 · red'],
       'pale':bpy.data.materials['教2北 · 灰米浅板'],
       'trim':bpy.data.materials['教2北 · 浅灰窗裙与腰线'],
       'frame':bpy.data.materials['教2北 · 暗灰墨色金属框'],
       'glass':bpy.data.materials['教2北 · 反树影灰蓝玻璃'],
       'dark':bpy.data.materials['教2北 · 灰黑窗内止口']}
    inv=r.matrix_world.inverted()
    def meshes(label,key,vv,ff):
        name='教2西翼北上 · '+label;m=bpy.data.meshes.new(name);m.from_pydata([inv@Vector(p)for p in vv],[],ff);m.update()
        bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
        m.materials.append(mats[key]);o=bpy.data.objects.new(name,m);c.objects.link(o);o.parent=r;o[MARK]=True;o['材质键']=key
    def box(label,key,a,b,d0,d1,z0,z1):
        assert a<b and d0<d1 and z0<z1
        vv=[e.p(s,d,z)for z in(z0,z1)for s,d in((a,d0),(b,d0),(b,d1),(a,d1))]
        meshes(label,key,vv,CUBE)
    box('西侧红端实墙','red',.05,PALE0,.015,.17,LO,HI)
    box('东侧红端实墙','red',PALE1,e.l-.05,.015,.17,LO,HI)
    cuts=sorted({LO,HI}|{z+d*WINH/2 for z,ss in ROWS for d in(-1,1)})
    for i,(z0,z1) in enumerate(zip(cuts,cuts[1:])):
        ss=next((ss for z,ss in ROWS if z-WINH/2<(z0+z1)/2<z+WINH/2),())
        cur=PALE0
        for j,(a,b) in enumerate([(s-WINW/2,s+WINW/2)for s in ss]+[(PALE1,PALE1)]):
            if a>cur:box(f'灰中板条{i+1}.{j+1}','pale',cur,a,.018,.206,z0,z1)
            cur=b
    for i,(z,ss)in enumerate(ROWS):
        p,q=z-WINH/2,z+WINH/2
        for j,s in enumerate(ss):
            a,b=s-WINW/2,s+WINW/2;tag=f'层{i+1}轴{j+1} · '
            box(tag+'暗止口','dark',a,b,.024,.072,p,q)
            box(tag+'灰蓝玻璃','glass',a+.031,b-.031,.112,.157,p+.035,q-.035)
            for k,x in enumerate((a+.035,s,b-.035)):box(tag+f'竖梃{k+1}','frame',x-.025,x+.025,.158,.195,p,q)
            for k,zz in enumerate((p+.025,q-.025,z+.32)):box(tag+f'横梃{k+1}','frame',a,b,.158,.195,zz-.025,zz+.025)
            box(tag+'浅石窗台','trim',a-.035,b+.035,.102,.23,p-.072,p)
    # The clear two broad chamfered rectangular relief skirts below the higher row.
    for j,s in enumerate(LOW_WINDOWS[:2]):
        z=7.53;w=1.77;h=.76
        def ring(w,h,t):
            return [(-w/2+t,-h/2),(w/2-t,-h/2),(w/2,-h/2+t),(w/2,h/2-t),(w/2-t,h/2),(-w/2+t,h/2),(-w/2,h/2-t),(-w/2,-h/2+t)]
        a=ring(w,h,.10);b=ring(w-.11,h-.10,.075);v=[]
        for d in(.203,.243):
            for q in(a,b):v.extend(e.p(s+x,d,z+y)for x,y in q)
        faces=[]
        for i in range(8):
            n=(i+1)%8
            faces.extend(((i,n,n+8,i+8),(i+16,i+24,n+24,n+16),(i,i+16,n+16,n),(i+8,n+8,n+24,i+24)))
        meshes(f'明确浅灰削角窗裙{j+1}','trim',v,faces)
    bpy.context.view_layer.update()
    return check_teach2_nw_upper_2027(scene,layers)
def check_teach2_nw_upper_2027(scene,layers):
    bpy.context.view_layer.update();r,=[o for o in scene.objects if o.get('档案编号')=='B009'];e=edge(layers);n=Vector((e.nx,e.ny,0));dg=bpy.context.evaluated_depsgraph_get()
    parts=list(bpy.data.collections[COL].objects);assert len(parts)>=55
    wall=BVHTree.FromPolygons([r.matrix_world@v.co for v in r.data.vertices],[tuple(p.vertices)for p in r.data.polygons]);vv=[];ff=[];support=0
    for o in parts:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(x.is_manifold for x in bm.edges) and bm.calc_volume(signed=False)>0,bm.calc_volume();bm.free()
        assert o.parent==r and o.get(MARK)
        off=len(vv);vs=[o.matrix_world@v.co for v in o.data.vertices];vv.extend(vs)
        for p in o.data.polygons:ff.append(tuple(off+i for i in p.vertices))
        for v in vs:
            q,*_=wall.ray_cast(v+n*.5,-n);assert q is not None
            d=(v-q).dot(n);assert .012<d<.25 and LO-.002<v.z<HI+.002,(o.name,d,v.z)
            support+=1
    new=BVHTree.FromPolygons(vv,ff)
    def hit(s,z,key):
        ok,p,_,_,o,_=scene.ray_cast(dg,e.p(s,.8,z),-n,distance=.8)
        assert ok and o.get(MARK) and o['材质键']==key,(s,z,key,o.name if o else None)
    rays=0
    for z,ss in ROWS:
        for s in ss:
            for x in (s-.36,s+.36):
                for zz in(z-.35,z+.52):hit(x,zz,'glass');rays+=1
            hit(s,z,'frame');rays+=1
    for s in(10.1,12.2,14.6):
        for z in(5.3,8.3,10.3):hit(s,z,'red');rays+=1
    for s in LOW_WINDOWS[:2]:
        hit(s,7.53+.355,'trim');rays+=1
    for s,z in((2.1,2.42),(4.72,3.63),(7.34,12.24)):
        assert new.ray_cast(e.p(s,.8,z),-n)[0]is None
    return dict(new_meshes=len(parts),confirmed_windows=5,support=support,actual_scene_rays=rays,old_low_high_unchanged=3,wall_area_m2=round((e.l-.1)*(HI-LO),2))
