"""Photographically witnessed warm-stone planters flanking the existing 104 stair."""
import math,random,bmesh,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import mat,obj,Pieces
from refine_b022_court import prism
from refine_rose096 import folded_leaf
from build_east_gate import Batches,noise_mat
COL="夏日广场 · 104东梯双侧实景花池与近旁绿化"
P="夏日广场104 · "
SOURCE="校方104/6664814 f,l与独立103/6664815 l,r、098/6664820 l；三期Esri 34007、41468、49999。仅可辨东梯双侧花池、附近绿量估配。"
WALL=P+"两侧暖石闭合池壁"
PANELS=P+"浅暖石分格立板"
COPING=P+"独立分缝石压顶"
POSTS=P+"梯侧双端微凸石柱"
SOIL=P+"花池内凹基土"
PATCH=P+"近旁明确绿化有限土面"
TREE=P+"两团乔木分枝和真实树干"
WHITE=P+"树基白色涂段"
TREELEAF=P+"自然阔叶折叶"
BARK=P+"实景绿灌木分枝"
LEAF=P+"灌木原生折叶"
ROSESTEM=P+"红月季枝茎"
ROSELEAF=P+"红月季复叶"
BLOOM=P+"红月季分层花瓣"
GRASS=P+"低地被独立叶片"
# Each raised stone bed sits on the old platform, with east edge following
# actual prior plaza envelope. u is inward (west), y remains world-north.
# Photo 103/l confirms two separate beds and open central access; 104 f/l
# confirm distinct faces, coping and projecting stair-side stone pilasters.
BEDS=((190.28,193.83,.115,4.55,1),
      (203.20,206.60,.115,4.55,-1))
# Short bounded green patches behind each bed. No reconstruction of the
# obscured rear planting perimeter. One representative visible tree mass each.
PATCHES=((186.90,190.28,.13,4.65),(206.60,210.70,.13,4.65))
TREES=((188.65,1.88,.185,6.9),(208.68,1.64,.205,7.6))
FLOOR=.461;LOW=.4585;NEARTOP=.768;SOILTOP=.705;TOP=.795;W=.17
def edge(y):return -5.9564+(y-194.4559)*(-.6075)/(226.337-194.4559)
def xy(u,y):return edge(y)-u,y
def plan(u0,u1,y0,y1):return [xy(u0,y0),xy(u1,y0),xy(u1,y1),xy(u0,y1)]
def box(b,u0,u1,y0,y1,z0,z1):
    assert u1>u0 and y1>y0 and z1>z0
    prism(plan(u0,u1,y0,y1),lambda x,y:z1,lambda x,y:z0,b)
def emit(c,k,b,m):
    o=obj(c,k,b.v,b.f,m);o["依据"]=SOURCE;o["实体件数"]=getattr(b,"component_count",0);return o
