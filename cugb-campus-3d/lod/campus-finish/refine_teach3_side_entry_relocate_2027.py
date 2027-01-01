"""Correct the photographed B008 door on the inner east face of the west wing."""
import bpy,bmesh,json,hashlib
from mathutils import Matrix,Vector
from refine_teaching_1 import Front
from refine_teaching_corners import corners,SCOPE
COL='B008 · 西翼内东门实景定位修正 2027'
MARK='B008西翼内东门实景定位已修正'
DEPTH=.60
FROM_END=2.65
MOVED_PREFIX=('教3东门 ·','东角楼号 ·','B008 教3楼东北牌 ·')
STAIR_PREFIX=('教3东门 · 门槛平台','教3东门 · 独立石踏面','教3东门 · 踏步浅鼻','教3东门 · 钢扶手立杆','教3东门 · 金属斜扶手','教3东门 · 踏脚过渡')

def face(layers):
    q=next(r for r in layers['buildings'] if r.get('archive_code')=='B008')['polygon'][0]
    f=Front(q[1],q[0]);assert abs(f.a.x-452.254)<.001 and 12.93<f.w<12.94 and f.n.x>.99
    return f,f.w-FROM_END

def basis(f,u):
    p=f.p(u,0,0);v=f.v;n=f.n
    return Matrix(((v.x,n.x,0,p.x),(v.y,n.y,0,p.y),(0,0,1,0),(0,0,0,1)))

def transform(layers,stair=False):
    f,u=face(layers);_,old,_=corners(layers);return basis(f,u)@Matrix.Diagonal((1.,DEPTH if stair else 1.,1.,1.))@basis(old,old.w-3.75).inverted()

def moved(scene):
    sub=next(c for c in bpy.data.collections[SCOPE].children if c.name.startswith('B008'))
    out=[o for o in sub.all_objects if o.name.startswith(MOVED_PREFIX)]
    assert len(out)==21 and sum(o.type=='FONT' for o in out)==2
    return out

def raw_sig(o):
    return hashlib.sha256(repr((o.type,tuple(tuple(v.co) for v in o.data.vertices) if o.type=='MESH' else o.data.body,tuple((tuple(p.vertices),p.material_index) for p in o.data.polygons) if o.type=='MESH' else o.data.font.name,tuple(m.material.name for m in o.material_slots),o.parent.name,o.hide_render,o.hide_viewport)).encode()).hexdigest()

def floor_points(f,u):
    for v in (-1.15,-.8,-.4,0,.4,.8,1.15):
        for d in (.20,.40,.65,.90,1.15,1.40,1.65,1.90,2.14):yield f.p(u+v,d,1.1)

def ground_probe(scene,dg,p):
    ok,h,_,_,o,_=scene.ray_cast(dg,p,Vector((0,0,-1)),distance=2.2);return o if ok else None,h

