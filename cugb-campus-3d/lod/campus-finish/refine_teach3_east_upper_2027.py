"""B008 east upper visible two rows after 2022 refurbishment, Jan 2023.
Old upper template disconnected components preserved with reversible masks.
"""
import bpy,bmesh
from mathutils import Vector
from refine_teaching_corners import corners
from refine_teach10_north_upper import CUBE
COL='B008 · 教3楼 | 学院路东上层实景窗群'
MASK='教3外东上两排替换（保留旧网格）'
MARK='B008外东上层实景'
AXES=(3.20,7.15,12.02,16.70,22.15)
WIDTHS=(.94,2.45,2.64,2.45,.94)
ROWS=(8.81,12.06)
LOW=7.30
OLDPREFIX=('教3东翼 · 深青框窗','教3东翼 · 浅石窗裙')
def old_ids(o):
    # Select complete disconnected old mesh components, never cut a window box.
    n=len(o.data.vertices);adj=[[]for i in range(n)]
    for edge in o.data.edges:
        a,b=edge.vertices;adj[a].append(b);adj[b].append(a)
    zs=[(o.matrix_world@p.co).z for p in o.data.vertices];seen=set();out=[]
    for i in range(n):
        if i in seen:continue
        stack=[i];seen.add(i);group=[]
        while stack:
            a=stack.pop();group.append(a)
            for q in adj[a]:
                if q not in seen:seen.add(q);stack.append(q)
        if min(zs[j]for j in group)>LOW and max(zs[j]for j in group)<14.2:out.extend(group)
    return sorted(out)
def owners(scene):
    return [o for o in scene.objects if o.name.startswith(OLDPREFIX)]
def apply_teach3_east_upper_2027(scene,layers):
    bpy.context.view_layer.update()
    _,f,_=corners(layers);r,=[o for o in scene.objects if o.get('档案编号')=='B008']
    assert 24.8<f.w<24.9 and r.get('地图ID')=='w171762555' and COL not in bpy.data.collections
    col=bpy.data.collections.new(COL);r.users_collection[0].children.link(col)
    col['实证']='2023-01-06 改造竣工后学院路三独立街景站放大；非2026现测，天桥遮挡低段不改'
    old=owners(scene);assert len(old)>=8
    for o in old:
        ids=old_ids(o);assert ids,(o.name, len(o.data.vertices))
        vg=o.vertex_groups.new(name=MASK);vg.add(ids,1,'REPLACE');m=o.modifiers.new(MASK,'MASK');m.vertex_group=vg.name;m.invert_vertex_group=True;o.modifiers.move(len(o.modifiers)-1,0)
    def oldmat(name):
        o,= [o for o in scene.objects if o.name==name]
        return o.active_material
    mats={'brick':oldmat('教3东北翼 · 红砖实墙'),'trim':oldmat('教3东翼 · 深青框窗 · 立框'),'glass':oldmat('教3东翼 · 深青框窗 · 玻璃'),'dark':oldmat('教3东翼 · 深青框窗 · 洞口背衬'),'stone':oldmat('教3东翼 · 浅石窗裙')}
    # Reuse the actual previously verified west-end color for wide grey inset skirts.
    mats['panel']=bpy.data.materials['教3西面 · 石质窗裙暗米底']
    inv=r.matrix_world.inverted()
    def box(label,key,a,b,d0,d1,z0,z1):
        assert a<b and d0<d1 and z0<z1
        verts=[inv@f.p(s,d,z) for z in(z0,z1)for s,d in((a,d0),(b,d0),(b,d1),(a,d1))]
        name='B008实景东上 · '+label;mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],CUBE);mesh.materials.append(mats[key]);mesh.update()
        o=bpy.data.objects.new(name,mesh);col.objects.link(o);o.parent=r;o[MARK]=True;o['材质键']=key
    for j,(s,w)in enumerate(zip(AXES,WIDTHS)):
        a,b=s-w/2,s+w/2
        for i,z in enumerate(ROWS):
            p,q=z-.83,z+.83;tag=f'轴{j+1}层{i+1} · '
            box(tag+'暗止口','dark',a-.06,b+.06,.134,.183,p-.04,q+.04)
            box(tag+'玻璃','glass',a,b,.19,.222,p,q)
            for k,x in enumerate((a+.027,b-.027)):box(tag+f'竖外框{k+1}','trim',x-.027,x+.027,.222,.267,p-.02,q+.02)
            for k,h in enumerate((p+.023,q-.023,z+.38)):box(tag+f'横框{k+1}','trim',a,b,.222,.267,h-.025,h+.025)
            for k,x in enumerate((s,)if w<1 else (s-w/6,s+w/6)):box(tag+f'窗中梃{k+1}','trim',x-.025,x+.025,.222,.267,p,q)
            box(tag+'窗台','stone',a-.065,b+.065,.135,.31,p-.075,p)
            if 0<j<4:
                # Rectangular broad pale inset below the upper glass, resolved in 2023.
                pp=max(LOW,z-2.25);qq=p-.085
                if qq>pp:box(tag+'整幅浅灰窗裙','panel',a-.035,b+.035,.132,.182,pp,qq)
    # Projecting solid brick pilasters between clearly visible central bays.
    for j,s in enumerate((5.15,9.60,14.35,19.12)):
        box(f'红砖竖肋{j+1}','brick',s-.34,s+.34,.125,.265,LOW,13.65)
    bpy.context.view_layer.update()
    return check_teach3_east_upper_2027(scene,layers)
def check_teach3_east_upper_2027(scene,layers):
    bpy.context.view_layer.update();_,f,_=corners(layers);dg=bpy.context.evaluated_depsgraph_get();objs=list(bpy.data.collections[COL].objects)
    assert len(objs)>=95
    nmask=0
    for o in owners(scene):
        vg=o.vertex_groups[MASK];ids=[v.index for v in o.data.vertices if any(g.group==vg.index and g.weight>.99 for g in v.groups)]
        assert ids==old_ids(o) and o.modifiers[MASK].invert_vertex_group
        nmask+=len(ids)
    for o in objs:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=False)>0;bm.free()
        assert o.get(MARK)
        for v in o.data.vertices:
            q=o.matrix_world@v.co-f.a
            assert .12<q.dot(f.n)<.32 and 0<q.dot(f.v)<f.w and LOW-.001<q.z<14
    def hit(s,z,key):
        ok,p,n,i,o,_=scene.ray_cast(dg,f.p(s,.85,z),-f.n,distance=.75)
        assert ok and o.get(MARK) and o['材质键']==key,(s,z,key,o.name if o else None)
    rays=0
    for z in ROWS:
        for s,w in zip(AXES,WIDTHS):
            for x in(s-w*.24,s+w*.24):
                for p in(z-.35,z+.61):hit(x,p,'glass');rays+=1
    for s in AXES[1:-1]:
        hit(s,10.38,'panel');rays+=1
    for s in(5.15,9.60,14.35,19.12):
        hit(s,10.7,'brick');rays+=1
    for s in(5.89,9.69,13.34):
        ok,p,n,i,o,_=scene.ray_cast(dg,f.p(s,1.11,5.75),-f.n,distance=1)
        assert ok and o.name.startswith('教3东翼 · 深青框窗 · 玻璃')
    return dict(editable_meshes=len(objs),windows=10,masked_legacy_vertices=nmask,facade_rays=rays,lower_old_rays=3)
