"""Reopen QA for the fixed south-wing grille."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_east_gate_fixed import ATS,ROWS,BASE,MARK,SCOPE,CFG,at

def bvh(objects):
    vs=[];fs=[]
    for o in objects:
        i=len(vs);vs.extend(o.matrix_world@v.co for v in o.data.vertices)
        fs.extend(tuple(v+i for v in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(vs,fs)

def check_east_gate_fixed(scene):
    g=bpy.data.collections[SCOPE]
    assert len(g.objects)==21 and all(o.type=="MESH" and o[MARK] for o in g.objects),len(g.objects)
    assert any(o.name.startswith("中轴黑色伸缩栅门") for o in scene.objects)
    turf=scene.objects["东门临街广场 · 主石板平台"]
    support=bvh([turf]); item=bvh(g.objects)
    oldwing=bvh([o for o in scene.objects if o.type=="MESH" and
        (o.name.startswith(("南翼第","南翼柱脚石","南翼字牌","中轴黑色伸缩栅门"))) and o.visible_get()])
    def hit(b,p,d,dist):return b.ray_cast(p,d,dist)[0]
    def normal(a,c):
        d=(c-a).normalized()
        return Vector((-d.y,d.x,0))
    feet=part=holes=lane=0
    for t in ATS:
        p=at(t,BASE+.006)
        h=hit(support,p,(0,0,-1),.022)
        assert h is not None and abs(h.z-BASE)<.00008,(p,h)
        h=hit(item,at(t,BASE-.078),(0,0,1),.14)
        assert h is not None and h.z<=BASE+.0001,(p,h)
        assert hit(oldwing,at(t,BASE+.08),(0,0,1),1.77) is None
        feet+=1
    for a,c in zip(ATS,ATS[1:]):
        A,C=at(a,0),at(c,0)
        n=normal(A,C)
        blocks=round((C-A).length/.106)
        for f in (2,4,6):
            P=A.lerp(C,f/blocks);P.z=1.33
            assert hit(item,P+.08*n,-n,.16) is not None,(P,"vertical")
            P=A.lerp(C,(f+.5)/blocks);P.z=1.33
            assert hit(item,P+.08*n,-n,.16) is None,(P,"opening")
            holes+=1
            for z in ROWS:
                P.z=z
                assert hit(item,P+.08*n,-n,.16) is not None
                part+=1
    cy=CFG["gate_centre_y_local_m"]
    for dy in (-4.3,-4,-3,-2,-1,0,1,2,3,4,4.3,4.75,5.2,-4.75,-5.2):
        for z in (.4,.58,.91,1.31,1.81,2.05):
            assert hit(item,(517,cy+dy,z),(-1,0,0),17) is None
            lane+=1
    return {"sections":6,"feet_supported":feet,"horizontal_steel_probes":part,
        "open_mesh_cells_and_vertical_pairs":holes,"portal_clear_probes":lane,
        "new_editable_meshes":len(g.objects)}
