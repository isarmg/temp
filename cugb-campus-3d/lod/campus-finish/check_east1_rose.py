import bpy
from mathutils import Vector
from refine_east1_rose import SOURCE,SCOPE,segment,verify_bed

def check_east1_rose(scene,layers):
    assert verify_bed(layers)==435
    c=bpy.data.collections[SCOPE]
    assert c["校方记录"]==SOURCE
    assert all(o.type=="MESH" and not o.library and not o.hide_render for o in c.all_objects)
    soil,=[o for o in c.objects if "接地窄带" in o.name]
    assert abs(min((soil.matrix_world@v.co).z for v in soil.data.vertices)+.027)<.001
    dg=scene.view_layers[0].depsgraph
    n=0
    e,a,b,d0,d1=segment(layers)
    for t in (a+.09,(b+2*a)/3,(2*b+a)/3,b-.09):
        for d in (d0+.22,d1-.22):
            yes,p,_,_,o,_=scene.ray_cast(dg,e.p(t,d,.080),Vector((0,0,-1)),distance=.09)
            assert yes and o==soil and abs(p.z-.064)<.001,(t,d,o)
            n+=1
    return {"scope_checks":435,"ground_rays":n,"editable_meshes":len(c.all_objects),"evidence":"plant type and side, not present-day inventory"}
