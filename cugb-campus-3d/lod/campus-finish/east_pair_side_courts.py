"""2026 B059/B064 passage: independently editable side courts with protected old grass."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL="东1东2楼新通道 · 两侧实际铺装院坪"
NORTH="东2楼南侧 · 连续浅灰院坪"
SOUTH="东1楼北侧 · 连续浅灰院坪"
TREE_GRASS="新通道侧院 · 树脚小岛"
A=Vector((56.1,230.40,0));D=Vector((114.2,233.15,0))-A;U=D.normalized();N=U.cross(Vector((0,0,1)))
BASE=-.027
TOP=.111
OLD_OBJECTS=("新通道 · 基础浅灰铺装","新通道 · 浅灰路缘","新通道 · 窄绿化带","乔木岛 · 照片近似草地")
SOURCE="2026学校后勤原照314475，东西新通道两侧活动铺地及树池；与现有中心步道、绿带、草岛、树干位置协调。"
def p(u,v,z,side):return tuple(A+u*U+side*v*N+Vector((0,0,z)))
def local(xy):
    q=Vector((*xy,0))-A;return (q.dot(U),q.dot(N))
def outer(side,u):
    # 0.40 m keep-away from actual adjacent building long wall.
    if side<0:return 14.64+(13.96-14.64)*(u-3.39)/(43.31-3.39)-.40
    return 14.27+(15.53-14.27)*(u-5.10)/(45.93-5.10)-.40
def config(side):
    # Actual old grass rectangles from refine_east_pair.walkway are untouched.
    # Positive v is toward B064; negative toward B059. Tree centres come from the original module.
    if side<0:
        return (21.20,42.80),[(40.40,42.,5.50,7.10)],(3.20,5.50,7.10)
    return (17.20,45.00),[(19.75,21.25,3.20,3.95),
                            (22.58,28.62,3.20,5.03),
                            (29.55,31.05,3.20,3.82)],(3.20,3.82,3.95,5.03)
def material(name,color,tile=None):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links;pr=n.get("Principled BSDF")
    pr.inputs["Base Color"].default_value=(*color,1);pr.inputs["Roughness"].default_value=.92
    geo=n.new("ShaderNodeNewGeometry")
    if tile:
        b=n.new("ShaderNodeTexBrick");b.offset=.5;b.offset_frequency=2
        b.inputs["Scale"].default_value=1;b.inputs["Brick Width"].default_value=tile[0]
        b.inputs["Row Height"].default_value=tile[1];b.inputs["Mortar Size"].default_value=.0035
        b.inputs["Mortar Smooth"].default_value=.012
        b.inputs["Color1"].default_value=(*[min(1.0,v*1.065) for v in color],1)
        b.inputs["Color2"].default_value=(*[v*.89 for v in color],1)
        b.inputs["Mortar"].default_value=(*[v*.71 for v in color],1)
        l.new(geo.outputs["Position"],b.inputs["Vector"]);l.new(b.outputs["Color"],pr.inputs["Base Color"])
        bump=n.new("ShaderNodeBump");bump.inputs["Distance"].default_value=.004
        bump.inputs["Strength"].default_value=.19
        l.new(b.outputs["Fac"],bump.inputs["Height"]);l.new(bump.outputs["Normal"],pr.inputs["Normal"])
    else:
        noise=n.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=24
        l.new(geo.outputs["Position"],noise.inputs["Vector"])
        ramp=n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color=(*[v*.55 for v in color],1)
        ramp.color_ramp.elements[1].color=(*[min(1,v*1.3) for v in color],1)
        l.new(noise.outputs["Fac"],ramp.inputs["Fac"]);l.new(ramp.outputs["Color"],pr.inputs["Base Color"])
    return m

def mesh(col,name,v,f,m):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    # Ignore unused grid vertices by making only required points and orienting normals.
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);col.objects.link(o);me.materials.append(m);o["证据"]=SOURCE
    return o

def court(col,side,name,m):
    (start,end),holes,vc=config(side)
    us=sorted(set([start,end]+[x for a,b,_,_ in holes for x in (a,b)]))
    vv=[lambda u,x=x:x for x in vc]+[lambda u:outer(side,u)]
    h,w=len(us),len(vv)
    active=set()
    for i in range(h-1):
        for j in range(w-1):
            u=(us[i]+us[i+1])/2;v=(vv[j](u)+vv[j+1](u))/2
            if not any(a<u<b and c<v<d for a,b,c,d in holes):active.add((i,j))
    verts=[];idx={};faces=[]
    def vi(i,j,z):
        k=(i,j,z)
        if k not in idx:
            idx[k]=len(verts);verts.append(p(us[i],vv[j](us[i]),TOP if z else BASE,side))
        return idx[k]
    for i,j in sorted(active):
        q=((i,j),(i+1,j),(i+1,j+1),(i,j+1))
        faces.extend((tuple(vi(*k,1) for k in q),tuple(vi(*k,0) for k in reversed(q))))
        for a,b,k in ((q[0],q[1],(i,j-1)),(q[1],q[2],(i+1,j)),
                      (q[2],q[3],(i,j+1)),(q[3],q[0],(i-1,j))):
            if k not in active:faces.append((vi(*a,0),vi(*b,0),vi(*b,1),vi(*a,1)))
    return mesh(col,name,verts,faces,m)

def grass_holes(col,m):
    # North enclosed tree island and two south-edge notches where original tree centres lie.
    rects=((-1,40.40,42.,5.50,7.10),(1,19.75,21.25,3.20,3.95),
           (1,29.55,31.05,3.20,3.82))
    v=[];f=[]
    for side,a,b,c,d in rects:
        n=len(v)
        v.extend(p(u,q,z,side) for z in (BASE,.097) for u,q in ((a,c),(b,c),(b,d),(a,d)))
        f.extend(tuple(n+i for i in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    return mesh(col,TREE_GRASS,v,f,m)

def apply_east_pair_side_courts(scene,data):
    assert not bpy.data.collections.get(COL)
    for name in OLD_OBJECTS:assert scene.objects.get(name),name
    row={r.get("archive_code"):r for r in data["buildings"]}
    assert row["B059"]["key"]=="w743552440" and row["B064"]["key"]=="w980542745"
    # Anchor the nominal limits to the actual scope, guarding against a remapped footprint.
    for side,code,ids in ((-1,"B059",(4,3)),(1,"B064",(3,5))):
        poly=row[code]["polygon"][0]
        for i in ids:
            u,v=local(poly[i]);assert abs(abs(v)-outer(side,u)-.40)<.06
    col=bpy.data.collections.new(COL);scene.collection.children.link(col)
    col["依据"]=SOURCE
    col["范围"]="既有新通道中心线及4m铺面、原三块草岛、原树干和两栋外墙不改；不复建拆除的平房，不据照片猜实际完整场地边界。"
    gray=material("东西新通道侧院 · 米灰矩形石砖",(.61,.61,.57),(.56,.30))
    grass=material("东西新通道侧院 · 树脚草岛",(.13,.27,.07))
    court(col,-1,NORTH,gray);court(col,1,SOUTH,gray);grass_holes(col,grass)
    bpy.context.view_layer.update()
    return check_east_pair_side_courts(scene,data)

def check_east_pair_side_courts(scene,data):
    names=(NORTH,SOUTH,TREE_GRASS)
    for n in names:
        o=scene.objects[n];bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,n;bm.free()
    for o in OLD_OBJECTS:assert scene.objects.get(o)
    meshes={n:BVHTree.FromPolygons([scene.objects[n].matrix_world@v.co for v in scene.objects[n].data.vertices],
                                  [tuple(f.vertices) for f in scene.objects[n].data.polygons],all_triangles=False) for n in names}
    def probe(n,u,v,side,z=None):
        q=meshes[n].ray_cast(Vector(p(u,v,.25,side)),Vector((0,0,-1)),.4)
        if z is None:assert q[0] is None,(n,u,v,side)
        else:assert q[0] and abs(q[0].z-z)<.002,(n,u,v,side,q)
    for side,n in ((-1,NORTH),(1,SOUTH)):
        for u in ((22.,28.,36.,42.4) if side<0 else (18.,24.,33.,43.)):
            for v in (8.8,11.5):probe(n,u,v,side,TOP)
        for u in (25.,36.):probe(n,u,0.,side)
    for u,v,side,n in ((41.2,6.3,-1,NORTH),(20.5,3.6,1,SOUTH),(30.3,3.55,1,SOUTH)):
        probe(n,u,v,side);probe(TREE_GRASS,u,v,side,.097)
    # Old large grass island at u25.6, south d3.17..4.97 stays wholly out of new southern hardscape.
    for u in (23.1,25.6,28.1):
        probe(SOUTH,u,4.2,1)
    return {"editable_meshes":3,"closed_solids":3,"court_probes":16,"old_center_clear_probes":4,
            "tree_hole_and_soil_probes":6,"existing_grass_clear_probes":3}
