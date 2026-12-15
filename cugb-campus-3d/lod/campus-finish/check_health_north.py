"""B031 native north facade: in-bounds relief, reversible pocket cuts, and fixed neighbors."""
from pathlib import Path
import json
import sys
from collections import Counter

import bpy
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_health_center import geometry
from refine_health_north import (AC, BODY, CUT_SKIN, CUT_WINDOWS, END, OMIT, PANEL_D, PIERS,
                                 POCKET_D, ROWS, SCOPE, SKIN_MOD, START, TAG, WINDOW_MOD,
                                 frame, local, root_of, windows)
from refine_teaching_1 import Front


def rays(scene, objects):
    v=scene.view_layers[0]
    v.update()
    dg=v.depsgraph
    vs,fs,names=[],[],[]
    for ob in objects:
        if ob.type not in {"MESH","FONT","CURVE"} or ob.hide_render or ob.hide_viewport:
            continue
        eo=ob.evaluated_get(dg)
        m=eo.to_mesh()
        try:
            p=len(vs)
            vs.extend(eo.matrix_world@v.co for v in m.vertices)
            fs.extend(tuple(p+i for i in face.vertices) for face in m.polygons)
            names.extend([ob.name]*len(m.polygons))
        finally:
            eo.to_mesh_clear()
    assert fs
    bvh=BVHTree.FromPolygons(vs,fs,epsilon=0.0)
    def fire(a,b):
        dr=b-a
        loc,_,ind,_=bvh.ray_cast(a,dr.normalized(),dr.length)
        return (names[ind],loc) if ind is not None else ("",None)
    return fire


def controls(f,quad):
    edges=[Front(a.xy,b.xy) for a,b in zip(quad,quad[1:]+quad[:1])]
    for k in (0,1,2):
        side=edges[k]
        for i in range(17):
            u=(i+.5)*side.w/17
            for row in range(12):
                z=.263+row*.936
                yield ("west","south","east")[k], side.p(u,1.46,z),side.p(u,-1.10,z)
    # Original glass-return side, unverified far-west tail, foundation and
    # roof all stay at their former coordinates.
    for u in (.17,.89,2.11,3.86,4.83,43.74,44.15,44.47):
        for i in range(19):
            z=.149+i*.586
            yield "north-outside",f.p(u,1.36,z),f.p(u,-1.04,z)
    for i in range(31):
        u=START+.32+(END-START-.64)*i/30
        yield "footing",f.p(u,.68,.231),f.p(u,-.56,.231)
    for u in (6,9,12,16,21,25,30,34,38,43):
        for d in (-.732,-3.077,-6.932):
            yield "roof",f.p(u,d,12.45),f.p(u,d,7.60)