def apply_teach3_side_entry_relocate_2027(scene,layers):
    f,u=face(layers);items=moved(scene);assert not bpy.data.collections.get(COL);root,=[o for o in scene.objects if o.get('档案编号')=='B008'];dg=bpy.context.evaluated_depsgraph_get();n=0
    for p in floor_points(f,u):
        o,z=ground_probe(scene,dg,p);assert o and (o.name=='OSM 校园地表' or o.name.startswith('教3北院 · 灰色错缝砖接地带')),(tuple(p),o.name if o else None);n+=1
    for v in (-.65,0,.65):
        for z in (1.5,2.,3.45,5.82):
            hit,_,_,_,o,_=scene.ray_cast(dg,f.p(u+v,3,z),-f.n,distance=3.1);assert hit and o==root,(v,z,o.name if o else None)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['旧门世界矩阵']=json.dumps({o.name:[list(row) for row in o.matrix_world] for o in items});c['旧门原始网格签名']=json.dumps({o.name:raw_sig(o) for o in items});c['门前地表采样']=n
    for o in items:
        o.matrix_parent_inverse=root.matrix_world.inverted()@transform(layers,o.name.startswith(STAIR_PREFIX))@o.matrix_world
        o.matrix_basis=Matrix.Identity(4)
        o[MARK]=True
    c['范围']='016/b门和蓝白楼号实见在西翼内东面近北角，原东外翼误定位移正；21原组件网格、父件、材质不变，阶梯径向从旧3.61估值压至2.17m，保留真实灰砖/草岛及通行，不推断其他外东翼门。'
    # Root wall is already red brick. Only the visible near-corner stone bands, sharing the
    # north-return material and grade, are absent. The doorway between the split plinth is open in this band.
    from refine_teach3_west_wing_return import COURSES
    from refine_teach3_west import COL as WEST
    old=bpy.data.collections[WEST];prefix='教3内东门 · '
    for name,source,z,h,depth,_ in COURSES:
        regions=((6.70,u-1.01),(u+1.01,f.w-.014)) if '勒脚' in name else ((6.70,f.w-.014),)
        for i,(a,b) in enumerate(regions):
            v=[tuple(f.p(x,d,s)) for s in (z-h/2,z+h/2) for x,d in ((a,-.026),(b,-.026),(b,depth),(a,depth))];fs=[(3,2,1,0),(4,5,6,7),((0,1,5,4)),((1,2,6,5)),((2,3,7,6)),((3,0,4,7))]
            me=bpy.data.meshes.new(prefix+name+str(i));me.from_pydata(v,[],fs);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
            me.materials.append(old.objects['教3西 · '+source].active_material);obj=bpy.data.objects.new(prefix+name+str(i),me);c.objects.link(obj);obj.parent=root;obj.matrix_parent_inverse=root.matrix_world.inverted();obj.matrix_world=Matrix.Identity(4)
    return c

def check_teach3_side_entry_relocate_2027(scene,layers):
    f,u=face(layers);c=bpy.data.collections[COL];items=moved(scene);original=json.loads(c['旧门世界矩阵']);sigs=json.loads(c['旧门原始网格签名']);assert set(original)=={o.name for o in items};assert len(c.objects)==6
    for o in items:
        assert o[MARK] and raw_sig(o)==sigs[o.name]
        m=transform(layers,o.name.startswith(STAIR_PREFIX))@Matrix(original[o.name]);assert max(abs(a-b) for r,t in zip(m,o.matrix_world) for a,b in zip(r,t))<.0003
    dg=bpy.context.evaluated_depsgraph_get();_,old,_=corners(layers);oldmouth=old.w-3.75;new=neg=0
    for v in (-.40,.40):
        ok,p,_,_,o,_=scene.ray_cast(dg,f.p(u+v,2.9,2),-f.n,distance=2.8);assert ok and o.name.startswith('教3东门 · 玻璃门扇'),o.name if o else None;new+=1
        ok,p,_,_,o,_=scene.ray_cast(dg,old.p(oldmouth+v,2.9,2),-old.n,distance=3.2);assert ok and not o.name.startswith(MOVED_PREFIX),o.name if o else None;neg+=1
    for x in (-.8,0,.8):
        for d,z in zip((2.95,2.52,2.12,1.73),(.246,.461,.676,.891)):
            h,p=ground_probe(scene,dg,f.p(u+x,d*DEPTH,1.8));assert h and h.name.startswith('教3东门 · 独立石踏面') and abs(p.z-z)<.004,(x,d,h.name if h else None,p);new+=1
    for v in (-.80,0,.80):
        h,p=ground_probe(scene,dg,f.p(u+v,2.60,1.1));assert h and not h.name.startswith(MOVED_PREFIX),h.name if h else None;neg+=1
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
    return {'relocated_original_editable_objects':len(items),'new_closed_trim_meshes':len(c.objects),'new_door_stair_real_probes':new,'old_false_door_and_grass_clear_controls':neg,'old_geometry_signatures_preserved':True}
