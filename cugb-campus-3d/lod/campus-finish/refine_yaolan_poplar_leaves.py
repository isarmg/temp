"""摇篮路杨树：用真正的折叶小枝替换旧椭球实例，保持树位与路宽。"""
from collections import defaultdict
import hashlib
import math
import random
import struct
import sys

import bpy
from mathutils import Vector

HOST="07 · 摇篮路的杨树、林下草带与步道"
LIB="摇篮路 · 可编辑杨树叶枝母版"
KEYS=("杨树微簇叶片","杨树顶冠新叶")
STAMP="摇篮路折叶改良"
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/"
NEWS="https://bm.cugb.edu.cn/twx/c/2026-09-07/856712.shtml"
BOTANY="https://www.cugb.edu.cn/xynews/43236.jhtml"
UP=Vector((0,0,1.))


class MeshBatch:
    def __init__(self):
        self.v=[]; self.f=[]; self.mi=[]
    def push(self,vs,fs,m):
        q=len(self.v)
        self.v.extend(vs);self.f.extend(tuple(q+i for i in p) for p in fs)
        self.mi.extend([m]*len(fs))
    def twig(self,p,q,r0,r1,m):
        d=q-p
        if d.length<=.0001:return
        d.normalize();u=d.cross(UP)
        if u.length<.05:u=d.cross(Vector((0,1,0)))
        u.normalize();v=d.cross(u)
        n=4
        vs=[a+(u*math.cos(math.tau*j/n)+v*math.sin(math.tau*j/n))*r for a,r in ((p,r0),(q,r1)) for j in range(n)]
        fs=[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
        self.push(vs,fs,m)


def leaf(r,b,base,ray,natural_z,m):
    az=r.uniform(-.80,.80)
    q=Vector((ray.x*math.cos(az)-ray.y*math.sin(az),ray.x*math.sin(az)+ray.y*math.cos(az),natural_z))
    q.normalize()
    side=q.cross(UP)
    if side.length<.01:side=q.cross(Vector((0,1.,0)))
    side.normalize()
    side=(side+q.cross(side)*r.uniform(-1.4,1.2)).normalized()
    normal=side.cross(q).normalized()
    stem=r.uniform(.039,.103)
    base_tip=base+q*stem
    b.twig(base,base_tip,.010,.005,0)
    ll=r.uniform(.328,.633)
    ww=ll*r.uniform(.29,.49)
    dz=normal*r.uniform(.038,.105)*ll
    # The tapered apex, two shoulders, and asymmetric lower margins give the
    # outline of a poplar leaf. A pronounced crown fold catches backlight.
    v=[base_tip,
       base_tip+q*(ll*.19)+side*ww*.84,
       base_tip+q*(ll*.42)+side*ww+dz*.30,
       base_tip+q*(ll*.71)+side*ww*.67+dz*.15,
       base_tip+q*ll-dz*.20,
       base_tip+q*(ll*.67)-side*ww*.61+dz*.25,
       base_tip+q*(ll*.38)-side*ww*.92+dz*.10,
       base_tip+q*(ll*.17)-side*ww*.72,
       base_tip+q*(ll*.40)+dz]
    b.push(v,[(j,(j+1)%8,8) for j in range(8)],m)


def prototype(lib,seed,label,leaf_mat,bark,tip):
    r=random.Random(seed)
    b=MeshBatch()
    heading=r.random()*math.tau
    stem_tip=Vector((.20*math.cos(heading),.20*math.sin(heading),.51 if tip else .36))
    b.twig(Vector((-.04,.03,-.56)),stem_tip,.031,.012,0)
    for j in range(8):
        head=heading+j*2.39996+r.uniform(-.12,.18)
        dir=Vector((math.cos(head),math.sin(head),0.0))
        a=Vector((-.04,.03,-.49)).lerp(stem_tip,r.uniform(.28,.96))
        apex=a+dir*r.uniform(.305,.64)+UP*r.uniform(.14,.41)
        b.twig(a,apex,.018,.0067,0)
        for k in range(7 if not tip else 8):
            t=(k+r.uniform(.26,.88))/(7.65 if not tip else 8.75)
            o=a.lerp(apex,t)
            if k%2==0:
                d=Vector((dir.y,-dir.x,0))*.61+dir*.73
            else:
                d=Vector((-dir.y,dir.x,0))*.57+dir*.78
            leaf(r,b,o,d,r.uniform(-.95,.95)*(1.5 if tip else .87),1)
    # Preserve the old point envelopes and scales; never move foliage into
    # the road, neighboring façades, or B029's separately modeled greens.
    mx=[max(abs(v[i]) for v in b.v) for i in range(3)]
    vv=[tuple(v[i]*min(1.,.965/mx[i]) for i in range(3)) for v in b.v]
    d=bpy.data.meshes.new(label)
    d.from_pydata(vv,[],b.f);d.update()
    for m in (bark,leaf_mat): d.materials.append(m)
    for face,slot in zip(d.polygons,b.mi):face.material_index=slot
    ob=bpy.data.objects.new(label,d)
    lib.objects.link(ob)
    ob["叶片名义数量"]=64 if tip else 56
    ob["可编辑"]="单片以八边叶缘和折脊建面；高度、主枝和树位沿用原场景。"
    return ob


def carriers(scene):
    gl=bpy.data.collections.get(HOST)
    if gl is None or gl not in scene.collection.children_recursive: 
        # Collection may nest in a different source assembly after import.
        if gl is None or not any(o.name in scene.objects for o in gl.objects):raise ValueError("No Yaolan greenery collection.")
    return sorted([o for o in gl.objects if any(o.name.startswith(p) for p in KEYS) and o.type=="MESH"
                   and not o.hide_render],key=lambda x:x.name)


def signature(os):
    h=hashlib.sha256()
    for o in os:
        h.update(o.name.encode("utf-8"))
        a=o.data.attributes.get("cugb_leaf_scale")
        if a is None:raise ValueError(o.name+" needs native leaf anchor scales.")
        for v,x in zip(o.data.vertices,a.data):
            h.update(struct.pack("<6f",*v.co,*x.vector))
    return h.hexdigest()


def apply_yaolan_poplar_leaves(scene):
    if bpy.data.collections.get(LIB):raise ValueError("Yaolan poplar leaves already applied")
    gl=bpy.data.collections[HOST]
    os=carriers(scene)
    if len(os)!=8:raise ValueError(f"Expected 8 Yaolan crown point meshes, got {len(os)}")
    label=bpy.data.collections.new(LIB);label.use_fake_user=True
    gl[STAMP]=signature(os)
    gl["摇篮路实景树冠"]=SOURCE+" · 056/6664862 r, 051/6664867 b/l/r, 049/6664869 b/r"
    gl["沿路杨树照片"]=NEWS
    gl["杨树校方命名"]=BOTANY
    bark=bpy.data.materials["杨树 · 老皮裂纹"]
    for i,ob in enumerate(os):
        mod=next((m for m in ob.modifiers if m.type=="NODES" and m.node_group
                  and any(n.bl_idname=="GeometryNodeMeshIcoSphere" for n in m.node_group.nodes)),None)
        if not mod or not mod.node_group or mod.node_group.users!=1:
            raise ValueError("Expected non-shared native Geometry Nodes modifier: "+ob.name)
        old=mod.node_group
        if sum(node.bl_idname=="GeometryNodeMeshIcoSphere" for node in old.nodes)!=1:
            raise ValueError("Unexpected geometry topology of old crown carrier: "+ob.name)
        old.use_fake_user=True
        ng=old.copy();ng.name=ob.name+" · 连枝杨叶实例"
        mod.node_group=ng
        match,=[node for node in ng.nodes if node.bl_idname=="GeometryNodeInstanceOnPoints"]
        mn,=[node for node in ng.nodes if node.bl_idname=="GeometryNodeSetMaterial"]
        material=mn.inputs["Material"].default_value
        title=ob.name+" · 折叶小枝"
        tint=material.copy()
        tint.name=material.name+" · 薄片杨叶"
        graph=tint.node_tree
        bs=graph.nodes.get("Principled BSDF")
        trans=graph.nodes.new("ShaderNodeBsdfTranslucent")
        ir=bs.inputs["Base Color"]
        if ir.is_linked:graph.links.new(ir.links[0].from_socket,trans.inputs["Color"])
        else:trans.inputs["Color"].default_value=ir.default_value
        mix=graph.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value=.22
        graph.links.new(bs.outputs[0],mix.inputs[1]);graph.links.new(trans.outputs[0],mix.inputs[2])
        graph.links.new(mix.outputs[0],graph.nodes.get("Material Output").inputs["Surface"])
        base=prototype(label,276117+i*263,title,tint,bark,ob.name.startswith(KEYS[1]))
        # Geometry not linked to any scene collection, only referenced here.
        # Leave existing Selection masks, spatial inputs and per-point scales unchanged.
        nd=ng.nodes.new("GeometryNodeObjectInfo")
        nd.transform_space="ORIGINAL"
        nd.label="可编辑折叶原件；树位继承原实例"
        nd.inputs["Object"].default_value=base
        ng.links.new(nd.outputs["Geometry"],match.inputs["Instance"])
        for node in tuple(ng.nodes):
            if node.bl_idname in ("GeometryNodeMeshIcoSphere","GeometryNodeSetMaterial","GeometryNodeSetShadeSmooth"):
                ng.nodes.remove(node)
        ob["原节点组备查"]=old.name
        ob["杨树叶片参考"]=SOURCE
    scene["摇篮路杨树叶冠已改为折叶"]=True
    bpy.context.view_layer.update()
    return check_yaolan_poplar_leaves(scene)


def check_yaolan_poplar_leaves(scene):
    gl=bpy.data.collections[HOST]
    lib=bpy.data.collections[LIB]
    os=carriers(scene)
    assert len(os)==len(lib.objects)==8
    assert len(lib.children)==0 and all(lib not in sc.collection.children_recursive for sc in bpy.data.scenes)
    assert signature(os)==gl[STAMP], "Input positions/scales changed"
    leaves=points=masked=0
    seen=defaultdict(list)
    valid_names={o.name for o in os}
    def xyz(p):return tuple(round(v,5) for v in p)
    for inst in bpy.context.evaluated_depsgraph_get().object_instances:
        if inst.is_instance and inst.parent and inst.parent.original.name in valid_names:
            seen[inst.parent.original.name].append(xyz(inst.matrix_world.translation))
    for ob in os:
        ng=next(m.node_group for m in ob.modifiers if m.type=="NODES" and m.node_group
                and any(n.bl_idname=="GeometryNodeObjectInfo" and n.inputs["Object"].default_value in lib.objects[:]
                        for n in m.node_group.nodes))
        nd,=[node for node in ng.nodes if node.bl_idname=="GeometryNodeObjectInfo"]
        inst,=[node for node in ng.nodes if node.bl_idname=="GeometryNodeInstanceOnPoints"]
        assert inst.inputs["Instance"].is_linked
        assert inst.inputs["Instance"].links[0].from_node==nd
        assert not any(n.bl_idname=="GeometryNodeMeshIcoSphere" for n in ng.nodes)
        assert bpy.data.node_groups[ob["原节点组备查"]].use_fake_user
        proto=nd.inputs["Object"].default_value
        assert proto.name in lib.objects and proto.type=="MESH"
        assert max(abs(x) for v in proto.data.vertices for x in v.co)<=.966
        pp=len(ob.data.vertices)
        mask=ob.data.attributes.get("yaolan_b029_sprays")
        hidden=sum(1 for v in mask.data if v.value) if mask else 0
        expected=[xyz(ob.matrix_world@v.co) for v in ob.data.vertices if not mask or not mask.data[v.index].value]
        assert sorted(seen[ob.name])==sorted(expected), (ob.name,len(seen[ob.name]),len(expected))
        masked+=hidden
        lf=proto["叶片名义数量"]
        assert sum(f.material_index==1 for f in proto.data.polygons)==lf*8
        leaves+=(pp-hidden)*lf
        points+=pp
    return {"crown_point_meshes":len(os),"editable_leaf_sprays":len(lib.objects),
            "retained_cluster_anchors":points,"b029_excluded_anchors":masked,
            "rendered_cluster_anchors":points-masked,"instanced_leaf_blades":leaves}


if __name__=="__main__":
    out=sys.argv[sys.argv.index("--")+1]
    s=bpy.context.scene
    info=check_yaolan_poplar_leaves(s) if out=="verify" else apply_yaolan_poplar_leaves(s)
    print("CUGB Yaolan poplar",info,flush=True)
    if out!="verify":
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
