"""B029 southeast projecting wing south-facing tip i6 only.
Two photo-resolved upper rows; clear blank ground wall. Existing base/pipe/path untouched.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teaching_24 import Face
from refine_teach10_north_upper import CUBE
COL='B029 · 教4楼东翼南向实景双排窗'
MARK='B029东翼南短面实景'
MASK='教4南短翼已核双排（原模板保留）'
PREFIX='教4临路东端 · '
SAFE=('红砖主体面','炭灰石基','连续石腰带','浅石挑出檐口','石勒脚分层线')
AXES=(4.18,6.98,9.66)
WIDTHS=(1.40,1.68,1.42)
ROWS=(6.592,11.462)
HEIGHTS=(2.05,2.12)
def face(scene,layers):
    r,=[o for o in scene.objects if o.get('档案编号')=='B029']
    assert r.get('地图ID')=='w381398540'
    p=next(q for q in layers['buildings']if q.get('archive_code')=='B029')['polygon'][0]
    f=Face(p[6],p[5]);assert 12.68<f.width<12.72 and f.n.y<-.99
    return r,f
def targets(scene):
    return [o for o in scene.objects if o.name.startswith(PREFIX)and not any(o.name.startswith(PREFIX+n)for n in SAFE)]
def apply_teach4_south_tip_2027(scene,layers):
    r,f=face(scene,layers);assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);r.users_collection[0].children.link(c)
    c['证据']='2022竣工后原图209132，及校方041/r、042/b、043/b三独立全景站；非2026现场测量'
    c['约束']='仅i6原南短墙上两排三轴和旧虚构低窗停显；原勒脚、腰带、檐、雨水管、东步道、草坪与全部其它面不变'
    old=targets(scene);assert len(old)>=8
    for o in old:
        assert o.type=='MESH' and o.parent==r and not o.hide_render and not o.hide_viewport,o.name
        vg=o.vertex_groups.new(name=MASK);vg.add(list(range(len(o.data.vertices))),1,'REPLACE')
        mod=o.modifiers.new(MASK,'MASK');mod.vertex_group=vg.name;mod.invert_vertex_group=True;o.modifiers.move(len(o.modifiers)-1,0)
    def mat_of(token):
        o,=[o for o in scene.objects if o.name==PREFIX+token];return o.active_material
    mats={'panel':mat_of('窄浅色窗竖带'),'trim':mat_of('奶灰窗裙嵌板'),'dark':None,'glass':None,'frame':None}
    # Copy known actual facade materials from already existing south short-face template.
    for key,token in (('dark','深窗洞'),('glass','玻璃门窗'),('frame','深灰竖分框')):
        found=[o for o in old if token in o.name]
        assert found,(key,[o.name for o in old])
        mats[key]=found[0].active_material
    inv=r.matrix_world.inverted()
    def solid(label,key,vv,ff):
        name='教4南短翼实景 · '+label
        m=bpy.data.meshes.new(name);m.from_pydata([inv@Vector(p)for p in vv],[],ff);m.update()
        bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
        m.materials.append(mats[key]);o=bpy.data.objects.new(name,m);c.objects.link(o);o.parent=r;o[MARK]=True;o['材质键']=key
    def box(label,key,a,b,d0,d1,z0,z1):
        assert a<b and d0<d1 and z0<z1
        vv=[f.xyz(s,d,z)for z in(z0,z1)for s,d in((a,d0),(b,d0),(b,d1),(a,d1))]
        solid(label,key,vv,CUBE)
    def relief(label,s,z,w,h):
        def ring(w,h,t):return [(-w/2+t,-h/2),(w/2-t,-h/2),(w/2,-h/2+t),(w/2,h/2-t),(w/2-t,h/2),(-w/2+t,h/2),(-w/2,h/2-t),(-w/2,-h/2+t)]
        a=ring(w,h,.12);b=ring(w-.12,h-.10,.08);v=[]
        for d in(.208,.251):
            for q in(a,b):v.extend(f.xyz(s+x,d,z+y)for x,y in q)
        faces=[]
        for i in range(8):
            n=(i+1)%8;faces.extend(((i,n,n+8,i+8),(i+16,i+24,n+24,n+16),(i,i+16,n+16,n),(i+8,n+8,n+24,i+24)))
        solid(label,'trim',v,faces)
    for j,(s,w)in enumerate(zip(AXES,WIDTHS)):
        a,b=s-w/2,s+w/2;lo,hi=a-.18,b+.18
        last=4.17
        for i,(z,h)in enumerate(zip(ROWS,HEIGHTS)):
            p,q=z-h/2,z+h/2;tag=f'轴{j+1}层{i+1} · '
            box(tag+'间层浅石面','panel',lo,hi,.103,.208,last,p)
            box(tag+'左石返','panel',lo,a,.103,.208,p,q)
            box(tag+'右石返','panel',b,hi,.103,.208,p,q)
            box(tag+'暗凹口','dark',a,b,.104,.13,p,q)
            box(tag+'实玻璃','glass',a+.035,b-.035,.135,.162,p+.035,q-.035)
            for k,x in enumerate((a+.026,s,b-.026)):box(tag+f'竖梃{k+1}','frame',x-.023,x+.023,.162,.192,p,q)
            for k,zz in enumerate((p+.025,q-.025,z+.35)):box(tag+f'横梃{k+1}','frame',a,b,.162,.192,zz-.025,zz+.025)
            box(tag+'浅窗台','trim',a-.035,b+.035,.138,.245,p-.068,p)
            last=q
        box(f'轴{j+1}顶收灰板','panel',lo,hi,.103,.208,last,13.70)
        relief(f'轴{j+1}上幅削角裙',s,9.06,w+.05,1.33)
        relief(f'轴{j+1}下幅短削角裙',s,4.87,w+.05,.47)
    bpy.context.view_layer.update()
    return check_teach4_south_tip_2027(scene,layers)
def check_teach4_south_tip_2027(scene,layers):
    bpy.context.view_layer.update();r,f=face(scene,layers);dg=bpy.context.evaluated_depsgraph_get();parts=list(bpy.data.collections[COL].objects)
    assert len(parts)==81
    for o in targets(scene):
        vg=o.vertex_groups[MASK];assert all(any(g.group==vg.index and g.weight>.99 for g in v.groups)for v in o.data.vertices)
        assert o.modifiers[MASK].invert_vertex_group and o.modifiers[MASK].show_viewport
    for o in parts:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=False)>0;bm.free()
        assert o.parent==r and o.get(MARK)
        for v in o.data.vertices:
            q=o.matrix_world@v.co-f.a
            assert 2.9<q.dot(f.t)<10.72 and .10<q.dot(f.n)<.26 and 4.16<q.z<13.71
    def hit(s,z,key):
        ok,p,n,i,o,_=scene.ray_cast(dg,f.xyz(s,.85,z),-f.n,distance=.8)
        assert ok and o.get(MARK)and o['材质键']==key,(s,z,key,o.name if o else None)
    rays=0
    for z,h in zip(ROWS,HEIGHTS):
        for s,w in zip(AXES,WIDTHS):
            for x in (s-w*.23,s+w*.23):
                for p in(z-.4,z+.63):hit(x,p,'glass');rays+=1
            hit(s,z,'frame');rays+=1
    for s in AXES:
        hit(s,9.06+.64,'trim');hit(s,4.87+.21,'trim');rays+=2
    # Blank lower red band is the old actual main wall, not a new overlay.
    for s in(1.25,3.0,5.1,7.9,10.6,11.7):
        ok,p,n,i,o,_=scene.ray_cast(dg,f.xyz(s,.80,2.30),-f.n,distance=.80)
        assert ok and o.name.startswith(PREFIX+'红砖主体面'),(s,o.name if o else None)
    # Explicitly retain original near-corner downpipes and stone base; upper
    # insert groups must not intersect even where the prior ground apron was corrected.
    def tree(o):
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons])
    pipes=[o for o in scene.objects if o.parent==r and o.type=='MESH' and ('雨水管' in o.name or '落水管' in o.name) and not o.hide_render]
    for o in pipes:
        t=tree(o)
        for p in parts:assert not t.overlap(tree(p)),(o.name,p.name)
    return dict(new_meshes=len(parts),windows=6,real_view_rays=rays,blank_ground_rays=6,old_proxy_objects=len(targets(scene)),original_pipe_controls=len(pipes))
