"""Three observed east tennis nets; use already matched court coordinates.

Ground images (2025-11-02) support white headbands / dark net fabric.
Current 2026-01-11 and earlier Wayback imagery support the three distinct
mid-court transverse alignments. No perimeter-fence, paint, boundary or
ground-level changes. Physical measurements are illustrative nominal sizes.
"""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_east_tennis import BASE,LABEL,COURTS,Z,point,check_east_tennis

COL="东操场网球区 · 三组实景球网"
TAG="网球区球网 · "
MARK="网球网12031"
END=.92  # local fit of visible transverse lines past painted sidelines
POST_R=.052
POST_H=1.065
CENTER_H=.92
BAND=.058
NET_BOTTOM=.032
STRIP=.008  # stylized open mesh, not textile manufacturing specification
GRID=.108
MATS=(
    ("网球网 · 暗绿支柱",(.055,.12,.095),.47,.27),
    ("网球网 · 暗色透空网格",(.025,.035,.030),.88,0),
    ("网球网 · 浅白顶边带",(.78,.81,.77),.83,0),
)
FACES=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def axes(court):
    p=Vector((*point(court,0,.5),Z))
    q=Vector((*point(court,1,.5),Z))
    u=(q-p).normalized(); v=Vector((-u.y,u.x,0))
    return (p+q)*.5,u,v,(q-p).length/2+END

def height(x,a):
    return CENTER_H+(POST_H-CENTER_H)*(x/a)**2

def material(spec):
    name,color,rough,metal=spec
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    return m

def apply_east_tennis_nets(scene):
    if bpy.data.collections.get(COL):return bpy.data.collections[COL]
    surface=scene.objects[LABEL]
    c=bpy.data.collections.new(COL)
    surface.users_collection[0].children.link(c)
    c["来源"]="2025-11-02 校方网球赛原照；Esri 当前2026-01-11实采及Wayback41468。"
    c["范围"]="只补三块已定位蓝场各一条中部球网（估配网带、透空网格、两支柱）；不改漆线、边界、外围围网、树或其他场区。"
    mats=[material(s) for s in MATS]
    for i,court in enumerate(COURTS,1):
        center,u,v,a=axes(court)
        prefix=TAG+str(i)+"号场 · "
        def p(x,y,z):
            return tuple(center+u*x+v*y+Vector((0,0,z)))
        def mesh(label,verts,faces,mat):
            name=prefix+label;m=bpy.data.meshes.new(name)
            m.from_pydata(verts,[],faces);m.update();m.materials.append(mats[mat])
            o=bpy.data.objects.new(name,m);c.objects.link(o);o[MARK]=i
            return o
        for side in (-1,1):
            k=16;x=side*a;verts=[]
            for z in (0,POST_H+.04):
                verts += [p(x+POST_R*math.cos(j*math.tau/k),POST_R*math.sin(j*math.tau/k),z) for j in range(k)]
            faces=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]
            faces += [(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)]
            mesh("西柱" if side<0 else "东柱",verts,faces,0)
        # Hollow planar grid: 100+ vertical and eight sagged horizontal
        # strip rows. Positive apertures are explicit mesh, not green wall.
        n=math.ceil(2*a/GRID);rows=8
        vv=[];ff=[]
        def quad(coords):
            off=len(vv);vv.extend(p(*q) for q in coords);ff.append(tuple(range(off,off+4)))
        for j in range(1,n):
            x=-a+2*a*j/n
            lo=x-STRIP/2;hi=x+STRIP/2
            quad([(lo,0,NET_BOTTOM),(hi,0,NET_BOTTOM),(hi,0,height(hi,a)-BAND),(lo,0,height(lo,a)-BAND)])
        for j in range(rows+1):
            t=j/rows
            for k in range(n):
                x=-a+2*a*k/n;y=-a+2*a*(k+1)/n
                h0=NET_BOTTOM+t*(height(x,a)-BAND-NET_BOTTOM)
                h1=NET_BOTTOM+t*(height(y,a)-BAND-NET_BOTTOM)
                # Separate front offset avoids coplanar intersections at wire crossings.
                quad([(x,.004,h0-STRIP/2),(y,.004,h1-STRIP/2),(y,.004,h1+STRIP/2),(x,.004,h0+STRIP/2)])
        mesh("开放暗网格",vv,ff,1)
        # White band is a thin solid ribbon approximating the photographed
        # top edging. It follows the net profile rather than a flat box.
        vv=[];ff=[]
        segments=40
        for j in range(segments+1):
            x=-a+2*a*j/segments; h=height(x,a)
            vv.extend(p(x,y,z) for y,z in ((-.013,h-BAND),(.013,h-BAND),(.013,h),(-.013,h)))
        for j in range(segments):
            for k in range(4):
                ff.append((4*j+k,4*j+(k+1)%4,4*j+4+(k+1)%4,4*j+4+k))
        ff.extend(((3,2,1,0),tuple(range(4*segments,4*segments+4))))
        mesh("浅白顶边带",vv,ff,2)
    check_east_tennis_nets(scene)
    return c

