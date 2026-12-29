"""Editable B021 west lawn, curb and six observed low cylindrical garden lights."""
import math
import bpy
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

COL="学17楼西侧 · 草坪石缘与矮灯"
LAWN="学17楼西侧 · 狭长草坪"
CURB="学17楼西侧 · 圆弧灰石缘"
LIGHT="学17楼西侧 · 草坪矮灯"
X0,X1=42.55,49.62
Y0,Y1=278.65,316.05
W=.125
R=1.06
BASE=-.025
TOP=.108
CURB_TOP=.166
LAMP_Y=(279.85,285.1,292.6,301.0,309.1,313.5)
SOURCE=("校方校园全景095/63820814/b及r（同机位不同方向），"
        "沿原B021西长墙i10与旧w544569993道路边估配。")

def outline(inset=0):
    """Nominal outer corners, following original i10 slight westward slope."""
    out=[]
    # Only west return corners visibly rounded; wall-side corners are small.
    for theta,rad in ((-90,.22),(0,.22),(90,R),(180,R)):
        # Arc centres fixed between inset loops.
        cx0=(X1-rad if theta in (-90,0) else X0+rad)
        cy0=(Y0+rad if theta in (-90,180) else Y1-rad)
        rad-=inset
        for j in range(13):
            a=math.radians(theta+90*j/12)
            x=cx0+rad*math.cos(a); y=cy0+rad*math.sin(a)
            out.append((x-.00671*(y-Y0),y))
    return out

def material(name,color,texture=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=.7 if not texture else .92
    if texture:
        geo=n.new("ShaderNodeNewGeometry")
        noise=n.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=texture
        noise.inputs["Detail"].default_value=2
        l.new(geo.outputs["Position"],noise.inputs["Vector"])
        ramp=n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color=(*[v*.55 for v in color],1)
        ramp.color_ramp.elements[1].color=(*[min(1,v*1.5) for v in color],1)
        l.new(noise.outputs["Fac"],ramp.inputs["Fac"]);l.new(ramp.outputs["Color"],p.inputs["Base Color"])
        bump=n.new("ShaderNodeBump");bump.inputs["Distance"].default_value=.009
        bump.inputs["Strength"].default_value=.28
        l.new(noise.outputs["Fac"],bump.inputs["Height"]);l.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m

def mesh(col,name,v,f,mats,mi=None):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    for m in mats: me.materials.append(m)
    if mi:
        for p,i in zip(me.polygons,mi):p.material_index=i
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);col.objects.link(o)
    o["实景依据"]=SOURCE;o["尺寸"]="位置、尺度为照片匹配的模型估值，非测绘。"
    return o

def lamp(col,i,y,mats):
    # Photo shows a charcoal round bollard, inset frosted lens, four dark vertical ribs and projecting flat cap.
    x=43.15-.00671*(y-Y0)
    rings=[(TOP-.005,.106),(TOP+.44,.106),(TOP+.45,.084),(TOP+.625,.084),
           (TOP+.636,.115),(TOP+.690,.115),(TOP+.700,.101)]
    n=24
    v=[(x+r*math.cos(2*math.pi*k/n),y+r*math.sin(2*math.pi*k/n),z) for z,r in rings for k in range(n)]
    f=[tuple(reversed(range(n)))];mi=[0]
    for j in range(len(rings)-1):
        for k in range(n):
            kk=(k+1)%n
            f.append((j*n+k,j*n+kk,(j+1)*n+kk,(j+1)*n+k))
            mi.append(1 if j==2 and k%6!=0 else 0)
    f.append(tuple((len(rings)-1)*n+k for k in range(n)));mi.append(0)
    return mesh(col,f"{LIGHT} {i+1:02d}",v,f,mats,mi)

def apply(scene):
    assert not scene.objects.get(LAWN)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SOURCE;c["范围"]="仅楼西侧狭长草坪、低缘和可见草坪灯，不动原西墙、原北草带、交通路面。"
    outer,inner=outline(),outline(W);n=len(outer)
    v=[(x,y,z) for z in (BASE,TOP) for x,y in inner];f=[]
    p=[Vector((x,y,TOP)) for x,y in inner]
    for t in tessellate_polygon([p]):
        idx=tuple(q if isinstance(q,int) else p.index(q) for q in t)
        f.extend((tuple(q+n for q in idx),tuple(reversed(idx))))
    f.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    mesh(c,LAWN,v,f,[material("学17西院 · 青绿草地",(.095,.23,.052),34)])
    # Wall-adjacent edge is almost flush to grass, unlike street side raised stone.
    def ht(x,y):return TOP+.006 if x>49.20-.00671*(y-Y0) else CURB_TOP
    v=[(x,y,z if z==BASE else ht(x,y)) for pts in (outer,inner) for z in (BASE,CURB_TOP) for x,y in pts]
    f=[]
    for i in range(n):
        j=(i+1)%n
        f.extend(((i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),
                  (i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)))
    mesh(c,CURB,v,f,[material("学17西院 · 浅灰石缘",(.52,.52,.49),16)])
    mats=[material("学17西院 · 灰蓝金属",(.11,.15,.18)),material("学17西院 · 乳白灯罩",(.73,.82,.86))]
    for i,y in enumerate(LAMP_Y): lamp(c,i,y,mats)
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    names=(LAWN,CURB)+tuple(f"{LIGHT} {i+1:02d}" for i in range(len(LAMP_Y)))
    for name in names:
        o=scene.objects[name];bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,name
        bm.free()
    dg=bpy.context.evaluated_depsgraph_get()
    for y in (282.,290.,299.,307.,315.):
        hit,loc,_,_,o,_=scene.ray_cast(dg,Vector((46.1,y,.40)),Vector((0,0,-1)),distance=.5)
        assert hit and o.name==LAWN and abs(loc.z-TOP)<.001,(y,o.name if o else None)
    for i,y in enumerate(LAMP_Y):
        x=43.15-.00671*(y-Y0)
        hit,loc,_,_,o,_=scene.ray_cast(dg,Vector((x,y,1.1)),Vector((0,0,-1)),distance=1.2)
        assert hit and o.name==names[i+2],(i,o.name if o else None)
    return {"new_meshes":8,"closed_solids":8,"grass_probes":5,"lamp_probes":6,
            "estimated_lawn_width_m":X1-X0,"estimated_lawn_length_m":Y1-Y0}
