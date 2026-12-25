"""096/097 witnessed curved rose bank, three visible stone boxes and short link."""
import math,random,bmesh,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches,noise_mat
from leiyuan_north_walk import mat,obj,Pieces,polygon_solid
from refine_b022_court import prism,rectclip
COL="学14东北 · 096转角实景花床及短接道"
P="096转角 · "
SOURCE="校方096/6664822 b,r,l,f；独立097/6664821 f；Esri Wayback 34007、41468、49999。照片方位交会与航影估配，未实测。"
# Six distinct projected anchors and conservative visible return, not a complete
# inferred island. Front is the photographed curve; back only bounded soil.
ARC=((40.18,226.68),(40.22,228.23),(40.55,229.67),(41.27,230.57),
     (42.58,231.25),(44.05,231.60),(45.74,231.43),(47.33,230.96),(48.95,230.16))
BACK=((49.15,228.62),(49.04,226.35),(44.0,225.84))
# The nearest box west edge was cross-checked across b/r; next two front
# faces clearly separate in r and the distant group is independently in 097/f.
BOXES=((39.43,40.78,240.02,241.17),(41.59,42.94,241.04,242.21),(43.51,44.86,243.08,244.25))
LINKS=((40.91,41.53,241.27,242.13),(42.99,43.44,242.29,243.00))
CURB=P+"弧形低灰石缘"
SOIL=P+"花岛局部种植基土"
BOXW=P+"三个灰石花箱实壁"
BOXCAP=P+"花箱独立浅色压顶"
BOXSOIL=P+"花箱内凹种植土"
GRASS=P+"花箱旁窄草基"
STEPS=P+"两段独立短石踏面"
LINK=P+"灰板短接道基层"
VERGE=P+"短道东侧有证据窄草带"
TILES=tuple(P+"实石短接板 · "+v for v in ("浅灰","中灰","暖灰"))
STEM=P+"月季可编辑枝茎"
LEAVES=P+"真实折叶复叶"
BLOOM=P+"分层曲面花瓣"
SHRUB=P+"圆绿灌木叶冠"
SHRUBBARK=P+"圆冠枝干"
def arc_smooth(points,n=3):
    q=list(points)
    for _ in range(n):
        r=[q[0]]
        for a,b in zip(q,q[1:]):
            r.extend((tuple(.75*x+.25*y for x,y in zip(a,b)),tuple(.25*x+.75*y for x,y in zip(a,b))))
        r.append(q[-1]);q=r
    return q
FRONT=arc_smooth(ARC);POLY=tuple(FRONT)+BACK
LENS=[0.]
for a,b in zip(FRONT,FRONT[1:]):LENS.append(LENS[-1]+math.dist(a,b))
NEDGE=math.ceil(LENS[-1]/.43);STEP=LENS[-1]/NEDGE
def along(s):
    s=max(0,min(LENS[-1],s))
    i=next((i for i,(a,b) in enumerate(zip(LENS,LENS[1:])) if a<=s<=b),len(FRONT)-2)
    t=(s-LENS[i])/(LENS[i+1]-LENS[i]);a,b=FRONT[i:i+2]
    return Vector(a).lerp(Vector(b),t)
def norm_at(s):
    t=along(s+.03)-along(s-.03)
    return Vector((-t.y,t.x)).normalized()
def curb_piece(batch,s0,s1):
    ss=[s0,*[q for q in LENS if s0<q<s1],s1];v=[];f=[]
    # Individual mitered curved blocks, closed shell and real ~6mm joint.
    for s in ss:
        pt=along(s);n=norm_at(s)
        for u,z in ((-.055,-.025),(.055,-.025),(.055,.168),(-.055,.168)):v.append((*(pt+n*u),z))
    for k in range(len(ss)-1):
        for j in range(4):f.append((k*4+j,k*4+(j+1)%4,(k+1)*4+(j+1)%4,(k+1)*4+j))
    f.extend(((3,2,1,0),tuple(range(len(v)-4,len(v)))));batch.add(v,f)
