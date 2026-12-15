"""Actual editable stair geometry, opened ground, walk-through and scope checks."""
from __future__ import annotations
from pathlib import Path
import json,sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_dorm19_south_entry import trace,eq,read,check_dorm19_south_entry
from refine_dorm19_b1_side_stairs import (
    BLADE,CUT,COUNT,CLEAR_Y0,CLEAR_Y1,GRADE,GROUND,LOW,OPEN_IN,OPEN_OUT,
    RISE,RUN,SCOPE,STAIR_X0,STAIR_X1,TAG,YO,YI,frame,grade_surfaces,root_of,step_xyz,
)

def _controls(f):
    for x in (-18.217,-17.041,-7.696,-7.409,-6.012,-3.,0.,3.94,6.19,7.41,7.696,17.01,18.19):
        for y in (.799,1.252,2.05,2.927,3.394,3.712,4.285):
            yield f.p(x,y,.373),f.p(x,y,-.217)
    for j in range(33):
        x=-18.39+1.144*j
        for y in (.26,.651,3.651,4.749,6.086,7.112):
            yield f.p(x,y,.373),f.p(x,y,-.217)

def _near(scene,f):
    # Include all native objects that can physically cover the two wells,
    # including pre-existing pavement or canopy columns outside B012.
    def active_render_collections(layer):
        # A disabled reference collection (notably the Sentinel
        # geolocation sheet) is not physical paving in this scene.
        if layer.exclude or layer.collection.hide_render:return
        yield layer.collection
        for child in layer.children:yield from active_render_collections(child)
    visible=set(active_render_collections(scene.view_layers[0].layer_collection))
    for o in scene.objects:
        if o.type!="MESH" or o.hide_render or o.hide_viewport or not any(q in visible for q in o.users_collection):continue
        q=[f.local(o.matrix_world@Vector(v)) for v in o.bound_box]
        x,y,z=zip(*q)
        if max(x)>-18.7 and min(x)<18.7 and max(y)>.63 and min(y)<4.01 and max(z)>-2.43 and min(z)<4.5:
            yield o

