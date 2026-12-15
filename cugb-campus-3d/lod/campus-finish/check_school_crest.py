"""Verify the five photographed building number badges in the reopened master."""
from mathutils import Vector

# Prefix, physical width, outward facing class; two inks may share a mesh.
PLACEMENTS=(
    ("B019 教12楼西北牌 · 校徽",.124,"west"),
    ("B008 教3楼南牌 · 校徽",.184,"south"),
    ("B008 教3楼东北牌 · 校徽",.142,"east"),
    ("教2楼南牌 · 校徽",.148,"south"),
    ("教4楼南牌 · 校徽",.148,"south"),
)

def check_school_crest(scene):
    import bpy
    dg=bpy.context.evaluated_depsgraph_get()
    report={}
    for prefix,width,side in PLACEMENTS:
        obs=[o for o in scene.objects if o.name.startswith(prefix)]
        assert len(obs)==(1 if "东北" in prefix else 2),prefix
        assert all(o.type=="MESH" and not o.hide_render and not o.hide_viewport
                   and o.library is None and o.animation_data is None
                   and o.get("标识版本").endswith("759953.shtml") for o in obs)
        basis=obs[0].matrix_world
        inverse=basis.inverted()
        xyz=[inverse@(o.matrix_world@v.co) for o in obs for v in o.data.vertices]
        ax=(basis.to_3x3()@Vector((0,0,1))).normalized()
        dominant,sign={"south":(1,-1),"west":(0,-1),"east":(0,1)}[side]
        assert ax[dominant]*sign>.85,(prefix,ax)
        assert abs(max(v.x for v in xyz)-min(v.x for v in xyz)-width)<width*.03
        assert (max(v.y for v in xyz)-min(v.y for v in xyz))>width*1.01
        assert -.00012<=min(v.z for v in xyz) and max(v.z for v in xyz)<.002,(prefix,min(v.z for v in xyz),max(v.z for v in xyz))
        assert len({m for o in obs for m in o.data.materials})==2
        assert sum(len(o.data.polygons) for o in obs)>10000
        # Confirm actual front-most position across the glyph's four quadrants,
        # not simply a mesh existing behind a wall or sign.
        seen=set()
        for k in ((0,0),(0,1),(1,0),(1,1)):
            candidates=[]
            for ob in obs:
                for face in ob.data.polygons:
                    dest=ob.matrix_world@face.center
                    p=inverse@dest
                    if (int(p.x>0),int(p.y>0))==k:
                        candidates.append((face.area,dest))
            for _,dest in sorted(candidates,key=lambda x:x[0],reverse=True)[:24]:
                ok,_,_,_,hit,_=scene.ray_cast(dg,dest+ax*.45,-ax,distance=.452)
                if ok and hit in obs:
                    seen.add(k)
                    break
        assert len(seen)==4,(prefix,seen)
        report[prefix]={"meshes":len(obs),"badge_quadrants_visible":len(seen),
                        "width_m":width,"outward":side}
    return report