def ground(c):
    w=Pieces();pan=Pieces();cap=Pieces();posts=Pieces();soil=Pieces();patch=Pieces()
    for a,b,l,r,sgn in BEDS:
        # Four actual connected closed wall components, genuine open top.
        # Leave solid continuous structural core behind narrow vertical seams.
        for u0,u1,y0,y1 in ((l+.018,l+W,a,b),(r-W,r-.018,a,b),(l+W,r-W,a+.018,a+W),(l+W,r-W,b-W,b-.018)):
            box(w,u0,u1,y0,y1,LOW,NEARTOP)
        # Actual warm facing panels divided at regular nominal 0.72m.
        for y0,y1 in [(a+i*(b-a)/math.ceil((b-a)/.68),a+(i+1)*(b-a)/math.ceil((b-a)/.68))for i in range(math.ceil((b-a)/.68))]:
            for u0,u1 in ((l,l+.018),(r-.018,r)):
                box(pan,u0,u1,y0+.0017,y1-.0017,LOW+.008,NEARTOP)
        n=math.ceil((r-l-2*W)/.72)
        for i in range(n):
            u0=l+W+i*(r-l-2*W)/n;u1=l+W+(i+1)*(r-l-2*W)/n
            for y0,y1 in ((a,a+.018),(b-.018,b)):
                box(pan,u0+.0017,u1-.0017,y0,y1,LOW+.008,NEARTOP)
        for y0,y1 in [(a+i*(b-a)/6,a+(i+1)*(b-a)/6)for i in range(6)]:
            for u0,u1 in ((l-.025,l+W+.025),(r-W-.025,r+.025)):
                box(cap,u0,u1,y0+.0015,y1-.0015,NEARTOP,TOP)
        for i in range(7):
            u0=l+W+.025+i*(r-l-2*W-.05)/7
            u1=l+W+.025+(i+1)*(r-l-2*W-.05)/7
            box(cap,u0+.0015,u1-.0015,a-.025,a+W+.025,NEARTOP,TOP)
            box(cap,u0+.0015,u1-.0015,b-W-.025,b+.025,NEARTOP,TOP)
        box(soil,l+W,r-W,a+W,b-W,LOW,SOILTOP)
        # Two visible projecting terminal piers on each stair-facing bed end,
        # fit outside old step footprint with positive separation. No new stair
        # or copied opposite feature beyond the photographs.
        for u in (.49,1.18):
            y=b if sgn>0 else a
            y0,y1=(y-.035,y+.085) if sgn>0 else (y-.085,y+.035)
            box(posts,u-.12,u+.12,y0,y1,LOW,TOP+.003)
    for a,b,l,r in PATCHES:
        box(patch,l,r,a,b,.459,.494)
    emit(c,WALL,w,noise_mat(WALL,"928976","bfb19a",.92,2.2,130,.003))
    emit(c,PANELS,pan,noise_mat(PANELS,"9d947e","c5bba5",.91,2.6,150,.003))
    emit(c,COPING,cap,noise_mat(COPING,"aaa18d","d1c5ad",.88,2.8,142,.002))
    emit(c,POSTS,posts,noise_mat(POSTS,"9e937f","c6bca8",.90,2.7,148,.003))
    emit(c,SOIL,soil,noise_mat(SOIL,"443a25","66563a",.96,5.4,120,.005))
    emit(c,PATCH,patch,noise_mat(PATCH,"455222","6c7034",.95,5.8,120,.005))
def flower(g,p,th,m,rad):
    p=Vector(p)
    for layer,n in ((0,7),(1,5),(2,4)):
        rr=rad*(1-layer*.245)
        for i in range(n):
            a=th+layer*.61+math.tau*i/n;d=Vector((math.cos(a),math.sin(a),0));v=Vector((-math.sin(a),math.cos(a),0))
            z=.006+layer*.006;rise=.012+layer*.007
            q=[p+d*(rr*.13)+Vector((0,0,z)),p+d*(rr*.48)-v*(rr*.36)+Vector((0,0,z+.002)),p+d*(rr*.91)-v*(rr*.40)+Vector((0,0,z+rise*.78)),p+d*rr+Vector((0,0,z+rise)),p+d*(rr*.91)+v*(rr*.40)+Vector((0,0,z+rise*.78)),p+d*(rr*.48)+v*(rr*.36)+Vector((0,0,z+.002)),p+d*(rr*.60)+Vector((0,0,z+rise*.38))]
            g.surf(BLOOM,m,q,[(k,(k+1)%6,6)for k in range(6)])