def box(batch,x0,x1,y0,y1,z0,z1):
    assert x1>x0 and y1>y0
    prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],lambda x,y:z1,lambda x,y:z0,batch)
def ringrect(batch,x0,x1,y0,y1,th,z0,z1):
    for r in ((x0,x0+th,y0,y1),(x1-th,x1,y0,y1),(x0+th,x1-th,y0,y0+th),(x0+th,x1-th,y1-th,y1)):box(batch,*r,z0,z1)
def emit(c,name,p,m):
    assert p.v and p.f
    o=obj(c,name,p.v,p.f,m)
    o["依据"]=SOURCE;return o
def within(x,y,p=POLY):
    hit=False
    for a,b in zip(p,p[1:]+p[:1]):
        if (a[1]>y)!=(b[1]>y) and a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1])>x:hit=not hit
    return hit
def clearance(x,y,p=POLY):
    q=Vector((x,y));best=1e10
    for a,b in zip(p,p[1:]+p[:1]):
        a,b=Vector(a),Vector(b);d=b-a;u=max(0,min(1,(q-a).dot(d)/d.length_squared));best=min(best,(q-a-u*d).length)
    return best
def ground(c):
    stone=noise_mat(CURB,"72766f","9b9b93",.83,20,200,.004)
    cap=noise_mat(BOXCAP,"8f938b","b6b6ab",.81,22,215,.003)
    soil=noise_mat(SOIL,"353a2b","5d5540",.92,15,220,.008)
    turf=noise_mat(GRASS,"3c572b","687d41",.9,38,220,.005)
    p=Pieces()
    for i in range(NEDGE):curb_piece(p,i*STEP+.003,(i+1)*STEP-.003)
    emit(c,CURB,p,stone)
    o=polygon_solid(c,SOIL,list(POLY),lambda x,y:.115,-.028,soil);o["依据"]=SOURCE
    w,cp,ss,gr,steps=(Pieces() for _ in range(5))
    for x0,x1,y0,y1 in BOXES:
        ringrect(w,x0,x1,y0,y1,.085,-.024,.397)
        ringrect(cp,x0-.014,x1+.014,y0-.014,y1+.014,.108,.397,.43)
        box(ss,x0+.085,x1-.085,y0+.085,y1-.085,.05,.352)
        # only the small photographed margins, not a new invented large grass patch
        box(gr,x0-.12,x1+.15,y0-.11,y1+.12,-.024,.077)
    for x0,x1,y0,y1 in LINKS:
        box(gr,x0-.035,x1+.035,y0-.035,y1+.035,-.024,.074)
        # Two columns and two separate short stones; top faces remain visible
        # above the grass seams, no inferred long path beyond the three boxes.
        for i in (0,1):
            for j in (0,1):
                dx=(x1-x0)/2;dy=(y1-y0)/2
                box(steps,x0+i*dx+.011,x0+(i+1)*dx-.011,y0+j*dy+.011,y0+(j+1)*dy-.011,.049,.092)
    emit(c,BOXW,w,stone);emit(c,BOXCAP,cp,cap);emit(c,BOXSOIL,ss,soil);emit(c,GRASS,gr,turf);emit(c,STEPS,steps,cap)
# End matches the existing B022 stone start y230.5, old x35.9..43.0. Leave
# the landed rose curb on its right; earlier dorm corridor remains untouched.
def western_arc_edge(y):
    if y<=FRONT[0][1]:return FRONT[0][0]-.025
    for a,b in zip(FRONT,FRONT[1:]):
        if a[1]<=y<=b[1] and b[1]>a[1]:
            return a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])-.025
    raise AssertionError(y)