def check_east_tennis_nets(scene):
    c=bpy.data.collections[COL]; source=scene.objects[LABEL]
    objs=set(c.objects)
    assert len(objs)==12 and {o for o in scene.objects if o.get(MARK)}==objs
    assert all(o.type=="MESH" and o.name.startswith(TAG) and not o.hide_render and not o.hide_viewport and not o.library and not o.data.library for o in objs)
    verts=[source.matrix_world@v.co for v in source.data.vertices]
    bvh=BVHTree.FromPolygons(verts,[tuple(f.vertices) for f in source.data.polygons])
    checks=0; holes=0; band_rays=0; grids=0
    for i,court in enumerate(COURTS,1):
        center,u,v,a=axes(court)
        parts={o.name.split(" · ")[-1]:o for o in objs if o[MARK]==i}
        assert set(parts)=={"西柱","东柱","开放暗网格","浅白顶边带"}
        for o in parts.values():
            assert o.data.polygons and not o.data.validate(verbose=False)
            for b in o.data.vertices:
                d=o.matrix_world@b.co-center
                assert abs(d.dot(v))<=POST_R+.0001 and abs(d.dot(u))<=a+POST_R+.0001
                assert -.0001<=d.z<=POST_H+.0401
        for s in (-1,1):
            o=parts["西柱" if s<0 else "东柱"]
            xs=[(o.matrix_world@b.co-center).dot(u) for b in o.data.vertices]
            assert abs((min(xs)+max(xs))/2-s*a)<1e-4
            for dx in (-POST_R,0,POST_R):
                for dy in (-POST_R,0,POST_R):
                    p=center+u*(s*a+dx)+v*dy+Vector((0,0,2))
                    hit,_,index,_=bvh.ray_cast(p,Vector((0,0,-1)),3)
                    assert hit is not None and abs(hit.z-Z)<1e-5 and source.data.polygons[index].material_index==0,(i,p,hit)
                    checks+=1
        def own_bvh(o):
            return BVHTree.FromPolygons([o.matrix_world@b.co for b in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
        mesh=parts["开放暗网格"]; network=own_bvh(mesh); band=own_bvh(parts["浅白顶边带"])
        assert mesh.data.materials[0].name==MATS[1][0]
        assert parts["浅白顶边带"].data.materials[0].name==MATS[2][0]
        n=math.ceil(2*a/GRID); assert len(mesh.data.polygons)==(n-1)+9*n
        for j in range(2,n-1,max(1,n//12)):
            # Mid-cell openings are present; actual strip and band hit nearby.
            x=-a+2*a*(j+.5)/n; xs=-a+2*a*j/n
            z=NET_BOTTOM+3.5/8*(height(x,a)-BAND-NET_BOTTOM)
            q=center+u*x-v*.2+Vector((0,0,z))
            assert network.ray_cast(q,v,.4)[0] is None
            holes+=1
            z2=NET_BOTTOM+3.5/8*(height(xs,a)-BAND-NET_BOTTOM)
            assert network.ray_cast(center+u*xs-v*.2+Vector((0,0,z2)),v,.4)[0] is not None
            grids+=1
            assert band.ray_cast(center+u*x-v*.2+Vector((0,0,height(x,a)-BAND/2)),v,.4)[0] is not None
            band_rays+=1
    old=check_east_tennis(scene)
    return {"net_assemblies":3,"editable_meshes":len(objs),"post_base_probes":checks,
            "open_cells":holes,"mesh_strip_hits":grids,"white_band_hits":band_rays,
            "prior_court_probes":old["ray_probes"]}
