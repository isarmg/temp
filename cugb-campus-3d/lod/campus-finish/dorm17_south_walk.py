"""Editable stone paving between B021 south facade and B059 north facade."""
import bpy,bmesh
from mathutils import Vector
COL="学17南侧与学2北侧 · 灰石夹道"
ROAD="residential · w868296017"
MAIN="学17—学2夹道 · 灰石与嵌色边线"
RAISED="学2北侧夹道 · 低铺装与白线"
X0,X1=64.0,109.65
SPANS=((70.0,94.25),(100.35,109.30))
SOUTH=((58.333,260.257),(113.132,261.928))
NORTH=((62.938,264.197),(110.248,264.48))
SOURCE=("校方全景092/f,b及093/f,b双机位双向；2026学2北墙照片314450证低缘和白边线。"
        "尺寸相对原足迹及w868296017视觉估配，非实地测绘。")
def ax(edge,x):
    (x0,y0),(x1,y1)=edge
    return y0+(y1-y0)*(x-x0)/(x1-x0)
def south(x):return ax(SOUTH,x)+.20
def north(x):return ax(NORTH,x)-.41
def mat(name,col,brick=None):
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*col,1);p.inputs["Roughness"].default_value=.91
    if brick:
        geo=n.new("ShaderNodeNewGeometry")
        br=n.new("ShaderNodeTexBrick");br.offset=.5;br.offset_frequency=2
        br.inputs["Scale"].default_value=1
        br.inputs["Brick Width"].default_value=brick[0];br.inputs["Row Height"].default_value=brick[1]
        br.inputs["Mortar Size"].default_value=.004
        br.inputs["Mortar Smooth"].default_value=.012
        br.inputs["Color1"].default_value=(*[v*1.08 for v in col],1)
        br.inputs["Color2"].default_value=(*[v*.88 for v in col],1)
        br.inputs["Mortar"].default_value=(*[v*.67 for v in col],1)
        l.new(geo.outputs["Position"],br.inputs["Vector"]);l.new(br.outputs["Color"],p.inputs["Base Color"])
        bump=n.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.21
        bump.inputs["Distance"].default_value=.004
        l.new(br.outputs["Fac"],bump.inputs["Height"]);l.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m
def slab(col,name,xs,bands,z0,zs,mats,mid):
    """Single closed solid; all paint colors are coplanar face materials."""
    w=len(bands);h=len(xs);n=w*h
    v=[(x,b(x),z) for layer in (0,1) for x,z1 in zip(xs,zs)
       for b in bands for z in (z0 if layer==0 else z1,)]
    f=[];mi=[]
    def add(q,m=0):f.append(q);mi.append(m)
    for i in range(h-1):
        for j in range(w-1):
            a=i*w+j;b=(i+1)*w+j
            add((a,a+1,b+1,b))
            add((a+n,b+n,b+1+n,a+1+n),mid[j] if 0<i<h-2 else 0)
    for i in range(h-1):
        a=i*w;b=(i+1)*w
        add((a,b,b+n,a+n))
        a+=w-1;b+=w-1
        add((a,a+n,b+n,b))
    for j in range(w-1):
        a=j;b=(h-1)*w+j
        add((a,a+n,a+1+n,a+1));add((b,b+1,b+1+n,b+n))
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    for m in mats:me.materials.append(m)
    for p,i in zip(me.polygons,mi):p.material_index=i
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);col.objects.link(o);o["来源"]=SOURCE;o["建模边界"]="保留原路面、原两侧楼及旧北门阶；不创建障碍物。"
    return o
def base_z(scene):
    o=scene.objects[ROAD];zs=[(o.matrix_world@v.co).z for v in o.data.vertices]
    assert max(zs)-min(zs)<.001 and .045<=max(zs)<=.07
    return max(zs)
def apply(scene,data=None):
    assert not scene.objects.get(MAIN)
    if data:
        b={r.get("archive_code"):r for r in data["buildings"]}
        assert (tuple(b["B059"]["polygon"][0][5]),tuple(b["B059"]["polygon"][0][0]))==SOUTH
        assert (tuple(b["B021"]["polygon"][0][6]),tuple(b["B021"]["polygon"][0][5]))==NORTH
    z=base_z(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SOURCE
    gray=mat("夹道主面 · 浅灰矩形石板",(.48,.49,.485),(.60,.32))
    pale=mat("夹道 · 白色边漆",(.78,.78,.73))
    yellow=mat("夹道 · 淡黄色旧线",(.69,.52,.20))
    small=mat("学2北侧 · 细灰砖铺面",(.39,.40,.38),(.26,.13))
    stone=mat("学2北侧 · 低灰石缘",(.51,.51,.49))
    b=[south,lambda x:north(x)-.32,lambda x:north(x)-.24,
       lambda x:north(x)-.205,lambda x:north(x)-.115,north]
    xs=(X0,X0+.38,X1-.38,X1)
    slab(c,MAIN,xs,b,z-.055,[z+.0004,z+.009,z+.009,z+.0004],
         [gray,pale,yellow],[0,1,0,2,0])
    # Keep the two original B059 north door stair envelopes free of the raised band.
    for i,(a,b) in enumerate(SPANS):
        xs=(a,a+.18,b-.18,b)
        bands=(south,lambda x:south(x)+.34,lambda x:south(x)+.405,
               lambda x:south(x)+.50,lambda x:south(x)+.59)
        slab(c,f"{RAISED} {i+1:02d}",xs,bands,z-.055,
             [z+.009,z+.075,z+.075,z+.009],[small,pale,stone],[0,1,0,2])
    bpy.context.view_layer.update()
    return check(scene)
def check(scene):
    z=base_z(scene)
    names=[MAIN]+[f"{RAISED} {i+1:02d}" for i in range(len(SPANS))]
    for n in names:
        bm=bmesh.new();bm.from_mesh(scene.objects[n].data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,n
        bm.free()
    dg=bpy.context.evaluated_depsgraph_get()
    def probe(x,y,name,h):
        found,loc,_,_,obj,_=scene.ray_cast(dg,Vector((x,y,.25)),Vector((0,0,-1)),distance=.4)
        assert found and obj.name==name and abs(loc.z-h)<.002,(x,y,name,obj.name if obj else None,loc.z)
    for x in (65.,72.,81.,91.,97.,104.,108.7):
        probe(x,(south(x)+north(x))/2,MAIN,z+.009)
    for i,(a,b) in enumerate(SPANS):
        x=(a+b)/2
        probe(x,south(x)+.29,names[i+1],z+.075)
    return {"editable_meshes":3,"closed_solids":3,"centerline_clear_probes":7,
            "raised_strip_probes":2,"nominal_length_m":X1-X0}
