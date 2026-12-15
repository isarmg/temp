"""Read-only reopening checks for the lower south returns and the views through the old glass."""
from pathlib import Path
import sys
import json
import bpy
import bmesh
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_library_returns import COL, PREFIX, frame


def check_library_returns(scene):
    root,u,v,x,y=frame(scene)
    col=bpy.data.collections[COL]
    assert col["批次"]=="B016-S-1" and len(col.objects)==20
    dg=bpy.context.evaluated_depsgraph_get()
    cut=.45*x
    pitch=.55*x/8
    faces=0
    for ob in col.objects:
        assert ob.type=="MESH" and ob.parent==root and ob.visible_get() and not ob.hide_render
        assert ob.get("立面归属")=="B016" and ob.get("估测")
        bm=bmesh.new()
        try:
            bm.from_mesh(ob.data)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name
            assert bm.calc_volume(signed=True)>0 and all(f.calc_area()>1e-8 for f in bm.faces),ob.name
            faces+=len(bm.faces)
        finally:
            bm.free()
        for p in ob.data.vertices:
            q=ob.matrix_local @ p.co
            assert cut+.21*pitch+.017<abs(q.dot(u))<x+.46 and -y-.99<q.dot(v)<-y+.002 and -.069<q.z<3.612,(ob.name,q.dot(u),q.dot(v),q.z)
        if "接地踢脚" in ob.name:
            assert min((ob.matrix_world @ q.co).z for q in ob.data.vertices)<-.024
    assert faces==960
    rays=0
    def ray(a,d,z,vec,expected):
        nonlocal rays
        loc=root.matrix_world @ (u*a-v*(y+d)+Vector((0,0,z)))
        hit,p,_,_,o,_=scene.ray_cast(dg,loc,vec,distance=3.25)
        assert hit and o.name.startswith(expected), (a,d,z,expected,o and o.name)
        rays+=1
        return root.matrix_world.inverted() @ p
    for s,code in ((1,"东"),(-1,"西")):
        for j in range(8):
            mid=s*(cut+(j+.5)*pitch)
            # The innermost bays sit over the return platform. Probe above its coping.
            p=ray(mid+s*.185,1.25,2.955,v,"B016 · 侧翼玻璃")
            assert abs(-p.dot(v)-y-.2545)<.002
            ray(mid,1.25,3.338,v,PREFIX+code+"石质窗楣")
            ray(mid,1.25,3.54,v,PREFIX+code+"南翼腰线")
            if j>0:
                ray(mid+s*.18,1.25,1.89,v,"B016 · 侧翼玻璃")
                ray(mid,1.25,.85,v,PREFIX+code+"窗下板")
                ray(mid,1.25,.22,v,PREFIX+code+"接地踢脚")
                ray(s*(cut+(j+1)*pitch-.126),1.25,1.45,v,PREFIX+code+"窗间褐石")
        # Two adjoining faces of each end: same side depth at the return and at original wing.
        for z,depth,prior,now in ((1.94,.32,"褐石基座分板","转角端石"),
                                  (3.54,.455,"基座腰线","转角压边")):
            for d,expected in ((-.18,"B016"+code+" · "+prior),(.04,PREFIX+code+now)):
                p=ray(s*(x+1.41),d,z,-u*s,expected)
                assert abs(abs(p.dot(u))-x-depth)<.003,(p,expected)
    for name in ("馆名字墙","弓窗","中厅镀膜分片","图书馆金属字","门厅扇","大阶翼墙","台阶彩绘 我爱你北地"):
        o=scene.objects["B016 · "+name]
        assert o.parent==root and not o.hide_render and not o.name.startswith(PREFIX)
    assert rays==112
    return dict(objects=len(col.objects),closed_meshes=len(col.objects),faces=faces,rays=rays)

if __name__=="__main__":
    print("PASS B016-S",json.dumps(check_library_returns(bpy.context.scene)))
