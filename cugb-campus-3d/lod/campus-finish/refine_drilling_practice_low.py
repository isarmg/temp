"""Low exterior beside 教11/教10. The red roof and visible wall colours are evidence-backed visual fits, not field measurements."""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='现代钻探实践中心 · 红坡低房'
MARK='现代钻探实践中心外形20260111'
# Roof footprints bounded by current visible red surfaces; keep the nearby road and existing 教10 displays clear.
# west, east, south, north, eave, ridge rise and hip setback
WINGS=((426.8,434.2,-95.,-81.2,3.04,.83,2.9),(428.7,442.25,-108.8,-95.,2.83,.64,3.65))
CUBE=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
SOURCES=('https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820755/imgs/mobile_b.jpg',
'https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820756/imgs/mobile_f.jpg',
'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198507/431584',
'https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/49999/19/198507/431584')
# Do not reverse-extrapolate the other facades from old partly concealed imagery.
WINDOWS=((( -84.05,1.02,1.18,1.00),(-88.35,1.02,1.18,1.00)),((-98.2,.96,1.15,.99),(-102.45,.96,1.15,.99)))
DOOR=(-92.5,.18,2.18,2.23)

def material(name,color,roughness=.82):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=roughness
    return m

def mesh(col,name,vs,fs,mats,ix=None):
    name='钻探实践低房 · '+name
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    for m in mats:me.materials.append(m)
    if ix is not None:
        for f,i in zip(me.polygons,ix):f.material_index=i
    o=bpy.data.objects.new(name,me);col.objects.link(o);o[MARK]=True
    return o