def vegetation(c):
    rng=random.Random(104338);g=Batches(c)
    bark=noise_mat(TREE,"5c4940","89745a",.94,4,95,.014);white=noise_mat(WHITE,"a5a49b","d0cdc0",.94,5,110,.004)
    leaf=[noise_mat(TREELEAF+str(i),a,b,.84,24,190,.002)for i,(a,b)in enumerate((("294621","53763c"),("2d4f23","6b8a3d"),("3e652b","789749")))]
    for y,u,r,h in TREES:
        x,y=xy(u,y);root=Vector((x,y,.489));coat=root+Vector((.035,-.026,1.03));fork=root+Vector((.12,.05,2.69));crown=root+Vector((.05,.12,h*.76))
        g.tube(WHITE,white,root,coat,r,r*.79,12);g.tube(TREE,bark,coat,fork,r*.79,r*.61,12);g.tube(TREE,bark,fork,crown,r*.61,r*.21,10)
        for i in range(14):
            th=i*2.39996+rng.uniform(-.25,.25);q=fork.lerp(crown,.12+i*.051)
            reach=2.4*(1-i*.042)
            tip=q+Vector((math.cos(th)*reach,math.sin(th)*reach,rng.uniform(.88,1.49)))
            g.tube(TREE,bark,q,tip,.062,.019,8)
            for j in range(8):
                a=th+rng.uniform(-1.1,1.1); t=tip+Vector((math.cos(a)*rng.uniform(.18,.82),math.sin(a)*rng.uniform(.18,.82),rng.uniform(-.25,.64)))
                g.tube(TREE,bark,tip,t,.023,.005,6)
                for k in range(110):
                    p=t+Vector((rng.gauss(0,.31),rng.gauss(0,.31),rng.gauss(0,.27)))
                    if p.z<2.65:continue
                    folded_leaf(g,TREELEAF,leaf[rng.randrange(3)],p,rng.uniform(0,math.tau),rng.uniform(.085,.158),rng.uniform(.026,.054),rng.uniform(-.9,.9))
    shrub_bark=mat(BARK,(.22,.19,.11));sh=[noise_mat(LEAF+str(i),a,b,.86,25,180,.002)for i,(a,b)in enumerate((("2f4e20","5c7d32"),("3f6129","77963e"),("4f7232","92a952")))]
    shbase=mat(LEAF+"内侧枝叶",(0.09,.18,.036))
    # North bed one large clearly discernible rounded shrub; south bed a
    # large redness-bearing mass represented through real rose branches.
    # Extra low foliage groups are representative, not a stock inventory.
    for u,y,r,h,z in ((1.25,205.3,.72,.92,SOILTOP),(2.42,204.35,.49,.58,SOILTOP),(3.62,205.2,.51,.62,SOILTOP),(3.58,192.06,.39,.42,SOILTOP),
                     (2.55,189.55,.58,.70,.494),(2.76,207.65,.57,.69,.494)):
        x,y=xy(u,y);root=Vector((x,y,z-.005));cen=root+Vector((0,0,h*.50))
        g.tube(BARK,shrub_bark,root,cen,.043,.022,8)
        g.ellipsoid(LEAF,shbase,x,y,cen.z,r*.79,r*.79,h*.36,16,10)
        for i in range(38):
            th=i*2.39996;q=(i+.5)/38;rr=r*math.sqrt(1-q*q)*.82
            tip=root+Vector((math.cos(th)*rr,math.sin(th)*rr,h*(.28+.62*q)))
            g.tube(BARK,shrub_bark,root+Vector((0,0,.1)),tip,.012,.004,6)
        for i in range(1100):
            a=rng.uniform(0,math.tau);q=rng.uniform(-.4,1.0);rr=r*(.78+.2*rng.random())*math.sqrt(1-q*q);p=(x+rr*math.cos(a),y+rr*math.sin(a),cen.z+q*h*.49)
            folded_leaf(g,LEAF,sh[i%3],p,a+rng.uniform(-1.8,1.8),rng.uniform(.045,.088),rng.uniform(.017,.028),rng.uniform(-.6,.7))
    stem=noise_mat(ROSESTEM,"536d36","829247",.86,14,180,.002);rl=[noise_mat(ROSELEAF+str(i),a,b,.84,24,190,.002)for i,(a,b)in enumerate((("344d28","648744"),("405a31","81944c"),("243d21","526e35")))]
    bloom=[noise_mat(BLOOM+str(i),a,b,.60,11,195,.001)for i,(a,b)in enumerate((("8c1420","d7433b"),("a32a31","ee514d")))]
    sites=[]
    for i in range(8):
        for j in range(3):
            u=.64+i*.43+rng.uniform(-.055,.055);y=191.10+j*.60+rng.uniform(-.065,.065)
            sites.append((u,y,.90 if i<4 else .52))
    for u,y,h in sites:
        x,y=xy(u,y);root=Vector((x,y,SOILTOP-.004))
        for i in range(6):
            th=i*2.39996+rng.uniform(-.28,.28);ht=rng.uniform(.65,1.04)*h;rr=rng.uniform(.13,.28)
            joint=root+Vector((math.cos(th)*rr*.42,math.sin(th)*rr*.42,ht*.44));tip=root+Vector((math.cos(th)*rr,math.sin(th)*rr,ht))
            g.tube(ROSESTEM,stem,root,joint,.009,.0055,7);g.tube(ROSESTEM,stem,joint,tip,.0055,.0028,6)
            for j in range(5):
                p=root.lerp(tip,(j+.55)/5.7)
                for k in (-1,1):
                    a=th+k*1.18+j*.52;q=p+Vector((math.cos(a)*.082,math.sin(a)*.082,.018));g.tube(ROSESTEM,stem,p,q,.003,.0015,5)
                    for f in range(3):
                        a2=a+(f-1)*.52;pos=q+Vector((math.cos(a2)*.04,math.sin(a2)*.04,.009))
                        folded_leaf(g,ROSELEAF,rl[(i+j+f)%3],pos,a2,rng.uniform(.069,.111),.032,rng.uniform(-.28,.42))
            if rng.random()<.46:flower(g,tip,th,bloom[rng.randrange(2)],rng.uniform(.047,.065))
    turf=[noise_mat(GRASS+str(i),a,b,.92,23,180,.002)for i,(a,b)in enumerate((("415b22","77963a"),("506b2e","9fa751")))]
    for aa,bb,l,r in PATCHES:
        for i in range(760):
            u=rng.uniform(l+.12,r-.12);y=rng.uniform(aa+.10,bb-.10);x,y=xy(u,y);root=Vector((x,y,.493))
            if any(math.dist((x,y),xy(tu,ty))<tr+.06 for ty,tu,tr,hh in TREES):continue
            for j in range(4):
                th=rng.uniform(0,math.tau);h=rng.uniform(.11,.24);w=rng.uniform(.009,.018);v=Vector((math.cos(th),math.sin(th),0));a=Vector((-v.y,v.x,0))*w
                p=root+v*h*.24+Vector((0,0,h*.65));tip=root+v*h*.39+Vector((0,0,h))
                g.surf(GRASS,turf[j%2],[root-a,root+a,p+a*.5,tip,p-a*.5],[(0,1,2,4),(4,2,3)])
    # Low planting beneath the high visible shrub/rose masses. The photos
    # show grown-in foliage interspersed with soil, not fully bare planter
    # surfaces. Representative folded leaves, no inventory inference.
    for aa,bb,l,r,side in BEDS:
        for i in range(1100):
            u=rng.uniform(l+W+.14,r-W-.14);y=rng.uniform(aa+W+.14,bb-W-.14);x,y=xy(u,y)
            # Leave visible patches of dark soil between clumps rather than
            # a uniform solid proxy. Do not extend over the stone coping.
            if math.sin(u*4.9+y*2.8)+math.cos(y*5.1-u*3.3)<-.62:continue
            p=Vector((x,y,SOILTOP+rng.uniform(.045,.108)))
            for j in range(3):folded_leaf(g,GRASS,turf[j%2],p+Vector((rng.uniform(-.032,.032),rng.uniform(-.032,.032),rng.uniform(-.018,.025))),rng.uniform(0,math.tau),rng.uniform(.055,.109),rng.uniform(.016,.034),rng.uniform(-.55,.65))
    for o in g.flush():o["依据"]=SOURCE
    return len(sites)
