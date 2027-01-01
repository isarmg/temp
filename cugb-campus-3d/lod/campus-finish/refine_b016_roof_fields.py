"""Five broad, stable roof field outlines from B016 two dated aerial views.
No speculative rooftop equipment, count, function, or measured elevation.
The original library block, bowed south frontage and every other facade remain.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='B016 · 图书馆屋面实景分区'
ROOT='B016 · 中国地质图书馆 · w244249227'
NW=Vector((223.6,215.483));NE=Vector((287.09,215.97));SW=Vector((224.014,162.756))
U=(NE-NW).normalized();V=(SW-NW).normalized()
# NW local corner, long side u east, v south. Nominal polygon contours
# conservative within the mutually recognizable roof patches.
FIELDS=(
 ('图书馆屋面 · 西北L形暗色覆面',((6.5,2.5),(33.5,2.5),(33.5,15.0),(20.3,15.0),(20.3,30.5),(6.5,30.5)),.34,(.24,.25,.23)),
 ('图书馆屋面 · 西南独立暗色覆面',((1.8,31.7),(19.5,31.7),(19.5,48.2),(1.8,48.2)),.28,(.25,.26,.245)),
 ('图书馆屋面 · 东南深色覆面',((42.5,30.5),(61.0,30.5),(61.0,41.7),(42.5,41.7)),.28,(.245,.25,.235)),
 ('图书馆屋面 · 东南蓝灰长条覆面',((43.0,42.3),(61.0,42.3),(61.0,49.0),(43.0,49.0)),.18,(.24,.34,.37)),
 ('图书馆屋面 · 中央浅灰方形区域',((23.1,17.9),(37.8,17.9),(37.8,30.0),(23.1,30.0)),.12,(.53,.55,.52)),
)
def xy(u,v):
    q=NW+U*u+V*v;return q.x,q.y
def pt(u,v,z):return Vector((*xy(u,v),z))
def bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)
def ray(t,u,v):
    return t.ray_cast(pt(u,v,25),Vector((0,0,-1)),25)[0]
def root(scene):
    o=scene.objects.get(ROOT);assert o and not o.hide_render and o.get('档案编号')=='B016'
    assert len(o.data.vertices)==8
    return bvh(o)
def contains(r,u,v):
    c=False
    for (x,y),(a,b) in zip(r,r[1:]+r[:1]):
        if (y>v)!=(b>v) and u<(a-x)*(v-y)/(b-y)+x:c=not c
    return c
def material(name,color):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*color,1);q.inputs['Roughness'].default_value=.79
    return m
def mesh(c,name,poly,z,h,rgb):
    n=len(poly);verts=[pt(u,v,z0)for z0 in (z,z+h)for u,v in poly]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();m.materials.append(material(name+' · 名义屋面色',rgb))
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(m);bm.free()
    o=bpy.data.objects.new(name,m);c.objects.link(o);o['证据']='2025-04-23 LG02 and 2026-01-11 WV02 dated actual imagery, nominal stable roof field shapes only.'
    return o
def apply(scene):
    assert not bpy.data.collections.get(COL);r=root(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['说明']='仅两期实景均可辨的大块色/边界分区，标高低差与材料未测；不据阴影判定楼层、机房、天窗或设备数量。'
    for name,poly,h,rgb in FIELDS:
        zs=[ray(r,u,v).z for u,v in poly];assert all(abs(z-15.24)<.002 for z in zs)
        mesh(c,name,poly,max(zs),h,rgb)
    bpy.context.view_layer.update()
    return check(scene)
def scene_roof_ray(scene,d,u,v):
    # Numbered roof labels are optional annotation objects, not architecture.
    ok,hit,no,idx,obj,_=scene.ray_cast(d,pt(u,v,25),Vector((0,0,-1)),distance=25)
    if ok and obj.name=='B016 · 屋顶编号':
        low=min((obj.matrix_world@Vector(v)).z for v in obj.bound_box)-.003
        # Only skip this explicit floating archival label, never physical objects.
        ok,hit,no,idx,obj,_=scene.ray_cast(d,pt(u,v,low),Vector((0,0,-1)),distance=low)
    return ok,hit,obj
def check(scene):
    c=bpy.data.collections[COL];assert len(c.objects)==5
    root_tree=root(scene);d=bpy.context.evaluated_depsgraph_get();n=0;live=0;outside=0
    for name,poly,h,rgb in FIELDS:
        o=c.objects[name];o_bvh=bvh(o)
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
        a,b=min(u for u,v in poly),max(u for u,v in poly);f,g=min(v for u,v in poly),max(v for u,v in poly)
        for i in range(14):
            u=a+(b-a)*(i+.5)/14
            for j in range(14):
                v=f+(g-f)*(j+.5)/14
                if not contains(poly,u,v):continue
                roof=ray(root_tree,u,v);hit=ray(o_bvh,u,v)
                assert roof and hit and abs(roof.z-15.24)<.002 and abs(hit.z-(roof.z+h))<.003
                n+=1
                if i in (2,7,11) and j in (2,7,11):
                    ok,hit,obj=scene_roof_ray(scene,d,u,v)
                    assert ok and obj.name==name,(name,u,v,obj.name if obj else None)
                    live+=1
        # Each new field leaves the others and original roof intact.
    for u,v in ((3,6),(4,20),(4,29),(22,33),(38.5,23),(48,20),(57,12),(40,43),(35,49),(25,50),(60,51),(59,27)):
        assert not any(contains(poly,u,v)for _,poly,_,_ in FIELDS)
        ok,hit,obj=scene_roof_ray(scene,d,u,v)
        assert ok and obj.name==ROOT and abs(hit.z-15.24)<.004,(u,v,obj.name if obj else None)
        outside+=1
    res={'editable_meshes':5,'top_and_original_support_probes':n,'native_scene_top_probes':live,'original_open_roof_probes':outside}
    print('B016 stable roof fields',res,flush=True);return res