def rect(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def box(col,name,mat,a,b,c,d,z0,z1):
    assert a<b and c<d and z0<z1,(name,a,b,c,d,z0,z1)
    return mesh(col,name,[(x,y,z) for z in (z0,z1) for x,y in rect(a,b,c,d)],CUBE,[mat])

def ground_check(scene):
    layer=scene.view_layers[0]
    own=[(o,o.hide_get(view_layer=layer)) for o in scene.objects if o.get(MARK)]
    levels=[]
    try:
        for o,_ in own:o.hide_set(True,view_layer=layer)
        layer.update()
        with bpy.context.temp_override(scene=scene,view_layer=layer):
            dep=bpy.context.evaluated_depsgraph_get()
            for a,b,c,d,*_ in WINGS:
                for i in range(1,10):
                    for j in range(1,15):
                        x=a+(b-a)*i/10;y=c+(d-c)*j/15
                        hit,loc,_,_,o,_=scene.ray_cast(dep,Vector((x,y,.23)),Vector((0,0,-1)),distance=.38)
                        assert hit and -.13<=loc.z<=.21 and o.name=='OSM 校园地表',(x,y,o.name if o else None,loc)
                        levels.append(loc.z)
    finally:
        for o,was in own:o.hide_set(was,view_layer=layer)
        layer.update()
    return levels

def roof_z(w,x,y):
    a,b,c,d,e,h,k=w;mid=(a+b)/2;half=(b-a)/2
    return e+h*min(1,(x-a)/half,(b-x)/half,(y-c)/k,(d-y)/k)

def apply(scene):
    if bpy.data.collections.get(COL):return check(scene)
    ground=min(ground_check(scene))-.025
    col=bpy.data.collections.new(COL);scene.collection.children.link(col)
    col['依据']='；'.join(SOURCES)
    col['身份']= '官方现代钻探实践中心（2020教学介绍及2026校方仪器名录），旧全景北端墙牌；不建内部。'
    col['模型限制']='2026-01-11正射确证红屋面 footprint；门窗只采用旧全景可辨外观与相对顺序，坐标、高度为视觉估配，不作测绘。'
    m={k:material('钻探低房 · '+k,v,r) for k,v,r in (
        ('灰米砖外墙',(.57,.56,.51),.92),('淡灰竖边',(.73,.72,.66),.87),
        ('褐灰勒脚',(.26,.24,.23),.90),('深赭红金属屋面',(.42,.12,.105),.66),
        ('暗灰檐边',(.21,.19,.17),.82),('暗灰窗玻璃',(.12,.14,.14),.32),
        ('浅窗框',(.68,.67,.61),.74),('红棕双扇外观',(.30,.075,.055),.84))}
    for wi,w in enumerate(WINGS):
        a,b,c,d,e,rise,hip=w; prefix=('北窄翼 ' if wi==0 else '南低翼 ')
        t=.20;A,B,C,D=a+.22,b-.22,c+.20,d-.20
        # Full enclosed volume behind west facade; stop above nominal ground plane within roof.
        box(col,prefix+'落地基与深色勒脚',m['褐灰勒脚'],A,B,C,D,ground,.30)
        box(col,prefix+'后部实体包络',m['灰米砖外墙'],A+t,B,C,D,.30,e-.10)
        # Actual shallow facade relief only (no inferred room plan).
        apertures=list(WINDOWS[wi])+([DOOR] if wi==0 else [])
        lows=[(yy-width/2,yy+width/2,z,z+h,(yy,z,width,h)==DOOR) for yy,z,width,h in apertures]
        ztop=e-.10
        last=C
        for j,(lo,hi,z0,z1,door) in enumerate(sorted(lows),1):
            if lo>last: box(col,prefix+f'西实墙 {j}',m['灰米砖外墙'],A,A+t,last,lo,.30,ztop)
            if z0>.30: box(col,prefix+f'窗下实墙 {j}',m['灰米砖外墙'],A,A+t,lo,hi,.30,z0)
            box(col,prefix+f'开口上实墙 {j}',m['灰米砖外墙'],A,A+t,lo,hi,z1,ztop)
            # 2-window group or red door panel; photo gives facade appearance but not detailed construction.
            if door:
                # Existing base overlaps low part by design. Red panel above plinth.
                box(col,prefix+'红棕门外观',m['红棕双扇外观'],A+.07,A+.105,lo,hi,max(z0,.30),z1)
                box(col,prefix+'中央明缝',m['暗灰檐边'],A+.058,A+.069,(lo+hi)/2-.015,(lo+hi)/2+.015,max(z0,.30),z1)
            else:
                zlo=z0+.055;zhi=z1-.055
                box(col,prefix+f'暗玻璃 {j}',m['暗灰窗玻璃'],A+.07,A+.12,lo+.05,hi-.05,zlo,zhi)
                # One combined editable mesh of window frame bars, using disjoint solids.
                v=[];f=[]
                for ll,rr,zz,hh in ((lo,hi,z0,z0+.055),(lo,hi,z1-.055,z1),(lo,lo+.055,zlo,zhi),(hi-.055,hi,zlo,zhi),((lo+hi)/2-.025,(lo+hi)/2+.025,zlo,zhi)):
                    start=len(v);v.extend((x,y,z) for z in (zz,hh) for x,y in rect(A+.012,A+.073,ll,rr));f.extend(tuple(start+i for i in face) for face in CUBE)
                mesh(col,prefix+f'浅灰窗框 {j}',v,f,[m['浅窗框']])
            last=hi
        if last<D:box(col,prefix+'末端实墙',m['灰米砖外墙'],A,A+t,last,D,.30,ztop)
        # Visually characteristic pale vertical trim from 036/b and 037/f.
        for i,y in enumerate((C+.07,D-.07),1):box(col,prefix+f'浅色转角竖边 {i}',m['淡灰竖边'],A-.03,A+.12,y-.07,y+.07,.30,ztop)
        # Closed hip roof, continuous each wing, no overlap with neighboring wing plan.
        ring=rect(a,b,c,d);v=[(x,y,z) for z in (e-.10,e) for x,y in ring]
        v += [((a+b)/2,c+hip,e+rise),((a+b)/2,d-hip,e+rise)]
        faces=[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,8,5),(5,8,9,6),(6,9,7),(7,9,8,4)]
        # one distinct edge/fascia material plus four sloping faces
        mesh(col,prefix+'连续红色四坡屋面',v,faces,[m['暗灰檐边'],m['深赭红金属屋面']],[0]*5+[1]*4)
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    col=bpy.data.collections[COL];obs=list(col.objects)
    assert obs and all(o.type=='MESH' and o.get(MARK) and not o.hide_render for o in obs)
    for o in obs:
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(edge.is_manifold for edge in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
    roofs=[o for o in obs if o.name.endswith('连续红色四坡屋面')]
    assert len(roofs)==2
    rays=0
    for w,o in zip(WINGS,roofs):
        a,b,c,d,e,rise,hip=w
        loc=lambda x,y: Vector((x,y,e+rise+1))
        tree=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)
        for i in range(1,14):
            for j in range(1,22):
                x=a+(b-a)*i/14;y=c+(d-c)*j/22
                v,*_=tree.ray_cast(loc(x,y),Vector((0,0,-1)),4)
                assert v is not None and abs(v.z-roof_z(w,x,y))<.003,(o.name,x,y,v)
                rays+=1
        for x,y in ((a-.1,(c+d)/2),(b+.1,(c+d)/2),((a+b)/2,c-.1),((a+b)/2,d+.1)):
            assert tree.ray_cast(loc(x,y),Vector((0,0,-1)),4)[0] is None
    # Explicit source-object preservation/clearance against teaching ten old displays.
    exhibits=[o for o in scene.objects if o.name.startswith('教10院旧构件 ·')]
    assert exhibits and min(min((o.matrix_world@Vector(c)).x for c in o.bound_box) for o in exhibits)>WINGS[1][1]+.60
    g=ground_check(scene)
    allverts=[o.matrix_world@v.co for o in obs for v in o.data.vertices]
    assert min(v.z for v in allverts)<min(g) and abs(max(v.z for v in allverts)-3.87)<.004
    return {'new_editable_meshes':len(obs),'two_hip_roofs':len(roofs),'roof_surface_rays':rays,'ground_rays':len(g),'nominal_roof_area':round(sum((b-a)*(d-c) for a,b,c,d,*_ in WINGS),2),'nominal_max_height':3.87,'east_exhibit_clearance_min_m':round(min(min((o.matrix_world@Vector(c)).x for c in o.bound_box) for o in exhibits)-WINGS[1][1],2)}