def left_edge(y):return 35.50+(35.90-35.50)*(y-221.5)/9
# Seal the precise curved curb flank instead of an arbitrary straight margin.
YB=sorted({221.5,222.5,229.5,230.5,*[p[1] for p in FRONT if 221.5<p[1]<230.5]})
LINK_BANDS=tuple((a,b,left_edge(a),western_arc_edge(a),left_edge(b),western_arc_edge(b)) for a,b in zip(YB,YB[1:]))
# Aerial and 096/l show green directly east of the narrow hard band south of
# the curve. This is only a 5.18m bounded local grass margin, not an extension
# of the flowerbed or additional unobserved flower count.
def verge_rear(x):return ARC[0][1]+(BACK[-1][1]-ARC[0][1])*(x-ARC[0][0])/(BACK[-1][0]-ARC[0][0])
VERGE_POLY=((western_arc_edge(221.5)-.012,221.5),(42.15,221.5),(42.15,verge_rear(42.15)+.012),
           (western_arc_edge(226.67)-.012,verge_rear(western_arc_edge(226.67)-.012)+.012))
def link_z(x,y):
    return .0524+.0106*max(0,min(1.,y-221.5,230.5-y))
def link_paving(c):
    base=Pieces();pp=[Pieces() for _ in TILES]
    for y0,y1,l0,r0,l1,r1 in LINK_BANDS:
        p=[(l0,y0),(r0,y0),(r1,y1),(l1,y1)]
        cuts=sorted({y0,y1,*[v for v in (221.5+.0031/.0106,230.5-.0031/.0106) if y0<v<y1]})
        for lo,hi in zip(cuts,cuts[1:]):
            q=rectclip(p,min(l0,l1),max(r0,r1),lo,hi);prism(q,lambda x,y:max(.0523,link_z(x,y)-.0032),lambda x,y:-.024,base)
        for j in range(math.floor(y0/.31),math.ceil(y1/.31)):
            yy=j*.31;phase=.31*(j%2)
            for i in range(math.floor((min(l0,l1)-phase)/.62),math.ceil((max(r0,r1)-phase)/.62)):
                x=i*.62+phase;q=rectclip(p,x+.0015,x+.6185,yy+.0015,yy+.3085)
                if q:prism(q,link_z,lambda x,y:max(.05225,link_z(x,y)-.0031),pp[(i*313+j*557)%3])
    emit(c,LINK,base,mat(LINK,(.34,.34,.33)))
    o=polygon_solid(c,VERGE,list(VERGE_POLY),lambda x,y:.081,-.024,noise_mat(VERGE,"3c572b","687d41",.9,38,220,.005));o["依据"]=SOURCE
    for n,p,rgb in zip(TILES,pp,((.61,.62,.60),(.55,.57,.56),(.58,.58,.55))):emit(c,n,p,mat(n,rgb))
def folded_leaf(g,key,m,p,theta,length,width,tilt):
    p=Vector(p);d=Vector((math.cos(theta),math.sin(theta),tilt)).normalized()*length
    v=Vector((-math.sin(theta),math.cos(theta),0))*width
    # native paired lobes approximate serrated outline, with a raised midrib
    vs=[p-d*.55,p-d*.18+v*.65,p+d*.12+v,p+d*.38+v*.51,p+d*.72,
        p+d*.38-v*.51,p+d*.12-v,p-d*.18-v*.65,p+d*.08+Vector((0,0,width*.19))]
    g.surf(key,m,vs,[(i,(i+1)%8,8) for i in range(8)])
def flower(g,p,theta,m,radius):
    p=Vector(p)
    for layer,n in ((0,7),(1,5),(2,4)):
        rr=radius*(1-layer*.245);phase=theta+layer*.61
        for i in range(n):
            a=phase+math.tau*i/n;d=Vector((math.cos(a),math.sin(a),0));v=Vector((-math.sin(a),math.cos(a),0))
            za=.006+layer*.006;rise=.012+layer*.007
            # Each petal is a curved cup with a parted edge, not a single disc.
            q=[p+d*(rr*.13)+Vector((0,0,za)),p+d*(rr*.48)-v*(rr*.36)+Vector((0,0,za+.002)),
               p+d*(rr*.91)-v*(rr*.40)+Vector((0,0,za+rise*.78)),
               p+d*rr+Vector((0,0,za+rise)),
               p+d*(rr*.91)+v*(rr*.40)+Vector((0,0,za+rise*.78)),
               p+d*(rr*.48)+v*(rr*.36)+Vector((0,0,za+.002)),
               p+d*(rr*.60)+Vector((0,0,za+rise*.38))]
            g.surf(BLOOM,m,q,[(i,(i+1)%6,6) for i in range(6)])
