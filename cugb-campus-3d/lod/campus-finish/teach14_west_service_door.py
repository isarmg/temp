"""B105 west façade south passage-side actual white door, louver and steps."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import hashlib,struct
from build_east_gate import Batches
from teach14_north_stair_recess import frame as north_frame
COL="B105 · 西南门洞旁实见白门和百叶"
P="B105西南白门 · "
BASE="B105 · 底层 · 玄灰石墙"
MOD=P+"可逆浅槽"
MASK=P+"替代旧小窗轴"
CUT=P+"门及百叶切型"
T=-22.598
STEP=P+"四级浅石阶"
LANE="B066东巷 · 教14西侧连续硬砖铺面"
LANE_TOP=.04932
GROUND_TOP=-.02
TREADS=((0,.52,.56),(.52,.76,.42),(.76,1.00,.28),(1.00,1.24,.14))
def lane_edge(y):
    return 182.721+(181.045-182.721)*(y-203.885)/(263.791-203.885)-.35
def clipped(poly,outer):
    # The exact existing pavement boundary is linear in this local section.
    def value(q):return (lane_edge(q.y)-q.x)*(1 if outer else -1)
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da,db=value(a),value(b)
        if da>=-1e-9:out.append(a.copy())
        if (da>0)!=(db>0):out.append(a.lerp(b,da/(da-db)))
    return out
def step_parts(f):
    for d0,d1,h in TREADS:
        poly=[p(f,t,d,0)for t,d in((T-1.03,d0),(T+1.03,d0),(T+1.03,d1),(T-1.03,d1))]
        assert min(q.y for q in poly)>210.2 and max(q.y for q in poly)<253.2
        for outer in (False,True):
            q=clipped(poly,outer)
            if len(q)<3:continue
            z=LANE_TOP if outer else GROUND_TOP
            # Top surfaces identical to the previously verified steps. Bottom
            # follows the actual two substrate elevations and share a vertical seam.
            vs=[(v.x,v.y,k)for k in(z,p(f,T,0,h).z)for v in q]
            n=len(q);fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
            yield outer,vs,fs
def step_mesh(g,f,m):
    for outer,vs,fs in step_parts(f):g.surf(STEP,m,vs,fs)
def actual_tree(o,dg):
    ev=o.evaluated_get(dg);me=ev.to_mesh()
    try:return BVHTree.FromPolygons([ev.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.polygons])
    finally:ev.to_mesh_clear()
def verify_lane_contact(s):
    # Called by the historic paved-alley validator before it temporarily
    # hides precisely this certified tread object. Use the real saved meshes.
    import gzip,json
    from pathlib import Path
    import refine_b066_east_lane_brick059 as lane
    data=json.loads(gzip.decompress((Path(__file__).resolve().parent.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
    f=frame(data);o=s.objects[STEP];area=s.objects[LANE];ground=s.objects["OSM 校园地表"]
    assert o in bpy.data.collections[COL].objects.values() and o.get("依据")==SOURCE
    assert not o.hide_render and o.visible_get() and not o.modifiers
    exp=[];faces=[]
    for outer,vs,fs in step_parts(f):
        k=len(exp);exp.extend(vs);faces.extend(tuple(i+k for i in face)for face in fs)
    assert len(exp)==len(o.data.vertices) and len(faces)==len(o.data.polygons)
    for p0,v in zip(exp,o.data.vertices):assert (o.matrix_world@v.co-Vector(p0)).length<.00005
    assert [tuple(p.vertices)for p in o.data.polygons]==faces
    dg=bpy.context.evaluated_depsgraph_get();steps=actual_tree(o,dg);pt=actual_tree(area,dg);gt=actual_tree(ground,dg)
    support=0;parts=0
    for outer,vs,fs in step_parts(f):
        n=len(vs)//2;vs0=[Vector(v)for v in vs[:n]];center=sum(vs0,Vector((0,0,0)))/n
        assert all(abs(v.z-(LANE_TOP if outer else GROUND_TOP))<.000001 for v in vs0)
        # Every complete closed polygon is separated from the other substrate
        # by the same linear half-plane, hence no positive-volume intersection.
        for v in vs0:
            sign=lane_edge(v.y)-v.x
            assert sign>=-.00005 if outer else sign<=.00005
        for v in vs0:
            # Interior support points, never boundary coplanar ambiguity.
            q=center.lerp(v,.55)
            substrate=pt if outer else gt
            hit=substrate.ray_cast(Vector((q.x,q.y,1)),Vector((0,0,-1)),2)[0]
            assert hit is not None and abs(hit.z-q.z)<.00005,(outer,q,hit)
            bot=steps.ray_cast(Vector((q.x,q.y,q.z-.04)),Vector((0,0,1)),.10)[0]
            assert bot is not None and abs(bot.z-q.z)<.00005,(outer,q,bot)
            support+=1
        parts+=1
    covered=[]
    for i,(x,y) in enumerate(lane.samples(s)):
        hit=steps.ray_cast(Vector((x,y,1.0)),Vector((0,0,-1)),2)[0]
        if hit is None:continue
        ok,q,_,_,obj,_=s.ray_cast(dg,Vector((x,y,1.0)),Vector((0,0,-1)),distance=1.1)
        assert ok and obj==o and abs(q.z-hit.z)<.00005,(i,x,y,obj.name if ok else None,q,hit)
        lanehit=pt.ray_cast(Vector((x,y,1)),Vector((0,0,-1)),2)[0]
        assert lanehit and abs(lanehit.z-LANE_TOP)<.00005
        covered.append((i//12,i%12,round(q.z,5)))
    assert [(i,j) for i,j,_ in covered]==[(i,j)for i in range(8)for j in (10,11)],covered
    return {"covered_original_lane_samples":covered,"exact_stair_support_rays":support,"supported_closed_parts":parts,"actual_substrate_positive_overlap":False}

DOOR=(T-.66,T+.66,.53,2.80)
VENT=(T-1.13,T+1.13,3.26,4.36)
SOURCE="校方058/l（63820777）清楚显示白门、上方宽百叶、四级石阶；059/r（63820778）反向全景远端复现门及百叶，毗邻贯通口。无室内与用途推断。"
def frame(data):
    c,_=north_frame(data);sw,se,nw,ne=c
    tangent=(nw-sw).normalized();normal=-tangent.cross(Vector((0,0,1)))
    return c,tangent,normal
def p(f,t,d,z):
    (sw,se,nw,ne),_,_=f
    return sw.lerp(se,-d/21.5).lerp(nw.lerp(ne,-d/21.5),.5+t/60)+Vector((0,0,z))
def uv(f,q):
    (sw,se,nw,ne),t,n=f
    return (q-sw).dot(t)*60/(nw-sw).length-30,(q-sw).dot(n),q.z-sw.z
def box(g,f,name,m,t0,t1,d0,d1,z0,z1):
    # Positive world orientation even though the west-facing normal reverses the plan axes.
    v=[tuple(p(f,t,d,z)) for z in(z0,z1) for t,d in((t0,d0),(t1,d0),(t1,d1),(t0,d1))]
    g.surf(P+name,m,v,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
def mat(label,rgb):
    m=bpy.data.materials.new(P+label);m.diffuse_color=(*rgb,1);m.use_nodes=True
    nt=m.node_tree.nodes["Principled BSDF"];nt.inputs["Base Color"].default_value=(*rgb,1);nt.inputs["Roughness"].default_value=.74
    return m
def old_parts(scene):
    return [o for o in scene.objects if o.name.startswith("B105 · 基座小窗 · ")]
def vertices(f,o):
    # Batches stores each mesh box contiguously; do not affect any other façade or neighboring window.
    assert len(o.data.vertices)%8==0
    result=[]
    for i in range(0,len(o.data.vertices),8):
        coords=[uv(f,o.matrix_world@o.data.vertices[j].co) for j in range(i,i+8)]
        t=sum(q[0] for q in coords)/8;d=sum(q[1] for q in coords)/8
        if abs(t-T)<.65 and -.15<d<.5:result.extend(range(i,i+8))
    return result
def ray(s,f,t,z,start=1.45):
    q=s.ray_cast(bpy.context.evaluated_depsgraph_get(),p(f,t,start,z),-f[2],distance=2.2)
    return q[4].name if q[0] else "",uv(f,q[1])[1] if q[0] else None
def expect(s,f,t,z,name,lo,hi):
    obj,d=ray(s,f,t,z)
    assert obj.startswith(name) and lo<d<hi,(t,z,obj,d,name)
def apply(s,data):
    assert COL not in bpy.data.collections;f=frame(data);base=s.objects[BASE]
    expect(s,f,T,2.43,"B105 · 基座小窗",0,.30)
    expect(s,f,T,4.016,"B105 · 基座小窗",0,.30)
    expect(s,f,T-.85,2.3,BASE,-.03,.03)
    counted=0
    for o in old_parts(s):
        v=vertices(f,o);assert v,o.name
        group=o.vertex_groups.new(name=MASK);group.add(v,1.,"REPLACE")
        mask=o.modifiers.new(MASK,"MASK");mask.vertex_group=group.name;mask.invert_vertex_group=True
        counted+=len(v)
    assert counted==144,counted
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE
    g=Batches(c)
    for a,b,z0,z1 in(DOOR,VENT):box(g,f,"门及百叶切型",base.data.materials[0],a,b,-.22,.32,z0,z1)
    cut,=g.flush();cut.hide_set(True);cut.hide_render=True;cut.display_type="WIRE"
    for name in (BASE,"B105 · 基座 · 横缝","B105 · 基座 · 竖缝"):
        o=s.objects[name];mod=o.modifiers.new(MOD,"BOOLEAN");mod.object=cut;mod.operation="DIFFERENCE";mod.solver="EXACT"
    g=Batches(c)
    dark=mat("槽内阴影",(.15,.16,.17));white=mat("门身暖白",(.65,.66,.64));light=mat("百叶浅银",(.56,.57,.54));stone=mat("石阶浅灰",(.50,.49,.45))
    for a,b,z0,z1 in(DOOR,VENT):
        box(g,f,"凹槽后衬",dark,a,b,-.22,-.19,z0,z1)
        for x in(a,b):box(g,f,"浅色收框",light,x-.025,x+.025,-.13,.015,z0,z1)
        for z in(z0,z1):box(g,f,"浅色收框",light,a,b,-.13,.015,z-.025,z+.025)
    a,b,z0,z1=DOOR
    box(g,f,"实白门扇",white,a+.045,b-.045,-.12,-.075,z0+.05,z1-.05)
    box(g,f,"门执手",dark,T+.43,T+.46,-.055,.035,1.39,1.59)
    a,b,z0,z1=VENT
    for i in range(20):
        z=z0+.05+(z1-z0-.10)*(i+.5)/20
        box(g,f,"真实横百叶",light,a+.045,b-.045,-.104,-.025,z-.017,z+.017)
    # Four external shallow risers and top landing; no ground/path mesh changes.
    assert s.objects.get(LANE),"Load the already verified B066 east alley before placing the supported treads."
    step_mesh(g,f,stone)
    for o in g.flush():o["依据"]=SOURCE
    bpy.context.view_layer.update();return check(s,data)
def check(s,data):
    f=frame(data);c=bpy.data.collections[COL];dg=bpy.context.evaluated_depsgraph_get()
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>0,o.name;bm.free()
    for o in old_parts(s):
        v=vertices(f,o);assert v and o.modifiers[MASK].type=="MASK"
        ev=o.evaluated_get(dg)
        assert not any(abs(t-T)<.65 and -.15<d<.5 for t,d,z in (uv(f,ev.matrix_world@v.co) for v in ev.data.vertices)),o.name
    for name in(BASE,"B105 · 基座 · 横缝","B105 · 基座 · 竖缝"):
        assert s.objects[name].modifiers[MOD].object.name==CUT
    hits=0
    for t in (T-.45,T-.22,T+.05,T+.25):
        for z in(.83,1.32,1.9,2.5):expect(s,f,t,z,P+"实白门扇",-.1,-.05);hits+=1
    a,b,z0,z1=VENT
    for t in(T-.8,T-.4,T+.1,T+.8):
        for i in range(20):
            z=z0+.05+(z1-z0-.10)*(i+.5)/20
            expect(s,f,t,z,P+"真实横百叶",-.055,0);hits+=1
        for i in range(1,20):
            z=z0+.05+(z1-z0-.10)*i/20
            expect(s,f,t,z,P+"凹槽后衬",-.22,-.16);hits+=1
    for d,h in ((.26,.56),(.64,.42),(.88,.28),(1.12,.14)):
        for t in(T-.8,T,T+.8):
            ok,q,_,_,o,_=s.ray_cast(dg,p(f,t,d,1.2),Vector((0,0,-1)),distance=1.4)
            assert ok and o.name.startswith(P+"四级浅石阶") and abs(q.z-p(f,t,d,h).z)<.01,(t,d,q,o.name)
            hits+=1
    for t in(T-1.33,T+1.36):
        expect(s,f,t,3.75,BASE,-.03,.03);hits+=1
    # Passage clear along original E-W axis, and adjacent north wall remains solid.
    contact=verify_lane_contact(s)
    return {"joint_lane_contact":contact,"new_manifold_meshes":len(c.objects),"real_door":1,"louver_slats":20,"steps":4,"local_physical_probes":hits,"masked_legacy_vertices":sum(len(vertices(f,o))for o in old_parts(s))}
