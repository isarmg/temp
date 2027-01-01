"""Read-only checks on the reopened B016 east wing.
blender -b FILE.blend -t 2 --python-exit-code 3 -P check_library_east.py
"""
from mathutils import Vector
from pathlib import Path
import json
import sys
import bpy
import bmesh

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_east_entry import MASK as ENTRY_MASK, entry_removes
from refine_library_east import COL, MASK, OLD, PREFIX, APERTURES, ROWS, DOOR, JOINT, frame


def check_library_east(scene):
    root,u,v,x,y = frame(scene)
    col = bpy.data.collections[COL]
    assert col["替换原东窗"] == 28
    assert len(col.objects)==51 and len({o.data for o in col.objects})==51
    total_faces=0
    for ob in col.objects:
        assert ob.parent == root and ob.type=="MESH" and ob.visible_get() and not ob.hide_render
        assert len(ob.data.materials)==1 and ob.data.materials[0]
        assert ob.get("立面归属")=="B016" and ob.get("估测")
        bm=bmesh.new()
        try:
            bm.from_mesh(ob.data)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name
            assert all(f.calc_area()>1e-8 for f in bm.faces),ob.name
            assert bm.calc_volume(signed=True)>0,ob.name
            total_faces += len(bm.faces)
        finally:
            bm.free()
        for q in ob.data.vertices:
            p=ob.matrix_local @ q.co
            assert x-.04<=p.dot(u)<=x+2.09 and -y-.005<=p.dot(v)<=.034,(ob.name,p)
    assert total_faces==4856
    dg=bpy.context.evaluated_depsgraph_get()
    # Every old box is present or absent as a unit, independent of its material batch.
    west = bpy.data.collections.get("B016 · 图书馆 | 西南翼及金属竖屏")
    if west is not None:
        assert west.get("批次")=="B016-SW-1"
    totals=[]
    for label in OLD:
        old=scene.objects["B016 · "+label]
        group=old.vertex_groups[MASK]
        assert old.modifiers[0].name==MASK and old.modifiers[0].show_render and old.modifiers[0].show_viewport
        counts=[0,0,0]
        for k in range(0,len(old.data.vertices),8):
            pts=old.data.vertices[k:k+8]
            mid=sum((old.matrix_local @ p.co for p in pts), Vector())/8
            side=0 if mid.dot(u)<0 else (1 if mid.dot(v)>0 else 2)
            for p in pts:
                kept=any(g.group==group.index and g.weight>.5 for g in p.groups)
                assert kept==(side!=2), (label,mid,k)
            counts[side]+=1
        totals.append(counts)
        ev=old.evaluated_get(dg)
        hidden=sum(entry_removes(sum((old.matrix_local @ p.co for p in old.data.vertices[k:k+8]),Vector())/8,u,v,x)
                   for k in range(0,len(old.data.vertices),8)) if old.modifiers.get(ENTRY_MASK) else 0
        assert not any(p.co.dot(u)>0 and p.co.dot(v)<0 for p in ev.data.vertices),label
        if label!="侧墙窗台":
            retained=2*counts[1] if west is not None else sum(counts[:2])
            assert len(ev.data.vertices)==8*(retained-hidden),(label,counts)
    assert totals[0]==totals[4]==totals[5]==[56,28,28]
    assert [sum(c[j] for c in totals[1:4]) for j in range(3)]==totals[0]
    for name in ("馆名字墙","弓窗","中厅镀膜分片","图书馆金属字","门厅扇","大阶翼墙","背侧示意暗框"):
        old=scene.objects["B016 · "+name]
        assert old.parent==root and not old.hide_render and not old.modifiers.get(MASK)
    def world(d,a,h):
        return root.matrix_world @ (u*(x+d)+v*a+Vector((0,0,h)))
    def ray(d,a,h,vec,expect):
        hit,p,_,_,ob,_=scene.ray_cast(dg,world(d,a,h),vec,distance=4.0)
        assert hit and ob.name.startswith(PREFIX+expect),(d,a,h,expect,ob and ob.name)
        q=root.matrix_world.inverted() @ p
        return q.dot(u)-x,q.z
    # The actual first intersection must be a pane/hood/stone, not the old generic model.
    for row,(lo,hi) in enumerate(ROWS,1):
        for a,_ in APERTURES:
            depth,_=ray(2.6,a+.145,lo+.46,-u,"内退窗扇")
            assert abs(depth-.08)<.001
        depth,_=ray(2.6,DOOR,hi+.24,-u,"弧形窗罩 "+str(row))
        assert abs(depth-1.064)<.002
    for a,w in APERTURES[:3]:
        ray(2.6,a,1.64,-u,"内退窗扇")
    for s in (-1,1):
        ray(2.6,DOOR+s*.33,1.41,-u,"侧门玻璃")
        ray(2.6,DOOR+s*.108,1.41,-u,"门拉手")
        ray(2.6,JOINT*.5+s*.37,5.16,-u,"蓝绿玻璃转角")
    ray(2.6,DOOR,2.95,-u,"褐石弧雨棚")
    for z,label in ((1.4,"褐石基座分板"),(4.26,"象牙白石分板")):
        d,_=ray(2.6,-20.48,z,-u,label)
        assert abs(d-.32)<.001
    # Three treads + landing seated from surveyed-in-scene grade, not floating overlays.
    down=Vector((0,0,-1))
    for s in (-.87,0,.87):
        for i,d in enumerate((.73,1.205,1.525,1.845)):
            _,z=ray(d,DOOR+s,1.1,down,"门槛平台" if not i else "三级踏步")
            assert abs(z-(.42-.12*i))<.001
        start=world(2.16,DOOR+s,.4)
        hit,p,_,_,ob,_=scene.ray_cast(dg,start,down,distance=1.0)
        # The later documented east paving intentionally covers these exact
        # three bottom-step approach samples. Preserve the old underlying
        # ground check and prove the new physical surface, not a generic hit.
        from refine_library_east_paving import COL as PAVING_COL, NAME as PAVING_NAME, FLAT
        pavement=bpy.data.collections.get(PAVING_COL)
        if pavement is not None and hit and ob.name==PAVING_NAME:
            assert ob in pavement.objects[:] and len(pavement.objects)==1
            assert abs(p.z-FLAT)<.003,(ob,p)
            terrain=scene.objects["OSM 校园地表"]
            inverse=terrain.matrix_world.inverted()
            ok,q,_,_=terrain.ray_cast(inverse@start,inverse.to_3x3()@down,distance=1.0)
            assert ok and abs((terrain.matrix_world@q).z+.02)<.003,(terrain.name,q)
            # Raw source terrain is still exactly the mesh signed by the
            # incremental pavement verifier; its physical QA runs elsewhere.
            from refine_library_east_planters import sig
            assert json.loads(pavement["旧网格"])["OSM 校园地表"]==sig(terrain)
        else:
            assert hit and ob.name=="OSM 校园地表" and abs(p.z+.02)<.003,(ob,p)
    for label in ("门槛平台","三级踏步","侧门石栏","转角石脚","褐石基座分板"):
        o=scene.objects[PREFIX+label]
        assert min((o.matrix_world @ p.co).z for p in o.data.vertices)<-.024
    return {"objects":len(col.objects),"faces":total_faces,"closed_meshes":len(col.objects),
            "east_mask_W_unaffected_E_kept_E_replaced":totals[0],"window_rays":19,
            "hood_rays":4,"door_and_hood_rays":5,"stone_rays":2,"glass_corner_rays":2,
            "landing_and_tread_rays":12,"ground_rays":3}


if __name__=="__main__":
    print("PASS B016-SE",json.dumps(check_library_east(bpy.context.scene)))
