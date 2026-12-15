"""Readback and non-target regression for the B007 west end."""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_teaching_lane import core_signature
from refine_teaching_lane import contains
from refine_dorm19_arcades import _surface
from refine_teach1_west import (
    CANOPY_A,CANOPY_B,CLERESTORY,HEIGHT,LOW,LOWER_GLAZED,MARK,MASK,PITCHES,SCOPE,STORY,VG,
    apply_teach1_west,bays,frame,old_west,read_layers,root_of,
)


def _vols(obs,dep):
    a={}
    for o in obs:
        if o.type=="MESH" and not o.hide_viewport and not o.hide_render:
            t=_surface(o,dep)
            if t:a[o.name]=t
    return a


def _ray(vols,a,b):
    a,b=Vector(a),Vector(b)
    dr=b-a
    q=[]
    for k,t in vols.items():
        h=t.ray_cast(a,dr.normalized(),dr.length)
        if h[0] is not None:q.append((round(h[3],5),k,h[0]))
    return min(q,key=lambda x:x[:2]) if q else (None,"",None)


def front(vols,f,x,z):
    return _ray(vols,f.p(x,2.3,z),f.p(x,-.046,z))


def check_teach1_west(scene,layers):
    f,fs=frame(layers)
    r=root_of(scene)
    c=bpy.data.collections[SCOPE]
    legacy=old_west(r)
    v=scene.view_layers[0];v.update();dp=v.depsgraph
    assert len(legacy)==9
    for o in legacy:
        m=o.modifiers[MASK]
        assert m.type=="MASK" and m.vertex_group==VG and m.invert_vertex_group and not m.use_smooth
        assert m.show_viewport and m.show_render and len(o.vertex_groups)==1
        assert all(any(g.group==o.vertex_groups[VG].index and g.weight>.999 for g in z.groups) for z in o.data.vertices)
        assert not o.evaluated_get(dp).data.polygons
    volumes=_vols(c.objects,dp)
    assert len(volumes)==len(c.objects)>25
    grid=[]
    for o in c.objects:
        assert o.type=="MESH" and o.parent==r and o.get(MARK) and not o.library and not o.data.library
        assert len(o.data.materials)==1 and not o.hide_viewport and not o.hide_render and not o.modifiers
        assert "门牌" not in o.name and "院牌" not in o.name and "开门" not in o.name
        for p in (o.matrix_world@v.co for v in o.data.vertices):
            u,d=(p-f.a).dot(f.v),(p-f.a).dot(f.n)
            assert .005<u<f.w-.005 and -.041<d<1.419 and LOW-.002<p.z<HEIGHT,(o.name,u,d,p.z)
            grid.append((u,d,p.z))
    assert min(z for u,d,z in grid)<LOW+.001
    upper=skirt=lower=0
    rows=bays(f)
    for j,(a,b) in enumerate(rows):
        u=a+(b-a)*.39
        for z in STORY:
            _,name,_=front(volumes,f,u,z+.14)
            assert name.startswith(("西端 · 三排浅框大窗","西端 · 上层实见菱格")),(j,z,name)
            upper+=1
            pz=z-(1.603 if z<11 else 1.462)*.5-.479
            _,name,_=front(volumes,f,u,pz)
            assert name=="西端 · 凸浅水泥窗裙",(j,z,name)
            skirt+=1
        if j in CLERESTORY:
            _,name,_=front(volumes,f,u,3.25)
            assert name.startswith("西端 · 矮横窗"),(j,name)
            lower+=1
    grounds=0
    atrium=[]
    soil=scene.objects.get("OSM 校园地表")
    ground=_surface(soil,dp) if soil else None
    if ground is not None:
        for u in (1.24,8.40,15.33,21.98,24.17):
            p=volumes["西端 · 坡棚细金属支柱"].ray_cast(f.p(u,1.21,.033),(0,0,-1),.13)[0]
            a=ground.ray_cast(f.p(u,1.21,.08),(0,0,-1),.15)[0]
            assert a is not None and p is not None and p.z<a.z<.02,(u,a,p)
            atrium.append(tuple(a.xy))
            grounds+=1
    roof_rays=[]
    for frac in (.05,.25,.53,.73,.94):
        u=CANOPY_A+(CANOPY_B-CANOPY_A)*frac
        sample=[]
        for d in (.35,.62,.97,1.22):
            vals={x:v for x,v in volumes.items() if x.startswith("西端 · 灰绿色通长坡棚")}
            name=""
            _,name,p=_ray(vals,f.p(u,d,3.57),f.p(u,d,2.53))
            assert name and 2.85<p.z<3.09
            sample.append(p.z)
        assert all(x>y+.038 for x,y in zip(sample,sample[1:])) and .138<sample[0]-sample[-1]<.213
        roof_rays.extend(sample)
    # These optional road checks reject constructing actual supports in traffic surfaces.
    overlap=[p for p in layers.get("road_surfaces",[]) if any(contains(x,y,k) for k in p["polygon"] for x,y in atrium)
             and p.get("kind") in {"roadway","carriageway","drive"}]
    assert not overlap,[p.get("key") for p in overlap]
    return dict(width_m=round(f.w,3),editable_meshes=len(volumes),replaced_west_only_meshes=len(legacy),
                upper_piers=PITCHES+1,upper_windows=upper,window_skirts=skirt,checked_short_clerestory=lower,
                sloped_canopy_rays=len(roof_rays),real_grounded_posts=grounds)


def compare_baseline(scene,layers):
    from check_teaching_1 import check as check_existing
    v=scene.view_layers[0];v.update();dp=v.depsgraph
    r=root_of(scene)
    sig={o.name:core_signature(o) for o in (r,*r.children)}
    old=old_west(r)
    extents={o.name:len(o.evaluated_get(dp).data.polygons) for o in old}
    fs=frame(layers)[1]
    before_check=check_existing(scene)
    def old_planes(vols):
        d={}
        for i,f in enumerate(fs):
            if i==2:continue
            for frac in (.08,.19,.33,.48,.66,.77,.93):
                for z in (.65,1.92,3.44,5.26,6.88,8.22,10.59,12.93):
                    d[i,frac,z]=front(vols,f,f.w*frac,z)[:2]
        return d
    seen=old_planes(_vols((r,*r.children),dp))
    c=apply_teach1_west(scene,None,layers)
    v.update()
    results=check_teach1_west(scene,layers)
    assert sig=={o.name:core_signature(o) for o in (r,*r.children) if o.name in sig}
    after=old_planes(_vols((r,*r.children),dp))
    diffs={k:(seen[k],after[k]) for k in seen if seen[k]!=after[k]}
    assert not diffs,diffs
    for o in old:o.modifiers[MASK].show_viewport=False
    for o in c.objects:o.hide_viewport=True
    v.update()
    assert extents=={o.name:len(o.evaluated_get(dp).data.polygons) for o in old}
    assert not any(o.visible_get(view_layer=v) for o in c.objects)
    for o in old:o.modifiers[MASK].show_viewport=True
    for o in c.objects:o.hide_viewport=False
    v.update()
    results.update(old_objects_untouched=len(sig),other_face_observations=len(seen),clean_reversibility=True,
                   existing_south_before=before_check)
    return results


if __name__=="__main__":
    a=sys.argv[sys.argv.index("--")+1:]
    assert len(a) in (1,2) and (len(a)==1 or a[1]=="--baseline")
    fn=compare_baseline if len(a)==2 else check_teach1_west
    print("TEACH1_WEST_READBACK",json.dumps(fn(bpy.context.scene,read_layers(a[0])),ensure_ascii=False))
