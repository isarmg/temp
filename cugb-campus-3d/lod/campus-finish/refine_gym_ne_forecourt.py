"""Photographed B005 NE stair forecourt, one continuous brick plane and three fixed stone spheres."""
import bpy,bmesh,math,hashlib,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import polygon_solid,mat
from refine_gym_east_paving import old_bounds
COL='B005 · 东北梯前石坪及三颗防车石球'
FLOOR='B005东北梯前 · 连续暖灰石坪'
BALL='B005东北梯前 · 三颗暖灰石球及基座'
GROUND='OSM 校园地表'
WALK='摇篮路体育馆段 · 体育馆侧沥青外步道'
CAR='service · w658100016'
APRON='摇篮路体育馆段 · 体育馆东院连通面'
SOURCE='馆方92829、229770；校方115/63820834 r；以旧东北梯、原道路、东院入路拟配，不作实测'
CENTERS=((17.4,110.18),(19.10,110.22),(20.80,110.26))
R=.27
def signature(o):
    h=hashlib.sha256()
    for r in o.matrix_world:h.update(struct.pack('4d',*r))
    for v in o.data.vertices:h.update(struct.pack('3d',*v.co))
    return h.hexdigest()
def bv(o):return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def zhit(b,x,y):
    return b.ray_cast(Vector((x,y,1.5)),Vector((0,0,-1)),1.7)[0]
def polygon(scene):
    # Exact service west edge interpolated by the existing object, not guessed.
    east=[(old_bounds(scene,y)[0],y) for y in (105.8,106.5,107.5,108.5,109.05)]
    o=scene.objects[WALK];rows={}
    for v in o.data.vertices:
        p=o.matrix_world@v.co
        if 16.7<p.x<19.3 and p.z>.09:rows[p.x]=min(rows.get(p.x,1e9),p.y)
    pts=sorted(rows.items())
    def at(x):
        for (a,b),(c,d) in zip(pts,pts[1:]):
            if a<=x<=c:return b+(d-b)*(x-a)/(c-a)
        raise RuntimeError(x)
    north=[(18.8,at(18.8)),*[(x,y) for x,y in pts if 17.1<x<18.8],(17.1,at(17.1))]
    north.sort(reverse=True)
    return [(17.2,105.8),*east,(22.0,110.8),(20.9,110.95),*north,(16.7,109.3),(16.7,107.2)]
def top(x,y):
    return .05+.055*min(1,max(0,(y-110.5)/.85))*min(1,max(0,(20-x)/1.3))
def contains(poly,x,y):
    inside=False
    for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:inside=not inside
    return inside
def edging(poly,x,y):
    p=Vector((x,y));best=99
    for a,b in zip(poly,poly[1:]+poly[:1]):
        a=Vector(a);b=Vector(b);d=b-a;t=max(0,min(1,(p-a).dot(d)/d.length_squared))
        best=min(best,(p-a-d*t).length)
    return best
def floor_material():
    # Gray continuous stone with a restrained warm strip as seen in both photos.
    m=mat('B005东北梯前 · 暖灰花岗石与淡红条带',(.59,.565,.53));n=m.node_tree.nodes;l=m.node_tree.links
    g=n.new('ShaderNodeNewGeometry');b=n.new('ShaderNodeTexBrick');b.offset=.5;b.offset_frequency=2
    b.inputs['Color1'].default_value=(.52,.50,.47,1);b.inputs['Color2'].default_value=(.67,.65,.61,1);b.inputs['Mortar'].default_value=(.35,.33,.31,1)
    b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=.32;b.inputs['Row Height'].default_value=.20;b.inputs['Mortar Size'].default_value=.003
    l.new(g.outputs['Position'],b.inputs['Vector'])
    xyz=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['Position'],xyz.inputs[0])
    lo=n.new('ShaderNodeMath');lo.operation='GREATER_THAN';lo.inputs[1].default_value=109.82;l.new(xyz.outputs['Y'],lo.inputs[0])
    hi=n.new('ShaderNodeMath');hi.operation='LESS_THAN';hi.inputs[1].default_value=110.55;l.new(xyz.outputs['Y'],hi.inputs[0])
    mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(lo.outputs[0],mul.inputs[0]);l.new(hi.outputs[0],mul.inputs[1])
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';l.new(mul.outputs[0],mix.inputs[0]);l.new(b.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(.57,.43,.36,1)
    p=n['Principled BSDF'];l.new(mix.outputs[0],p.inputs['Base Color'])
    return m
