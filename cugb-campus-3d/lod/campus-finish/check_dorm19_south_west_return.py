"""Compound Blender verification for B012 west alongside South Entry and East Return."""
from __future__ import annotations
from pathlib import Path
import json
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_dorm19_south_entry import eq,read,trace
from refine_dorm19_south_east_return import ARCADES,Return
from refine_dorm19_south_west_return import (
    AIR,BAYS,CAVITY,CUT,MASK,PIPES,ROWS,SCOPE,TAG,TRIM,TRIM_BLADE,
    X0,X1,Z0,Z1,existing,frame,root_of,
)

def controls(r,f):
    for x in (.552,1.862,3.417,4.633,18.897,19.119):
        for j in range(25):
            z=.37+1.773*j
            yield "旁端",f.p(x,2.07,z),f.p(x,-.146,z)
    for j in range(36):
        x=.37+j*.519
        for z in (.299,1.352,2.402,3.324,4.432,4.925,5.044,12.179,13.056,16.922,23.604,29.972,38.415,43.557):
            yield "原架空与上段",f.p(x,2.08,z),f.p(x,-.135,z)
    pts=[r.matrix_world@v.co for v in r.data.vertices[:12]]
    for i in (0,1,3,4,5,6,7,8,9,10,11):
        f2=Return(pts[i],pts[(i+1)%12])
        for j in range(15):
            x=(j+.5)*f2.w/15
            for z in (.235,1.215,2.431,3.671,4.719,5.003,6.32,7.89,10.511,14.111,22.825,34.122,43.519):
                yield "含已验入口与东返",f2.p(x,1.42,z),f2.p(x,-.137,z)

