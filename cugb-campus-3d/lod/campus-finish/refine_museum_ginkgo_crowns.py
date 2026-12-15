"""B065 Museum ginkgo crowns; precisely two existing grove crowns, no new trees."""
from __future__ import annotations
import hashlib,struct
import bpy
from refine_east_tree_crowns import make_leaf_bundle

SOURCE="https://ser.cugb.edu.cn/c/2022-11-18/767907.shtml"
PHOTO="https://ser.cugb.edu.cn/upload/resources/image/2022/11/18/214057.jpeg"
COLL="校史馆前 · 银杏扇叶母版"
NAMES=("中北路 · 林冠 22","中北路 · 林冠 23")

def crowns(scene):
    return [o for o in scene.objects if o.name.startswith("中北路 · 林冠 ")]

def _fingerprint(o):
    raw=bytearray()
    for v in o.data.vertices:raw.extend(struct.pack("<fff",*v.co))
    for name in ("twig_scale","twig_rotation"):
        for p in o.data.attributes[name].data:raw.extend(struct.pack("<fff",*p.vector))
    return hashlib.sha256(raw).hexdigest()

def apply_museum_ginkgo_crowns(scene,parent=None,data=None):
    if bpy.data.collections.get(COLL):raise ValueError("校史馆前银杏已修整")
    c=bpy.data.collections.new(COLL)
    c.use_fake_user=True
    c["报道和图片"]=SOURCE+" · "+PHOTO
    c["范围"]="以校史馆题字与照片中的扇叶确认馆前银杏；将两组既有,估设的树冠节点改用扇叶，不逐株声称照片标定、不增删树、不改变干/枝/点/位置/道路。模型仍采用夏季绿，秋照只复核树种。"
    palette=[bpy.data.materials[f"中北银杏 · 夏季扇叶 {i+1}"] for i in range(4)]
    proto=make_leaf_bundle("校史馆前扇叶与浅缺刻",palette,c,650235,"fan")
    digest=hashlib.sha256()
    for o in sorted(crowns(scene),key=lambda x:x.name):
        if o.name in NAMES:continue
        digest.update(f"{o.name}:{o.modifiers[0].node_group.name}:{_fingerprint(o)}\n".encode('utf-8'))
    c["其他冠节点与点校验"]=digest.hexdigest()
    for name in NAMES:
        o=scene.objects[name]
        o["馆前银杏 · 原点校验"]=_fingerprint(o)
        o["馆前银杏证据"]=PHOTO
        mod=o.modifiers[0]
        assert mod.type=='NODES'
        g=mod.node_group.copy()
        g.name=o.name+" · 局部银杏扇叶实例"
        n,=[n for n in g.nodes if n.bl_idname=="GeometryNodeObjectInfo"]
        n.inputs["Object"].default_value=proto
        mod.node_group=g
    return c

def check_museum_ginkgo_crowns(scene,data=None):
    lib=bpy.data.collections[COLL]
    target,=lib.objects
    assert len(crowns(scene))==24 and len(target.data.materials)==4
    digest=hashlib.sha256()
    for o in sorted(crowns(scene),key=lambda x:x.name):
        if o.name in NAMES:continue
        digest.update(f"{o.name}:{o.modifiers[0].node_group.name}:{_fingerprint(o)}\n".encode('utf-8'))
    assert digest.hexdigest()==lib["其他冠节点与点校验"]
    v=scene.view_layers[0];v.update()
    graph_names=[]
    want_count=0
    for name in NAMES:
        o=scene.objects[name]
        assert o["馆前银杏 · 原点校验"]==_fingerprint(o)
        group=o.modifiers[0].node_group;graph_names.append(group.name)
        n,=[n for n in group.nodes if n.bl_idname=="GeometryNodeObjectInfo"]
        assert n.inputs["Object"].default_value==target
        want_count+=len(o.data.vertices)
    assert len(set(graph_names))==2
    result=sum(1 for i in v.depsgraph.object_instances if i.is_instance and i.parent and i.parent.original.name in NAMES)
    assert result==want_count,(result,want_count)
    return dict(existing_crowns=24,converted_in_place=2,other_crowns_unchanged=22,real_fan_leaf_instances=result)
