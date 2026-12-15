"""Blender reopen QA for B016 south side stairs; tests both landings and original centre approach."""
import sys
from pathlib import Path
import json
import bpy
import bmesh
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_terrace import (COL,KEY,OLD,PREFIX,FLOOR,DECK,TOP,START,BREAK,END,
                                    STEP,RUN,frame,JAMB,NORTH,SOUTH_EDGE)


def check_library_terrace(scene):
    root,u,v,x,y=frame(scene)
    edge=.45*x+2.775
    col=bpy.data.collections[COL]
    assert len(col.objects)==62 and col["批次"]=="B016-T-1"
    dg=bpy.context.evaluated_depsgraph_get()
    for key in OLD:
        ob=scene.objects["B016 · "+key]
        blocks=ob.data.shape_keys.key_blocks
        assert ob.parent==root and len(blocks)==2 and blocks[KEY].value==1.
        assert not ob.hide_render and ob.visible_get()
        assert max((p.co-k.co).length for p,k in zip(ob.data.vertices,blocks[0].data))<1e-6
        assert abs(max(-v.dot(ob.matrix_local@p.co)-y for p in blocks[0].data)-10.62)<.001
        assert abs(max(-v.dot(ob.matrix_local@p.co)-y for p in blocks[KEY].data)-JAMB)<.001
        assert sum((p.co-q.co).length>.001 for p,q in zip(blocks[0].data,blocks[KEY].data))==8
    faces=0
    for ob in col.objects:
        assert ob.parent==root and ob.type=="MESH" and ob.visible_get() and not ob.hide_render
        assert ob.get("立面归属")=="B016" and ob.get("估测") and ob.data.materials[0]
        bm=bmesh.new()
        try:
            bm.from_mesh(ob.data)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name
            assert all(f.calc_area()>1e-8 for f in bm.faces) and bm.calc_volume(signed=True)>0,ob.name
            faces+=len(bm.faces)
        finally:
            bm.free()
        for p in ob.data.vertices:
            q=ob.matrix_local@p.co
            assert edge-2.552<abs(q.dot(u))<END+.02 and .855<-v.dot(q)-y<10.85 and -.069<q.z<3.094
    assert faces==2276
    rays=0
    for s,code in ((1,'东'),(-1,'西')):
        def cast(a,d,z,vec,want):
            nonlocal rays
            start=root.matrix_world@(u*(a*s)-v*(y+d)+Vector((0,0,z)))
            ok,p,_,_,o,_=scene.ray_cast(dg,start,vec,distance=6.75)
            assert ok and o.name==want,(a,d,z,want,o and o.name)
            rays+=1
            return root.matrix_world.inverted()@p
        def drop(a,d,h,want,tol=.002):
            p=cast(a,d,5.51,Vector((0,0,-1)),want)
            assert abs(h-p.z)<tol,(a,d,h,p.z,want)
        name=PREFIX+code
        for d in (NORTH+.14,(NORTH+SOUTH_EDGE)/2,SOUTH_EDGE-.14):
            drop(END+.28,d,FLOOR,"OSM 校园地表")
            for k in range(10):
                drop(END-RUN*(k+.5),d,FLOOR+STEP*(k+1),name+"下段踏步")
            drop((BREAK+START)*.5,d,FLOOR+10*STEP,name+"中段休息台")
            for k in range(8):
                drop(BREAK-RUN*(k+.5),d,FLOOR+STEP*(k+11),name+"上段踏步")
            drop((TOP+edge)/2,d,DECK,name+"上平台接板")
            # A surviving old cap or side wall would obstruct the next two probes.
            drop(edge-.35,d,DECK,"B016 · 一层平台")
            drop(edge-2.34,d,DECK,"B016 · 一层平台")
            drop(11.6,d,DECK,"B016 · 一层平台")
        for d in ((JAMB+NORTH)/2,SOUTH_EDGE+.165):
            for a,b,z0,z1 in ((TOP,BREAK,DECK,FLOOR+10*STEP),
                              (BREAK,START,FLOOR+10*STEP,FLOOR+10*STEP),
                              (START,END,FLOOR+10*STEP,FLOOR)):
                drop((a+b)/2,d,(z0+z1)*.5+.93,name+"侧阶扶手",.007)
                drop((a+b)/2,d+.105,(z0+z1)*.5+.614,name+"磨石压沿")
        for d,z,label,depth in ((2.18,1.23,"下层小窗1",.114),(3.46,1.23,"下层小窗2",.114),
                                  (5.39,1.25,"平台门玻璃",.116),(5.39,2.108,"平台门挑檐",.948),
                                  (6.281,1.24,"浅灰竖栅",.341),(6.328,1.24,"格栅暗衬",.077)):
            p=cast(edge+2.1,d,z,-s*u,name+label)
            assert abs(p.dot(u)*s-edge-depth)<.002,(p,label)
    for label in ("下段宽阶","台阶彩绘 我爱你北地","台阶彩绘 I♥CUGB","门厅短阶",
                  "图书馆金属字","门厅深色玻璃","弓窗","馆名字墙","阶梯金属扶手"):
        ob=scene.objects["B016 · "+label]
        assert ob.parent==root and not ob.hide_render and not ob.data.shape_keys
    assert rays==180
    return dict(objects=len(col.objects),closed_meshes=len(col.objects),faces=faces,
                original_objects_with_reversible_keys=len(OLD),rays=rays)


if __name__=="__main__":
    print("PASS B016-T",json.dumps(check_library_terrace(bpy.context.scene)))
