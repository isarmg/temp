"""Open-space landmark at the northwest corner of Yaolan / Zhongbei."""
import math
from pathlib import Path
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

COL="摇篮路口 · 摇篮石"
STONE="摇篮石 · 灰色题刻原石"
LABELS=("摇","篮")
P=Vector((117.40,129.38,0.0))
DIR=Vector((.81,-.586,0.0)).normalized()
U=Vector((-DIR.y,DIR.x,0))
Z=Vector((0,0,1))
BASIS=Matrix((U,Z,DIR)).transposed().to_4x4()
# (local lateral, depth) in each contour; front center stays gently planar for text.
SECTION=((-1.,.29),(-.63,.54),(.64,.54),(1.,.26),(1.04,-.16),(.61,-.63),(-.55,-.62),(-.98,-.36))
RINGS=((0.,.90,.02),(.18,1.00,0.),(.67,.98,-.04),(1.18,.91,-.02),
       (1.62,.76,.04),(2.02,.59,.04),(2.28,.37,.01),(2.39,.12,-.05))
SOURCE="校方全景 085/f、086/f+l、087/r；校方 43236 称摇篮石"

def ground(scene,p):
    ground_obj=scene.objects["西侧 · 树下疏草"]
    inv=ground_obj.matrix_world.inverted()
    hit,pt,_,_=ground_obj.ray_cast(inv@Vector((p.x,p.y,.32)),
                                 inv.to_3x3()@Vector((0,0,-1)),distance=.7)
    assert hit,p
    return (ground_obj.matrix_world@pt).z

def material(name,c,rock=False):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*c,1)
    if rock:
        m.use_nodes=True
        n=m.node_tree.nodes;l=m.node_tree.links
        n.clear();out=n.new("ShaderNodeOutputMaterial");bs=n.new("ShaderNodeBsdfPrincipled")
        noise=n.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=7.8
        noise.inputs["Detail"].default_value=4.
        ramp=n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(.079,.090,.076,1)
        ramp.color_ramp.elements[1].position=.81;ramp.color_ramp.elements[1].color=(.31,.328,.286,1)
        bump=n.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.48;bump.inputs["Distance"].default_value=.095
        l.new(noise.outputs["Fac"],ramp.inputs["Fac"]);l.new(noise.outputs["Fac"],bump.inputs["Height"])
        l.new(ramp.outputs["Color"],bs.inputs["Base Color"]);l.new(bump.outputs["Normal"],bs.inputs["Normal"])
        bs.inputs["Roughness"].default_value=.88;l.new(bs.outputs["BSDF"],out.inputs["Surface"])
    return m

def apply_yaolan_stone(scene):
    old=bpy.data.collections.get(COL)
    if old and old.name in scene.collection.children:return check_yaolan_stone(scene)
    base=ground(scene,P)-.014
    col=bpy.data.collections.new(COL);scene.collection.children.link(col)
    gray=material("摇篮石 · 灰绿纹理",(.26,.28,.245),True)
    red=material("摇篮石 · 朱红题字",(.35,.020,.014))
    verts=[]
    for j,(height,scale,shift) in enumerate(RINGS):
        for i,(u,d) in enumerate(SECTION):
            # Keep the readable central facet planar; roughen the outer/back contours.
            relief=0. if i in (1,2) else .036*math.sin(i*2.3+j*1.8)
            p=P+(scale*u+shift)*U+(scale*d+relief)*DIR+(base+height)*Z
            verts.append(tuple(p))
    n=len(SECTION)
    faces=[tuple(reversed(range(n)))]
    faces += [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
              for j in range(len(RINGS)-1) for i in range(n)]
    faces.append(tuple((len(RINGS)-1)*n+i for i in range(n)))
    me=bpy.data.meshes.new(STONE);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(STONE,me);col.objects.link(ob);me.materials.append(gray)
    ed=ob.modifiers.new("天然矿石 · 棱缘倒圆","BEVEL")
    ed.width=.11;ed.segments=3;ed.limit_method="ANGLE";ed.angle_limit=.22
    ed.harden_normals=True
    ob["证据"]=SOURCE;ob["尺寸状态"]="多视角形态估拟；非测绘；不复刻题字书法"
    font=bpy.data.fonts.load(str(Path(__file__).with_name("YaolanStoneSerif.otf")),check_existing=True)
    if not font.packed_file:font.pack()
    for ch,h,d,angle in (("摇",1.43,.453,-.182),("篮",.96,.515,-.074)):
        cu=bpy.data.curves.new(f"摇篮石 · {ch}字",type="FONT");cu.body=ch;cu.font=font
        cu.align_x="CENTER";cu.align_y="CENTER";cu.size=.345
        cu.extrude=.002;cu.resolution_u=8;cu.materials.append(red)
        label=bpy.data.objects.new(cu.name,cu);col.objects.link(label)
        rot=BASIS @ Matrix.Rotation(angle,4,"X")
        rot.translation=P-.15*U+d*DIR+(base+h)*Z
        label.matrix_world=rot
    bpy.context.view_layer.update()
    return check_yaolan_stone(scene)

