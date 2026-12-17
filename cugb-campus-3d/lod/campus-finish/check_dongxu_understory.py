"""Native independent readback. No production generator imports."""
from collections import Counter
import bpy
from mathutils import Vector

GROUP="冬旭广场 · 北灯西侧实景复层树丛"
STOCK={"东门修剪灌木":(70,54),"东门修剪灌木.001":(70,60),
       "东门修剪灌木.002":(63,58),"东门修剪灌木.003":(77,68)}
# Positions and heights refer to the editable model, not a botanical survey.
SITES={"暗绿尖冠":(471.12,18.86,7.60,8.40),
       "前丛铜红":(473.73,19.78,3.93,4.55),
       "后丛绛绿":(472.74,21.64,3.69,4.20),
       "背角金棕":(475.33,22.18,3.12,3.57)}
BOUNDS=((472.35,473.81),(19.02,20.38),(.42,1.40))

def main():
    b=bpy.context
    b.view_layer.update()
    scene=b.scene; dg=b.evaluated_depsgraph_get()
    lawn=bpy.data.objects["校门内绿岛 · 3"]
    inv=lawn.matrix_world.inverted()
    group=bpy.data.collections[GROUP]
    assert len(group.objects)==12
    assert sum(o.type=="MESH" for o in group.objects)==8
    trees={}
    for label,(x,y,var_min,var_max) in SITES.items():
        ax=group.objects["冬旭北草岛 · "+label]
        assert not ax.hide_render and len(ax.children)==2 and (ax.location.xy-Vector((x,y))).length<.010
        hit,p,_,_=lawn.ray_cast(inv@Vector((x,y,1)),inv.to_3x3()@Vector((0,0,-1)),distance=2)
        assert hit and abs((lawn.matrix_world@p).z-ax.location.z)<.002
        twig,=tuple(o for o in ax.children if o.name.endswith("木质主细枝"))
        leaf,=tuple(o for o in ax.children if o.name.endswith("实体折叶"))
        assert not twig.hide_render and not leaf.hide_render and not twig.modifiers and not leaf.modifiers
        assert -.091<min(v.co.z for v in twig.data.vertices)<-.015
        assert var_min<max(v.co.z for v in leaf.data.vertices)<var_max,(label,max(v.co.z for v in leaf.data.vertices))
        assert len(leaf.data.polygons)>24000 and len(twig.data.polygons)>3500
        assert len(leaf.data.materials)>=5
        trees[label]=[len(twig.data.polygons),len(leaf.data.polygons)]
    assert len(set(tuple(v) for v in trees.values()))==4,"trees should not share a copied geometry"
    survived=Counter()
    for i in dg.object_instances:
        if not i.is_instance or i.parent is None or i.parent.name not in STOCK: continue
        v=i.matrix_world.translation
        assert not all(a<=z<=b for z,(a,b) in zip(v,BOUNDS)),("old smooth ellipsoid still occupied",v)
        survived[i.parent.name]+=1
    for k,(p,n) in STOCK.items():
        q=bpy.data.objects[k]
        assert q.data.attributes.get("cugb_leaf_scale") and len(q.data.vertices)==p,(k,p)
        old=bpy.data.node_groups.get(q["冬旭北草岛 · 原节点组"])
        assert old and old.use_fake_user,(k,"original node graph must survive reopen")
        assert survived[k]==n,(k,n,survived[k])
        assert len([o for o in q.modifiers if o.type=="NODES" and o.node_group.name.startswith("冬旭北草岛 · 原光滑椭圆冠遮罩")])==1
    controls=0
    for xc,yc in ((468.12,20.1),(468.4,23.65),(469.75,24.88),(471.53,24.50),(473.62,24.77),
                  (475.25,24.84),(477.12,24.95),(478.93,25.66),(480.26,25.21),(482.02,24.8),
                  (485.10,13.24),(488.73,16.22),(484.21,17.81),(485.89,20.36)):
        hit,p,_,_,o,_=scene.ray_cast(dg,Vector((xc,yc,2.45)),Vector((0,0,-1)),distance=5)
        assert hit and o.name not in group.objects and p.z<.21,(xc,yc,o.name if hit else None,p.z)
        controls+=1
    print("DONGXU INDEPENDENT PASS: 4 tree anchors, 8 meshes; 40 old spheres off, ",
          sum(survived.values()),"out-of-site instances remain;",controls,"open route probes",flush=True)
    print("Site tree mesh faces (wood, folded leaves):",trees,flush=True)

if __name__=="__main__":main()
