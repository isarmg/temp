"""Five independently editable school ore displays; no site-wide landscaping."""
from math import cos,sin,pi,tau
from random import Random
from collections import Counter

import bpy
from mathutils import Vector
from refine_jinshiping_exhibits import mesh, prism, plaque, material, point

COL="金石坪 · 东段五座标本"
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/"
# IDs, title, English plate label, fitted x, rock dimensions, base size, ring
# silhouette (height fraction, cross-section width/depth and x shear).
ROWS=(
 (46,63820765,"矽卡岩型铜铅锌矿石","Skarn Copper Lead Zinc Ore",311.31,(1.49,1.07,.62),(1.72,1.56),
  ((0,.79,.78,-.04),(.24,1,1,.01),(.52,.90,.92,.01),(.73,.80,.83,-.04),(.91,.57,.71,-.15),(1,.27,.34,-.19)),
  ((.07,.075,.072),(.16,.17,.155),(.44,.45,.398))),
 (45,63820764,"矽卡岩型多金属矿石","Skarn Polymetallic Ore",323.94,(1.66,1.19,.91),(1.83,1.68),
  ((0,.58,.67,-.13),(.19,.67,.81,-.05),(.44,.95,.94,.08),(.63,1,1,.05),(.83,.84,.84,-.04),(1,.53,.56,-.16)),
  ((.054,.048,.042),(.163,.140,.105),(.308,.269,.19))),
 (44,63820763,"玢岩型铁矿石","Porphyry Iron Ore",337.71,(1.14,.83,.63),(1.60,1.45),
  ((0,.72,.74,.03),(.27,.98,.91,-.09),(.52,1,1,-.04),(.78,.84,.81,.07),(.92,.67,.64,.11),(1,.40,.40,.17)),
  ((.063,.061,.052),(.166,.148,.104),(.315,.268,.14))),
 (43,63820762,"斑岩型钼铜矿石","Porphyry Molybdenum Copper Ore",351.49,(1.10,1.00,.71),(1.70,1.49),
  ((0,.92,.83,.05),(.20,1,1,.03),(.42,.85,.95,-.01),(.66,.63,.71,-.06),(.87,.46,.54,-.17),(1,.22,.26,-.25)),
  ((.112,.095,.063),(.265,.226,.157),(.445,.403,.276))),
 (42,63820761,"矽卡岩型钼多金属矿石","Skarn Molybdenum Polymetallic Ore",364.12,(1.13,.92,1.98),(1.86,1.60),
  ((0,.64,.69,.04),(.17,.88,.88,.01),(.42,1,1,.05),(.65,.86,.88,.04),(.84,.69,.72,-.04),(.95,.49,.51,-.15),(1,.19,.25,-.24)),
  ((.052,.060,.050),(.148,.161,.142),(.293,.305,.272))),
)

def rock(c,name,k,x,y,start,dims,profile,mat):
    rng=Random(9100+k)
    count=20
    width,depth,height=dims
    vertices=[];faces=[tuple(range(count-1,-1,-1))]
    values=[rng.uniform(.86,1.12) for _ in range(count)]
    orient={42:.23,43:-.18,44:.15,45:-.37,46:.20}[k]
    for j,(level,sx,sy,off) in enumerate(profile):
        for n in range(count):
            a=n*tau/count+.07*j+rng.uniform(-.032,.032)
            u,v=cos(a),sin(a)
            ri=values[n]*rng.uniform(.96,1.044)
            px=width/2*((1 if u>=0 else -1)*abs(u)**.77*ri*sx+off)
            py=depth/2*((1 if v>=0 else -1)*abs(v)**.80*ri*sy)
            z=start+height*(level+(rng.uniform(-.031,.021) if j else 0.))
            vertices.append(point(x+px*cos(orient)-py*sin(orient),y+px*sin(orient)+py*cos(orient),z))
    for j in range(len(profile)-1):
        for n in range(count):
            a=j*count+n;b=j*count+(n+1)%count
            e=a+count;f=b+count
            faces.extend(((a,b,e),(b,f,e)) if (j+n)%2 else ((a,b,f),(a,f,e)))
    u=len(vertices)-count
    apex=sum((Vector(v) for v in vertices[u:]),Vector())/count
    apex.z+=.014
    vertices.append(tuple(apex))
    faces.extend((u+n,u+(n+1)%count,len(vertices)-1) for n in range(count))
    return mesh(c,name,vertices,faces,mat)