def check_yaolan_stone(scene):
    c=scene.collection.children[COL]
    rock,=[o for o in c.objects if o.type=="MESH"]
    assert rock.name==STONE and len(rock.data.vertices)==64
    bm=bmesh.new();bm.from_mesh(rock.data)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1.0
    bm.free()
    signs={o.data.body:o for o in c.objects if o.type=="FONT"}
    assert tuple(sorted(signs))==tuple(sorted(LABELS))
    dg=bpy.context.evaluated_depsgraph_get()
    xy=[P+u*U+d*DIR for u in (-.54,0,.54) for d in (-.28,0,.28)]
    for v in xy:
        # low ray starts inside the planted ground, below stone; a trunk or road fails.
        p=ground(scene,v)
        hit,pt,n,i,o,m=scene.ray_cast(dg,Vector((v.x,v.y,p+.24)),Vector((0,0,-1)),distance=.25)
        assert hit and (o==rock or "树下疏草" in o.name),(v,getattr(o,"name",None))
    for o in signs.values():
        assert o.data.font.packed_file
        pt=o.matrix_world.translation
        hit,v,n,i,hit_obj,m=scene.ray_cast(dg,pt+.15*DIR,-DIR,distance=.36)
        assert hit and hit_obj in (o,rock),(o.name,getattr(hit_obj,"name",None))
        hit2,v2,n2,i2=rock.ray_cast(pt+.15*DIR,-DIR,distance=.36)
        assert hit2 and .001 <= (pt-v2).dot(DIR) <= .023,(o.name,pt,v2)
        lo=Vector(tuple(min(p[k] for p in o.bound_box) for k in range(3)))
        hi=Vector(tuple(max(p[k] for p in o.bound_box) for k in range(3)))
        for k in (lo.x,hi.x):
            for j in (lo.y,hi.y):
                p=o.matrix_world @ Vector((k,j,0))
                h,v,_,_=rock.ray_cast(p+.10*DIR,-DIR,distance=.17)
                assert h and .0005 <= (p-v).dot(DIR) <= .023,(o.name,p,v)
    bounds=[(min(v.co[k] for v in rock.data.vertices),max(v.co[k] for v in rock.data.vertices))
            for k in range(3)]
    tree=BVHTree.FromObject(rock,dg)
    evaluated={o.original.name for o in dg.objects}
    count=0
    for o in scene.objects:
        if o==rock or o.type!="MESH" or o.name=="西侧 · 树下疏草" or o.hide_render or o.name not in evaluated:
            continue
        b=[o.matrix_world@Vector(p) for p in o.bound_box]
        if any(max(p[k] for p in b)<lo or min(p[k] for p in b)>hi for k,(lo,hi) in enumerate(bounds)):
            continue
        eo=o.evaluated_get(dg)
        if not eo.data.polygons:continue
        t=BVHTree.FromPolygons([eo.matrix_world@v.co for v in eo.data.vertices],
                               [tuple(p.vertices) for p in eo.data.polygons])
        assert not tree.overlap(t),o.name
        count+=1
    return {"nearby_meshes_compared":count,"stone_meshes":1,"editable_glyphs":len(signs),"footprint_probes":len(xy)}

if __name__=="__main__":
    sc=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args and args[0]!="verify":
        print(apply_yaolan_stone(sc));bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()))
    else:
        print(check_yaolan_stone(sc))
