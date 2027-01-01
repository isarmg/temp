"""Photographed north/west edge of the teaching lawn opposite B009, not invented perimeter."""
import math
import bpy,bmesh
from mathutils import Vector
from refine_teach2_south_forecourt_2027 import MARK as PRIOR_MARK, COL as PRIOR_COL
COL="教2南院对侧松林草地 · 实景北西缘"
MARK="教2对侧松林北西缘实证"
ROAD="residential · w437731460"
Y0=166.2
Y1=175.
YN=176.20
YO=177.99
XE=432.2
BASE=-.029
GRASS_Z=.104
WALK_Z=.126
CURB_Z=.141
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
def road(layers):return next(r['polygon'][0] for r in layers['road_surfaces'] if r['key']=='w437731460')
def right(P,y):
    xs=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(P,P[1:]+P[:1]) if min(a[1],b[1])<=y<max(a[1],b[1])]
    assert len(xs)==2,(y,xs)
    return max(xs)
def left(y):
    if y<=Y1:return 406.95+(Y1-y)*.035
    return 408.15-math.sqrt(max(0.,1.2**2-(y-Y1)**2))
def taper(x,y):
    return max(0.,min(1.,(x-XE)/-1.,(y-Y0)/1.0))
def ground_z(x,y,z):
    # The two unverified artificial ends have no abrupt retaining edge.
    return -.018+(z+.018)*taper(x,y)
def mat(name,a,b,brick=False):
    m=bpy.data.materials.new(COL+' · '+name);m.diffuse_color=(*a,1);m.use_nodes=True
    n=m.node_tree.nodes;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.88
    t=n.new('ShaderNodeTexCoord')
    if brick:
        q=n.new('ShaderNodeTexBrick');q.offset=.5
        for k,v in [('Color1',(*a,1)),('Color2',(*b,1)),('Mortar',(.18,.19,.184,1)),('Scale',1.),('Brick Width',.23),('Row Height',.112),('Mortar Size',.004),('Mortar Smooth',.002)]:q.inputs[k].default_value=v
        m.node_tree.links.new(t.outputs['Object'],q.inputs['Vector']);m.node_tree.links.new(q.outputs['Color'],p.inputs['Base Color'])
    else:
        q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=12.
        r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*a,1);r.color_ramp.elements[1].color=(*b,1)
        m.node_tree.links.new(t.outputs['Object'],q.inputs['Vector']);m.node_tree.links.new(q.outputs[0],r.inputs[0]);m.node_tree.links.new(r.outputs[0],p.inputs['Base Color'])
    return m
def solid(c,name,pieces,m,z):
    vs=[];fs=[]
    for poly in pieces:
        n=len(poly);k=len(vs)
        vs.extend([(x,y,h) for up in (False,True) for x,y in poly for h in (ground_z(x,y,z) if up else BASE,)])
        assert n==4
        # Correct explicit top diagonal across the intersecting taper axes:
        # preserve min(x/y) grade on the corner, rather than Blender's
        # arbitrary diagonal of a nonplanar n-gon.
        fs.extend(tuple(k+i for i in f) for f in [(3,2,1,0),(4,5,7),(5,6,7)]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
    d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update();d.materials.append(m)
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(d);bm.free()
    o=bpy.data.objects.new(name,d);c.objects.link(o);o[MARK]=True
    return o
def ys():
    return [Y0,Y0+1.,170.,Y1]+[Y1+1.20*math.sin(math.pi*j/16) for j in range(1,9)]
def band(a,b,l,r):
    return [(l(a),a),(r(a),a),(r(b),b),(l(b),b)]
def pieces(layers):
    P=road(layers);yy=ys()
    lawn=[];walk=[];kerb=[]
    # inner and outer west kerbs follow two different real lines;
    # actual road shape is not widened and vehicle edge never moved.
    for a,b in zip(yy,yy[1:]):
        w=lambda y:right(P,y)+.005
        if a<Y1:
            kerb.append(band(a,b,w,lambda y:w(y)+.13))
        else:
            kerb.append(band(a,b,w,lambda y:w(y)+.13))
        walk.append(band(a,b,lambda y:w(y)+.13,lambda y:left(y)-.065))
        kerb.append(band(a,b,lambda y:left(y)-.065,lambda y:left(y)+.065))
        # grass grid separates last 1 m into a sloped transition without
        # building an unevidenced southern or eastern wall.
        for l,r in ((lambda y:left(y)+.065,lambda y:XE-1),(lambda y:XE-1,lambda y:XE)):
            lawn.append(band(a,b,l,r))
    # North walkway includes corner from road edge to the inner curve endpoint.
    # At y=176.2 the original matches the western strip and lawn.
    for a,b in ((YN,YO-.13),(YO-.13,YO)):
        w=lambda y:right(P,y)+.005
        if a<YO-.13:
            walk.append(band(a,b,lambda y:w(y)+.13,lambda y:XE-1))
            walk.append(band(a,b,lambda y:XE-1,lambda y:XE))
            kerb.append(band(a,b,w,lambda y:w(y)+.13))
        else:
            kerb.append(band(a,b,w,lambda y:XE-1))
            kerb.append(band(a,b,lambda y:XE-1,lambda y:XE))
    # Only the photographed north grass edge; no unobserved east/south kerb.
    for a,b in ((408.15,XE-1),(XE-1,XE)):
        kerb.append([(a,YN-.065),(b,YN-.065),(b,YN+.065),(a,YN+.065)])
    return (lawn,walk,kerb)
def area(p):return abs(sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))*.5)
def hit(scene,g,x,y):
    h,p,n,i,o,m=scene.ray_cast(g,Vector((x,y,.40)),Vector((0,0,-1)),distance=.7)
    assert h,(x,y);return o,p.z