def roses(c):
    g=Batches(c);rng=random.Random(9664822)
    stem=noise_mat(STEM,"536f3a","83904c",.86,14,180,.002)
    leaf=[noise_mat(LEAVES+" "+str(i),a,b,.82,20,210,.002) for i,(a,b) in enumerate((("344d28","648744"),("405a31","81944c"),("243d21","526e35")))]
    blooms=[noise_mat(BLOOM+" "+str(i),a,b,.60,11,210,.001) for i,(a,b) in enumerate((("8c1820","d84542"),("b84e70","eea0b7"),("d5b8ae","f1e2d5")))]
    shrubs=((42.9,229.42,.65,.74),(45.03,229.58,.74,.84),(47.03,229.13,.64,.73))
    rose_sites=[]
    # Visually observed front planting masses, no asserted real plant tally.
    for x0,x1,y0,y1 in BOXES:
        for i in (0,1):
            for j in (0,1):
                rose_sites.append((x0+(x1-x0)*(.30+.40*i),y0+(y1-y0)*(.30+.40*j),.348,(1,2,1,0)[(i+2*j)%4],.39))
    for i in range(17):
        for j in range(6):
            x=40.66+i*.50+rng.uniform(-.09,.09);y=228.21+j*.51+rng.uniform(-.08,.08)
            if within(x,y) and clearance(x,y)>.43 and all(math.hypot(x-a,y-b)>r+.3 for a,b,r,h in shrubs):
                rose_sites.append((x,y,.111,0 if rng.random()<.73 else rng.choice((1,2)),.54))
    for x,y,z,co,hmax in rose_sites:
        root=Vector((x,y,z))
        # The photographs show dense rose foliage along the curved verge.
        # Use several real branch fans with compound serrated folded leaves
        # from mid-stem through terminal twigs; no solid green proxy sphere.
        for i in range(7):
            th=i*2.39996+rng.uniform(-.32,.32)
            h=rng.uniform(.62,1.17)*hmax;r=rng.uniform(.125,.285)
            joint=root+Vector((math.cos(th)*r*.45,math.sin(th)*r*.45,h*.44))
            tip=root+Vector((math.cos(th)*r,math.sin(th)*r,h))
            g.tube(STEM,stem,root,joint,.009,.0055,7);g.tube(STEM,stem,joint,tip,.0055,.0028,6)
            for j in range(5):
                t=(j+.55)/5.7;p=root.lerp(tip,t)+Vector((0,0,.018))
                for k in (-1,1):
                    a=th+k*1.18+j*.52
                    q=p+Vector((math.cos(a)*(0.06+.018*(j%2)),math.sin(a)*(0.06+.018*(j%2)),.018))
                    g.tube(STEM,stem,p,q,.003,.0015,5)
                    for f in (0,1,2):
                        a2=a+(-1+f)*.52
                        pos=q+Vector((math.cos(a2)*.04,math.sin(a2)*.04,.009))
                        folded_leaf(g,LEAVES,leaf[(i+j+f)%3],pos,a2,rng.uniform(.072,.113),.032,rng.uniform(-.28,.42))
            if rng.random()<.82:flower(g,tip,th,blooms[co],rng.uniform(.052,.067))
    shrub_m=[noise_mat(SHRUB+" "+str(i),a,b,.86,22,190,.002) for i,(a,b) in enumerate((("294a1e","557733"),("3e642a","799340"),("507835","91a750")))]
    shrub_base=mat(SHRUB+" 内部密枝叶",(.075,.18,.036));shrub_bark=mat(SHRUBBARK,(.22,.17,.09))
    for x,y,r,h in shrubs:
        root=Vector((x,y,.112));center=root+Vector((0,0,h*.50))
        g.tube(SHRUBBARK,shrub_bark,root,center,.046,.022,7)
        # dense internal leaf mass, real outer folded leaves and branches
        g.ellipsoid(SHRUB,shrub_base,x,y,center.z,r*.82,r*.82,h*.40,16,9)
        for i in range(34):
            th=i*2.39996;u=(i+.5)/34;reach=r*math.sqrt(1-u*u)
            tip=root+Vector((math.cos(th)*reach*.85,math.sin(th)*reach*.85,h*(.32+.60*u)))
            g.tube(SHRUBBARK,shrub_bark,root+Vector((0,0,h*.15)),tip,.012,.004,6)
        for i in range(920):
            a=rng.uniform(0,math.tau);u=rng.uniform(-.23,1.0);rr=r*(.84+.14*rng.random())*math.sqrt(1-u*u);q=(x+rr*math.cos(a),y+rr*math.sin(a),center.z+u*h*.48)
            folded_leaf(g,SHRUB,shrub_m[i%3],q,a+rng.uniform(-1.8,1.8),rng.uniform(.045,.085),rng.uniform(.017,.026),rng.uniform(-.6,.7))
    for o in g.flush():o["依据"]=SOURCE
    return len(rose_sites)
