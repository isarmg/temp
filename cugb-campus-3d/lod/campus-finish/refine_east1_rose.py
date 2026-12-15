"""East 1 south-side planting, an explicitly idealized campus landscape detail."""
import math,random
from mathutils import Vector
from build_blender import collection,in_ring
from build_east_gate import Batches,noise_mat

SCOPE="东1楼南侧 · 校方记录的月季（理想化）"
SOURCE="https://www.cugb.edu.cn/xynews/45983.jhtml"
OWNER="w980542745"
VIEW=("东1楼南侧 · 月季花带近景",(63.3,195.6,1.64),(84.8,202.1,.72),32)

def segment(layers):
    row,=[b for b in layers["buildings"] if b["key"]==OWNER]
    assert row["archive_code"]=="B064"
    from refine_teaching_1 import Front
    e=Front(row["polygon"][0][2],row["polygon"][0][1])
    assert e.n.y<-.999 and e.w>54
    # Clear of east end and existing path; photo does not fix the bed ends.
    return e,4.4,47.8,.98,2.85

def verify_bed(layers):
    e,a,b,d0,d1=segment(layers)
    checks=0
    for i in range(87):
        for j in range(5):
            point=e.p(a+(b-a)*i/86,d0+(d1-d0)*j/4,0)
            for row in (*layers["buildings"],*layers["road_surfaces"]):
                p=row["polygon"]
                assert not (in_ring(point.x,point.y,p[0]) and
                            not any(in_ring(point.x,point.y,h) for h in p[1:])),(row["key"],tuple(point))
            checks+=1
    return checks

def apply_east1_rose(scene,parent,layers):
    e,u0,u1,v0,v1=segment(layers)
    verify_bed(layers)
    col=collection(SCOPE,parent)
    col["校方记录"]=SOURCE
    col["误差边界"]="校方2024报道记录东一楼南侧、淼园种植月季；不分摊实际棵数 300，也不把花色、尺寸、走向或2026现状作为测绘。"
    g=Batches(col)
    soil=noise_mat("东1南 · 花带细土","38392d","5d5542",.91,15,216,.008)
    edge=noise_mat("东1南 · 近地石边","74746c","a3a195",.82,17,170,.004)
    stem=noise_mat("东1南 · 月季茎","496842","677e45",.83,13,200,.002)
    leaf=noise_mat("东1南 · 深浅月季小叶","304c30","5d793e",.84,12,200,.002)
    bloom=[noise_mat("东1南 · 模型花色"+str(i),c,d,.66,8,220,.0015) for i,(c,d) in enumerate(
     (("6e3c30","bd7863"),("913e52","db7e8a"),("99493e","e88f80"),("ac685e","edb5a3")))]
    top=.064;bottom=-.027
    e.box(g,"月季 · 接地窄带",soil,(u0+u1)/2,(v0+v1)/2,(top+bottom)/2,u1-u0,v1-v0,top-bottom)
    for d in (v0+.048,v1-.048):
        e.box(g,"月季 · 灰石浅边",edge,(u0+u1)/2,d,(.090+bottom)/2,u1-u0,.093,.090-bottom)
    rng=random.Random(981542745)
    for i in range(61):
        t=u0+.58+(u1-u0-1.16)*i/60
        for j in (0,1):
            if rng.random()<.16:continue
            d=v0+.49+j*.75+rng.uniform(-.19,.19)
            x=t+rng.uniform(-.13,.13)
            h=rng.uniform(.30,.61)
            a=e.p(x,d,top-.002)
            for k in range(3):
                angle=rng.uniform(0,math.tau)
                du,dv=math.cos(angle),math.sin(angle)
                r=rng.uniform(.048,.19)
                b=e.p(x+r*du,d+r*dv,h*(.76+.19*rng.random()))
                g.tube("月季 · 原生枝茎",stem,a,b,.0085,.0030,6)
                for m in range(4):
                    z=.16+m*.065
                    if z>b.z-.06:continue
                    q=a.lerp(b,(z-a.z)/(b.z-a.z))
                    angle+=1.95
                    leaf_r=rng.uniform(.034,.070)
                    for side in (-1,1):
                        g.leaf("月季 · 可编辑复叶",leaf,q.x+side*leaf_r*math.cos(angle),
                               q.y+side*leaf_r*math.sin(angle),q.z+.014,leaf_r,.041,.013)
                if rng.random()<.63:
                    mat=bloom[(j+(i//5+2*k)%4)%4]
                    vs=[b+Vector((0,0,-.012))]
                    for q in range(12):
                        t=q*math.tau/12+angle
                        r=.064 if q%2==0 else .047
                        vs.append(b+Vector((r*math.cos(t),r*math.sin(t),.027)))
                    g.surf("月季 · 可编辑花瓣简形",mat,[tuple(q) for q in vs],[(0,k+1,(k+1)%12+1) for k in range(12)])
    g.flush()
    return col
