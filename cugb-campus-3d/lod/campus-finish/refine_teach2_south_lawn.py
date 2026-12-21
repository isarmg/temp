"""B009: photographed east lawn and four young cherries; leave access paths unchanged."""
from math import cos,pi,sin
from random import Random

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

from refine_dongxu_understory import Geometry, UP, tree_twig, unit
from refine_jinshiping_exhibits import material, mesh

COL="教2楼南院 · 东草带与四株幼樱"
PHOTO="校方全景 014/63820733/b 与 015/63820734/f,r；校新闻 43760"
GRASS_Z=.097
CURB_Z=.126
BOTTOM=-.038
# Shape in the current local floor coordinates, estimated from two cube stations.
# A shorter northwestern return stays off the stair-side ramp approach.
EDGE=((410.7,182.6),(412.65,181.48),(429.55,181.03),(431.11,181.68),
      (430.45,186.44),(416.0,186.0),(414.6,184.89),(410.7,184.52))
TREES=((412.85,183.44,2.80,.88,8),(417.30,183.48,3.04,.96,12),
       (421.83,183.13,2.70,.86,18),(426.66,183.08,2.94,.94,28))
# Both access strips remain outside the patch. Coordinates are acceptance probes.
EXCLUDE=((409.84,183.56),(409.15,185.12),(410.17,186.04),(412.1,185.65),
         (414.5,186.35),(415.9,186.66),(424,180.63),(419,180.68),
         (413.1,180.92),(431.5,182.48),(432.15,183.81),(432.15,186.2))

def slab(c,name,points,z,mat,base=BOTTOM):
    n=len(points)
    ring=[Vector((x,y,z)) for x,y in points]
    tris=tessellate_polygon([ring])
    tops=[tuple(n+(v if isinstance(v,int) else ring.index(v)) for v in f) for f in tris]
    # Make each solid correctly oriented, so it shades as field geometry.
    quads=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    verts=[(x,y,h) for h in (base,z) for x,y in points]
    return mesh(c,"教2东草带 · "+name,verts,tops+[tuple(q-n for q in reversed(t)) for t in tops]+quads,mat)

def kerb_points(p,q,width=.145):
    a,b=Vector(p),Vector(q);t=(b-a).normalized()
    n=Vector((-t.y,t.x))*width
    return tuple(tuple(v) for v in (a,b,b+n,a+n))

def four_branches(col,k,x,y,h,r,seed,wood_mats,foliage):
    root=bpy.data.objects.new(f"{COL} · 幼樱 {k}",None)
    col.objects.link(root)
    root.location=(x,y,GRASS_Z)
    root.empty_display_size=.17
    root["资料"]=PHOTO
    root["场景尺寸"]="树冠、沿墙位置是实景比例估计"
    wood,leaf=Geometry(),Geometry()
    rng=Random(seed)
    angle=rng.uniform(-pi,pi)
    axis=unit(angle)
    main=[-UP*.012,axis*.025+UP*h*.26,axis*.055+UP*h*.46,axis*.13+UP*h*.64,
          axis*.25+UP*h*.89]
    wood.tube(main,(.052,.039,.028,.020,.0055),8,0,rng)
    # A narrow common stem with five to seven rising shoots rather than mature round crowns.
    for j in range(5+k%3):
        a=angle+j*2.399963+rng.uniform(-.2,.2)
        v=unit(a)
        p=main[1].lerp(main[2],rng.uniform(.42,1.))
        tip=v*r*rng.uniform(.40,.79)+UP*h*rng.uniform(.78,.99)
        elbow=p.lerp(tip,.5)-v*r*.11
        wood.tube((p,elbow,elbow.lerp(tip,.63),tip),(.026,.018,.011,.0029),7,0,rng)
        for i in range(8+j%3):
            t=.25+i*.72/(7+j%3)
            s=elbow.lerp(tip,t) if t>.35 else p.lerp(elbow,t/.35)
            q=a+2.4*i+rng.uniform(-.26,.26)
            d=unit(q,rng.uniform(.16,.66))
            u=min(.30,.20+.19*(1.-t))
            end=s+d*u
            wood.tube((s,s.lerp(end,.52)+UP*.035,end),(.0093,.0058,.0026),5,1,rng)
            for l in range(4):
                base=s.lerp(end,.43+l*.18)
                dr=unit(q+(l-1.5)*.68,rng.uniform(.15,.92))
                tree_twig(base,dr,rng.uniform(.145,.255),len(foliage),rng,wood,leaf,
                          lambda p:p.z<=h+.23 and abs(p.x)<r*1.35 and abs(p.y)<r*1.35)
    wood.create(wood_mats,f"教2东草带 · 幼樱 {k} 主枝",col,root,True)["part"]="wood"
    leaf.create(foliage,f"教2东草带 · 幼樱 {k} 绿叶",col,root)["part"]="leaf"

