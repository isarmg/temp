"""Permanent Summer Plaza north stone platform; nominal photo/aerial fit.

Only additive, one manifold solid. Existing continuous slab, its archive, stairs,
trees and planting beds stay unchanged. Do not model event banners or stages.
"""
from collections import Counter
import hashlib
import json
import struct
import bpy
import bmesh
from mathutils import Vector
from refine_plaza_surface import FLOOR

COL = "夏日广场北部 · 固定单级花岗岩台"
NAME = "夏广实景石台 · 连续台面与单级立边"
SOURCE = "校方2023全景103/b,r；2025-09-26实验室安全文化月；2026-05-15马克思主义文化节；多期实景航影。估配，非测绘。"
X0, X1 = -34.5, -17.9
Y0, Y1 = 216.9, 223.3
Z0, Z1 = .46, .66
# Exact nominal contact with the old continuous slab; no raised fragment tiles.
CORNERS = ((X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1))


def signature(mesh):
    s = hashlib.sha256()
    for v in mesh.vertices:
        s.update(struct.pack("<3f", *v.co))
    for f in mesh.polygons:
        s.update(struct.pack("<I", len(f.vertices)))
        s.update(struct.pack("<"+"I"*len(f.vertices), *f.vertices))
        s.update(struct.pack("<I", f.material_index))
    return s.hexdigest()


def stone(name, light, dark, dx, dy, facing=False):
    m=bpy.data.materials.new(name);m.use_nodes=True
    m.diffuse_color=(*light,1.0)
    n=m.node_tree.nodes;l=m.node_tree.links
    p=n.get("Principled BSDF");p.inputs["Roughness"].default_value=.81
    t=n.new("ShaderNodeTexCoord");sep=n.new("ShaderNodeSeparateXYZ")
    l.new(t.outputs["Object"],sep.inputs[0])
    tex=n.new("ShaderNodeTexNoise");tex.inputs["Scale"].default_value=8.0
    tex.inputs["Detail"].default_value=3
    l.new(t.outputs["Object"],tex.inputs["Vector"])
    ramp=n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color=(*dark,1)
    ramp.color_ramp.elements[1].color=(*light,1)
    l.new(tex.outputs["Fac"],ramp.inputs[0])
    def math(op,a,b):
        q=n.new("ShaderNodeMath");q.operation=op
        for j,v in enumerate((a,b)):
            if isinstance(v,(int,float)):q.inputs[j].default_value=v
            else:l.new(v,q.inputs[j])
        return q.outputs[0]
    def edge(axis,origin,pitch):
        v=math("FRACT",math("DIVIDE",math("SUBTRACT",axis,origin),pitch),1)
        d=math("MULTIPLY",math("MINIMUM",v,math("SUBTRACT",1,v)),pitch)
        return math("LESS_THAN",d,.0035)
    x=sep.outputs["X"];y=sep.outputs["Y"]
    ex=edge(x,X0,dx);ey=edge(y,Y0,dy)
    if facing:
        # Riser joints vertical on the long edge, transverse on short returns.
        # Avoid sampling the other edge's coordinate precisely at a joint.
        geo=n.new("ShaderNodeNewGeometry");norm=n.new("ShaderNodeSeparateXYZ")
        l.new(geo.outputs["Normal"],norm.inputs[0])
        long=math("ABSOLUTE",norm.outputs["Y"],0)
        g=math("ADD",math("MULTIPLY",ex,long),math("MULTIPLY",ey,math("SUBTRACT",1,long)))
    else:
        g=math("MAXIMUM",ex,ey)
    g.node.label="石面正常接缝 · 无实体微碎砖"
    mix=n.new("ShaderNodeMixRGB");mix.blend_type="MIX"
    l.new(g,mix.inputs[0]);l.new(ramp.outputs["Color"],mix.inputs[1])
    mix.inputs[2].default_value=(.22,.215,.20,1)
    l.new(mix.outputs[0],p.inputs["Base Color"])
    bump=n.new("ShaderNodeBump");bump.inputs["Distance"].default_value=.004
    bump.inputs["Strength"].default_value=.2
    l.new(tex.outputs["Fac"],bump.inputs["Height"]);l.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m


def probes_inside():
    return [(X0+.08+(X1-X0-.16)*i/16,Y0+.08+(Y1-Y0-.16)*j/8)
            for i in range(17) for j in range(9)]


def probes_outside():
    v=[]
    for i in range(13):
        x=X0+.25+(X1-X0-.5)*i/12
        for offset in (.08,.30):
            v.append((x,Y0-offset));v.append((x,Y1+offset))
    for j in range(7):
        y=Y0+.25+(Y1-Y0-.5)*j/6
        for offset in (.08,.30):
            v.append((X0-offset,y));v.append((X1+offset,y))
    return v


def dg(s):
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()


def down(s,d,x,y,z=1.35):
    ok,p,n,i,o,m=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=1.4)
    assert ok,(x,y)
    return o.name,p.z


def old_snapshot(s,d,pts):
    return [(down(s,d,x,y)[0],round(down(s,d,x,y)[1],5))for x,y in pts]