def pad_bounds(x,w):return (x-w/2-.21,x+w/2+1.01,113.02,116.02)

def apply_jinshiping_east(scene):
    if bpy.data.collections.get(COL):raise ValueError("duplicate display group")
    prev=bpy.data.collections.get("金石坪 · 图书馆南侧标本序列")
    if prev is None:raise ValueError("existing displays must be built first")
    c=bpy.data.collections.new(COL)
    scene.collection.children.link(c)
    c["依据"]=SOURCE
    c["坐标精度"]="逐站与九座旧展位对位，非测绘；只动五个台位。"
    grey=bpy.data.materials.get("金石坪 · 浅灰窄砖与条石") or material("东段灰铺",((.25,.25,.21),(.37,.36,.32),(.50,.49,.44)))
    red=bpy.data.materials.get("金石坪 · 中国红花岗岩") or material("东段红石",((.17,.04,.02),(.28,.08,.04),(.40,.13,.07)))
    board=bpy.data.materials["金石坪标本 · 淡灰说明板"]
    dull=bpy.data.materials["金石坪标本 · 斜牌字及拉丝基材"]
    for k,im,title,en,x,dims,(w,depth),profile,palette in ROWS:
        prefix=f"东段展位 {k:03d}"
        m=material(prefix+" · 原矿岩面",palette,5.+k%3,.86,.017,("Z",1.43,.51,.32) if k in (42,46) else None)
        a,b,y0,y1=pad_bounds(x,w)
        prism(c,prefix+" · 灰铺接地",a,b,y0,y1,-.057,.055,grey,.009)
        prism(c,prefix+" · 红花岗岩座",x-w/2,x+w/2,114.39-depth/2,114.39+depth/2,.051,.31,red,.025)
        o=rock(c,prefix+" · 标本",k,x,114.39,.302,dims,profile,m)
        o["中文名"]=title;o["原生全景素材"]=str(im);o["场景号"]=6664918-k
        o["说明"]="据校方全景形态拟合，不是标本测量。"
        before=set(c.objects)
        plaque(c,prefix,x+w/2+.57,115.07,board,dull,en)
        for o in set(c.objects)-before:
            if o.type in {"MESH","FONT"}:
                o.location.z+=.036
    return len(ROWS)

def check_jinshiping_east(scene):
    coll=bpy.data.collections[COL]
    assert len(coll.objects)==30
    dg=bpy.context.evaluated_depsgraph_get()
    ground=terrain=profile=0
    for k,im,title,en,x,dims,(w,depth),_p,_m in ROWS:
        prefix=f"东段展位 {k:03d}"
        rock_o=coll.objects[prefix+" · 标本"]
        edge=Counter(tuple(sorted(e)) for f in rock_o.data.polygons for e in f.edge_keys)
        assert len(edge) and set(edge.values())=={2}
        assert rock_o["中文名"]==title and rock_o["原生全景素材"]==str(im)
        h=max(v.co.z for v in rock_o.data.vertices)
        assert abs(h-(.302+dims[2]))<.085
        profile+=1
        a,b,y0,y1=pad_bounds(x,w)
        for u,v in [(a+.11,y0+.11),(b-.11,y0+.11),(a+.11,y1-.11),(b-.11,y1-.11)]:
            p=Vector(point(u,v,.11))
            ok,hit,_,_,o,_=scene.ray_cast(dg,p,Vector((0,0,-1)),distance=.10)
            assert ok and o.name==prefix+" · 灰铺接地",(prefix,getattr(o,"name",None))
            ground+=1
            ok,hit,_,_,o,_=scene.ray_cast(dg,Vector(point(u,v,-.058)),Vector((0,0,1)),distance=.07)
            # Upward ray first sees the pad bottom. Terrain is checked in the
            # increment preflight before the pad is installed.
            assert ok and o.name==prefix+" · 灰铺接地"
        for u,y in [(a-.23,y1+.25),(b+.22,y1+.25),(x,y0-.30)]:
            ok,_,_,_,o,_=scene.ray_cast(dg,Vector(point(u,y,.18)),Vector((0,0,-1)),distance=.27)
            assert not ok or not o.name.startswith("东段展位"),(prefix,"保留外侧通路")
            terrain+=1
        texts=[o for o in coll.objects if o.type=="FONT" and o.name.startswith(prefix)]
        assert len(texts)==1 and texts[0].data.body==en
    return {"exhibits":profile,"ground_probes":ground,"no_expansion_probes":terrain,"objects":len(coll.objects)}