def apply(scene):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c["依据"]=SOURCE
    c["限定说明"]="三个照片确认的灰石箱体、花岛可见弧缘及短连接；未推断其它箱体、株数、后界、地下设施。"
    ground(c);link_paving(c);c["模型花株锚点数非实测"]=roses(c)
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    c=bpy.data.collections[COL];d=bpy.context.evaluated_depsgraph_get()
    assert all(o.type=='MESH' and o["依据"]==SOURCE for o in c.objects)
    closed={CURB,SOIL,BOXW,BOXCAP,BOXSOIL,GRASS,STEPS,LINK,VERGE,*TILES,STEM,SHRUBBARK}
    assert closed<={o.name for o in c.objects}
    for name in closed:
        o=c.objects[name];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),name;bm.free()
    bv={o.name:BVHTree.FromObject(o,d) for o in c.objects}
    def z(k,x,y,h=.90):
        p,n,i,dist=bv[k].ray_cast(Vector((x,y,h)),Vector((0,0,-1)),h+.1);return p.z if p is not None else None
    n=0
    for i in range(NEDGE):
        q=along((i+.5)*STEP);assert abs(z(CURB,*q)-.168)<2e-5;n+=1
        if i:
            q=along(i*STEP);assert z(CURB,*q) is None;n+=1
    for x0,x1,y0,y1 in BOXES:
        x=(x0+x1)/2;y=(y0+y1)/2
        assert abs(z(BOXSOIL,x,y)-.352)<2e-5 and z(BOXW,x,y) is None and z(BOXCAP,x,y) is None;n+=3
        for xx,yy in ((x0+.04,y),(x1-.04,y),(x,y0+.04),(x,y1-.04)):
            assert abs(z(BOXW,xx,yy)-.397)<2e-5 and abs(z(BOXCAP,xx,yy)-.43)<2e-5
            hit,loc,normal,idx,o,m=scene.ray_cast(d,Vector((xx,yy,.46)),Vector((0,0,-1)),distance=.06)
            assert hit and o.name==BOXCAP,(xx,yy,o.name if hit else None);n+=3
        assert abs(z(GRASS,x0-.05,y)-.077)<2e-5;n+=1
    for x0,x1,y0,y1 in LINKS:
        for i in (0,1):
            for j in (0,1):
                x=x0+(i+.5)*(x1-x0)/2;y=y0+(j+.5)*(y1-y0)/2
                assert abs(z(STEPS,x,y)-.092)<2e-5;n+=1
        assert z(STEPS,(x0+x1)/2,(y0+y1)/2) is None;n+=1
    for x,y in ((42.5,230.4),(44.5,230.7),(47.,230.),(46.1,227.8)):
        assert within(x,y) and abs(z(SOIL,x,y)-.115)<2e-5;n+=1
    for j in range(17):
        y=221.65+j*(230.35-221.65)/16
        for x in (36.45,37.1,38.0,38.85,39.35):
            hit,loc,normal,idx,o,m=scene.ray_cast(d,Vector((x,y,.8)),Vector((0,0,-1)),distance=.8)
            assert hit and o.name in {LINK,*TILES} and .048<loc.z<.065,(x,y,o.name if hit else None,loc)
            # physical open walkway, not only ground texture
            for h in (.18,.9,1.55):
                hit,loc,norm,idx,o,m=scene.ray_cast(d,Vector((x,y,h)),Vector((0,1,0)),distance=.12)
                assert not hit,(x,y,h,o.name if hit else None)
            n+=4
    # Actual visible paving against the arc's west face and the evidence-
    # bounded grassy margin. No old black asphalt stripe is left beside it.
    for y in (221.8,223.2,224.8,226.05):
        for x in (40.4,41.2,41.8):
            hit,loc,_,_,o,_=scene.ray_cast(d,Vector((x,y,.2)),Vector((0,0,-1)),distance=.24)
            assert hit and o.name==VERGE and abs(loc.z-.081)<2e-5,(x,y,o.name if hit else None);n+=1
    for x in (40.4,41.2,41.8):
        for y,key,h in ((verge_rear(x)-.025,VERGE,.081),(verge_rear(x)+.025,SOIL,.115)):
            hit,loc,_,_,o,_=scene.ray_cast(d,Vector((x,y,.2)),Vector((0,0,-1)),distance=.24)
            assert hit and o.name==key and abs(loc.z-h)<2e-5,(x,y,o.name if hit else None);n+=1
    for y in (227.0,227.9,228.8,229.6,230.3):
        x=western_arc_edge(y)-.11
        hit,loc,_,_,o,_=scene.ray_cast(d,Vector((x,y,.2)),Vector((0,0,-1)),distance=.24)
        assert hit and o.name in {LINK,*TILES} and .049<loc.z<.065,(x,y,o.name if hit else None,loc);n+=1
    # Seam into the prior B022 patch, both sides match its actual start datum.
    for x in (36.5,37.2,38.0,38.8,39.4,40.05):
        for y,allowed in ((230.48,{LINK,*TILES}),(230.52,{o.name for o in scene.objects if o.name.startswith("B022东南广场 · 实体错缝板") or o.name in ("B022东南广场 · 闭合基层","B022东南广场 · 连续石铺面")})):
            hit,loc,_,_,o,_=scene.ray_cast(d,Vector((x,y,.20)),Vector((0,0,-1)),distance=.2)
            assert hit and o.name in allowed and .048<loc.z<.055,(x,y,o.name if hit else None,loc);n+=1
    # Prior B022 court approach remains real and unblocked; these exact
    # positions are deliberately outside the new photographed boxes.
    for x,y in ((39.6,238.8),(38.4,232.1),(43.,250.6),(34.3,240.2)):
        hit,loc,_,_,o,_=scene.ray_cast(d,Vector((x,y,.60)),Vector((0,0,-1)),distance=.7)
        assert hit and o.name.startswith("B022东南广场 · ") and .049<loc.z<.064,(x,y,o.name if hit else None,loc);n+=1
    for x,y in ((39.,225.),(39.,232.),(37.,240.),(42.,239.),(48.,235.),(42.,221.0)):
        assert z(BOXW,x,y) is None and z(SOIL,x,y) is None and z(CURB,x,y) is None;n+=1
    # No rose leaf/flower may obstruct the measured 2.9m walking-spine window.
    for o in c.objects:
        if o.name.startswith((LEAVES,BLOOM,STEM,SHRUB,SHRUBBARK)):
            for v in o.data.vertices:
                q=o.matrix_world@v.co
                assert not (36.4<q.x<39.35 and 221.5<q.y<231.5 and q.z>.12),(o.name,q)
    return {"native_meshes":len(c.objects),"closed_meshes":len(closed),"visible_stone_boxes":3,"curb_segments":NEDGE,"stone_steps":8,"modeled_link_m":9.,"physical_probes":n,"representative_rose_sites_not_inventory":int(c["模型花株锚点数非实测"])}
