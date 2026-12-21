"""Two evidence-bounded Summer Plaza access stairs (not survey geometry)."""
import math
import bpy
from mathutils import Vector

LIFT = .22
UPPER = .46
# Model intervals in the existing local metre coordinates; subdued rounding
# intentionally reflects both the sketch-map and the panorama registration.
SECTIONS = {
    '东侧': ('x', 194.0, 203.0, .0506, .098, .71, 1.45),
    '南侧': ('y', -29.7, -22.0, .0461, .094, .71, 1.34),
}
BASE = '抬起的广场基体'
NAME = '夏日广场 · '

def edge_frame(ring, axis, s):
    """Follow the active outline edge, not a rectangular approximation."""
    idx = int(axis == 'x')  # axis is normal; s is on the other axis
    n_idx = 1-idx
    matches=[]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        if abs(b[idx]-a[idx]) < 1e-5 or not min(a[idx],b[idx]) <= s <= max(a[idx],b[idx]):
            continue
        f=(s-a[idx])/(b[idx]-a[idx])
        p=(a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1]))
        dx,dy=b[0]-a[0],b[1]-a[1]
        l=math.hypot(dx,dy)
        matches.append((p,(dy/l,-dx/l)))
    assert len(matches)>=2,(axis,s)
    return (max if axis=='x' else min)(matches,key=lambda k:k[0][n_idx])

def envelope(root):
    ob=next(o for o in root.all_objects if o.name==BASE)
    z=max(v.co.z for v in ob.data.vertices)
    return [tuple(v.co[:2]) for v in ob.data.vertices if abs(v.co.z-z)<.001]

def coord(ring,axis,s,dist,z):
    p,n=edge_frame(ring,axis,s)
    return (p[0]+n[0]*dist,p[1]+n[1]*dist,z)

def profile(road,walk,run,outer):
    dz=(UPPER-walk)/3
    return [(0.,-.025),(0.,walk+2*dz),
            (run/2,walk+2*dz),(run/2,walk+dz),
            (run,walk+dz),(run,walk),(outer,walk),
            (outer,road),(outer,-.025)]

def apply(root,stone,facing,walk_mat):
    assert len(root.children)==4
    layer=bpy.data.collections.new('05 · 东侧和南侧石台阶');root.children.link(layer)
    for o in root.all_objects:
        if o.type!='MESH': continue
        if o.name==BASE:
            z=max(v.co.z for v in o.data.vertices)
            for v in o.data.vertices:
                v.co.z=v.co.z+LIFT if abs(v.co.z-z)<.001 else -.025
            o.data.update()
        else:
            # Move plaza-native paving, pergola and landscaping together.
            o.location.z+=LIFT
    ring=envelope(root)
    for tag,(axis,a,b,road,walk,run,outer) in SECTIONS.items():
        sec=profile(road,walk,run,outer);n=len(sec)
        # Faces [caps, then the perimeter of the section]. The hand of
        # the extrusion depends on the edge, so recalculate mesh normals.
        vs=[coord(ring,axis,t,d,z) for t in (a,b) for d,z in sec]
        fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        fs.extend((i,(i+1)%n,((i+1)%n)+n,i+n) for i in range(n))
        ob_name=NAME+tag+' · 三级石阶与接步带'
        me=bpy.data.meshes.new(ob_name);me.from_pydata(vs,[],fs);me.update()
        import bmesh
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        ob=bpy.data.objects.new(ob_name,me);layer.objects.link(ob)
        for m in (stone,facing,walk_mat):me.materials.append(m)
        for f in me.polygons:
            # Normal orientation, not vertex ordering, determines stone finish.
            zc=sum(me.vertices[i].co.z for i in f.vertices)/len(f.vertices)
            f.material_index=(2 if f.normal.z>.9 and abs(zc-walk)<.002
                              else 0 if f.normal.z>.9 else 1)
        ob['估设尺度'] = '三步，局部参考 2023 校方全景；不是测绘。'
        ob['台阶高差与接步带标高'] = [UPPER-walk,walk,road]
    root['平台估设标高'] = UPPER
    root['边缘证据'] = '校方全景 104/f,l（东），105/f,l（南）；仅此两段。'
    return layer

def check(root):
    """Audit actual extruded solids, three risers, landings, join and no wrap."""
    import bmesh
    ring=envelope(root)
    assert abs(root['平台估设标高']-UPPER)<1e-6
    base=next(o for o in root.all_objects if o.name==BASE)
    assert abs(min(v.co.z for v in base.data.vertices)+.025)<1e-6
    layer=root.children['05 · 东侧和南侧石台阶']
    assert len(layer.objects)==2
    for side,(axis,a,b,road,walk,run,outer) in SECTIONS.items():
        o=layer.objects[NAME+side+' · 三级石阶与接步带']
        assert len(o.data.vertices)==18 and len(o.data.polygons)==11
        expected=[coord(ring,axis,t,d,z) for t in (a,b) for d,z in profile(road,walk,run,outer)]
        assert max((v.co-Vector(p)).length for v,p in zip(o.data.vertices,expected))<.000035
        assert all(f.area>.003 for f in o.data.polygons)
        dz=(UPPER-walk)/3
        top=sorted(float(f.center.z) for f in o.data.polygons if f.normal.z>.98)
        assert len(top)==3 and max(abs(p-q) for p,q in zip(top,(walk,walk+dz,walk+2*dz)))<.0001
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
    return {'east_and_south_runs':len(layer.objects),'risers_per_run':3,'model_plaza_z':UPPER}
