"""One separately witnessed golden angular boulder at the east garden fork; mineral identity unknown."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_xinshengdai_fossilwood import COL as FOSSIL_COL,signature
from refine_xinshengdai_paths import FLOOR as PATH
from leiyuan_north_walk import mat
COL='新生代广场 · 东丘实见浅黄景石'
ROCK='新生代东丘 · 一体淡黄扁棱景石'
GROUND='新生代广场 · 原边界草皮'
GROUND2='新生代广场'
SOURCE='校方098/63820817 f，099/63820818 f，硅化木官网原近照背景；Esri 41468、49999、12718同位亮块，形体名义拟配，矿物名称不明'
X,Y=-12.32,263.32
def bv(o):return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def zhit(b,x,y):
    return b.ray_cast(Vector((x,y,2.)),Vector((0,0,-1)),2.15)[0]
def materials():
    result=[]
    for n,rgb in [('浅黄上破面',(.64,.48,.29)),('暖灰黄风化侧面',(.43,.32,.20)),('低略深灰黄底面',(.37,.30,.19))]:
        m=mat('新生代东丘 · '+n,rgb);p=m.node_tree.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.9
        ns=m.node_tree.nodes;ln=m.node_tree.links;g=ns.new('ShaderNodeNewGeometry');noise=ns.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=6.;noise.inputs['Detail'].default_value=3.;noise.inputs['Roughness'].default_value=.65;ln.new(g.outputs['Position'],noise.inputs['Vector'])
        ramp=ns.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color=tuple(v*.73 for v in rgb)+(1,);ramp.color_ramp.elements[1].color=tuple(min(1,v*1.12) for v in rgb)+(1,)
        ln.new(noise.outputs['Fac'],ramp.inputs[0]);ln.new(ramp.outputs[0],p.inputs['Base Color'])
        bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.012
        ln.new(noise.outputs['Fac'],bump.inputs['Height']);ln.new(bump.outputs[0],p.inputs['Normal']);result.append(m)
    return result
def apply(scene):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['依据']=SOURCE
    keep=[scene.objects[GROUND],scene.objects[GROUND2],scene.objects[PATH],*bpy.data.collections[FOSSIL_COL].objects]
    for o in keep:c['old_'+o.name]=signature(o)
    g=bv(scene.objects[GROUND]);pz=zhit(g,X,Y);assert pz and .02<pz.z<.03
    z=pz.z
    # Stepped natural contours with a broad irregular pale roof and darker
    # fractured faces. Dimensions limited to aerial/photo envelope.
    rings=(
      ((-1.05,-.34,-.016),(-.49,-.57,-.016),(.47,-.57,-.016),(.98,-.31,-.016),(1.02,.28,-.016),(.48,.52,-.016),(-.49,.56,-.016),(-1.03,.30,-.016)),
      ((-1.18,-.38,.26),(-.63,-.66,.30),(.54,-.64,.29),(1.14,-.33,.20),(1.12,.33,.25),(.48,.65,.27),(-.52,.68,.32),(-1.13,.34,.36)),
      ((-.95,-.31,.56),(-.56,-.45,.83),(.26,-.46,.86),(.90,-.22,.50),(.87,.30,.43),(.39,.46,.68),(-.42,.47,.75),(-.84,.23,.69))
    )
    v=[(X+x,Y+y,z+h) for ring in rings for x,y,h in ring]
    # Offset crest vertices make the broad pale upper surface come from
    # distinct large planes rather than a spherical placeholder.
    v += [(X-.34,Y-.07,z+.98),(X+.30,Y+.08,z+.85)]
    f=[tuple(range(7,-1,-1))];mi=[2]
    for level in (0,1):
        for i in range(8):
            j=(i+1)%8;f.append((level*8+i,level*8+j,(level+1)*8+j,(level+1)*8+i));mi.append(2 if level==0 else 1)
    f.extend([(16,17,24),(17,18,24),(18,25,24),(18,19,25),(19,20,25),(20,21,25),(21,22,25),(22,24,25),(22,23,24),(23,16,24)])
    mi.extend([0]*10)
    me=bpy.data.meshes.new(ROCK);me.from_pydata(v,[],f);me.update()
    for m in materials():me.materials.append(m)
    for p,i in zip(me.polygons,mi):p.material_index=i
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(ROCK,me);c.objects.link(o);o['依据']=SOURCE;bpy.context.view_layer.update()
    return check(scene)
def check(scene):
    c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={ROCK}
    for o in (scene.objects[GROUND],scene.objects[GROUND2],scene.objects[PATH],*bpy.data.collections[FOSSIL_COL].objects):
        assert signature(o)==c['old_'+o.name],o.name
    o=c.objects[ROCK];bm=bmesh.new();bm.from_mesh(o.data)
    assert len(bm.verts)==26 and all(e.is_manifold and e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True)>.5;bm.free()
    rock=bv(o);grass=bv(scene.objects[GROUND]);path=bv(scene.objects[PATH]);tree=bv(scene.objects['自然分枝树干'])
    d=bpy.context.evaluated_depsgraph_get();n=0
    for i in range(17):
        x=X-1.2+i*.15
        for j in range(11):
            y=Y-.75+j*.15
            h=zhit(rock,x,y)
            if h is None:continue
            g=zhit(grass,x,y)
            assert g and g.z+.15<h.z<g.z+1.04,(x,y,h)
            assert zhit(path,x,y) is None
            assert tree.ray_cast(Vector((x,y,1.7)),Vector((0,0,-1)),1.7)[0] is None
            yes,p,_,_,r,_=scene.ray_cast(d,Vector((x,y,1.7)),Vector((0,0,-1)),distance=1.8)
            assert yes and r.name==ROCK,(x,y,r.name if yes else None)
            n+=1
    for v in o.data.vertices:
        x,y,z=v.co
        g=zhit(grass,x,y);assert g and g.z-.02<z<g.z+1.03
        if z<g.z:
            assert .010<g.z-z<.018
        assert zhit(path,x,y) is None
        assert tree.ray_cast(Vector((x,y,1.7)),Vector((0,0,-1)),1.7)[0] is None
        n+=1
    # Confirm clear old turf outside footprint on both sides, no scattered rocks.
    for x,y in ((X-1.5,Y),(X+1.5,Y),(X,Y-.9),(X,Y+.9)):
        assert zhit(rock,x,y) is None and zhit(grass,x,y) is not None;n+=1
    return {'editable_meshes':1,'physical_probes':n,'model_bounds_m':[2.32,1.34,.996],'mineral_identity':'unknown'}
