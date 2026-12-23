"""B019 north frontage beside Qiuzhen Road; evidence-bounded local street repair."""
import bpy
import math
import random
from mathutils import Vector
import refine_xue19_south_road as street

ROAD='教12北侧 · 南车行补幅'
CURB='教12北侧 · 浅石缘'
WALK='教12北侧 · 门前连续灰砖基层'
PAVERS='教12北侧 · 错缝灰砖'
COL='求真路 · 教12楼北侧连续步带'
OLD='residential · w437731462'
END_A,CORE_A,CORE_B,END_B=214.5,241.8,276.4,303.7
WALK_A,WALK_B=241.8,276.4
ADDED=3.0
Z=.052
PAVE_Z=.113
CURB_W=.16
SRC='校方全景073/6664845 b、l 与074/6664844 b、r，校图/模型约束；宽度和高程均估配，非测绘。'

def smooth(s):
    s=max(0.,min(1.,s));return s*s*(3-2*s)

def src_edges(scene,x):
    # Read original actual mesh, not a hard-coded OSM line.
    return street.crosscut(street.old_polys(scene.objects[OLD]),x)

def source_s(x):
    # Respect the original OSM boundary vertices where the long nearly
    # straight section changes direction. Taper only over the adjacent
    # unmeasured link, so the road does not acquire short repeated S bends.
    if x<=233.625:
        a,b=(205.433,268.05),(233.625,268.475)
    elif x<=233.628:
        return 268.475
    elif x<=292.647:
        a,b=(233.628,268.475),(292.647,269.428)
    elif x<=292.672:
        return 269.428
    else:
        a,b=(292.672,269.428),(328.622,270.362)
    return a[1]+(b[1]-a[1])/(b[0]-a[0])*(x-a[0])

def south(x):
    w=smooth((x-END_A)/(CORE_A-END_A))*smooth((END_B-x)/(END_B-CORE_B))
    return source_s(x)-ADDED*w

def north_wall(x):
    return 261.08+(260.657-261.08)/(276.55-241.754)*(x-241.754)

def mat(name,color):
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=.88
    return m

def make(name,col,verts,faces,materials,ids=None):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    assert not me.validate(verbose=False)
    ob=bpy.data.objects.new(name,me);col.objects.link(ob)
    for m in materials:me.materials.append(m)
    if ids is not None:
        for f,idx in zip(me.polygons,ids):f.material_index=idx
    ob['来源']=SRC
    return ob

def samples(a,b):
    n=math.ceil((b-a)/.25)
    return sorted(set((a+(b-a)*i/n for i in range(n+1)))|{x for x in (CORE_A,CORE_B) if a<x<b} )

def prism_strip(col,name,xs,bottom,top,low,high,mats):
    # Each transverse pair yields a closed strip, not a floating top plane.
    verts=[]
    for x in xs:
        a,b=bottom(x),top(x)
        assert b>a+.001
        verts.extend(((x,a,low),(x,b,low),(x,a,high),(x,b,high)))
    faces=[(0,2,3,1)]
    for i in range(0,len(verts)-4,4):
        faces.extend(((i+2,i+6,i+7,i+3),(i,i+1,i+5,i+4),
                      (i,i+4,i+6,i+2),(i+1,i+3,i+7,i+5)))
    i=len(verts)-4
    faces.append((i,i+1,i+3,i+2))
    return make(name,col,verts,faces,mats)

