"""Blender reopen verification of actual exportable turf geometry and hardscape exclusion."""
from refine_dongxu_sward import SCOPE,MARK,Z,H_MAX,islands,ring,signed_clearance,ground_probe
import bpy

def check_dongxu_sward(scene):
    old=islands(scene)
    group=bpy.data.collections[SCOPE]
    grass=sorted(group.objects,key=lambda o:o[MARK])
    assert len(grass)==3
    original_hidden=[o.hide_get() for o in grass]
    assert not any(original_hidden) and not any(o.hide_render for o in grass)
    for o in grass:o.hide_set(True)
    bpy.context.view_layer.update()
    supported=ground_probe(scene)
    n_all=n_ray=0
    top=0.
    min_gap=10.
    coverage=[]
    try:
        for new,base in zip(grass,old):
            assert new.type=="MESH" and not new.modifiers and len(new.data.materials)==7
            assert len(new.data.vertices)%5==0
            assert len(new.data.polygons)*5==len(new.data.vertices)*2
            assert base.data.materials[0].name.startswith(f"冬旭绿岛 {new[MARK]} · 短草地表")
            p=ring(base); cells=set()
            for i,data in enumerate(new.data.vertices):
                v=new.matrix_world@data.co
                gap=signed_clearance(v.x,v.y,p)
                min_gap=min(gap,min_gap)
                assert gap>.17,(v,gap)
                n_all+=1
                h=v.z-Z
                assert h < H_MAX+5e-6 and h>=-.00303
                top=max(h,top)
                if i%5==4: cells.add((int(v.x//1),int(v.y//1)))
                if i%113==0 or (i%127==1):
                    assert supported(base,v.x,v.y),(new.name,tuple(v))
                    n_ray+=1
            coverage.append(len(cells))
            assert len(cells)>125,(new.name,len(cells))
    finally:
        for o,h in zip(grass,original_hidden):o.hide_set(h)
        bpy.context.view_layer.update()
    return {"vertex_support_clearance_tests":n_all,"physical_ground_rays":n_ray,
            "covered_1m_cells":coverage,"max_blade_height_m":round(top,4),
            "min_curb_clearance_m":round(min_gap,4)}
