"""B029 complete west facade: materials, real visible tier count and reopen checks."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_teach4_west import (COL,MARK,WINDOW_X,WINDOW_W,ROWS,
    BELT_Z,EAVE_Z,PIPES,frame,read_layers)


def check_teach4_west(scene,layers):
    bpy.context.view_layer.update()
    r,e=frame(scene,layers)
    g=bpy.data.collections[COL]
    all_objects=set(g.objects)
    assert all_objects == {o for o in scene.objects if o.get(MARK)}
    assert len(all_objects)==len({o.data for o in all_objects})
    assert all(o.parent==r and o.type=="MESH" and o.visible_get() and
               not o.hide_render and not o.library and not o.data.library for o in all_objects)
    door_marks=[o for o in all_objects if any(v in o.name for v in ("入口","招牌","屋顶","门阶"))]
    assert not door_marks
    for o in all_objects:
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            s=(p.x-e.ax)*e.x+(p.y-e.ay)*e.y
            d=(p.x-e.ax)*e.nx+(p.y-e.ay)*e.ny
            assert -.001<s<e.l+.001 and -.029<d<.56 and -.029<p.z<15.00,(o.name,s,d,p.z)
    expected=g.objects["教4西 · 整面砖衬"].active_material
    assert expected.node_tree.nodes["西面砖纹"].type=="TEX_BRICK"
    for a,b in [("连续石质勒脚","炭灰石基"),("沿南面原高度的米灰腰线","连续石腰带"),
                ("连接旧南檐的挑檐面","浅石挑出檐口")]:
        assert g.objects["教4西 · "+a].active_material == scene.objects["教4临路西端 · "+b].active_material

    dg=bpy.context.evaluated_depsgraph_get()
    n=Vector((e.nx,e.ny,0))
    wall=BVHTree.FromPolygons([r.matrix_world@v.co for v in r.data.vertices],
                             [p.vertices[:] for p in r.data.polygons])
    def visible(u,z,name,dep=None,startswith=False):
        v=Vector(e.p(u,.55,z));hit,q,n0,i,o,_=scene.ray_cast(dg,v,-n,distance=.552)
        assert hit and (o.name.startswith(name) if startswith else o.name==name),(u,z,name,o.name if hit else None)
        assert n0.dot(n)>.60,(name,n0.dot(n))
        if dep is not None:
            assert abs((q-Vector(e.p(u,0,z))).dot(n)-dep)<.00021
        return q,o
    def attach(u,z):
        q,n0,*_=wall.ray_cast(Vector(e.p(u,.25,z)),-n,.251)
        assert q is not None and abs((q-Vector(e.p(u,0,z))).dot(n))<.00021 and n0.dot(n)>.99

    audit={"pane_rays":0,"frame_rays":0,"sill_rays":0,"inset_outline_rays":0,
           "wall_contact_rays":0,"band_and_resolved_rainspout_rays":0,"cassette_rays":0}
    for i,x in enumerate(WINDOW_X):
        u,w=x*e.l,WINDOW_W[i]
        for j,(z,h) in enumerate(ROWS):
            k=f"教4西 · 轴{i+1:02d}层{j+1}"
            for a,y in ((-.27*w,z-h*.126),(.27*w,z+h*.329)):
                q,o=visible(u+a,y,k+" · 窗玻璃")
                assert "玻璃" in o.active_material.name
                audit["pane_rays"]+=1
            for a,y,s in ((0 if i in (0,5) else w*.166,z," · 深灰竖梃"),(-w*.26,z+h*.18," · 深灰横梃")):
                visible(u+a,y,k+s,startswith=True)
                audit["frame_rays"]+=1
            visible(u,z-h/2-.047,k+" · 石窗台")
            audit["sill_rays"]+=1
            attach(u,z)
            audit["wall_contact_rays"]+=1
            if 0<i<5 and j>0:
                low=(BELT_Z+.520/2+.025) if j==1 else ROWS[1][0]+ROWS[1][1]/2+.034
                top=z-h/2-.066
                height=(top-low)*(.425 if j==1 else .751)
                visible(u,(top+low)/2+height/2-.019,k+" · 凹线浅石边")
                audit["inset_outline_rays"]+=1
            if i==5 and j>0:
                q,o=visible(u+.025+.226*w,z-h*.140,k+" · 可见外开扇玻璃")
                depths=[(p.x-e.ax)*e.nx+(p.y-e.ay)*e.ny for p in (o.matrix_world@v.co for v in o.data.vertices)]
                assert max(depths)-min(depths)>.20 and max(depths)>.475
                audit["cassette_rays"]+=1
    assert len([o for o in all_objects if o.name.endswith(" · 窗玻璃")])==18
    for frac in (.15,.312,.47,.758,.884):
        for z,k in ((.713,"连续石质勒脚"),(BELT_Z,"沿南面原高度的米灰腰线"),
                    (EAVE_Z,"连接旧南檐的挑檐面")):
            visible(e.l*frac,z,"教4西 · "+k)
            attach(e.l*frac,z)
            audit["band_and_resolved_rainspout_rays"]+=1
            audit["wall_contact_rays"]+=1
    for f in PIPES:
        for z in (2.7,9.22,13.88):
            visible(e.l*f,z,"教4西 · 深灰落水管")
            audit["band_and_resolved_rainspout_rays"]+=1
    return dict(audit,axes=len(WINDOW_X),three_rows=len(ROWS),editable_meshes=len(all_objects))


if __name__=="__main__":
    print("REOPEN_TEACH4_WEST",check_teach4_west(bpy.context.scene,read_layers(sys.argv[-1])))