def downward(scene,dg,x,y,hi=.36):
    q,p,_,_,o,_=scene.ray_cast(dg,Vector((x,y,hi)),Vector((0,0,-1)),distance=hi+.19)
    return (o,p.z) if q else (None,None)

def preflight(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    pts=[(x,y) for x,y,*_ in TREES]+list(EDGE)+[(415,182.45),(420,185),(427.8,182.05)]
    for x,y in pts:
        o,z=downward(scene,dg,x,y)
        assert o and o.name=="OSM 校园地表" and abs(z+.02)<.005,(x,y,getattr(o,"name",None),z)
    return len(pts)

def apply_teach2_south_lawn(scene):
    assert bpy.data.collections.get(COL) is None
    ground=preflight(scene)
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=PHOTO
    c["范围"]="只重现南院东侧可配准草带、四株幼树；入门台阶、道路和坡道通路保留。"
    c["旧地表探针数"]=ground
    grass=material(COL+" · 夏季草层",((.048,.089,.026),(.088,.159,.045),(.165,.245,.075)),7.8,.89,.016)
    stone=material(COL+" · 浅灰坡边石",((.32,.31,.27),(.46,.45,.408),(.58,.555,.50)),21,.81,.006)
    soil=material(COL+" · 树根褐土",((.12,.092,.055),(.23,.179,.10),(.30,.24,.15)),19,.93,.009)
    wood=[material(COL+" · 木色",((.125,.096,.060),(.20,.155,.100),(.289,.238,.162)),17,.86,.006),
          material(COL+" · 细枝",((.1,.086,.052),(.18,.14,.082),(.27,.21,.138)),17,.86,.005)]
    leaf=[material(COL+f" · 绿叶 {i}",(t,t,t),19,.71,.001)
          for i,t in enumerate(((.057,.11,.023),(.105,.174,.037),(.123,.208,.051),(.171,.274,.061),(.239,.333,.094)))]
    slab(c,"东侧草地",EDGE,GRASS_Z,grass)
    # The photographs show curb only on the paved-facing side and east nose.
    for i in range(4):
        slab(c,f"低石边 {i+1}",kerb_points(EDGE[i],EDGE[i+1]),CURB_Z,stone)
    for k,(x,y,h,r,j) in enumerate(TREES,1):
        soil_poly=[(x+.37*cos(t*pi/10),y+.32*sin(t*pi/10)) for t in range(20)]
        slab(c,f"幼樱 {k} 的土边",soil_poly,GRASS_Z+.006,soil,GRASS_Z-.006)
        four_branches(c,k,x,y,h,r,j,wood,leaf)
    return c

def check_teach2_south_lawn(scene):
    c=bpy.data.collections[COL]
    assert c["依据"]==PHOTO and c["旧地表探针数"]==15 and len(c.objects)==21
    assert len([o for o in c.objects if o.type=="EMPTY"])==4
    d=bpy.context.evaluated_depsgraph_get()
    for k,(x,y,h,r,_) in enumerate(TREES,1):
        root=c.objects[COL+f" · 幼樱 {k}"]
        assert (root.location-Vector((x,y,GRASS_Z))).length<1e-4
        assert set(o.type for o in root.children)=={"MESH"} and len(root.children)==2
        limbs,greens=(next(o for o in root.children if o.get("part")==label) for label in ("wood","leaf"))
        assert min(v.co.z for v in limbs.data.vertices)<-.01 and len(greens.data.polygons)>1100
        assert 2.25<max(v.co.z for v in greens.data.vertices)<3.4
        o,z=downward(scene,d,x+.27,y)
        assert o.name==f"教2东草带 · 幼樱 {k} 的土边" and abs(z-GRASS_Z-.006)<1e-4,(o.name,z)
    for x,y in EXCLUDE:
        o,z=downward(scene,d,x,y)
        assert not o or o.name not in c.objects,(x,y,getattr(o,"name",None),z)
    for i in range(4):
        a,b=Vector(EDGE[i]),Vector(EDGE[i+1])
        u=(a+b)/2; w=(b-a).normalized()
        target=u+Vector((-w.y,w.x))*.067
        o,z=downward(scene,d,*target)
        assert o.name==f"教2东草带 · 低石边 {i+1}" and abs(z-CURB_Z)<1e-4
    return {"roots":4,"kept_access_probes":len(EXCLUDE),"curb_segments":4,"objects":len(c.objects)}