def clipped_road(col,m):
    # At both ends the new strip tapers to one vertex per layer, keeping closed
    # manifold faces, with no duplicated old asphalt face or abrupt sideways step.
    xs=sorted(set(samples(END_A,END_B))|{233.625,233.628,292.647,292.672})
    verts=[];rings=[]
    for i,x in enumerate(xs):
        a,b=south(x),source_s(x)
        if i in (0,len(xs)-1):
            ids=(len(verts),len(verts)+1)
            verts.extend(((x,b,-.022),(x,b,Z)))
        else:
            ids=tuple(range(len(verts),len(verts)+4))
            verts.extend(((x,a,-.022),(x,b,-.022),(x,a,Z),(x,b,Z)))
        rings.append(ids)
    faces=[]
    for l,r in zip(rings,rings[1:]):
        if len(l)==2:
            p,q=l;a,b,c,d=r
            faces.extend(((q,c,d),(p,b,a),(p,a,c,q),(p,q,d,b)))
        elif len(r)==2:
            a,b,c,d=l;p,q=r
            faces.extend(((c,q,d),(a,b,p),(a,p,q,c),(b,d,q,p)))
        else:
            a,b,c,d=l;e,f,g,h=r
            faces.extend(((c,g,h,d),(a,b,f,e),(a,e,g,c),(b,d,h,f)))
    return make(ROAD,col,verts,faces,[m])

def curb_and_walk(col):
    stone=mat('教12北侧浅赭路缘石',(.41,.37,.31))
    base=mat('教12北侧灰色步带基层',(.38,.37,.35))
    # True observed curb begins at the built section. The ends retain a smooth
    # matching asphalt transition; don't extrapolate the curb to other buildings.
    xs=samples(WALK_A,WALK_B)
    prism_strip(col,CURB,xs,lambda x:south(x)-CURB_W, south,-.022,PAVE_Z,[stone])
    prism_strip(col,WALK,xs,lambda x:north_wall(x)+.07,lambda x:south(x)-CURB_W,-.022,PAVE_Z-.004,[base])
    # Paving only around two documented door approaches and narrow continuous
    # strip along the curb. Other area has planting soil and is not a road lane.
    return

def apply(scene):
    bpy.context.window.scene=scene
    assert COL not in bpy.data.collections
    assert scene.objects[OLD].type=='MESH'
    # Pixel backprojection is independent of source coordinates. Only use the
    # northern existing boundary as a model anchor; this is not a field survey.
    for x in (214.6,220.,234.5,240.,250.,260.,269.,281.,292.7,303.6):
        old_s,old_n=src_edges(scene,x)
        assert abs(old_s-source_s(x))<.0001,(x,old_s,source_s(x))
        assert 4.999<old_n-old_s<5.004
    col=bpy.data.collections.new(COL);scene.collection.children.link(col)
    col["估配说明"]=SRC
    col["中心短段补幅"]=ADDED
    col["路宽模型估值"]=8.0
    asphalt=scene.objects[OLD].data.materials[0]
    clipped_road(col,asphalt)
    curb_and_walk(col)
    # Raised brick tops, staggered joints. Door paths and curbside through
    # strip are continuous; leave observed shrub beds separately editable.
    shades=[mat('教12灰青错缝砖 '+str(i), tuple(c*k for c in (.43,.42,.39)))
            for i,k in enumerate((.89,.96,1.,1.06,1.11))]
    verts=[];faces=[];ids=[]
    for ix in range(math.ceil((WALK_B-WALK_A)/.30)):
        a=WALK_A+ix*.30+.004;b=min(WALK_B,WALK_A+(ix+1)*.30)-.004
        if b-a<.03:continue
        y0=north_wall((a+b)/2)+.07
        y1=min(south(a),south(b))-CURB_W
        for j in range(-1,math.ceil((y1-y0)/.20)+1):
            lo=max(y0,y0+(j+.5*(ix%2))*.20+.004);hi=min(y1,y0+(j+1+.5*(ix%2))*.20-.004)
            if hi-lo<.025:continue
            xx=(a+b)/2;yy=(lo+hi)/2
            # In the two photographically identifiable planted runs, retain a
            # separate soil surface below the brick plane for the landscape.
            if ((247.0<xx<256.3) or (261.7<xx<274.9)) and yy<y0+2.08:continue
            v=len(verts);verts.extend(((a,lo,PAVE_Z),(b,lo,PAVE_Z),(b,hi,PAVE_Z),(a,hi,PAVE_Z)))
            faces.append((v,v+1,v+2,v+3));ids.append((ix*7+j*3)%len(shades))
    make(PAVERS,col,verts,faces,shades,ids)
    earth=mat('教12北侧花池土',(.23,.20,.145))
    for q,(a,b) in enumerate(((247.0,256.3),(261.7,274.9)),1):
        prism_strip(col,'教12北侧 · 绿篱植床 '+str(q),samples(a,b),
                    lambda x:north_wall(x)+.08,lambda x:north_wall(x)+2.12,
                    PAVE_Z-.008,PAVE_Z+.008,[earth])
    # Low hedges flank both approaches as seen in 074/b.  Two compact
    # runs; individual leaves and plant count are representational.
    from build_east_gate import Batches
    rng=random.Random(299166720)
    batch=Batches(col)
    leaves=mat('教12北侧常绿篱',(.075,.14,.039))
    tips=mat('教12北侧绿篱新叶',(.12,.20,.064))
    for q,(a,b) in enumerate(((247.0,256.3),(261.7,274.9)),1):
        n=math.ceil((b-a)/.29)
        for i in range(n):
            x=a+(i+.5)*(b-a)/n
            y=north_wall(x)+1.72
            for j in (-1,1):
                batch.ellipsoid('教12北侧 · 修剪绿篱',leaves,x,y+j*.095,.37,.23,.23,.25,8,5)
                batch.ellipsoid('教12北侧 · 绿篱叶簇',tips,
                    x+rng.uniform(-.07,.07),y+j*.115+rng.uniform(-.04,.04),
                    .59+rng.uniform(-.045,.05),.18,.155,.13,7,4)
    for o in batch.flush():o['来源']=SRC
    return col