def check_dorm19_south_west_return(scene,layers=None):
    view=scene.view_layers[0]
    view.update()
    r=root_of(scene);f=frame(r)
    a=bpy.data.collections[SCOPE]
    blade,trim=(a.objects[k] for k in (CAVITY,TRIM_BLADE))
    part={o for o in a.objects if o not in {blade,trim}}
    old,masks,slices=existing(r,f)
    panel=a.objects[TAG+"保留赭色墙的局部实景覆层"]
    assert all(o.hide_get(view_layer=view) and o.hide_render for o in (blade,trim))
    assert (len(blade.data.vertices),len(blade.data.polygons))==(144,108)
    assert (len(trim.data.vertices),len(trim.data.polygons))==(8,6)
    assert all(o.type=="MESH" and o.parent==r and not (o.library or o.data.library) for o in a.objects)
    assert panel.data.materials[0]==old.data.materials[0]
    assert all((o.matrix_world@p.co).z>=Z0-.00010 for o in part for p in o.data.vertices)
    cm=[]
    for o in (r,old,panel):
        m=o.modifiers[CUT]
        assert m.type=="BOOLEAN" and m.object==blade and m.operation=="DIFFERENCE" and m.solver=="EXACT"
        cm.append(m)
    for o in slices:
        m=o.modifiers[TRIM]
        assert m.type=="BOOLEAN" and m.object==trim and m.operation=="DIFFERENCE" and m.solver=="EXACT"
        cm.append(m)
    masked=0
    for o,idx in masks.items():
        m=o.modifiers[MASK];g=o.vertex_groups[MASK]
        assert m.type=="MASK" and m.vertex_group==MASK and m.invert_vertex_group
        assert set(idx)=={p.index for p in o.data.vertices if any(q.group==g.index for q in p.groups)}
        masked+=len(idx)//8;cm.append(m)
    assert masked==a["旧模板整块遮罩"] and all(m.show_viewport and m.show_render for m in cm)
    assert sum(m.type=="BOOLEAN" and m.object in bpy.data.collections[ARCADES].objects[:] for m in r.modifiers)==2
    structural=trace(scene,[r,old,panel])
    skin=trace(scene,[panel])
    glazing=trace(scene,[o for o in part if o.name in tuple(TAG+s for s in ("偏浅帘色面","窗叶内置青灰玻璃"))])
    sill=trace(scene,[a.objects[TAG+"浅灰窗台薄缘"]])
    samples=seats=solid_piers=0
    for low,high in ROWS:
        for center,w in BAYS:
            for u,v in ((.167,.173),(.48,.53),(.827,.863)):
                x,z=center+w*(u-.5),low+(high-low)*v
                assert not structural(f.p(x,.574,z),f.p(x,-.272,z))[0],(x,z)
                n,q=structural(f.p(x,-.278,z),f.p(x,-.440,z))
                assert n==r.name and abs(f.local(q)[1]+.304)<.00010,(x,z,n,q)
                n,q=glazing(f.p(x,.093,z),f.p(x,-.220,z))
                assert n and abs(f.local(q)[1]+.110)<.00010,(x,z,n,q)
                samples+=1
            n,q=sill(f.p(center,.296,low-.028),f.p(center,-.170,low-.028))
            assert n and abs(f.local(q)[1]-.173)<.00011
            assert skin(f.p(center,.284,low-.028),f.p(center,-.103,low-.028))[0]
            seats+=1
        for i in (0,2,4):
            (xc,wa),(yc,wb)=BAYS[i:i+2]
            x=(xc+wa*.5+yc-wb*.5)*.5
            for q in (.20,.50,.79):
                z=low+(high-low)*q
                n,p=skin(f.p(x,.418,z),f.p(x,-.15,z))
                assert n and abs(f.local(p)[1]-.146)<.00011
                solid_piers+=1
    fasteners=trace(scene,[a.objects[TAG+"明管贴赭墙的固定配件"]])
    verticals=trace(scene,[a.objects[TAG+"横管上接奶白细竖管"]])
    feed=trace(scene,[a.objects[TAG+"跨两跨度的实见奶白横管"]])
    joins=0
    for x in PIPES:
        for z in (5.229,6.633,7.971,9.936,11.605):
            n,q=fasteners(f.p(x,.365,z),f.p(x,.127,z))
            assert n and abs(f.local(q)[1]-.222)<.00011,(x,z,n,q)
            assert skin(f.p(x,.291,z),f.p(x,-.094,z))[0],(x,z)
            n,q=verticals(f.p(x,.38,z+.079),f.p(x,.131,z+.079))
            assert n and .233<f.local(q)[1]<.243
            joins+=1
    for x in (5.429,6.41,9.271,11.63,14.39):
        n,q=feed(f.p(x,.342,5.151),f.p(x,.126,5.151))
        assert n and .239<f.local(q)[1]<.25
        joins+=1
    ac=trace(scene,[a.objects[TAG+"实见的旧室外机壳体"]])
    bracket=trace(scene,[a.objects[TAG+"两根挂墙的支托"]])
    ac_count=0
    for k,j,off in AIR:
        x=BAYS[j][0]+off;z=max(Z0+.141,ROWS[k][0]-.459)
        n,q=ac(f.p(x,.714,z+.188),f.p(x,.115,z+.188))
        assert n and abs(f.local(q)[1]-.481)<.00011
        for u in (x-.213,x+.214):
            n,q=bracket(f.p(u,.156,z-.179),f.p(u,.156,z+.024))
            assert n and abs(f.local(q)[2]-(z-.103))<.034
            assert skin(f.p(u,.291,z-.099),f.p(u,.097,z-.099))[0],(u,z)
        ac_count+=1
    samples_before=list(controls(r,f))
    visible=trace(scene,{r,*r.children})
    current=[visible(x,y) for _,x,y in samples_before]
    history={}
    try:
        for o in part:o.hide_render=True
        for m in cm:m.show_viewport=False
        view.update()
        original=trace(scene,{r,*r.children})
        for (label,x,y),sample in zip(samples_before,current):
            previous=original(x,y)
            assert eq(sample,previous),(label,tuple(round(q,5) for q in f.local(x)),sample,previous)
            history[label]=history.get(label,0)+1
        prior_solid=trace(scene,[r,old])
        for low,high in ROWS:
            for x,w in BAYS:
                z=(low+high)*.5
                n,q=prior_solid(f.p(x,.419,z),f.p(x,-.20,z))
                assert n and f.local(q)[1]>.058
    finally:
        for o in part:o.hide_render=False
        for m in cm:m.show_viewport=True
        view.update()
    from refine_dorm19_arcades import check_dorm19_arcades
    prior=check_dorm19_arcades(scene)
    assert prior["bidirectional_clear_rays"]==80
    return {"editable_meshes":len(part),"recesses":18,"paired_pane_separations":solid_piers,
            "glass_and_hull":samples,"sill_contacts":seats,"pipe_mount_and_run":joins,"air_units":ac_count,
            "original_boxes_masked":masked,"original_cross_boundary_groups":len(slices),
            "untouched_checks":sum(history.values()),"untouched_by_zone":history,
            "old_solid_wall_slots_restored":18,"arcade_both_ways":prior["bidirectional_clear_rays"]}

if __name__=="__main__":
    path=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else None
    print("DORM19_WEST_RETURN_REOPEN",json.dumps(check_dorm19_south_west_return(bpy.context.scene,read(path) if path else None),ensure_ascii=False))
