"""Low planting island visible at the southwest corner of the B033 entrance court."""
from math import atan2, cos, hypot, pi, sin, sqrt, tau
from random import Random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parent.parent)]

from build_blender import in_ring
from build_east_gate import Batches, noise_mat
from refine_teach10 import face, KEY, U

COL = "B033 · 西门角花池"
PREFIX = "教10西门 · 花池 · "
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCES = PANO+"63820754/imgs/mobile_b.jpg ; "+PANO+"63820757/imgs/mobile_f.jpg"
ALIAS = "南翼楼"
# Tangent offsets from the verified southwest facade. Curved end is represented
# only at the visible corner; the old lane and short entrance paving are unchanged.
RING = ((17.67,2.94),(22.82,2.48),(24.07,3.55),(23.19,5.56),
        (21.55,6.21),(18.11,6.11),(17.52,5.34))
TREE = (20.65,4.73)
SHRUBS = ((19.2,3.46,.78),(22.22,3.49,.86))
GROUND = -.02

def root_of(scene):
    root, = (o for o in scene.objects if o.get("档案编号")=="B033")
    assert root.get("地图ID")==KEY
    return root

def collision_controls(layers, f):
    rings = [(r['key'],r["polygon"][0]) for k in ("buildings","road_surfaces") for r in layers[k]]
    samples = [((a+(b-a)*k/10),(d+(e-d)*k/10)) for (a,d),(b,e) in zip(RING,RING[1:]+RING[:1])
               for k in range(10)]
    samples.extend((17.5+i*.25,2.5+j*.25) for i in range(27) for j in range(16)
                   if in_ring(17.5+i*.25,2.5+j*.25,RING))
    for a,d in samples:
        x,y,_=f.p(a,d,0)
        assert in_ring(x,y,layers["campus"][0])
        assert all(not in_ring(x,y,ring) for _,ring in rings),(a,d)
        assert not (abs(a-U)<=2.60 and d<=2.10),(a,d)
    return len(samples)

