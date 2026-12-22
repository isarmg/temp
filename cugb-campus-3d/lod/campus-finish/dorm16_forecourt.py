"""B028 west entry: replace the incorrectly dark road buffer with the evidenced tiled apron.

The middle width is constrained by the existing garden and building/stair anchors, not
measured from an oblique photograph. Keep the separate Yaolan road and trim the northern apron to its actual mesh edge.
"""
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
import bpy
import bmesh

ROAD="residential · w1478721486"
GROUP="学16楼西门 · 灰砖前庭"
A,B=58.,113.11
Z=.05
BED=-.023

def clip(poly,y,above):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        ia=(a[1]>=y) if above else (a[1]<=y)
        ib=(b[1]>=y) if above else (b[1]<=y)
        if ia:out.append(a)
        if ia!=ib:out.append((a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]),y))
    return out

def x_at(poly,y):
    return sorted(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
                  for a,b in zip(poly,poly[1:]+poly[:1]) if (a[1]-y)*(b[1]-y)<0)

def grass(y):
    # Existing OSM garden boundary, not measured in the aerial.
    return 84.897+(83.972-84.897)*(y-59.478)/(113.54-59.478)

MAIN_ROAD="摇篮路西段 · 连续沥青"

def north_edge(scene,west,east):
    # The existing solid carriageway supplies the precise shared edge. Use its
    # top boundary rather than a second guessed road width or a buried cap.
    road=scene.objects[MAIN_ROAD]
    rows={}
    for v in road.data.vertices:
        q=road.matrix_world@v.co
        if 84.5<q.x<90.6 and q.z>.04:
            rows[q.x]=min(rows.get(q.x,1e9),q.y)
    line=sorted(rows.items())
    assert len(line)>20 and all(114.6<y<114.9 for x,y in line)
    def get_end(a,b):
        slope=(b[0]-a[0])/(b[1]-a[1])
        for (x0,y0),(x1,y1) in zip(line,line[1:]):
            d=(y1-y0)/(x1-x0)
            x=(a[0]+slope*(y0-a[1]-d*x0))/(1-slope*d)
            if x0<=x<=x1:
                return (x,y0+d*(x-x0))
        raise ValueError("Apron side does not meet the verified road edge")
    left=get_end(*west);right=get_end(*east)
    return [left]+[p for p in line if left[0]<p[0]<right[0]]+[right]

def bounds(data,scene):
    p=[tuple(v) for v in next(x for x in data['road_surfaces'] if x['key']=='w1478721486')['polygon'][0]]
    w0,e0=x_at(p,A); w1,e1=x_at(p,B)
    west=[(w0,A),(grass(62)+.06,62),(grass(108)+.06,108),(w1,B)]
    # Preserve exact south seam; widen into unoccupied paved space up to the stair front.
    # The wall return at y84.53 abruptly narrows the route, not an interpolated diagonal through the wing.
    east=[(e0,A),(95.30,62),(95.30,70.84),(91.89,70.84),(91.89,79.23),
          (95.30,79.23),(95.30,84.38),(89.44,84.38),(89.40,104.45),(89.15,104.55),(89.15,105.71),(89.40,105.87),(e1,B)]
    # Continue the native cap side lines only to the existing southern road
    # boundary, not across the carriageway. Keep the original south footprint.
    wn,en=x_at(p,116.)
    seam=north_edge(scene,((w1,B),(wn,116.)),((e1,B),(en,116.)))
    mid=west+seam+east[::-1]
    return clip(p,A,False),mid

def area(poly):
    return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(poly,poly[1:]+poly[:1]))*.5

