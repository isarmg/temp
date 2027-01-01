"""Observed western paved extension of w437731460, no inferred parking marks."""
import bpy,bmesh,hashlib,json,math
from mathutils import Vector
KEY='w437731460'
SIDE='w437731461'
NAME='摇篮路北支 · 西侧已见连续灰铺面'
COL='摇篮路北支 · 三期航影西侧铺面校正'
MARK='摇篮路北支西铺面2027'
Y0,Y1=134.0,168.10
W=3.2
TOP=.05106
BOTTOM=-.027
OVERLAP=.065

def road(scene,layers):
    rec=next(a for a in layers['road_surfaces'] if a['key']==KEY)
    assert rec['width']==5
    ob,=[o for o in scene.objects if o.name.endswith(' · '+KEY)]
    assert not ob.hide_render and len(ob.data.materials)==1 and ob.data.materials[0].name=='旧干沥青'
    assert all(abs((ob.matrix_world@v.co).z-.05136)<.0001 for v in ob.data.vertices)
    return ob,rec['polygon'][0]

def edge(p,y):
    xs=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(p,p[1:]+p[:1]) if a[1]<=y<b[1] or b[1]<=y<a[1]]
    assert len(xs)==2
    return min(xs)

def width(y):
    t=max(0.,min(1.,(y-Y0)/5.2));return W*(t*t*(3-2*t))

def signature(o):
    return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[(tuple(p.vertices),p.material_index) for p in o.data.polygons],tuple(m.name for m in o.data.materials),tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_viewport)).encode()).hexdigest()

def hit(scene,dg,x,y,z=.40):
    ok,q,n,i,o,_=scene.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1)),distance=1.0)
    return o,q.z if ok else None

def samples(p):
    for i in range(1,134):
        y=Y0+(Y1-Y0)*i/134
        w=width(y)
        if w<.15:continue
        x=edge(p,y)
        for t in (.10,.35,.60,.85):yield x-w*t,y

def apply_yaolan_north_branch_widen_2027(scene,layers):
    ob,p=road(scene,layers);assert not bpy.data.collections.get(COL)
    dg=bpy.context.evaluated_depsgraph_get();count=0
    for x,y in samples(p):
        o,z=hit(scene,dg,x,y)
        assert o and (o.name=='OSM 校园地表' or o.name.endswith(' · '+SIDE)),(x,y,o.name if o else None,z)
        assert abs(z+.02)<.001 or (o.name.endswith(' · '+SIDE) and .04<z<.06)
        count+=1
    # closed thin ground strip, source-road grade at the narrow seam.
    n=137;ys=[Y0+(Y1-Y0)*i/(n-1) for i in range(n)]
    outer=[(edge(p,y)-width(y),y) for y in ys];inner=[(edge(p,y)+OVERLAP,y) for y in ys]
    v=[(x,y,z) for z in (BOTTOM,TOP) for q in (outer,inner) for x,y in q]
    f=[]
    for i in range(n-1):
        f.extend(((i,i+1,n+i+1,n+i),(2*n+i,3*n+i,3*n+i+1,2*n+i+1),(i,2*n+i,2*n+i+1,i+1),(n+i,n+i+1,3*n+i+1,3*n+i)))
    f.extend(((0,n,3*n,2*n),(n-1,3*n-1,4*n-1,2*n-1)))
    me=bpy.data.meshes.new(NAME);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update();me.materials.append(ob.data.materials[0])
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);o=bpy.data.objects.new(NAME,me);c.objects.link(o);o[MARK]=KEY;c['原路网格签名']=signature(ob);c['新增前地表验收点']=count
    c['边界']='只补公开影像三期同位可辨西侧硬质路面内部3.20m，不声称真实全路宽，保持北支、西支、摇篮路、树、车位与原道牙。'
    return c

def check_yaolan_north_branch_widen_2027(scene,layers):
    ob,p=road(scene,layers);c=bpy.data.collections[COL];assert len(c.objects)==1 and signature(ob)==c['原路网格签名'];o=c.objects[NAME];assert o[MARK]==KEY and o.data.materials[0]==ob.data.materials[0]
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
    dg=bpy.context.evaluated_depsgraph_get();count=0
    for x,y in samples(p):
        other,z=hit(scene,dg,x,y)
        assert other and (other==o and abs(z-TOP)<.0002 or other.name.endswith(' · '+SIDE) and abs(z-TOP)<.001),(x,y,other.name if other else None,z)
        count+=1
    seam=negative=0
    for y in (136.,138.,140.,145.,150.,155.,160.,165.,167.):
        x=edge(p,y);w=width(y)
        for dx in (-min(.10,w*.5),.015,.15,.35,2.4):
            h,z=hit(scene,dg,x+dx,y);assert h in (o,ob) and abs(z-TOP)<.001;seam+=1
        for dx in (-w-.22,5.7):
            h,z=hit(scene,dg,x+dx,y);assert h!=o;negative+=1
    branch=0
    for x in (397.3,398.2,399.2):
        for y in (167.75,167.95,168.05,168.18,168.35):
            h,z=hit(scene,dg,x,y);assert h and (h==o or h==ob or h.name.endswith(' · '+SIDE)) and abs(z-TOP)<.001,(x,y,h.name if h else None,z);branch+=1
    footprint=(Y1-Y0-5.2*.5)*W
    return {'new_closed_meshes':1,'new_west_paved_area_m2':round(footprint,2),'conservative_added_width_m':W,'existing_5m_road_unchanged':True,'actual_surface_probes':count,'seam_probes':seam,'outside_controls':negative,'north_branch_join_probes':branch}
