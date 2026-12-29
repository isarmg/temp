"""111 north entrance: continuous stone-paved apron, without loose tile geometry."""
import bpy
import bmesh
WALK="摇篮路体育馆段 · 体育馆侧沥青外步道"
APRON="体育馆北厅111 · 连续灰石前场"
COL="体育馆北厅111 · 门前铺面"
MAT="体育馆北厅111 · 灰石方砖纹理"
WALK_MAT="体育馆北厅111 · 石材接原步道"
SRC="校方全景111/6664807 f：北厅暗石门架外连续灰石铺地及路缘；估配尺寸非测绘。"
X0,X1=-42.,-22.
N=80
def inner(x):
    return 110.077+(x+35)*.0243+.03
def back(x):
    return 104.35+(x+32)*.033
def stone(t):
    g=t.nodes.new('ShaderNodeNewGeometry')
    brick=t.nodes.new('ShaderNodeTexBrick');brick.name='连续方砖缝与灰度'
    t.links.new(g.outputs['Position'],brick.inputs['Vector'])
    brick.offset=0.;brick.offset_frequency=2;brick.squash=1.
    brick.inputs['Scale'].default_value=1.
    brick.inputs['Brick Width'].default_value=.26
    brick.inputs['Row Height'].default_value=.26
    brick.inputs['Mortar Size'].default_value=.003
    brick.inputs['Mortar Smooth'].default_value=.001
    brick.inputs['Color1'].default_value=(.43,.41,.38,1)
    brick.inputs['Color2'].default_value=(.53,.51,.47,1)
    brick.inputs['Mortar'].default_value=(.28,.26,.24,1)
    p=t.nodes.new('ShaderNodeBsdfPrincipled');p.name='暖灰石面'
    t.links.new(brick.outputs['Color'],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.89
    noise=t.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=110.;noise.inputs['Detail'].default_value=2
    t.links.new(g.outputs['Position'],noise.inputs['Vector'])
    bump=t.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0008;bump.inputs['Strength'].default_value=.13
    t.links.new(noise.outputs['Fac'],bump.inputs['Height']);t.links.new(bump.outputs[0],p.inputs['Normal'])
    return p.outputs[0],g
def apply(scene):
    old=scene.objects[WALK]
    assert len(old.data.materials)==1 and old.data.materials[0].name=="林荫路暖灰人行道"
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['来源']=SRC
    m=bpy.data.materials.new(MAT);m.use_nodes=True;m['依据']=SRC;m.diffuse_color=(.48,.46,.43,1)
    t=m.node_tree;t.nodes.clear()
    p,_=stone(t);out=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(p,out.inputs['Surface'])
    v=[];f=[]
    for i in range(N+1):
        x=X0+(X1-X0)*i/N
        a,b=back(x),inner(x)
        v.extend([(x,a,-.02),(x,b,-.02),(x,b,.106),(x,a,.106)])
        if i:
            k=4*(i-1)
            f.extend([(k,k+4,k+5,k+1),(k+1,k+5,k+6,k+2),(k+2,k+6,k+7,k+3),(k+3,k+7,k+4,k)])
    f.extend([(0,1,2,3),(4*N+3,4*N+2,4*N+1,4*N)])
    me=bpy.data.meshes.new(APRON);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(APRON,me);c.objects.link(ob);ob.data.materials.append(m);ob['来源']=SRC
    # Just the adjoining existing walkway segment changes finish; same mesh and height.
    wm=old.data.materials[0].copy();wm.name=WALK_MAT;wm['依据']=SRC
    old.data.materials[0]=wm
    t=wm.node_tree;out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    prev=out.inputs['Surface'].links[0].from_socket
    p,g=stone(t)
    sep=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(g.outputs['Position'],sep.inputs[0])
    def op(mode,a,b):
        n=t.nodes.new('ShaderNodeMath');n.operation=mode
        for i,q in enumerate((a,b)):
            if isinstance(q,(int,float)):n.inputs[i].default_value=q
            else:t.links.new(q,n.inputs[i])
        return n.outputs[0]
    mask=op('MULTIPLY',op('GREATER_THAN',sep.outputs[0],X0),op('LESS_THAN',sep.outputs[0],X1))
    mix=t.nodes.new('ShaderNodeMixShader');mix.name='仅北厅入口前石面'
    t.links.new(mask,mix.inputs[0]);t.links.new(prev,mix.inputs[1]);t.links.new(p,mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs['Surface'])
def check(scene):
    ob=scene.objects[APRON];old=scene.objects[WALK]
    assert old.data.materials[0].name==WALK_MAT and old.data.materials[0].users==1
    assert len(old.data.vertices)==1062
    assert ob.data.materials[0].name==MAT and len(ob.data.vertices)==324
    bm=bmesh.new();bm.from_mesh(ob.data)
    try:
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>10.
    finally:bm.free()
    assert max(v.co.z for v in ob.data.vertices)<.107
    assert old.data.materials[0].node_tree.nodes.get('仅北厅入口前石面')
    return {'continuous_solid':True,'nominal_extent_m':X1-X0,'nominal_slab_top_m':.106,'original_walk_vertices':1062,'added_objects':1,'flat_editable_pavers':True}
