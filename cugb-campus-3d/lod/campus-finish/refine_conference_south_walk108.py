"""108 station: confirmed north sidewalk on Yaolan Road south of B023."""
import bpy,bmesh,math
from statistics import median
COL="国际会议中心南沿108 · 连续暖灰砖人行道"
BASE="会南108 · 人行石基层"
TOP="会南108 · 暖灰错缝砖面"
SRC="校方108/6664810 l、b同一站连续北侧石铺和低缘；109/6664809 r只作摇篮路方位辅助；视觉估配非测绘"
X0,X1=-109.9,-103.50
OFF=.28
WIDTH=2.50

def road_section(o):
    v=[o.matrix_world@p.co for p in o.data.vertices]
    edges=[(v[e.vertices[0]],v[e.vertices[1]]) for e in o.data.edges]
    def y(x):
        vals=[a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x) for a,b in edges if min(a.x,b.x)<=x<max(a.x,b.x)]
        if len(vals)<2:raise ValueError(("No original Yaolan road section at",x))
        low,high=min(vals),max(vals)
        assert 4.8<high-low<6.2,(x,low,high)
        return high
    return y

def mat(name,rgb,brick=False):
    m=bpy.data.materials.new(COL+" · "+name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    t=m.node_tree;n=t.nodes;l=t.links;p=n.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=.88
    if brick:
        geo=n.new("ShaderNodeNewGeometry");geo.location=(-520,100)
        tex=n.new("ShaderNodeTexBrick");tex.name="实景暖灰错缝小砖";tex.location=(-300,100)
        tex.offset=.5;tex.offset_frequency=2;tex.inputs["Scale"].default_value=1.
        tex.inputs["Brick Width"].default_value=.21;tex.inputs["Row Height"].default_value=.105
        tex.inputs["Mortar Size"].default_value=.0018;tex.inputs["Mortar Smooth"].default_value=.001
        tex.inputs["Color1"].default_value=(.53,.51,.45,1);tex.inputs["Color2"].default_value=(.64,.61,.54,1)
        tex.inputs["Mortar"].default_value=(.33,.32,.29,1)
        l.new(geo.outputs["Position"],tex.inputs["Vector"]);l.new(tex.outputs["Color"],p.inputs["Base Color"])
        bump=n.new("ShaderNodeBump");bump.invert=True;bump.inputs["Strength"].default_value=.18;bump.inputs["Distance"].default_value=.004
        l.new(tex.outputs["Fac"],bump.inputs["Height"]);l.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m

def slab(c,name,edge,lo,hi,m):
    # Indexed manifold top and bottom, with enough stations to follow the
    # source road bend without any separate disconnected pavement fragments.
    count=41;xs=[X0+i*(X1-X0)/count for i in range(count+1)]
    v=[]
    for x in xs:
        y=edge(x)+OFF
        v.extend(((x,y,lo),(x,y+WIDTH,lo),(x,y,hi),(x,y+WIDTH,hi)))
    f=[(0,2,3,1)]
    for j in range(count):
        k=j*4
        f.extend(((k,k+1,k+5,k+4),(k+2,k+6,k+7,k+3),
                  (k,k+4,k+6,k+2),(k+1,k+3,k+7,k+5)))
    k=count*4;f.append((k,k+1,k+3,k+2))
    # Faces were laid with increasing X; recalc gives consistent outward normals.
    m0=bpy.data.meshes.new(name);m0.from_pydata(v,[],f);m0.update()
    bm=bmesh.new();bm.from_mesh(m0);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m0);bm.free()
    m0.update();o=bpy.data.objects.new(name,m0);c.objects.link(o);m0.materials.append(m);o["依据"]=SRC;return o

def apply(scene):
    old=scene.objects["摇篮路"];edge=road_section(old)
    a,b=edge(X0),edge(X1)
    assert 116.6<a<117.5 and 117.0<b<117.5,(a,b)
    if scene.collection.children.get(COL):raise ValueError("Duplicate B023 south sidewalk")
    # Read the existing kerb heights, never overlay or delete those meshes.
    # The new walkway begins 0.28 m behind the actual road's northern edge.
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();tops=[]
    for x in (-109.8,-108.5,-107.0,-106.,-104.):
        for off in (.06,.14,.20):
            ok,q,n,idx,o,m=scene.ray_cast(dg,(x,edge(x)+off,.35),(0,0,-1),distance=.43)
            if ok and .09<q.z<.26 and n.z>.7 and ("路沿石" in o.name or "缘石" in o.name or "道牙" in o.name):
                tops.append(q.z)
    z=min(.218,max(.135,median(tops)-.003)) if tops else .15
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SRC
    c["范围"]="北侧-109.9至-103.5m正式裁切范围内已有道路外；名义2.5m宽，不跨支路/不加树、不外推未知路口"
    c["缘石顶面采样"]=len(tops);c["新铺装顶标高"]=z
    slab(c,BASE,edge,-.035,z-.018,mat("灰色基层",(.39,.38,.34)))
    slab(c,TOP,edge,z-.018,z,mat("暖灰砖",(.58,.56,.49),True))
    return c

def check(scene):
    c=scene.collection.children.get(COL);assert c and {o.name for o in c.objects}=={BASE,TOP}
    edge=road_section(scene.objects["摇篮路"])
    for o in c.objects:
        bm=bmesh.new()
        try:
            bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.10,o.name
            assert all(X0-.001<=v.co.x<=X1+.001 and OFF-.001<=v.co.y-edge(v.co.x)<=OFF+WIDTH+.001 for v in bm.verts)
        finally:bm.free()
    return {"editable_meshes":2,"nominal_length_m":X1-X0,"nominal_width_m":WIDTH,"kerb_surface_samples":c["缘石顶面采样"],"top_z_m":c["新铺装顶标高"],"original_road_and_kerb_preserved":True}