def material():
    m=bpy.data.materials.new("学16西院 · 浅灰错缝砖与浅红砖带")
    m.diffuse_color=(.57,.55,.50,1);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links; p=n.get('Principled BSDF')
    p.inputs['Roughness'].default_value=.86
    geo=n.new('ShaderNodeNewGeometry'); xyz=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],xyz.inputs[0])
    def math(op,a,b):
        z=n.new('ShaderNodeMath');z.operation=op
        for v,k in ((a,0),(b,1)):
            if isinstance(v,(float,int)):z.inputs[k].default_value=v
            else:l.new(v,z.inputs[k])
        return z.outputs[0]
    def band(v,lo,hi):return math('MULTIPLY',math('GREATER_THAN',v,lo),math('LESS_THAN',v,hi))
    # The photographs show crossing red rows in the grey courtyard, not a measured tile schedule.
    redmask=math('MULTIPLY',band(xyz.outputs['Y'],64.,84.),
                 math('MAXIMUM',band(xyz.outputs['X'],88.45,88.85),band(xyz.outputs['Y'],75.0,75.4)))
    def brick(c1,c2):
        z=n.new('ShaderNodeTexBrick');z.offset=.5;z.offset_frequency=2
        z.inputs['Color1'].default_value=(*c1,1);z.inputs['Color2'].default_value=(*c2,1)
        z.inputs['Mortar'].default_value=(.37,.36,.33,1);z.inputs['Scale'].default_value=1.
        z.inputs['Brick Width'].default_value=.40;z.inputs['Row Height'].default_value=.30
        z.inputs['Mortar Size'].default_value=.004;z.inputs['Mortar Smooth'].default_value=.005
        l.new(geo.outputs['Position'],z.inputs['Vector']);return z
    grey=brick((.55,.53,.48),(.66,.64,.59));red=brick((.54,.34,.29),(.63,.43,.37))
    mix=n.new('ShaderNodeMixRGB');l.new(redmask,mix.inputs[0]);l.new(grey.outputs['Color'],mix.inputs[1]);l.new(red.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.invert=True;bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.004
    l.new(grey.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
    m["说明"]="照片证灰色矩形错缝砖及局部浅红相交带；砖规格/带位置为效果估配，非测绘"
    return m

def road_mesh(o,data,mat,scene):
    south,mid=bounds(data,scene)
    inv=o.matrix_world.inverted()
    verts=[];faces=[];mats=[]
    def add(poly,closed,index):
        if area(poly)<0:poly=poly[::-1]
        assert area(poly)>0
        i=len(verts); pts=[Vector((x,y,Z)) for x,y in poly];nv=len(pts)
        verts.extend(inv@q for q in pts)
        # tessellate_polygon returns coordinate objects from supplied list.
        for ts in tessellate_polygon([pts]):
            ts=tuple(pts[v] if isinstance(v,int) else v for v in ts)
            q=tuple(i+pts.index(v) for v in ts)
            # top normal +z
            if (ts[1]-ts[0]).cross(ts[2]-ts[0]).z<0:q=q[::-1]
            faces.append(q);mats.append(index)
            if closed:faces.append(tuple(j+nv for j in q[::-1]));mats.append(index)
        if closed:
            verts.extend(inv@Vector((v.x,v.y,BED)) for v in pts)
            for j in range(nv):
                k=(j+1)%nv
                faces.append((i+j,i+j+nv,i+k+nv,i+k));mats.append(index)
    add(south,False,0); add(mid,True,0)
    old=o.data
    d=bpy.data.meshes.new("学16西院 · 连续前庭至摇篮路南缘")
    d.from_pydata(verts,[],faces);d.update()
    d.materials.append(mat)
    for p,i in zip(d.polygons,mats):p.material_index=i
    o.data=d
    if old.users==0:bpy.data.meshes.remove(old)
    o["实景核对"]="118/f,l,b；117/b独立看见西门和前庭；119/r独立北接摇篮路。南端保留，北端按既有精修摇篮路实际南缘截断，前庭按原有绿地/楼脚匹配。"
    o["尺寸口径"]="中段宽度是模型锚点之间空间，不是现场净宽；未改其他道路。"

def meshboxes(col,name,boxes,mat):
    vs=[];fs=[]
    for cx,cy,cz,w,d,h in boxes:
        i=len(vs);vs.extend((cx+u*w/2,cy+v*d/2,cz+z*h/2) for z in (-1,1) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)))
        fs.extend(tuple(i+j for j in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(mat);return o

def simple(n,c):
    m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.58
    return m

def build(scene,data):
    assert not bpy.data.collections.get(GROUP)
    o=scene.objects[ROAD];assert o.type=='MESH' and len(o.data.vertices)==66
    road_mesh(o,data,material(),scene)
    # Three yellow slatted benches seen from both courtyard and garden. Estimated spacing
    # follows the existing grass edge; keep the door stepping and clear path.
    col=bpy.data.collections.new(GROUP);scene.collection.children.link(col)
    col["依据"]="117/b、118/b、119/r；三椅样式及相对草边位置，非逐件测量。"
    yellow=simple("学16西院 · 黄漆座板",(.76,.59,.065)); iron=simple("学16西院 · 深色金属支架",(.085,.082,.07))
    for j,y in enumerate((67.2,76.8,83.0),1):
        x=grass(y)+.64
        slats=[(x+u,y,Z+.48,.105,1.52,.039) for u in (-.18,-.07,.04,.15)]
        slats +=[(x-.23,y,Z+z,.044,1.52,.083) for z in (.60,.70,.80,.90)]
        support=[]
        for dy in (-.60,.60):
            support +=[(x-.17,y+dy,Z+.235,.07,.12,.47),(x+.15,y+dy,Z+.235,.07,.12,.47),
                       (x-.22,y+dy,Z+.48,.07,.10,.92),(x,y+dy,Z+.465,.44,.08,.06)]
        support +=[(x,y,Z+.255,.07,1.26,.06)]
        meshboxes(col,f"学16西院 · 黄椅{j}座背板",slats,yellow)
        meshboxes(col,f"学16西院 · 黄椅{j}支架",support,iron)
    bpy.context.view_layer.update()
    return check(scene,data)

def check(scene,data):
    o=scene.objects[ROAD];assert len(o.data.materials)==1
    assert len(o.data.vertices)>66
    dg=bpy.context.evaluated_depsgraph_get()
    col=scene.collection.children[GROUP]
    assert len(col.objects)==6
    for x in col.objects:
        bm=bmesh.new();bm.from_mesh(x.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,x.name
        bm.free()
    n=0
    def hit(x,y,z=1.15):
        h,q,no,i,obj,_=scene.ray_cast(dg,Vector((x,y,z)),Vector((0,0,-1)),distance=2)
        return (obj,q,i) if h else (None,q,-1)
    for y,xs in ((64,(85.3,88.,91.,94.8)),(70,(85.3,88.,91.,94.8)),
                 (72,(86.5,88.,90.,91.7)),(76,(86.5,88.,90.,91.7)),
                 (80,(85.3,88.,91.,94.8)),(83,(86.5,88.,91.,94.8)),
                 (90,(85.1,86.5,88.,89.25)),(100,(85.1,86.5,88.,89.25)),
                 (110,(85.35,86.5,88.,89.5))):
        for x in xs:
            obj,p,i=hit(x,y)
            assert obj==o and abs(p.z-Z)<.001 and obj.data.polygons[i].material_index==0,(x,y,obj.name if obj else None,p)
            n+=1
    # The formerly penetrating road edge has been pulled outside the north wing.
    for y in (90,95,100,105):
        for x in (89.7,90.15):
            obj,p,i=hit(x,y)
            assert obj!=o,(x,y,p)
    for y in (68,75,82):
        obj,p,i=hit(grass(y)-.25,y,.3)
        assert obj!=o,(y,obj.name if obj else None)
    # The middle thick slab is an independent, closed mesh island; the old planar south cap remains.
    bm=bmesh.new();bm.from_mesh(o.data)
    middle=set(v for v in bm.verts if (o.matrix_world@v.co).z < Z-.03)
    assert middle
    seen=set(middle);stack=list(middle)
    while stack:
        v=stack.pop()
        for e in v.link_edges:
            assert e.is_manifold
            u=e.other_vert(v)
            if u not in seen:seen.add(u);stack.append(u)
    assert len(seen)==2*len(bounds(data,scene)[1]);bm.free()
    paving=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
    # Probe both sides of the precise junction. Direct mesh BVH checks that
    # no legacy cap survives under the main road, and each seam row is paved.
    road=scene.objects[MAIN_ROAD]
    rb=BVHTree.FromPolygons([road.matrix_world@v.co for v in road.data.vertices],
                            [tuple(f.vertices) for f in road.data.polygons])
    seam_hits=0
    for x in (85.2,86.,87.,88.,89.,89.8):
        for y in (113.4,114.1,114.55):
            q,_,_,_=paving.ray_cast(Vector((x,y,.3)),Vector((0,0,-1)),.5)
            assert q is not None and abs(q.z-Z)<1.e-5,(x,y,q)
            seam_hits+=1
        # Existing solid asphalt owns the north side and the apron is absent.
        for y in (115.0,117.0,119.0):
            q,_,_,_=paving.ray_cast(Vector((x,y,.3)),Vector((0,0,-1)),.5)
            r,_,_,_=rb.ray_cast(Vector((x,y,.3)),Vector((0,0,-1)),.5)
            assert q is None and r is not None,(x,y,q,r)
            seam_hits+=1
    foot_hits=0
    # Three benches have two separate grounded metal feet and seat clear of the route.
    for j,y in enumerate((67.2,76.8,83.0),1):
        for dy in (-.6,.6):
            for dx in (-.17,.15):
                p,_,_,_=paving.ray_cast(Vector((grass(y)+.64+dx,y+dy,.2)),Vector((0,0,-1)),.4)
                assert p is not None and abs(p.z-Z)<1.e-5
                foot_hits+=1
        o0=scene.objects[f"学16西院 · 黄椅{j}支架"]
        low=min((o0.matrix_world@v.co).z for v in o0.data.vertices)
        assert abs(low-Z)<1.e-5
    return {"paving_probes":n,"wing_exclusions":8,"old_grass_exclusions":3,"benches":3,"bench_foot_contacts":foot_hits,"closed_apron":1,"north_seam_probes":seam_hits}
