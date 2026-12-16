import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teach13_east_soffit import COL,MARK,DEPTH,LIGHT_OFFSETS,frame

def check_teach13_east_soffit(scene,layers):
    root,e,a,b,back,front,z=frame(scene,layers)
    assert root.get(MARK)
    g=bpy.data.collections[COL]
    assert len(g.objects)==4
    assert all(o.parent==root and o.type=='MESH' and o.get(MARK) and not o.hide_render and not o.hide_viewport and o.library is None for o in g.objects)
    mid=(a+b)/2
    assert back+.1<DEPTH<front-.1 and abs(z-4.275)<.001
    def cast(o,u,d,h):
        t=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
        p,*_=t.ray_cast(Vector(e.p(u,d,z-.08)),Vector((0,0,1)),.1)
        assert p and abs(p.z-(z+h))<.0002,(o.name,u,d,p)
    for off in LIGHT_OFFSETS:
        cast(g.objects['东门雨棚 · 乳白圆灯芯'],mid+off,DEPTH,-.017)
        cast(g.objects['东门雨棚 · 浅金属灯圈'],mid+off+.095,DEPTH,-.014)
    for off in (-3.6,-1.2,1.2,3.6):
        cast(g.objects['东门雨棚 · 横接缝'],mid+off,.67,-.004)
    cast(g.objects['东门雨棚 · 贯通接缝'],mid,1.17,-.004)
    return {'round_downlights':2,'panel_seams':5,'rays':9,'native_meshes':4}
