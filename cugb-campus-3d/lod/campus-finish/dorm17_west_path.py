"""B021 west side stone road and red narrow wall-side paving; preserve lawn & old road."""
import bpy,bmesh
from mathutils import Vector

COL="学17楼西侧 · 灰石步道与贴墙暖红步带"
MAIN="学17楼西侧 · 灰石步道"
INNER="学17楼西侧 · 贴墙暖红步带"
OLD="residential · w544569993"
Y0,Y1=280.,314.85
SOURCE=("校方095/r及095/b同站两朝向证西草坪外浅灰错缝石板、淡黄边和墙侧暖红铺地；"
        "091/r及091/b北院连接位置供相对定位；非现场测绘。")

def old_west(poly,y):
    xs=[x+(xx-x)*(y-yy)/(yyy-yy)
        for (x,yy),(xx,yyy) in zip(poly,poly[1:]+poly[:1])
        if min(yy,yyy)<=y<max(yy,yyy)]
    assert xs
    return min(xs)
def grass_outer(y):return 42.55-.00671*(y-278.65)
def grass_inner_edge(y):return 49.62-.00671*(y-278.65)
def red_east(y):return 50.68-.00671*(y-278.65)
def old_poly(data):
    return next(r for r in data["road_surfaces"] if r["key"]=="w544569993")["polygon"][0]
def old_z(scene):
    o=scene.objects[OLD]
    zs=[(o.matrix_world@v.co).z for v in o.data.vertices]
    # The existing north apron cuts the horizontal road mesh locally, not its level.
    assert .04<min(zs)<=max(zs)<.08 and max(zs)-min(zs)<.002
    return max(zs)

def mat(name,c,tile=None,paint=False):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*c,1);p.inputs["Roughness"].default_value=.93
    geo=n.new("ShaderNodeNewGeometry")
    if tile:
        b=n.new("ShaderNodeTexBrick");b.offset=.5;b.offset_frequency=2
        b.inputs["Scale"].default_value=1;b.inputs["Brick Width"].default_value=tile[0]
        b.inputs["Row Height"].default_value=tile[1];b.inputs["Mortar Size"].default_value=.004
        b.inputs["Mortar Smooth"].default_value=.012
        b.inputs["Color1"].default_value=(*[v*1.06 for v in c],1)
        b.inputs["Color2"].default_value=(*[v*.89 for v in c],1)
        b.inputs["Mortar"].default_value=(*[v*.65 for v in c],1)
        l.new(geo.outputs["Position"],b.inputs["Vector"]);l.new(b.outputs["Color"],p.inputs["Base Color"])
        bump=n.new("ShaderNodeBump");bump.inputs["Distance"].default_value=.005
        bump.inputs["Strength"].default_value=.20
        l.new(b.outputs["Fac"],bump.inputs["Height"]);l.new(bump.outputs["Normal"],p.inputs["Normal"])
    elif paint:
        # Faded painted line has no relief. Weathering is only diffuse color.
        tex=n.new("ShaderNodeTexNoise");tex.inputs["Scale"].default_value=25
        tex.inputs["Detail"].default_value=2
        l.new(geo.outputs["Position"],tex.inputs["Vector"])
        ramp=n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color=(.36,.36,.31,1)
        ramp.color_ramp.elements[0].position=.23
        ramp.color_ramp.elements[1].color=(*c,1)
        ramp.color_ramp.elements[1].position=.60
        l.new(tex.outputs["Fac"],ramp.inputs["Fac"]);l.new(ramp.outputs["Color"],p.inputs["Base Color"])
    return m

def slab(col,name,ys,bands,bottom,tops,mats,index):
    """Longitudinally continuous solid with flush material-coded top bands."""
    w=len(bands);h=len(ys);n=w*h
    v=[(b(y),y,z) for layer in (0,1) for y,t in zip(ys,tops)
       for b in bands for z in (bottom if layer==0 else t,)]
    f=[];mi=[]
    def add(q,m=0):f.append(q);mi.append(m)
    for i in range(h-1):
        for j in range(w-1):
            a=i*w+j;b=(i+1)*w+j
            add((a,a+1,b+1,b))
            add((a+n,b+n,b+1+n,a+1+n),index[j] if 0<i<h-2 else 0)
    for i in range(h-1):
        a=i*w;b=(i+1)*w
        add((a,b,b+n,a+n));a+=w-1;b+=w-1
        add((a,a+n,b+n,b))
    for j in range(w-1):
        a=j;b=(h-1)*w+j
        add((a,a+n,a+1+n,a+1));add((b,b+1,b+1+n,b+n))
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    for m in mats:me.materials.append(m)
    for p,i in zip(me.polygons,mi):p.material_index=i
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);col.objects.link(o);o["实景依据"]=SOURCE
    return o

def apply(scene,data):
    assert not scene.objects.get(MAIN)
    assert scene.objects.get("学17楼西侧 · 狭长草坪") and scene.objects.get("学17楼西侧 · 圆弧灰石缘")
    p=old_poly(data);z=old_z(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SOURCE;c["范围"]="只做西草坪之外可见灰石路径及墙前红色窄带；草坪、圆石缘、灯、北院、路轴及原路面对象都保留。"
    west=lambda y:old_west(p,y)+.004
    east=lambda y:grass_outer(y)-.003
    gray=mat("学17西道 · 浅灰大石板",(.49,.49,.48),(.60,.34))
    yellow=mat("学17西道 · 旧淡黄漆",(.74,.57,.23),paint=True)
    red=mat("学17西墙脚 · 暖赭红条砖",(.38,.185,.145),(.29,.14))
    ys=(Y0,Y0+.4,285.,295.,305.,Y1-.4,Y1)
    bs=(west,lambda y:west(y)+.10,lambda y:west(y)+.18,
        lambda y:east(y)-.16,lambda y:east(y)-.065,east)
    slab(c,MAIN,ys,bs,z-.055,[z+.0005]+[z+.009]*(len(ys)-2)+[z+.0005],
         [gray,yellow],[0,1,0,1,0])
    # Thin, shallow red walkway lies entirely BETWEEN grass east edge and B021 west facade,
    # not over grass or existing stair zones. Its ends stop short of both corner returns.
    slab(c,INNER,(Y0+.2,Y0+.5,Y1-.5,Y1-.2),
         (lambda y:grass_inner_edge(y)+.006,red_east),-.027,[z+.004,z+.031,z+.031,z+.004],
         [red],[0])
    bpy.context.view_layer.update()
    return check(scene,data)

def check(scene,data):
    p=old_poly(data);z=old_z(scene)
    for n in (MAIN,INNER):
        bm=bmesh.new();bm.from_mesh(scene.objects[n].data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,n
        bm.free()
    dg=bpy.context.evaluated_depsgraph_get()
    def probe(x,y,name,h=None):
        found,loc,_,_,obj,_=scene.ray_cast(dg,Vector((x,y,.32)),Vector((0,0,-1)),distance=.5)
        assert found and obj.name==name and (h is None or abs(loc.z-h)<.002),(x,y,name,obj.name if obj else None,loc.z)
    for y in (281.,290.,300.,310.,314.):
        probe((old_west(p,y)+grass_outer(y))/2,y,MAIN,z+.009)
        probe((grass_inner_edge(y)+red_east(y))/2,y,INNER,z+.031)
        probe(grass_outer(y)+2.3,y,"学17楼西侧 · 狭长草坪")
    return {"editable_meshes":2,"closed_solids":2,"path_probes":10,"old_lawn_protect_probes":5,
            "nominal_length_m":Y1-Y0}
