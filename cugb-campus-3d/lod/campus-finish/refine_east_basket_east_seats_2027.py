"""2024/25 photographed concrete stepped seating, east side of south-row court only."""
import bpy,bmesh,hashlib
from mathutils import Vector
COL='东场北篮球 · 东端南排灰色连续座阶 2027'
NAME='东场北篮球 · 东侧实见两级座阶与后起边'
BASE='东场北 · 原范围砖红及十绿面'
Y0,Y1=57.,75.
OFFSET=.12
SECTION=((0,-.027),(1.12,-.027),(1.12,.72),(.80,.72),(.80,.50),(.32,.50),(.32,.23),(0,.23))

def edge(layers,y):
    r=next(r for r in layers['area_surfaces'] if r['key']=='w171762250');a,b=r['polygon'][0][0],r['polygon'][0][-1]
    assert a==[370.971,47.314] and b==[369.122,111.64]
    return a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])

def ray(scene,dg,layers,y,d):
    x=edge(layers,y)+OFFSET+d
    ok,p,_,_,o,_=scene.ray_cast(dg,Vector((x,y,.92)),Vector((0,0,-1)),distance=1.2)
    return o,p.z if ok else None

def sig(o):
    return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),tuple(tuple(v.co) for v in o.data.vertices),tuple((tuple(p.vertices),p.material_index) for p in o.data.polygons),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)).encode()).hexdigest()

def points():
    for i in range(1,37):
        y=Y0+(Y1-Y0)*i/37
        for d,z in ((.10,.23),(.22,.23),(.43,.50),(.68,.50),(.91,.72),(1.04,.72)):yield y,d,z

def material(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=.84;return m

def apply_east_basket_east_seats_2027(scene,layers):
    base=scene.objects[BASE];assert not bpy.data.collections.get(COL);dg=bpy.context.evaluated_depsgraph_get();n=0
    for y,d,z in points():
        o,h=ray(scene,dg,layers,y,d);assert o and o.name=='OSM 校园地表' and abs(h+.02)<.001,(y,d,o.name if o else None,h);n+=1
    for y in (58,62,66,70,74):
        o,z=ray(scene,dg,layers,y,-.35);assert o==base and abs(z-.15)<.001
    v=[(edge(layers,y)+OFFSET+d,y,z) for y in (Y0,Y1) for d,z in SECTION];nsec=len(SECTION);f=[tuple(range(nsec-1,-1,-1)),tuple(range(nsec,2*nsec)),*((i,(i+1)%nsec,(i+1)%nsec+nsec,i+nsec) for i in range(nsec))]
    me=bpy.data.meshes.new(NAME);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update()
    m=material('东场北座阶 · 浅青灰旧混凝土',(.53,.57,.59));m2=material('东场北座阶 · 深灰底踢面',(.36,.40,.42));me.materials.append(m);me.materials.append(m2)
    for p in me.polygons:
        if p.center.z<.12:p.material_index=1
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);o=bpy.data.objects.new(NAME,me);c.objects.link(o);c['原球场面签名']=sig(base);c['原地表采样']=n;c['证据范围']='2024及2025校方照片实见东侧南排中段连续低阶；18m为保守内带，不推定北排、全长或固定构造；不恢复围栏。'
    return c

def check_east_basket_east_seats_2027(scene,layers):
    c=bpy.data.collections[COL];o=c.objects[NAME];base=scene.objects[BASE];assert len(c.objects)==1 and sig(base)==c['原球场面签名'];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
    dg=bpy.context.evaluated_depsgraph_get();n=0;outside=0
    for y,d,z in points():
        h,p=ray(scene,dg,layers,y,d);assert h==o and abs(p-z)<.0002,(y,d,h.name if h else None,p);n+=1
    for y in (58,61,64,67,70,73,74):
        for d in (-.35,-.65):
            h,p=ray(scene,dg,layers,y,d);assert h==base and abs(p-.15)<.001;outside+=1
        h,p=ray(scene,dg,layers,y,1.36);assert h!=o;outside+=1
    for y in (Y0-.3,Y1+.3):
        for d in (.1,.5,.9):
            h,p=ray(scene,dg,layers,y,d);assert h!=o;outside+=1
    return {'new_closed_meshes':1,'observed_central_segment_length_m':18,'width_m':1.12,'highest_world_z_m':.72,'actual_step_surface_probes':n,'court_and_outside_controls':outside,'original_court_unchanged':True,'fence_added':False}