def apply(scene):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['资料']=SOURCE
    for n in (GROUND,WALK,CAR,APRON):c['old_'+n]=signature(scene.objects[n])
    poly=polygon(scene)
    floor=polygon_solid(c,FLOOR,poly,top,-.025,floor_material())
    bpy.context.view_layer.update();fb=bv(floor)
    stone=mat('B005东北梯前 · 暖灰石球',(.60,.55,.47))
    vv=[];ff=[]
    # Each photographed stone sphere is a closed lathed shell over a compact tapered plinth.
    # One editable group, three separated components; no vehicle or portable cones.
    for x,y in CENTERS:
        z0=zhit(fb,x,y).z
        profile=[(.00,0),(.22,0),(.22,.045),(.19,.065),(.135,.10)]
        # A nearly spherical body begins above plinth, overlapping smoothly at small neck.
        cz=.345
        for i in range(1,19):
            a=-math.pi/2+i*math.pi/20
            z=cz+R*math.sin(a);r=R*math.cos(a)
            if z>.10:profile.append((r,z))
        profile.extend(( (R*math.cos(-math.pi/2+19*math.pi/20),cz+R*math.sin(-math.pi/2+19*math.pi/20)),(.00,cz+R)))
        # Lathe poles are single vertices to avoid degenerate faces.
        rings=[]
        for r,z in profile:
            if r<1e-6:rings.append([len(vv)]);vv.append((x,y,z0+z))
            else:
                rings.append(list(range(len(vv),len(vv)+32)))
                vv.extend((x+r*math.cos(i*math.tau/32),y+r*math.sin(i*math.tau/32),z0+z) for i in range(32))
        for a,b in zip(rings,rings[1:]):
            if len(a)==1:ff.extend((a[0],b[(i+1)%32],b[i]) for i in range(32))
            elif len(b)==1:ff.extend((a[i],a[(i+1)%32],b[0]) for i in range(32))
            else:ff.extend((a[i],a[(i+1)%32],b[(i+1)%32],b[i]) for i in range(32))
    m=bpy.data.meshes.new(BALL);m.from_pydata(vv,[],ff);m.update();o=bpy.data.objects.new(BALL,m);c.objects.link(o);m.materials.append(stone)
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    for o in c.objects:o['依据']=SOURCE
    bpy.context.view_layer.update()
    return check(scene)
def check(scene):
    c=bpy.data.collections[COL];assert set(o.name for o in c.objects)=={FLOOR,BALL}
    for n in (GROUND,WALK,CAR,APRON):assert signature(scene.objects[n])==c['old_'+n]
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)
        assert bm.calc_volume(signed=True)>0;bm.free()
    f,b=c.objects[FLOOR],c.objects[BALL];fb,bb=bv(f),bv(b)
    for p in f.data.polygons:
        if p.normal.z>.2:assert p.normal.z>.99,(p.normal,p.center)
    d=bpy.context.evaluated_depsgraph_get();ground=bv(scene.objects[GROUND]);natural=bv(scene.objects['自然分枝树干'])
    old_objs=[scene.objects[n] for n in (WALK,CAR,APRON)]
    old_bvh=[bv(o) for o in old_objs];poly=polygon(scene);n=0
    for i in range(36):
        x=16.65+i*.20
        for j in range(30):
            y=105.7+j*.20
            if not contains(poly,x,y) or edging(poly,x,y)<.045:continue
            hit=zhit(fb,x,y);assert hit and .049<hit.z<.107,(x,y,hit)
            assert zhit(ground,x,y) and not any(zhit(ob,x,y) for ob in old_bvh),(x,y)
            assert natural.ray_cast(Vector((x,y,1.7)),Vector((0,0,-1)),1.68)[0] is None,(x,y)
            if min(math.hypot(x-a,y-b) for a,b in CENTERS)>R+.05:
                yes,p,_,_,o,_=scene.ray_cast(d,Vector((x,y,1.7)),Vector((0,0,-1)),distance=1.73)
                assert yes and o.name==FLOOR,(x,y,o.name if yes else None)
            n+=1
    for x,y in CENTERS:
        assert contains(poly,x,y) and edging(poly,x,y)>R+.05
        for dx,dy in ((0,0),(.15,0),(-.15,0),(0,.15),(0,-.15)):
            h=zhit(bb,x+dx,y+dy);f0=zhit(fb,x+dx,y+dy)
            assert h and f0 and .3<h.z-f0.z<.65
            assert all(zhit(ob,x+dx,y+dy) is None for ob in old_bvh)
            n+=1
    assert min(math.dist(a,b) for a,b in zip(CENTERS,CENTERS[1:]))-2*R>1.15
    # Longitudinal access between stair toe and new outer apron; 1.7m headroom.
    for x in (17.25,18.,19.,20.,21.,22.):
        for y in (106.25,107.25,108.25):
            h,p,_,_,o,_=scene.ray_cast(d,Vector((x,y,1.7)),Vector((0,0,-1)),distance=1.73)
            assert h and o.name==FLOOR,(x,y,o.name if h else None);n+=1
    for x,y in ((24.9,110.0),(26.1,107.5),(18.1,112.2),(21.4,113.0)):
        assert not zhit(fb,x,y) and not zhit(bb,x,y);n+=1
    return {'editable_meshes':2,'physical_probes':n,'stone_spheres':3,'min_between_spheres_m':round(min(math.dist(a,b) for a,b in zip(CENTERS,CENTERS[1:]))-2*R,2)}
