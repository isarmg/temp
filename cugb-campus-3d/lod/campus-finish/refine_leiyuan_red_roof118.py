"""The photographed steep red-roof garden structure, south of Leiyuan."""
import bpy,bmesh,math
from mathutils import Vector
COL="磊园南端118 · 红顶景屋"
SRC="校方全景118/6664800 r及119/6664799 r：小景屋红瓦陡坡、浅墙、券门窗。估配非测绘；仅外观。"
ORIGIN=Vector((70.1,58.8,.02))
U=Vector((-.8660254,.5,0))
V=Vector((-.5,-.8660254,0))
def world(u,v,z):return ORIGIN+U*u+V*v+Vector((0,0,z))
def material(n,c,rough=.83):
    m=bpy.data.materials.new(COL+" · "+n);m.use_nodes=True;m.diffuse_color=(*c,1)
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough
    return m
def make(c,n,verts,faces,m):
    me=bpy.data.meshes.new(n);me.from_pydata([world(*v) for v in verts],[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(COL+" · "+n,me);c.objects.link(ob);me.materials.append(m);ob['依据']=SRC;return ob
def prism(c,n,profile,a,b,m):
    k=len(profile);vv=[(u,v,z) for v in (a,b) for u,z in profile]
    ff=[tuple(range(k-1,-1,-1)),tuple(range(k,k*2))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
    return make(c,n,vv,ff,m)
def box(c,n,x0,x1,y0,y1,z0,z1,m):return prism(c,n,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,m)
def roof(c,n,x0,x1,z0,z1,a,b,m):
    thick=.075
    return prism(c,n,[(x0,z0-thick),(x1,z1-thick),(x1,z1),(x0,z0)],a,b,m)
def arch_profile(x,w,z0,z1):
    r=w/2;spring=z1-r
    return [(x-r,z0),(x+r,z0)]+[(x+r*math.cos(i*math.pi/24),spring+r*math.sin(i*math.pi/24)) for i in range(25)]
def arch(c,n,x,w,z0,z1,v,outer,inner):
    prism(c,n+"券框",arch_profile(x,w+.16,z0,z1+.09),v-.035,v+.025,outer)
    prism(c,n+"内扇",arch_profile(x,w,z0+.055,z1),v-.065,v-.035,inner)
def apply(scene):
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["来源"]=SRC
    wall=material("暖浅灰石墙",(.56,.54,.49));stone=material("灰褐角石与券框",(.42,.39,.35))
    blue=material("浅灰蓝门扇",(.35,.47,.49));glass=material("暗蓝灰玻璃",(.12,.19,.20),.35);silver=material("浅灰百叶",(.53,.56,.56))
    red=material("深红瓦面",(.32,.032,.024),.82)
    nt=red.node_tree;pr=nt.nodes.get('Principled BSDF')
    tc=nt.nodes.new('ShaderNodeTexCoord');tex=nt.nodes.new('ShaderNodeTexBrick');tex.offset=.5;tex.offset_frequency=2
    tex.inputs['Scale'].default_value=14.;tex.inputs['Brick Width'].default_value=.50;tex.inputs['Row Height'].default_value=.31;tex.inputs['Mortar Size'].default_value=.008
    tex.inputs['Color1'].default_value=(.28,.024,.018,1);tex.inputs['Color2'].default_value=(.44,.055,.039,1);tex.inputs['Mortar'].default_value=(.18,.019,.016,1)
    nt.links.new(tc.outputs['Generated'],tex.inputs['Vector']);nt.links.new(tex.outputs['Color'],pr.inputs['Base Color'])
    # Main visible tall gable with a lower right return and the low rear cross-gable.
    prism(c,"高山墙实体",[(-1.9,0),(1.9,0),(1.9,2.85),(0,7.15),(-1.9,2.85)],0.,3.55,wall)
    roof(c,"高红瓦左坡",-2.02,0,2.86,7.23,-.15,3.68,red)
    roof(c,"高红瓦右坡",0,2.02,7.23,2.86,-.15,3.68,red)
    prism(c,"低侧翼实体",[(1.9,0),(4.05,0),(4.05,2.74),(1.9,4.16)],.08,3.55,wall)
    roof(c,"低侧翼红瓦",1.88,4.18,4.23,2.74,-.09,3.68,red)
    prism(c,"后低山墙实体",[(-1.9,0),(1.9,0),(1.9,2.75),(0,4.42),(-1.9,2.75)],3.55,5.15,wall)
    roof(c,"后低红瓦左坡",-2.02,0,2.79,4.50,3.50,5.27,red)
    roof(c,"后低红瓦右坡",0,2.02,4.50,2.79,3.50,5.27,red)
    # Raised masonry trim and visually discernible opaque/arched outer door skin.
    arch(c,"东向高券门",0,1.28,.04,2.63,-.02,stone,blue)
    arch(c,"右侧窄券窗",2.98,.87,.87,2.46,.055,stone,glass)
    box(c,"门扇中框",-.035,.035,-.105,-.068,.095,2.56,silver)
    box(c,"门扇横框",-.60,.60,-.106,-.069,1.95,2.01,silver)
    box(c,"右窗中竖框",2.94,3.02,-.03,.0,.94,2.39,silver)
    # Tall gable vent and pale horizontal band below, evident in 118/r.
    box(c,"山墙浅灰横带",-1.42,1.42,-.045,.0,3.34,3.77,silver)
    box(c,"山墙百叶外框",-.48,.48,-.06,.0,4.05,5.14,stone)
    for i in range(11):
        z=4.09+i*.092
        box(c,"山墙水平百叶%02d"%i,-.42,.42,-.09,-.055,z,z+.045,silver)
    # The near wall side seen in the photo has arched openings, represented only
    # as exterior recess-like trim panels; no invented accessible interior.
    def sidearch(n,y,w,z0,z1):
        for name,p,x0,x1,m in ((n+"券框",arch_profile(y,w+.14,z0,z1+.08),-1.94,-1.9,stone),
                             (n+"玻璃",arch_profile(y,w,z0+.05,z1),-1.955,-1.94,glass)):
            k=len(p);vv=[(x,v,z) for x in (x0,x1) for v,z in p]
            f=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
            make(c,name,vv,f,m)
    sidearch("可见南侧窄窗",1.30,.86,.91,2.43)
    sidearch("可见后间窄窗",4.29,.73,.91,2.38)
    for j in range(7):
        z=.12+j*.39
        w=.24 if j%2 else .40
        box(c,"高山墙左角石%02d"%j,-1.91,-1.91+w,-.052,-.006,z,z+.28,stone)
        box(c,"低侧翼右角石%02d"%j,4.05-w,4.05,.028,.075,z,z+.28,stone)
    box(c,"门口浅石门槛",-.74,.74,-.22,.05,0,.075,stone)
    bpy.context.view_layer.update()
def check(scene):
    c=scene.collection.children[COL]
    assert len(c.objects)==47,len(c.objects)
    for o in c.objects:
        assert o.type=='MESH' and o.data.polygons and o['依据']==SRC
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
    pts=[o.matrix_world@v.co for o in c.objects for v in o.data.vertices]
    assert .01<min(p.z for p in pts)<.03 and 7.20<max(p.z for p in pts)<7.30
    for root in ('树干 014','树干 009'):
        o=scene.objects.get(root)
        if o:
            pos=o.matrix_world.translation-ORIGIN;u,v=pos.dot(U),pos.dot(V)
            assert not (-2.1<u<4.25 and -.24<v<5.37),root
    return {'garden_feature_objects':len(c.objects),'existing_trunks_clear':True,'nominal_high_roof_m':7.23,'evidence_stations':2,'external_only':True}