def check(scene):
    import bmesh
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    col=bpy.data.collections[COL];d=bpy.context.evaluated_depsgraph_get()
    assert len(col.objects)==8
    for name in (ROAD,CURB,WALK,'教12北侧 · 绿篱植床 1','教12北侧 · 绿篱植床 2'):
        bm=bmesh.new();bm.from_mesh(col.objects[name].data)
        assert all(e.is_manifold for e in bm.edges),(name,'nonmanifold')
        assert abs(bm.calc_volume(signed=True))>.0001
        bm.free()
    slopes=[(south(x+.25)-south(x))/.25 for x in [END_A+i*.25 for i in range(int((END_B-END_A)/.25))]]
    assert max(abs(math.degrees(math.atan(t))) for t in slopes)<12.0
    assert max(abs(math.degrees(math.atan(t))-math.degrees(math.atan(u))) for t,u in zip(slopes,slopes[1:]))<.5
    raycount=0
    for x in (243.,245.,248.,251.,255.,259.,263.,267.,268.5,271.,274.,276.):
        orig_s,orig_n=src_edges(scene,x)
        assert abs(orig_n-south(x)-8.0)<.002
        for y in (south(x)+.07, south(x)+.35, orig_s-.04):
            hit,p,_,_,o,_=scene.ray_cast(d,Vector((x,y,1.0)),Vector((0,0,-1)),distance=2.)
            assert hit and o.name==ROAD and abs(p.z-Z)<.0002,(x,y,p,o)
            raycount+=1
        y=south(x)-.10
        hit,p,_,_,o,_=scene.ray_cast(d,Vector((x,y,1.0)),Vector((0,0,-1)),distance=2.)
        assert hit and o.name==CURB and abs(p.z-PAVE_Z)<.0002,(x,y,o)
        raycount+=1
    # Access in front of both existing actual stair flights is not bare earth.
    for x,y0 in ((245.1,261.91),(259.1,263.29)):
        for i in range(8):
            y=y0+(south(x)-CURB_W-y0-.05)*i/7
            hit,p,_,_,o,_=scene.ray_cast(d,Vector((x,y,.8)),Vector((0,0,-1)),distance=2.)
            assert hit and o.name in (WALK,PAVERS) and .10<p.z<.12,(x,y,o,p)
            raycount+=1
    return {'road_and_pavement_rays':raycount,'new_surface_objects':len(col.objects),'model_core_width_m':8.0}