def apply(scene):
    assert COL not in bpy.data.collections
    floor=scene.objects[FLOOR]
    d=dg(scene)
    base=old_snapshot(scene,d,probes_inside())
    # An independently measured existing floor is required. Reject overlap
    # rather than hiding or deleting any old permanent feature.
    assert all(name==FLOOR and abs(z-Z0)<.0001 for name,z in base),[(p,v)for p,v in zip(probes_inside(),base)if v[0]!=FLOOR or abs(v[1]-Z0)>=.0001]
    outside=old_snapshot(scene,d,probes_outside())
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SOURCE
    c["旧连续铺面SHA256"]=signature(floor.data)
    c["旧周界射线名称"]=json.dumps([name for name,z in outside],ensure_ascii=False)
    c["旧周界射线Z"]=[z for name,z in outside]
    c["估配轮廓"]=[X0,X1,Y0,Y1,Z0,Z1]
    vs=[(x,y,z)for z in (Z0,Z1)for x,y in CORNERS]
    fs=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new(NAME);me.from_pydata(vs,[],fs);me.update()
    o=bpy.data.objects.new(NAME,me);c.objects.link(o)
    # The actual reference has a light warm granite surface, no dark bands,
    # and the visibly darker single-step stone face.
    top=stone("石台 · 暖灰花岗岩连续面",(.57,.535,.465),(.40,.378,.328),1.0,.66)
    riser=stone("石台 · 深灰石立边",(.40,.375,.33),(.29,.273,.248),1.0,.66,True)
    me.materials.append(top);me.materials.append(riser)
    for f in me.polygons:f.material_index=0 if f.normal.z>.9 else 1
    o["依据"]=SOURCE;o["高差估配m"]=Z1-Z0
    o["尺寸备注"]="约16.6×6.4m，单级0.20m；照片配准及航影边界估配。旧地面完整保留。"
    dg(scene)
    return c


def check(scene):
    c=bpy.data.collections[COL]
    assert len(c.objects)==1 and c.objects[0].name==NAME
    o=c.objects[0];floor=scene.objects[FLOOR]
    assert signature(floor.data)==c["旧连续铺面SHA256"]
    assert len(o.data.vertices)==8 and len(o.data.polygons)==6
    assert not o.hide_render and not o.hide_viewport
    bm=bmesh.new();bm.from_mesh(o.data)
    vol=bm.calc_volume(signed=True)
    assert all(e.is_manifold for e in bm.edges)
    assert abs(vol-(X1-X0)*(Y1-Y0)*(Z1-Z0))<.001
    bm.free()
    # Check active appearance has no image texture, actual geometry displacement
    # or detached individual stones.
    for m in o.data.materials:
        assert not any(n.type=="TEX_IMAGE" for n in m.node_tree.nodes)
        out=next(n for n in m.node_tree.nodes if n.type=="OUTPUT_MATERIAL")
        assert not out.inputs["Displacement"].is_linked
    d=dg(scene)
    for x,y in probes_inside():
        name,z=down(scene,d,x,y)
        assert name==NAME and abs(z-Z1)<.0001,(x,y,name,z)
    outside=old_snapshot(scene,d,probes_outside())
    assert [q[0]for q in outside]==json.loads(c["旧周界射线名称"])
    assert max(abs(q[1]-z)for q,z in zip(outside,c["旧周界射线Z"]))<.0001
    # Physically query all four vertical faces at two heights, approached from
    # 80 mm outside; ensures this is a continuous real solid, not a painted mark.
    from mathutils.bvhtree import BVHTree
    b=BVHTree.FromObject(o,d);side_count=0
    for a,z in ((.052,Z0+.052),(.151,Z0+.151)):
        for i in range(17):
            x=X0+.08+(X1-X0-.16)*i/16
            for y,v,target in ((Y0-.08,(0,1,0),Y0),(Y1+.08,(0,-1,0),Y1)):
                p,no,ix,dist=b.ray_cast(Vector((x,y,z)),Vector(v),.15)
                assert p is not None and abs(p.y-target)<.0001;side_count+=1
        for i in range(9):
            y=Y0+.08+(Y1-Y0-.16)*i/8
            for x,v,target in ((X0-.08,(1,0,0),X0),(X1+.08,(-1,0,0),X1)):
                p,no,ix,dist=b.ray_cast(Vector((x,y,z)),Vector(v),.15)
                assert p is not None and abs(p.x-target)<.0001;side_count+=1
    # Preserve the prior .46m original substrate at every upper-platform
    # probe and all outside states. Local hide is exactly one newly verified
    # mesh, restored even if a probe fails.
    o.hide_viewport=True
    try:
        old=old_snapshot(scene,dg(scene),probes_inside())
        assert all(name==FLOOR and abs(z-Z0)<.0001 for name,z in old)
    finally:
        o.hide_viewport=False
        d=dg(scene)
    assert down(scene,d,(X0+X1)/2,(Y0+Y1)/2)[0]==NAME
    return {"permanent_stone_platform_meshes":1,"nominal_width_m":X1-X0,
            "nominal_depth_m":Y1-Y0,"nominal_riser_m":Z1-Z0,
            "area_m2":(X1-X0)*(Y1-Y0),"top_and_original_substrate_rays":len(probes_inside())*2,
            "side_face_probes":side_count,"unchanged_outside_rays":len(probes_outside()),
            "original_floor_signature_unchanged":True}
