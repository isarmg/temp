"""Permanent paved apron west of the B036 north entrance, from panos 100/101."""
import math
import random
import bpy
import bmesh
import refine_dining_north_access as p

COL = "餐饮中心北门 · 西侧临楼石铺"
BASE = COL + " · 连续基层"
TILES = COL + " · 错缝灰石"
# Short decorative inlays; surveyed position unavailable. Photo-derived nominal
# dimensions in metres and campus world coordinates, not kerbs or raised bars.
INLAYS = ((-65.05,225.5,230.7,.32),(-71.75,225.1,230.4,.32),
          (-79.0,224.6,229.7,.32))
WEST = -94.0

def point(r,u,t):
    # Right edge follows existing approach's west boundary. Its final 0.10 m
    # overlaps the old road; stop at the old road's southern edge instead.
    edge=p.landing_pos(r,0,t)
    x=p.mix(WEST,edge[0],u)
    # Adjacent facade-facing edge is deliberately outside B036 footprint.
    a,_,z=p.at(r,x)
    y0=p.mix(222.14,p.landing_pos(r,0,0)[1],u)
    y=p.mix(y0,a,t)
    # Preserve the adjacent landing's grade and existing road height.
    return x,y,p.mix(-.0139,z-.00088,t)

def overlay_material(m):
    """World-space colour mask preserves the underlying original tile material,
    geometry, joins and collision surface. Individual parameters are editable."""
    tree=m.node_tree; n=tree.nodes; l=tree.links
    if n.get("B036 apron inlays"): return
    bsdf=n.get("Principled BSDF")
    original=tuple(bsdf.inputs['Base Color'].default_value)
    coord=n.new("ShaderNodeNewGeometry");coord.location=(-1050,300)
    xyz=n.new("ShaderNodeSeparateXYZ");xyz.location=(-840,300)
    l.new(coord.outputs['Position'],xyz.inputs[0])
    def test(op,component,value,label):
        a=n.new("ShaderNodeMath");a.operation=op;a.label=label
        l.new(xyz.outputs[component],a.inputs[0]);a.inputs[1].default_value=value
        return a.outputs[0]
    def op(kind,a,b):
        q=n.new("ShaderNodeMath");q.operation=kind;l.new(a,q.inputs[0]);l.new(b,q.inputs[1])
        return q.outputs[0]
    mask=None
    for x,y0,y1,width in INLAYS:
        lo=test('GREATER_THAN','X',x-width/2,'Inlay left')
        hi=test('LESS_THAN','X',x+width/2,'Inlay right')
        south=test('GREATER_THAN','Y',y0,'Inlay south end')
        north=test('LESS_THAN','Y',y1,'Inlay north end')
        rect=op('MULTIPLY',op('MULTIPLY',lo,hi),op('MULTIPLY',south,north))
        mask=rect if mask is None else op('MAXIMUM',mask,rect)
    mix=n.new("ShaderNodeMixRGB");mix.name="B036 apron inlays";mix.label="Dark flush granite strips"
    mix.location=(-220,150);mix.inputs[1].default_value=original
    mix.inputs[2].default_value=(.12,.126,.124,1)
    l.new(mask,mix.inputs[0]);l.new(mix.outputs[0],bsdf.inputs['Base Color'])

def apply(scene):
    if scene.collection.children.get(COL): raise ValueError('Existing B036 apron')
    r=p.sections(scene.objects[p.OLD]);c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    grout=bpy.data.materials['北门接道 · 灰色灰缝基层']
    mats=[bpy.data.materials[f'北门接道 · 灰石 {i+1}'] for i in range(4)]
    # Grid closes a volume. Existing facade/road/landing meshes are unaltered.
    # Dense grid avoids a large nonplanar face being triangulated across the
    # graded apron differently from its visible tiles. The top is intentionally
    # recessed 0.5 mm relative to its nominal envelope for realistic seams.
    nx,ny=52,14
    vv=[point(r,i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]
    count=len(vv)
    vv=[(x,y,z-.0005) for x,y,z in vv]+[(x,y,-.063) for x,y,z in vv]
    ff=[]
    def k(i,j):return j*(nx+1)+i
    for j in range(ny):
        for i in range(nx):
            a,b,d,e=k(i,j),k(i+1,j),k(i+1,j+1),k(i,j+1)
            ff.extend(((a,b,d),(a,d,e),(a+count,e+count,d+count),(a+count,d+count,b+count)))
    perimeter=[k(i,0) for i in range(nx+1)]+[k(nx,j) for j in range(1,ny+1)]+[k(i,ny) for i in range(nx-1,-1,-1)]+[k(0,j) for j in range(ny-1,0,-1)]
    for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):
        ff.append((a,a+count,b+count,b))
    base=p.make(c,BASE,vv,ff,[grout])
    rng=random.Random(36100);v=[];f=[];indices=[]
    for j in range(14):
        t0=j/14+.0004;t1=(j+1)/14-.0004
        for i in range(-1,27):
            d=.5*(j%2)
            a=max(0.,(i+d)/26+.00018);b=min(1.,(i+1+d)/26-.00018)
            if b<=a:continue
            corners=[point(r,u,t) for u,t in ((a,t0),(b,t0),(b,t1),(a,t1))]
            start=len(v);v.extend((x,y,z+.00048) for x,y,z in corners)
            f.append(tuple(range(start,start+4)));indices.append(rng.choices(range(4),(.53,.30,.10,.07))[0])
    stones=p.make(c,TILES,v,f,mats,indices)
    for m in [grout,*mats]:overlay_material(m)
    c['source']='CUGB official panorama 100/6664818 front/right, 101/6664817 back/front; approximate dimensions and location'
    c['scope']='West of existing B036 north stair, between facade and paved road; no transient bicycles or queue barriers.'
    c['inlay_nominal_dimensions']=str(INLAYS)
    return c

def check(scene):
    c=scene.collection.children.get(COL)
    assert c and {o.name for o in c.objects}=={BASE,TILES}
    base=scene.objects[BASE];tiles=scene.objects[TILES]
    bm=bmesh.new()
    try:
        bm.from_mesh(base.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.1
    finally:bm.free()
    assert len(tiles.data.polygons)>=350
    assert all(m.node_tree.nodes.get('B036 apron inlays') for m in tiles.data.materials)
    return {'editable_meshes':2,'stone_tiles':len(tiles.data.polygons),'flush_inlay_regions':len(INLAYS),'west_edge_m':WEST}
