"""Paint the existing 114–105 south passage as stone; add bounded warm-brick wall walk."""
import bpy,bmesh
from mathutils import Vector
ROAD="residential · w544569994"
COL="学14南路114 · 灰石通道与墙脚暖砖"
SLAB="学14南路114 · 连续窄砖步带"
CURB="学14南路114 · 贴边浅石缘"
MAT="学14南路114 · 石板与原沥青"
SRC="校方114/6664804 r、105/6664813 r反向看同一通道：灰石错缝铺面、学14暖砖窄步带与低石缘。仅可证段，尺寸估配。"
A=Vector((1.731,167.072,0));B=Vector((33.088,168.005,0));U=(B-A).normalized();N=U.cross(Vector((0,0,1)));L=(B-A).length
def pt(s,d,z):return A+U*s+N*d+Vector((0,0,z))
def stone(t,warm=False):
    g=t.nodes.new("ShaderNodeNewGeometry")
    b=t.nodes.new("ShaderNodeTexBrick");b.offset=.5;b.offset_frequency=2;b.inputs["Scale"].default_value=1.
    b.inputs["Brick Width"].default_value=.21 if warm else .62;b.inputs["Row Height"].default_value=.105 if warm else .31
    b.inputs["Color1"].default_value=(.50,.47,.40,1) if warm else (.42,.43,.42,1)
    b.inputs["Color2"].default_value=(.58,.54,.46,1) if warm else (.48,.49,.47,1)
    b.inputs["Mortar"].default_value=(.30,.28,.24,1) if warm else (.31,.31,.30,1)
    b.inputs["Mortar Size"].default_value=.002 if warm else .0018;b.inputs["Mortar Smooth"].default_value=.001
    t.links.new(g.outputs["Position"],b.inputs["Vector"])
    p=t.nodes.new("ShaderNodeBsdfPrincipled");p.inputs["Roughness"].default_value=.86
    t.links.new(b.outputs["Color"],p.inputs["Base Color"])
    return p.outputs[0],g
def plain(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=.85;return m
def block(c,n,s0,s1,d0,d1,z0,z1,m):
    v=[pt(s,d,z)for z in(z0,z1)for s,d in((s0,d0),(s1,d0),(s1,d1),(s0,d1))]
    f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(n,me);c.objects.link(ob);me.materials.append(m);ob["依据"]=SRC;return ob
def apply(scene):
    o=scene.objects[ROAD]
    assert len(o.data.vertices)==92 and len(o.data.polygons)==90 and len(o.data.materials)==1 and o.data.materials[0].name=="旧干沥青"
    assert any(x.get("档案编号")=="B014" and x.get("地图ID")=="w244249225" for x in scene.objects)
    m=o.data.materials[0].copy();m.name=MAT;m["依据"]=SRC;o.data.materials[0]=m
    t=m.node_tree;out=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output)
    old=out.inputs["Surface"].links[0].from_socket
    p,g=stone(t)
    xyz=t.nodes.new("ShaderNodeSeparateXYZ");t.links.new(g.outputs["Position"],xyz.inputs[0])
    x,y=xyz.outputs[0],xyz.outputs[1]
    def op(mode,a,b):
        n=t.nodes.new("ShaderNodeMath");n.operation=mode
        for i,q in enumerate((a,b)):
            if isinstance(q,(int,float)):n.inputs[i].default_value=q
            else:t.links.new(q,n.inputs[i])
        return n.outputs[0]
    xr=op("MULTIPLY",op("GREATER_THAN",x,.65),op("LESS_THAN",x,33.0))
    yr=op("MULTIPLY",op("GREATER_THAN",y,154.),op("LESS_THAN",y,162.))
    mask=op("MULTIPLY",xr,yr)
    mix=t.nodes.new("ShaderNodeMixShader");mix.name="仅已证直路浅灰石板"
    t.links.new(mask,mix.inputs[0]);t.links.new(old,mix.inputs[1]);t.links.new(p,mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs["Surface"])
    # The narrow paving at B014's actual wall toe is spatially separate.
    # Preserve existing road width/mesh. Do not assume the intermediate
    # area is entirely paved: clear photo extent is the toe strip itself.
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["来源"]=SRC
    warm=bpy.data.materials.new("学14南路114 · 暖灰小砖");warm.use_nodes=True;warm.diffuse_color=(.54,.50,.43,1)
    t=warm.node_tree;t.nodes.clear();p,_=stone(t,True);out=t.nodes.new("ShaderNodeOutputMaterial");t.links.new(p,out.inputs["Surface"])
    curb=plain("学14南路114 · 浅灰低缘",(.44,.44,.41))
    block(c,SLAB,L-14.3,L-.22,.015,1.19,-.02,.09,warm)
    block(c,CURB,L-14.3,L-.22,1.19,1.32,-.02,.09,curb)
    bpy.context.view_layer.update()
def check(scene):
    o=scene.objects[ROAD];m=o.data.materials[0]
    assert len(o.data.vertices)==92 and len(o.data.polygons)==90 and m.name==MAT and m.users==1
    assert all(abs((o.matrix_world@v.co).z-.0523)<.0002 for v in o.data.vertices)
    assert m.node_tree.nodes.get("仅已证直路浅灰石板")
    c=scene.collection.children[COL];assert {o.name for o in c.objects}=={SLAB,CURB}
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
        assert abs(max(v.co.z for v in o.data.vertices)-.09)<.0002
    return {"existing_road_vertices":92,"existing_road_faces":90,"nominal_stone_extent_m":32.35,"new_toe_meshes":2,"old_road_elevation_unchanged":True}
