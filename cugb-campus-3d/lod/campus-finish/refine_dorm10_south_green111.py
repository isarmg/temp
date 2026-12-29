"""Evidence-limited green edge north of Yaolan Road opposite stadium entrance."""
import bpy
from mathutils import Vector
COL="学10南中段111 · 实景草带及木栅"
P="学10南中段111 · "
TAG="pano111_b015_green"
ROAD="摇篮路体育馆段 · 学10侧沥青外步道"
HALL="体育馆北厅111 · 连续灰石前场"
# Follow measured sidewalk edge on existing model; x range approximate from
# 111 north-facing photo and opposite stadium apron footprint.
X0,X1=-45.,-25.
def line(x):
    return 121.55+(x-X0)*.023

def mat(n,rgb):
    m=bpy.data.materials.get(P+n) or bpy.data.materials.new(P+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=.87
    return m

def group(c,n,boxes,m):
    v=[];f=[]
    for a,b,s,t,z0,z1 in boxes:
        k=len(v);v.extend((x,line(x)+y,z) for x,y,z in [(a,s,z0),(b,s,z0),(b,t,z0),(a,t,z0),(a,s,z1),(b,s,z1),(b,t,z1),(a,t,z1)])
        f.extend(tuple(k+i for i in p) for p in [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    mesh=bpy.data.meshes.new(P+n);mesh.from_pydata(v,[],f);mesh.update()
    o=bpy.data.objects.new(P+n,mesh);c.objects.link(o);mesh.materials.append(m);o[TAG]=True;return o

def apply(scene):
    if bpy.data.collections.get(COL):return
    assert scene.collection.all_objects.get(ROAD) and scene.collection.all_objects.get(HALL)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    grass=mat("实景近路草地",(.19,.27,.11));stone=mat("浅灰石缘",(.59,.57,.51)); wood=mat("暖旧木低栏",(.25,.18,.10));pave=mat("灰暖石砖",(.58,.55,.48))
    nodes=pave.node_tree.nodes;links=pave.node_tree.links
    xy=nodes.new("ShaderNodeNewGeometry"); tex=nodes.new("ShaderNodeTexBrick")
    tex.inputs["Scale"].default_value=1.;tex.inputs["Brick Width"].default_value=.23;tex.inputs["Row Height"].default_value=.115;tex.inputs["Mortar Size"].default_value=.003
    tex.inputs["Color1"].default_value=(.57,.55,.49,1);tex.inputs["Color2"].default_value=(.49,.48,.44,1);tex.inputs["Mortar"].default_value=(.37,.36,.33,1)
    links.new(xy.outputs["Position"],tex.inputs["Vector"]);links.new(tex.outputs["Color"],nodes.get("Principled BSDF").inputs["Base Color"])
    # Preserve original sidewalk edge; only fill visibly paved shoulder beyond it.
    group(c,"连续灰砖步带",[(X0,X1,0.,1.65,.02,.11)],pave)
    # Photo shows low stone edge and small wood palings; no invented large earth mound.
    group(c,"连续草面",[(X0,X1,1.79,4.99,-.013,.12)],grass)
    group(c,"低浅石边",[(X0,X1,1.65,1.79,.035,.16)],stone)
    group(c,"木栅水平双杆",[(X0,X1,1.70,1.79,z,z+.045) for z in (.21,.35)],wood)
    # One editable mesh containing the repeated low palings.
    v=[];f=[];x=X0+.10
    while x<X1-.035:
        a,b=x-.028,x+.028; s,t=1.695,1.775;k=len(v)
        v.extend((u,line(u)+d,z) for u,d,z in [(a,s,.15),(b,s,.15),(b,t,.15),(a,t,.15),(a,s,.43),(b,s,.43),(b,t,.43),(a,t,.43),(x,s,.47),(x,t,.47)])
        f.extend(tuple(k+i for i in p) for p in ((0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(7,9,6),(4,8,9,7),(5,6,9,8)))
        x+=.17
    data=bpy.data.meshes.new(P+"尖头低木栅");data.from_pydata(v,[],f);data.update()
    o=bpy.data.objects.new(P+"尖头低木栅",data);c.objects.link(o);data.materials.append(wood);o[TAG]=True
    c["source"]="Official 111/b and 111/r; photo-defined roadside section, no inferred path around building"
    c["limits"]="Existing sidewalk and trees retained. Approximate 20m exposed strip only; east end open, no unsupported extension or inferred rear garden."
def check(scene):
    c=bpy.data.collections.get(COL)
    assert c and scene.collection.all_objects.get(HALL) and scene.collection.all_objects.get(ROAD)
    assert len(c.objects)==5 and all(o.type=="MESH" and o.get(TAG) and len(o.data.polygons)>0 for o in c.objects)
    return {"objects":len(c.objects),"roadside_length_m":X1-X0,"grass_area_approx_m2":64.0,"brick_extension_approx_m2":33.0,"estimated":True}
