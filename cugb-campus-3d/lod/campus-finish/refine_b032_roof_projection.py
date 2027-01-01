"""One persistent rooftop raised rectangle on B032, two Wayback dates.
No storefront, tenant, function, height survey or proprietary photo texture."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL="B032 · 海业楼 · 跨期可辨屋面长方凸体"
MARK="B032屋面跨期实证"
CENTER=(479.30,329.43)
WIDTH=3.70;LENGTH=8.55;RISE=1.60
KEY="w436059507"
TILE="https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/"
UP=Vector((0,0,1))
def frame(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B032" and o.get("地图ID")==KEY]
    row,=[r for r in layers["buildings"] if r["archive_code"]=="B032" and r["key"]==KEY]
    assert len(row["polygon"][0])==7 and abs(root["高度 m"]-15.2)<.01
    v=[root.matrix_world@p.co for p in root.data.vertices]
    top=max(q.z for q in v)
    assert 15.19<top<15.30
    # Fit the visually parallel roof axes, not the geographic world X/Y.
    t=Vector((488.496-437.642,343.258-341.434,0)).normalized();n=Vector((-t.y,t.x,0))
    return root,top,t,n

def apply_b032_roof_projection(scene,parent,layers):
    bpy.context.view_layer.update()
    root,top,t,n=frame(scene,layers)
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
    c["关联楼体"]="B032 / w436059507"
    c["来源"]=TILE+"12718/19/198500/431585 ; "+TILE+"49999/19/198500/431585"
    c["说明"]="两期同一切角屋顶中央可辨南北向长方凸体，位置尺度及凸高为名义目视估配；不判断用途、不补其它未核构件。"
    mats=[]
    for label,color in (("侧面",(.43,.436,.411)),("顶面",(.48,.482,.44))):
        m=bpy.data.materials.new("B032屋面长凸体 · "+label);m.diffuse_color=(*color,1);m.use_nodes=True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1)
        mats.append(m)
    a=Vector((*CENTER,0))
    pts=[a+dx*t+dy*n for dx,dy in ((-WIDTH/2,-LENGTH/2),(WIDTH/2,-LENGTH/2),(WIDTH/2,LENGTH/2),(-WIDTH/2,LENGTH/2))]
    vv=[tuple(q+UP*z) for z in (top-.008,top+RISE) for q in pts]
    fs=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    mesh=bpy.data.meshes.new("B032屋面 · 可见长方凸体（非设备定义）");mesh.from_pydata(vv,[],fs);mesh.update()
    for m in mats:mesh.materials.append(m)
    mesh.polygons[1].material_index=1
    ob=bpy.data.objects.new(mesh.name,mesh);c.objects.link(ob);ob[MARK]=True;ob["尺寸性质"]="屋面范围约3.7×8.55m，凸高1.6m为保守视觉估设，无测绘。"
    bpy.context.view_layer.update()
    return check_b032_roof_projection(scene,layers)

def check_b032_roof_projection(scene,layers):
    root,top,t,n=frame(scene,layers)
    c=bpy.data.collections[COL];parts=list(c.objects)
    assert len(parts)==1 and parts[0].get(MARK) and not parts[0].hide_render and not parts[0].hide_viewport and parts[0].type=="MESH"
    ob=parts[0];bm=bmesh.new();bm.from_mesh(ob.data)
    assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True)-WIDTH*LENGTH*(RISE+.008))<.01;bm.free()
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    a=Vector((*CENTER,0));cnt=0
    for fx in (-.85,-.5,0,.5,.85):
        for fy in (-.85,-.5,0,.5,.85):
            p=a+fx*WIDTH/2*t+fy*LENGTH/2*n+(top+RISE+1)*UP
            ok,q,_,_,o,_=scene.ray_cast(dg,p,-UP,distance=3)
            assert ok and o==ob and abs(q.z-top-RISE)<.002,(fx,fy,o.name if o else None)
            cnt+=1
    base=BVHTree.FromPolygons([root.matrix_world@v.co for v in root.data.vertices],[tuple(f.vertices) for f in root.data.polygons])
    retained=0
    for sign in (-1,1):
        for h in (-.7,-.35,0,.35,.7):
            for off in (.45,1.05):
                p=a+sign*(WIDTH/2+off)*t+h*LENGTH/2*n+(top+RISE+1)*UP
                ok,q,_,_,o,_=scene.ray_cast(dg,p,-UP,distance=4)
                assert ok and (o==root or o.name.startswith("B032 · 屋顶编号")),(tuple(p),o.name if o else None)
                hit,*_=base.ray_cast(p,-UP,4)
                assert hit is not None and abs(hit.z-top)<.003
                retained+=1
    return {"editable_meshes":1,"width_m":WIDTH,"length_m":LENGTH,"nominal_rise_m":RISE,
            "new_top_probes":cnt,"retained_roof_probes":retained,"base_roof_m":top}