def check_dorm19_b1_side_stairs(scene,layers=None):
    v=scene.view_layers[0];v.update();r=root_of(scene);f=frame(r)
    c=bpy.data.collections[SCOPE];surfaces=grade_surfaces(scene)
    top=surfaces[0];ground=top
    knife=c.objects[BLADE];parts={o for o in c.objects if o!=knife}
    assert knife.hide_render and knife.hide_get(view_layer=v)
    assert all(o.type=="MESH" and o.parent==r and not(o.library or o.data.library) for o in c.objects)
    assert (len(knife.data.vertices),len(knife.data.polygons))==(16,12)
    mods=[o.modifiers[CUT] for o in surfaces]
    assert len(mods)==c["落空切层"]
    for m in mods:
        assert m.type=="BOOLEAN" and m.operation=="DIFFERENCE" and m.solver=="EXACT" and m.use_hole_tolerant and m.object==knife and m.show_viewport and m.show_render
    gf=trace(scene,surfaces)
    all_f=trace(scene,list(_near(scene,f)))
    floor_samples=0;connections=0;no_overlays=0;rail_fit=0;walk_path=0;front_silver=0;daylight=0;faces_slope=0
    by_side={}
    for side,label in ((-1,"西"),(1,"东")):
        t=c.objects[TAG+label+"侧下行梯步踏面"]
        slab=c.objects[TAG+label+"侧下行见到的低平台"]
        top=c.objects[TAG+label+"侧贴广场起步板"]
        hand=c.objects[TAG+label+"侧贴楼下行斜扶手"]
        guard=c.objects[TAG+label+"侧沿广场横护栏"]
        riser=c.objects[TAG+label+"侧下梯浅色踏鼻"]
        tf=trace(scene,[t])
        slabf=trace(scene,[slab]);topf=trace(scene,[top]);hf=trace(scene,[hand]);gf2=trace(scene,[guard]);rs=trace(scene,[riser])
        childstair_check=[]
        for i in range(COUNT):
            x,y,z=step_xyz(side,i)
            if i:x0,y0,z0=step_xyz(side,i-1);assert (x0-x)*side>.31 and abs(z0-z-RISE)<.000001
            for u in (CLEAR_Y0+.245,2.020,CLEAR_Y1-.212):
                hit,p=tf(f.p(x,u,.226),f.p(x,u,LOW-.151))
                assert hit==t.name and abs(p.z-z)<.00011,(side,i,u,hit,p,z)
                n,q=all_f(f.p(x,u,.312),f.p(x,u,LOW-.151))
                assert n==t.name and abs(q.z-z)<.00011,(side,i,u,n,q,z)
                n0,q0=gf(f.p(x,u,.27),f.p(x,u,LOW-.309))
                assert not n0,(side,i,u,n0,q0)
                floor_samples+=1;no_overlays+=1
            nose_x=x-side*RUN*.5
            n,p=rs(f.p(nose_x-side*.095,2.14,z-.017),f.p(nose_x+side*.085,2.14,z-.017))
            assert n==riser.name and abs(f.local(p)[0]-(nose_x-.016*side))<.00012,(side,i,n,p)
            faces_slope+=1
            n,p=hf(f.p(x,.937,z+1.21),f.p(x,.937,z+.59))
            assert n==hand.name and .880<p.z-z<1.052,(side,i,n,p)
            childstair_check.append(p.z)
            n,p=gf2(f.p(x,3.466,1.25),f.p(x,3.466,.72))
            assert n==guard.name and .862<p.z<.903,(side,i,n,p)
            front_silver+=1;rail_fit+=1
            head=f.p(x,2.13,z+1.28)
            xnew,ynew,znew=step_xyz(side,i+1) if i<COUNT-1 else (side*(STAIR_X0-.287),2.13,LOW)
            path=f.p(xnew,ynew,znew+1.28)
            assert not all_f(head,path)[0],(side,i,"corridor",head,path)
            walk_path+=1
        assert all(a>b+.125 for a,b in zip(childstair_check,childstair_check[1:]))
        for X in (OPEN_IN+.171,8.123,9.117,10.068,11.772,STAIR_X0-.058):
            for y in (1.07,2.071,3.258):
                n,q=slabf(f.p(side*X,y,.153),f.p(side*X,y,LOW-.245))
                assert n==slab.name and abs(q.z-LOW)<.00010
                n,q=all_f(f.p(side*X,y,.216),f.p(side*X,y,LOW-.201))
                assert n==slab.name and abs(q.z-LOW)<.00010,(side,n,q)
                assert not gf(f.p(side*X,y,.15),f.p(side*X,y,LOW-.309))[0]
                connections+=1
        mid=(OPEN_OUT+STAIR_X1)*.5
        n,q=topf(f.p(side*mid,2.147,.152),f.p(side*mid,2.147,-.191))
        assert n==top.name and abs(q.z-GRADE)<.0001
        n,q=gf(f.p(side*(OPEN_OUT+.111),2.144,.152),f.p(side*(OPEN_OUT+.111),2.144,-.191))
        assert n==GROUND and abs(q.z-GRADE)<.00010
        assert not all_f(f.p(side*(OPEN_OUT+.254),2.13,1.26),f.p(side*(STAIR_X1-.325),2.13,1.22))[0]
        connections+=2;walk_path+=1
        # From the real exterior approach, a slant down into the well
        # can see descending treads without false ground anywhere inside.
        eye=f.p(side*(OPEN_OUT+.342),2.15,1.676)
        visible_levels=[]
        for i in (0,2,4,6):
            x,y,z=step_xyz(side,i)
            n,p=all_f(eye,f.p(x,y,z-.068))
            assert n in {t.name,riser.name} and p is not None and z-.016<=p.z<=z+RISE+.014 and p.z<-.109,(side,i,n,p)
            visible_levels.append(p.z)
            daylight+=1
        assert all(a>b-.0001+.123 for a,b in zip(visible_levels,visible_levels[1:])),(side,visible_levels)
        by_side[label]={"treads":COUNT,"direction_local":-side,"estimated_rise_model":round(RISE,4)}
    raw=[(a,b,gf(a,b)) for a,b in _controls(f)]
    try:
        for m in mods:m.show_viewport=False
        v.update()
        previous=trace(scene,surfaces)
        for a,b,n in raw:
            assert eq(n,previous(a,b)),(a,n,previous(a,b))
        restored=0
        for x in (-16.31,-13.165,-9.75,9.75,13.165,16.31):
            for y in (1.07,2.43,3.212):
                n,p=previous(f.p(x,y,.252),f.p(x,y,-.37))
                assert n==GROUND and abs(p.z-GRADE)<.00010
                restored+=1
    finally:
        for m in mods:m.show_viewport=True
        v.update()
    portal=check_dorm19_south_entry(scene,layers)
    assert portal["true_eight_step_probes"]==24 and portal["clear_right_inside_rays"]==16
    return {"side_flights":by_side,"tread_points_exposed":floor_samples,
            "confirmed_facing_descents":faces_slope,"no_old_pavement_through_stepping":no_overlays,
            "low_landing_and_top_grade_contact":connections,"real_sloped_guard_points":rail_fit,
            "front_horizontal_guards":front_silver,"walk_line_collision_clear":walk_path,
            "approach_eye_line_treads_seen":daylight,"ground_elsewhere_similar":len(raw),
            "old_ground_reversibility_probes":restored,
            "main_positive_stairs_depth_rays":portal["true_eight_step_probes"],"main_open_door":portal["clear_right_inside_rays"],
            "old_arcades_both_ways":portal["legacy_passages"]["bidirectional_clear_rays"],"native_meshes":len(parts),"campus_ground_layers_actually_cut":len(surfaces)}

if __name__=="__main__":
    path=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else None
    print("DORM19_B1_STAIRS_QA",json.dumps(check_dorm19_b1_side_stairs(bpy.context.scene,read(path) if path else None),ensure_ascii=False))