def check_health_north(scene,full):
    r=root_of(scene)
    f,q=frame(full)
    col=bpy.data.collections.get(SCOPE)
    assert col and not col.children
    children=set(col.objects)
    blades={bpy.data.objects[name] for name in (CUT_SKIN,CUT_WINDOWS)}
    visible=children-blades
    old=bpy.data.objects[BODY]
    skin, win=[old.modifiers[name] for name in (SKIN_MOD,WINDOW_MOD)]
    assert {m.object for m in (skin,win)}==blades
    assert len(r.data.vertices)==len(old.data.vertices)==8
    assert all(m.type=="BOOLEAN" and m.operation=="DIFFERENCE" and m.solver=="EXACT"
               and m.show_render and m.show_viewport for m in (skin,win))
    assert all(o.type=="MESH" and o.parent==r and not o.library and not o.data.library for o in children)
    assert all(o.hide_render and o.hide_get(view_layer=scene.view_layers[0]) for o in blades)
    assert all(not o.hide_render and not o.hide_viewport and len(o.data.materials)==1 for o in visible)
    scene.view_layers[0].update()
    bounds=0
    for ob in sorted(visible,key=lambda o:o.name):
        for v in ob.data.vertices:
            p=ob.matrix_world@v.co
            u,d,z=local(f,p)
            assert START-.011<u<END+.011 and -.518<d<0 and .384<z<8.52,(ob.name,u,d,z)
            assert all((b-a).cross(p-a).z>=-.002 for a,b in zip(q,q[1:]+q[:1])), (ob.name,u,d,z)
            bounds+=1
    tile=bpy.data.objects[TAG+"分缝砖墙"]
    tex=tile.data.materials[0]
    assert tile.data.uv_layers.get("北墙砖线 · 米制") and any(n.bl_idname=="ShaderNodeTexBrick" for n in tex.node_tree.nodes)
    group=list(windows())
    assert len(group)==37 and col["已核窗数"]==len(group)
    assert len(bpy.data.objects[CUT_WINDOWS].data.vertices)==8*len(group)
    assert all(0<=row<3 and (row, i) not in OMIT for row,i,*_ in group)
    bodies=set(r.children)|{r}
    after=rays(scene,bodies)
    old_body=rays(scene,[old])
    glass=bpy.data.objects[TAG+"窗后灰青玻璃"]
    glass_cast=rays(scene,[glass])
    case=bpy.data.objects[TAG+"淡米灰室外机"]
    ac_ray=rays(scene,[case])
    shaft=bpy.data.objects[TAG+"照片定位的灰色壁柱"]
    shaft_ray=rays(scene,[shaft])
    footing_ray=rays(scene,[r])
    recessed,frosted,holes,physical=0,0,[],0
    for _,_,a,b,z,h in group:
        for u in (a+.235*(b-a),b-.228*(b-a)):
            s,t=f.p(u,.70,z+.387*(h-z)),f.p(u,-.65,z+.387*(h-z))
            n,p=old_body(s,t)
            assert n==BODY and abs(local(f,p)[1]-POCKET_D)<.00010,(local(f,s),n,local(f,p) if p else ())
            n,p=glass_cast(s,t)
            assert n==glass.name and abs(local(f,p)[1]+.369)<.00008
            recessed+=1
            holes.append((s,t))
    # Omitted top apertures stay brick, not recreated using the bottom rows.
    from refine_health_north import AXES
    for row,i in OMIT:
        u=AXES[i][0]
        z=sum(ROWS[row])/2
        n,p=after(f.p(u,.64,z),f.p(u,-.59,z))
        assert (n==tile.name) and abs(local(f,p)[1]+.224)<.00008
        frosted+=1
    for row,xs in AC.items():
        for i,x in enumerate(xs):
            z={1:2.750,2:5.337}[row]+(.028,-.006,.014)[i%3]
            n,p=ac_ray(f.p(x,.64,z),f.p(x,-.25,z))
            assert n==case.name and abs(local(f,p)[1]+.020)<.00008
            physical+=1
    for u,_ in PIERS:
        for z in (.422,2.57,6.11):
            n,p=shaft_ray(f.p(u,.52,z),f.p(u,-.29,z))
            assert n==shaft.name and abs(local(f,p)[1]+.016)<.00008
        # New pillar base meets (slightly embeds in) the original plinth.
        n,p=footing_ray(f.p(u,-.090,.421),f.p(u,-.090,.31))
        assert n==r.name and abs(p.z-.393)<.00008
    counts=Counter()
    try:
        for m in (skin,win):
            m.show_viewport=False
        for ob in visible:
            ob.hide_render=True
        original=rays(scene,bodies)
        for a,b in holes:
            n,p=original(a,b)
            assert n==BODY and abs(local(f,p)[1])<.015
        for k,a,b in controls(f,q):
            n,p=original(a,b)
            m,y=after(a,b)
            assert n==m and (p is None or (p-y).length<.00010),(k,n,m,local(f,a))
            counts[k]+=1
    finally:
        for m in (skin,win):
            m.show_viewport=True
        for ob in visible:
            ob.hide_render=False
        scene.view_layers[0].update()
    return dict(archive="B031", native_visible_meshes=len(visible), proven_window_pockets=len(group),
                unchanged_occluded_windows=frosted, original_brick_return_rays=len(holes),
                real_recess_and_glass_rays=recessed, detailed_machine_probes=physical,
                original_plinth_contacts=len(PIERS), in_footprint_vertices=bounds,
                controls_by_face=dict(counts), unchanged_control_rays=sum(counts.values()))


if __name__=="__main__":
    from refine_dorm18_south import read_layers
    a=sys.argv[sys.argv.index("--")+1:]
    print("HEALTH_NORTH_REOPEN",json.dumps(check_health_north(bpy.context.scene,read_layers(a[0])),ensure_ascii=False))
