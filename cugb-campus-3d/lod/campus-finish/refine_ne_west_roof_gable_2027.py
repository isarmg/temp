"""North-row western building: aerial-confirmed roof shape, estimate heights only."""
import bpy,bmesh,hashlib,json
from mathutils import Vector
from refine_ne_gate_low_rows import COL as BASE,NORTH
COL='东北门北排西段 · 实景双坡屋面'
PREFIX='东北门内 · 北排 1 · 实景双坡'
MARK='东北门低屋北1双坡'
MASK='原近水平外壳可逆遮罩'
EAVE=3.23
RIDGE=3.88
THICK=.078
T=.52

def records(scene):
    base=bpy.data.collections[BASE]
    root=base.objects['东北门东侧小院 · 两排平房']
    wall=base.objects['东北门内 · 北排 1 · 低墙'];roof=base.objects['东北门内 · 北排 1 · 屋面'];foot=base.objects['东北门内 · 北排 1 · 基部']
    assert wall.parent==roof.parent==foot.parent==root
    return root,wall,roof,foot

def sig(o):
    return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[(tuple(p.vertices),p.material_index) for p in o.data.polygons],tuple(m.name for m in o.data.materials),tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_viewport)).encode()).hexdigest()

def plan():
    # NORTH order SW,SE,NE,NW. Add corresponding ridge endpoints from north.
    sw,se,ne,nw=map(Vector,NORTH[0][:4]);rw=nw.lerp(sw,T);re=ne.lerp(se,T)
    return (sw,se,re,ne,nw,rw)

def build(name,vertices,faces,m,c,root):
    me=bpy.data.meshes.new(name);me.from_pydata(vertices,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update()
    me.materials.append(m);o=bpy.data.objects.new(name,me);c.objects.link(o);o.parent=root;o[MARK]=True;return o

def apply_ne_west_roof_gable_2027(scene,layers):
    root,wall,roof,foot=records(scene);assert not bpy.data.collections.get(COL)
    assert all(len(x.data.vertices)==8 and len(x.data.polygons)==6 and x.modifiers.get(MASK) is None for x in (wall,roof))
    old_top=max((roof.matrix_world@v.co).z for v in roof.data.vertices);assert abs(old_top-RIDGE)<.001
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['原保留记录']=json.dumps({o.name:sig(o) for o in (wall,roof,foot)})
    sw,se,re,ne,nw,rw=plan();p=(sw,se,ne,nw);q=(sw,se,re,ne,nw,rw)
    z=[EAVE-THICK,EAVE-THICK,RIDGE-THICK,EAVE-THICK,EAVE-THICK,RIDGE-THICK]
    # Wall fills the actual gabled section. Existing grey footing remains.
    vertices=[(*v,.345) for v in p]+[(*v,h) for v,h in zip(q,z)]
    faces=[(3,2,1,0),(0,1,5,4),(1,2,7,6,5),(2,3,8,7),(3,0,4,9,8),(4,5,6,9),(9,6,7,8)]
    build(PREFIX+' · 墙体',vertices,faces,wall.data.materials[0],c,root)
    # Closed double roof plate with constant vertical thickness; use original colour family.
    vertices=[(*v,h) for v,h in zip(q,z)]+[(*v,h+THICK) for v,h in zip(q,z)]
    faces=[(3,2,5,4),(5,2,1,0),(6,7,8,11),(11,8,9,10)]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
    build(PREFIX+' · 屋面',vertices,faces,roof.data.materials[0],c,root)
    for old in (wall,roof):
        vg=old.vertex_groups.new(name=MASK);vg.add(list(range(8)),1.,'REPLACE');mod=old.modifiers.new(MASK,'MASK');mod.vertex_group=vg.name;mod.invert_vertex_group=True;mod.use_smooth=False
    c['观测边界']='四期航影见独立东西向屋脊，3.23m檐及3.88m峰均场景估配，墙窗未证，保留原5屋组与通路；不增新楼。'
    return c

def check_ne_west_roof_gable_2027(scene,layers):
    root,wall,roof,foot=records(scene);c=bpy.data.collections[COL];assert len(c.objects)==2
    saved=json.loads(c['原保留记录']);dg=bpy.context.evaluated_depsgraph_get()
    for o in (wall,roof,foot):assert sig(o)==saved[o.name]
    for o in (wall,roof):
        m=o.modifiers[MASK];assert m.type=='MASK' and m.invert_vertex_group and m.show_render and m.show_viewport
        assert len(o.evaluated_get(dg).data.vertices)==0
    nw=bpy.data.objects[PREFIX+' · 墙体'];nr=bpy.data.objects[PREFIX+' · 屋面'];assert nw.parent==nr.parent==root
    sw,se,re,ne,nwq,rw=plan();hits=0
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
    for t in (.08,.2,.4,.6,.8,.92):
        for f in (.08,.25,.45,.60,.78,.92):
            near=sw.lerp(se,t);ridge=rw.lerp(re,t);far=nwq.lerp(ne,t)
            if f<=1-T:r=f/(1-T);p=near.lerp(ridge,r);z=EAVE+(RIDGE-EAVE)*r
            else:r=(f-(1-T))/T;p=ridge.lerp(far,r);z=RIDGE+(EAVE-RIDGE)*r
            hit,q,normal,_,obj,_=scene.ray_cast(dg,Vector((*p,5)),Vector((0,0,-1)),distance=3)
            assert hit and obj==nr and abs(q.z-z)<.001,(p,obj,q.z,z)
            assert normal.z>.99 and abs(normal.y)>.08;hits+=1
    assert max(v.co.z for v in nr.data.vertices)>3.879 and min(v.co.z for v in nr.data.vertices)<EAVE-.075
    return {'new_editable_solids':2,'raw_previous_wall_roof_foot_kept':True,'roof_peak_estimate_m':RIDGE,'eave_estimate_m':EAVE,'actual_two_slope_probes':hits,'original_footprint_m2':round(sum((a.x*b.y-a.y*b.x) for a,b in zip((sw,se,ne,nwq),(se,ne,nwq,sw)))/2,2)}