def apply_teach10_planter(scene, layers):
    f=face(layers)
    root=root_of(scene)
    assert abs(f.w-20.62621)<.012 and bpy.data.collections.get(COL) is None
    collision_controls(layers,f)
    root["楼宇别称"]=ALIAS
    root["楼宇名称同址来源"]="https://bm.cugb.edu.cn/yjsyzsb/upload/resources/file/2024/11/26/254620.pdf#page=9 与 #page=12"
    c=bpy.data.collections.new(COL)
    root.users_collection[0].children.link(c)
    c["两实景机位"]=SOURCES
    c["位置限界"]="仅西门右侧可辨绿岛：估设边线与树株大小，不改路、铺地、墙、门、楼号。"
    def mat(k,a,b,r=.85):
        return noise_mat(PREFIX+k,a,b,r,8,105,.009)
    stone=mat("浅灰压边","746854","ada38a")
    earth=mat("草土","605438","837b52")
    grass=mat("草面","55653a","85954c")
    rail=mat("深灰低栏杆","262827","4b5149",.62)
    bark=mat("树皮","554432","826646")
    lime=mat("白灰护干","beb8a4","e0d8b9")
    yellow=mat("浅赭环","b0802b","d5a742")
    deep=mat("暗叶","283222","596c31")
    leaf=mat("浅叶","52683a","8b9950")
    g=Batches(c)

    # One joined solid bed, sunk a few millimetres into the existing terrain.
    n=len(RING)
    v=[f.p(a,d,z) for z in (GROUND-.008,GROUND+.104) for a,d in RING]
    g.surf(PREFIX+"沿原地的种植基面",earth,v,[tuple(range(n)),tuple(range(n*2-1,n-1,-1))]
           +[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)])
    cy=sum(q[0] for q in RING)/n; cd=sum(q[1] for q in RING)/n
    top=[f.p(cy+(a-cy)*.969,cd+(d-cd)*.969,GROUND+.114) for a,d in RING]
    g.surf(PREFIX+"低草面",grass,top,[tuple(range(n-1,-1,-1))])
    segs=(0,1,2,3,4,5,6)
    for i in segs:
        a,d=RING[i];b,e=RING[(i+1)%n]
        length=hypot(b-a,e-d)
        p=f.p(a,d,0);q=f.p(b,e,0)
        for j in range(max(1,round(length/.66))):
            k=max(1,round(length/.66));s=p.lerp(q,(j+.5)/k)
            g.box(PREFIX+"分段低石缘",stone,s.x,s.y,GROUND+.057,length/k-.010,.101,.133,
                  atan2(q.y-p.y,q.x-p.x))
    # Only the one short run visible in the panorama. Posts use individual footings.
    p=f.p(23.06,5.49,GROUND+.409);q=f.p(20.72,6.09,GROUND+.409)
    g.between(PREFIX+"一道直低护栏",rail,p,q,.054,.058)
    for k in (.0,.53,1.):
        t=p.lerp(q,k)
        g.box(PREFIX+"三根落地栏柱",rail,t.x,t.y,GROUND+.23,.053,.053,.491)
    rr=Random(2033035)
    x,y,_=f.p(*TREE,0)
    z=GROUND+.08
    p0=Vector((x,y,z));p1=Vector((x-.11,y+.12,z+1.35));p2=Vector((x-.29,y+.34,z+2.62))
    g.tube(PREFIX+"分叉树干",bark,p0,p1,.130,.097,12)
    g.tube(PREFIX+"分叉树干",bark,p1,p2,.097,.055,12)
    for a,b,m,r in ((.0,.75,lime,.136),(.75,.94,yellow,.123)):
        g.tube(PREFIX+"树干护涂",m,p0.lerp(p1,a/1.35),p0.lerp(p1,b/1.35),r,r-.006,12)
    for i in range(7):
        angle=i*tau/7+rr.uniform(-.18,.18)
        a=p1.lerp(p2,(i%4)/4)
        b=Vector((x+cos(angle)*rr.uniform(.73,1.38),y+sin(angle)*rr.uniform(.73,1.34),
                  z+rr.uniform(2.85,3.87)))
        g.tube(PREFIX+"分叉树干",bark,a,b,.040,.018,8)
        for j in range(44):
            t=b+Vector((rr.gauss(0,.36),rr.gauss(0,.36),rr.gauss(.10,.28)))
            r=rr.uniform(.11,.27)
            g.ellipsoid(PREFIX+"疏冠叶簇",leaf if rr.random()>.53 else deep,*t,r,r*.86,r*.58,6,4)
    for i,(a,d,r) in enumerate(SHRUBS,1):
        x,y,_=f.p(a,d,0);base=GROUND+.12+r*.70
        for j in range(126):
            h=rr.uniform(-.6,1.); t=rr.random()*tau; a0=sqrt(1-h*h); dr=r*rr.uniform(.53,.85)
            size=rr.uniform(.105,.210)
            g.ellipsoid(PREFIX+f"圆灌木 {i:02d}",leaf if rr.random()>.57 else deep,
                        x+dr*a0*cos(t),y+dr*a0*sin(t),base+dr*h,size,size*.93,size*.86,7,4)
        g.ellipsoid(PREFIX+f"圆灌木 {i:02d} · 低层",deep,x,y,base,r*.60,r*.59,r*.63,12,8)
    inv=root.matrix_world.inverted()
    for o in g.flush():
        o.parent=root
        o.matrix_parent_inverse=inv
        if "叶" in o.name or "灌木" in o.name or "树干" in o.name:
            for poly in o.data.polygons:
                poly.use_smooth=True
    bpy.context.view_layer.update()
    return c

def check_teach10_planter(scene,layers):
    f=face(layers)
    root=root_of(scene)
    c=bpy.data.collections[COL]
    assert root["楼宇别称"]==ALIAS and c["两实景机位"]==SOURCES
    assert len(c.objects)==16 and all(o.parent==root and o.type=="MESH" and o.data.polygons for o in c.objects)
    ray=bpy.context.evaluated_depsgraph_get()
    down=Vector((0,0,-1))
    for value in ((18.25,4.2),(18.70,5.55),(20.0,5.59),(22.95,4.84),(22.52,5.25)):
        hit,p,_,_,ob,_=scene.ray_cast(ray,f.p(*value,.25),down,distance=.28)
        assert hit and ob.name==PREFIX+"低草面" and abs(p.z-(GROUND+.114))<.002,(tuple(p),ob)
    for value in ((U,1.72),(U,2.8),(16.66,5.2),(25.10,4.5),(21.1,7.2),(21.4,1.55)):
        hit,_,_,_,ob,_=scene.ray_cast(ray,f.p(*value,.65),down,distance=1.0)
        assert hit and not ob.name.startswith(PREFIX),(value,ob)
    return {"editable_meshes":len(c.objects),"native_footprint_clearance_samples":collision_controls(layers,f),
            "terrain_and_entrance_probes":11,"shrubs":2,"tree":1}

if __name__=="__main__":
    import argparse,gzip,json,sys
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path)
    q=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    with gzip.open(Path(__file__).resolve().parent.parent/"conference-east"/"scope-layers.json.gz","rt") as stream:
        layers=json.load(stream)
    if q.out:
        apply_teach10_planter(scene,layers)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(q.out.resolve()),compress=True,relative_remap=False)
    print(check_teach10_planter(scene,layers),flush=True)
