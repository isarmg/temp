"""Reopened B008 west wall geometry, component material, and ray checks."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach3_west import (COL,MARK,AXES,WIDTH,ROWS,BAND,EAVE,PIPES,reference,read_layers)


def check_teach3_west(scene,layers):
    bpy.context.view_layer.update()
    root,e=reference(scene,layers)
    c=bpy.data.collections[COL]
    members=set(c.objects)
    assert members=={o for o in scene.objects if o.get(MARK)} and len(members)==len({o.data for o in members})
    assert all(o.parent==root and o.type=="MESH" and o.visible_get() and not o.hide_render and
               not o.library and not o.data.library for o in members)
    assert all(not any(t in o.name for t in ("入口","招牌","门阶","屋顶")) for o in members)
    for o in members:
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            u=(p.x-e.ax)*e.x+(p.y-e.ay)*e.y
            d=(p.x-e.ax)*e.nx+(p.y-e.ay)*e.ny
            assert -.0001<u<e.l+.0001 and -.032<d<.38 and -.029<p.z<14.94,(o.name,u,d,p.z)
    for t,s in (("通长深色石基","低位深灰台基"),("与南侧同高的通长浅腰线","米灰首层贯通横带"),
                ("续接原南檐的西侧压檐","宽平檐石压边")):
        assert c.objects["教3西 · "+t].active_material==scene.objects["南正立面（全景019） · "+s].active_material
    assert c.objects["教3西 · 整面暖砖外皮"].active_material.node_tree.nodes["教3西烧结砖"].type=="TEX_BRICK"
    dg=bpy.context.evaluated_depsgraph_get()
    n=Vector((e.nx,e.ny,0))
    wall=BVHTree.FromPolygons([root.matrix_world@v.co for v in root.data.vertices],
            [p.vertices[:] for p in root.data.polygons])
    k="教3西 · "
    report={"panes":0,"frames":0,"sills":0,"mouldings":0,"old_wall_mounts":0,"courses_and_pipes":0}

    def vis(u,z,name,depth=None,end=None):
        origin=Vector(e.p(u,.59,z))
        h,p,n0,_,obj,_=scene.ray_cast(dg,origin,-n,distance=.591)
        assert h and n0.dot(n)>.58,(u,z,name,obj.name if h else None)
        assert obj.name==name or end is not None and obj.name.startswith(name) and obj.name.endswith(end),(u,z,name,obj.name)
        if depth is not None:
            assert abs((p-Vector(e.p(u,0,z))).dot(n)-depth)<.00019,(name,depth,(p-Vector(e.p(u,0,z))).dot(n))
        return obj

    def foot(u,z):
        p,n0,*_=wall.ray_cast(Vector(e.p(u,.25,z)),-n,.251)
        assert p is not None and n0.dot(n)>.995 and abs((p-Vector(e.p(u,0,z))).dot(n))<.0002
        report["old_wall_mounts"]+=1

    for i,(u,w) in enumerate(zip(AXES,WIDTH),1):
        wide=1<i<6
        for j,(z,h) in enumerate(ROWS):
            name=f"{k}轴{i:02d}层{j+1}"
            d=.151 if wide else .108
            for x,delta,label in ((-.277,-.093,"下窗玻璃"),(.275,.349,"窗上亮")):
                o=vis(u+w*x,z+h*delta,name+" · "+label,d-.002,end=".001")
                assert "玻璃" in o.active_material.name and o.active_material.use_nodes
                report["panes"]+=1
            vis(u+w*(.143 if wide else 0),z,name+" · 深灰金属竖框",d+.021+.075/2)
            vis(u-w*.29,z+.23*h,name+" · 深灰金属横框",d+.024+.073/2)
            report["frames"]+=2
            vis(u,z-h/2-.04,name+" · 浅石窗台")
            report["sills"]+=1
            foot(u,z)
            if j>0 and wide:
                lo=BAND+.291 if j==1 else ROWS[1][0]+ROWS[1][1]/2+.031
                hi=z-h/2-.049
                center=(lo+hi)/2
                h0=(hi-lo)*(.438 if j==1 else .726)
                vis(u,center+h0/2-.018,name+" · 窗裙内收线")
                report["mouldings"]+=1
    for frac in (.113,.298,.514,.710,.91):
        u=e.l*frac
        for z,label in ((.651,"通长深色石基"),(BAND,"与南侧同高的通长浅腰线"),
                        (EAVE,"续接原南檐的西侧压檐")):
            vis(u,z,k+label)
            foot(u,z)
            report["courses_and_pipes"]+=1
    for u in PIPES:
        for z in (2.31,9.53,12.77):
            vis(u,z,k+"暗灰落水明管")
            report["courses_and_pipes"]+=1
    assert len([o for o in members if o.name.endswith(" · 窗上亮") and o.active_material.name.endswith("青灰反射玻璃")])==18
    return dict(report,axes=len(AXES),levels=len(ROWS),editable_meshes=len(members))


if __name__=="__main__":
    print("REOPEN_TEACH3_WEST",check_teach3_west(bpy.context.scene,read_layers(sys.argv[-1])))
