"""B016 southwest module: reopened Blender geometry, two masks in series, independent rays.
blender -b FILE.blend -t 2 --python-exit-code 3 -P check_library_west.py
"""
from pathlib import Path
import sys
import json
import bpy
import bmesh
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_east_entry import MASK as ENTRY_MASK, entry_removes
from refine_library_west import COL, PREFIX, SCREEN, MASK, EAST_MASK, OLD, frame
from refine_library_east import APERTURES, ROWS, DOOR, JOINT


def check_library_west(scene):
    root,u,v,x,y=frame(scene)
    col=bpy.data.collections[COL]
    assert col["替换原西窗"]==28 and col["批次"]=="B016-SW-1"
    assert len(col.objects)==49 and len({ob.data for ob in col.objects})==49
    nfaces=0
    for ob in col.objects:
        assert ob.parent==root and ob.visible_get() and ob.type=="MESH" and not ob.hide_render
        assert ob.matrix_world.to_3x3().determinant()>0 and ob.get("立面归属")=="B016"
        assert len(ob.data.materials)==1 and ob.data.materials[0]
        bm=bmesh.new()
        try:
            bm.from_mesh(ob.data)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name
            assert all(f.calc_area()>1e-8 for f in bm.faces),ob.name
            assert bm.calc_volume(signed=True)>0,ob.name
            nfaces+=len(bm.faces)
        finally:
            bm.free()
        for vert in ob.data.vertices:
            p=ob.matrix_local @ vert.co
            assert -x-2.05<=p.dot(u)<=-x+.04 and -y-.005<=p.dot(v)<=.034,(ob.name,p)
    assert nfaces==4941
    dg=bpy.context.evaluated_depsgraph_get()
    totals=[]
    for label in OLD:
        ob=scene.objects['B016 · '+label]
        assert [m.name for m in ob.modifiers[:2]]==[EAST_MASK,MASK]
        assert all(m.show_render and m.show_viewport for m in ob.modifiers[:2])
        grp=ob.vertex_groups[MASK]
        counts=[0,0,0,0]
        for k in range(0,len(ob.data.vertices),8):
            pts=ob.data.vertices[k:k+8]
            p=sum((ob.matrix_local @ q.co for q in pts),Vector())/8
            side=(2 if p.dot(u)>0 else 0)+(1 if p.dot(v)>0 else 0)
            counts[side]+=1
            for q in pts:
                kept=any(g.group==grp.index and g.weight>.5 for g in q.groups)
                assert kept==(side!=0)
        totals.append(counts)
        ev=ob.evaluated_get(dg)
        hidden=sum(entry_removes(sum((ob.matrix_local @ p.co for p in ob.data.vertices[k:k+8]),Vector())/8,u,v,x)
                   for k in range(0,len(ob.data.vertices),8)) if ob.modifiers.get(ENTRY_MASK) else 0
        assert all(q.co.dot(v)>0 for q in ev.data.vertices),label
        if label!='侧墙窗台':
            assert len(ev.data.vertices)==8*(counts[1]+counts[3]-hidden)
    assert totals[0]==totals[4]==totals[5]==[28]*4
    assert [sum(t[j] for t in totals[1:4]) for j in range(4)]==[28]*4
    def world(d,a,h):
        return root.matrix_world @ (-u*(x+d)+v*a+Vector((0,0,h)))
    def ray(d,a,h,vec,expect):
        hit,p,_,_,ob,_=scene.ray_cast(dg,world(d,a,h),vec,distance=4.0)
        assert hit and ob.name.startswith(PREFIX+expect),(d,a,h,expect,ob and ob.name)
        q=root.matrix_world.inverted() @ p
        return -q.dot(u)-x,q.z
    for row,(lo,hi) in enumerate(ROWS,1):
        for a,_ in APERTURES:
            d,_=ray(2.6,a+.14,lo+.46,u,"内退窗扇")
            assert abs(d-.08)<.001
        d,_=ray(2.6,DOOR,hi+.24,u,"弧形窗罩 "+str(row))
        assert abs(d-1.064)<.002
    for a,_ in APERTURES[:3]:
        ray(2.6,a,1.64,u,"内退窗扇")
    for j in range(16):
        pos=SCREEN-.855+(j+.5)*1.71/16
        ray(2.6,pos,12.32,u,"金属竖格片")
        if j<15:
            # Real openings, not a dark surface texture: rays reach the recessed substrate.
            ray(2.6,pos+.855/16,12.32,u,"竖屏背衬")
    for j in range(6):
        for sign in (-1,1):
            ray(.338+.153*j,SCREEN+sign*1.4,13.22,-v*sign,"竖屏侧向开缝")
    ray(2.6,DOOR,1.45,u,"西门暗口")
    ray(2.6,DOOR,2.97,u,"西门褐石弧罩")
    for sign in (-1,1):
        ray(2.6,JOINT*.5+sign*.37,5.16,u,"蓝绿玻璃转角")
    down=Vector((0,0,-1))
    for s in (-.87,0,.87):
        for j,d in enumerate((.70,1.16,1.47,1.78)):
            _,z=ray(d,DOOR+s,1.12,down,"侧门平台" if not j else "短踏步")
            assert abs(z-(.42-.12*j))<.001
        hit,p,_,_,ob,_=scene.ray_cast(dg,world(2.14,DOOR+s,.4),down,distance=1.0)
        assert hit and ob.name=="OSM 校园地表" and abs(p.z+.02)<.003,(ob,p)
    for key in ("侧门平台","短踏步","转角石脚","侧门石栏","褐石基座分板"):
        ob=scene.objects[PREFIX+key]
        assert min((ob.matrix_world @ q.co).z for q in ob.data.vertices)<-.024
    return dict(objects=len(col.objects),faces=nfaces,closed_meshes=49,retained_NE_NW=56,
                window_rays=19,hood_rays=4,screen_rays=43,portal_rays=2,glass_corner_rays=2,
                stair_rays=12,ground_rays=3)


if __name__=="__main__":
    from check_library_east import check_library_east
    print("PASS B016-SW",json.dumps(check_library_west(bpy.context.scene)))
    print("PASS B016-SE",json.dumps(check_library_east(bpy.context.scene)))