def samples(pieces):
    for poly in pieces:
        # Coordinates interpolate both edges of each convex strip quad.
        a,b,c,d=map(Vector,poly)
        nx=max(1,math.ceil(max((b-a).length,(c-d).length)/1.0))
        ny=max(1,math.ceil((d-a).length/.8))
        for i in range(nx):
            for j in range(ny):
                t=(i+.5)/nx;u=(j+.5)/ny
                p=a.lerp(b,t).lerp(d.lerp(c,t),u)
                yield tuple(p)
def build(scene,layers):
    assert not bpy.data.collections.get(COL) and bpy.data.collections.get(PRIOR_COL)
    assert scene.objects.get(ROAD)
    sets=pieces(layers);g=bpy.context.evaluated_depsgraph_get()
    count=0
    for pp in sets[:2]:
        for x,y in samples(pp):
            o,z=hit(scene,g,x,y)
            assert o.name=='OSM 校园地表' and abs(z+.02)<.002,(x,y,o.name,z)
            count+=1
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["实景"]=SOURCE+"63820733/imgs/mobile_l.jpg ; "+SOURCE+"63820734/imgs/mobile_l.jpg"
    c["范围"]="仅教2南院对侧真实草岛北/西缘、约1.7m灰砖步道及路缘；不拟造南/东完整边界，不改旧路、前批铺装和树位。"
    c["旧裸地探针"]=count
    gm=mat("林下绿色草面",(.072,.125,.029),(.19,.31,.075))
    pm=mat("细灰砖铺面",(.27,.29,.28),(.36,.37,.35),True)
    km=mat("浅灰低石缘",(.36,.37,.355),(.46,.47,.45))
    for nm,pp,m,z in zip(("草地","灰砖步道","北西石缘"),sets,(gm,pm,km),(GRASS_Z,WALK_Z,CURB_Z)):
        solid(c,"教2对侧松林 · "+nm,pp,m,z)
    bpy.context.view_layer.update();return c
apply_teach2_opposite_grove_2027=build
def check(scene,layers):
    c=bpy.data.collections.get(COL);assert c and len(c.objects)==3
    sets=pieces(layers);g=bpy.context.evaluated_depsgraph_get()
    vol=0
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);vol+=bm.calc_volume();bm.free()
    n=0
    for pp,z,tag in zip(sets,(GRASS_Z,WALK_Z,CURB_Z),("草地","灰砖步道","北西石缘")):
        for x,y in samples(pp):
            o,h=hit(scene,g,x,y);assert o.get(MARK),(x,y,o.name,h)
            # North kerb intersection and grass boundary use higher stone;
            # separate mesh still grounded and no outside overlap.
            if tag=="北西石缘":assert o.name.endswith(tag),(x,y,o.name,h)
            else:assert o.name.endswith(tag) or o.name.endswith("北西石缘"),(x,y,o.name,h)
            expected=CURB_Z if o.name.endswith("北西石缘") else z
            assert abs(h-ground_z(x,y,expected))<.03,(x,y,h,expected)
            n+=1
    for x,y in ((402,168),(404,173),(410,178.3),(425,178.3),(433,176),(433,172),(416,165.7),(407,165.7)):
        o,h=hit(scene,g,x,y);assert not o.get(MARK),(x,y,o.name,h)
    return {"closed_meshes":3,"lawn_m2":round(sum(area(p) for p in sets[0]),2),"walk_m2":round(sum(area(p) for p in sets[1]),2),"stone_edge_m2":round(sum(area(p) for p in sets[2]),2),"volume_m3":round(vol,3),"surface_probes":n,"old_clear_controls":8}
check_teach2_opposite_grove_2027=check