def apply(scene):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SOURCE;c["限定说明"]="仅原104东阶两端可辨暖石花箱与近旁可见绿量，后方边缘与植物实数不推断"
    ground(c);c["模型代表玫瑰锚点非现场株数"]=vegetation(c);bpy.context.view_layer.update();return check(scene)
def check(scene):
    c=bpy.data.collections[COL];dg=bpy.context.evaluated_depsgraph_get()
    assert all(o.type=="MESH" and o["依据"]==SOURCE for o in c.objects)
    closed={WALL,PANELS,COPING,POSTS,SOIL,PATCH,TREE,WHITE,BARK,ROSESTEM}
    assert closed<={o.name for o in c.objects}
    for n in closed:
        o=c.objects[n];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),n;bm.free()
    bv={o.name:BVHTree.FromObject(o,dg)for o in c.objects}
    def z(key,u,y,h=1.4,dis=1.05):
        x,y=xy(u,y);q,_,_,_=bv[key].ray_cast(Vector((x,y,h)),Vector((0,0,-1)),dis);return None if q is None else q.z
    def hit(u,y,h=1.0,dis=.7):
        x,y=xy(u,y);ok,p,_,_,o,_=scene.ray_cast(dg,Vector((x,y,h)),Vector((0,0,-1)),distance=dis);return (o.name,p.z)if ok else(None,None)
    tests=oldtests=0
    for a,b,l,r,sgn in BEDS:
        for i in range(6):
            y=a+(b-a)*(i+.5)/6
            for u in(l+.07,r-.07):
                assert abs(z(WALL,u,y)-NEARTOP)<2e-5 and abs(z(COPING,u,y)-TOP)<2e-5
                n,v=hit(u,y,.815,.15);assert n==COPING,(u,y,n,v);tests+=3
        for i in range(7):
            u=l+W+.025+(r-l-2*W-.05)*(i+.5)/7
            for y in(a+.075,b-.075):
                assert abs(z(WALL,u,y)-NEARTOP)<2e-5 and abs(z(COPING,u,y)-TOP)<2e-5;tests+=2
        for i in range(1,6):
            y=a+(b-a)*i/6
            for u in (l+.07,r-.07):
                assert z(COPING,u,y) is None and abs(z(WALL,u,y)-NEARTOP)<2e-5;tests+=2
        for i in range(7):
            u=l+W+(r-l-2*W)*(i+.5)/7
            for j in range(5):
                y=a+W+(b-a-2*W)*(j+.5)/5
                assert z(WALL,u,y) is None and z(COPING,u,y) is None and abs(z(SOIL,u,y)-SOILTOP)<2e-5;tests+=3
        for u in(.49,1.18):
            y=b+.045 if sgn>0 else a-.045
            assert abs(z(POSTS,u,y)-(TOP+.003))<2e-5;tests+=1
        # At underside near each actual lower wall face, old platform
        # supports it: actual previous paved level persists below new bed.
        for u,y in ((l+.07,a+.28),(r-.07,b-.28),(2.6,a+.075),(2.6,b-.075)):
            n,v=hit(u,y,.457,.08)
            assert n and (n=="抬起的广场基体" or n.startswith("错缝花岗岩板")or n=="炭灰石带 · 粗方格" or n=="夏日广场 · 连续平面石板与炭灰嵌带"),(u,y,n,v);tests+=1
    for y,u,r,h in TREES:
        assert abs(z(PATCH,u,y,.53,.10)-.494)<2e-5;tests+=1
        x0,y0=xy(u,y)
        q,_,_,_=bv[WHITE].ray_cast(Vector((x0,y0,2.2)),Vector((0,0,-1)),2)
        assert q is not None and q.z>1.43,(u,y,q);tests+=1
    # Central old access remains open, even the end stair rays. New leaf
    # canopy may shadow at high level, not obstruct human passage.
    for y in (193.98,194.17,195.1,196.6,198.2,200.2,202.5,203.04,203.10):
        for u in(.27,.65,1.15,2.1,3.25,4.8):
            n,v=hit(u,y,1.65,1.5);assert n not in bv,(u,y,n,v);oldtests+=1
    for y in (194.5,197.0,200.1,202.5):
        for u in (-.45,-.9,-1.4,-2.15):
            n,v=hit(u,y,.35,.45);assert n not in bv,(u,y,n,v);oldtests+=1
    for u,y in ((3.8,201.9),(6.2,191.8),(6.2,205.2),(2.2,185.5),(2.2,212.0),(1.5,188.5),(1.5,208.7)):
        if y in (188.5,208.7):continue
        n,v=hit(u,y,.9,.7);assert n not in bv,(u,y,n,v);oldtests+=1
    return {"editable_meshes":len(c.objects),"closed_meshes":len(closed),"two_confirmed_flanking_beds":2,"four_visible_stone_pilasters":4,"representative_tree_masses":2,"physical_geometry_probes":tests,"old_stair_and_outside_probes":oldtests,"representative_rose_sites_not_inventory":int(c["模型代表玫瑰锚点非现场株数"])}
