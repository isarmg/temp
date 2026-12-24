"""Dorm 9/15 west corridor: evidence-bounded grey slab, local grates and junctions."""
import math,random,bpy,bmesh
from build_east_gate import Batches
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import mat, obj, polygon_solid, Pieces
from refine_dorm9_west import frame as dorm9_frame
COL='学9／学15西侧 · 实景灰石通道'
SLAB='学9／学15西侧 · 连续灰石步道与两个支口'
CURB='学9／学15西侧 · 两侧浅灰石缘'
VERGE='学9／学15西侧 · 证据范围内草带'
FRAME='学9／学15西侧 · 三处可编辑格栅外框'
BARS='学9／学15西侧 · 三处真实开缝格栅'
ENTRY='学9西门 · 暖灰石砖短接'
STEMS='学9／学15西侧 · 常绿冠体枝干估形'
LEAVES='学9／学15西侧 · 常绿绿量估形'
LEAF_DARK=LEAVES+' · 深叶'
LEAF_MED=LEAVES+' · 中叶'
LEAF_TIP=LEAVES+' · 叶梢'
SOURCE='校方114/6664804 b,f,r；独立096/6664822 l、105/6664813 l,r、115/6664803 b；Esri多期航影。视觉估配，不是施工测绘。'
Y0,Y1=126.0,198.3
# Previous gate apron reaches y125.97436; keep its complete shape and all old probes.
OLD_GATE_MAX=125.97436
OLD_ROAD_Z=.0522
HALF=2.8
WEST=(155.9,161.0,-6.1)
EAST=(193.45,198.0,8.0)
# Shared coordinate datum from the original w544569993 edge trajectories.
def cx(y):
    if y<=158.449:return 41.2715-.019218*(y-117.696)
    return 40.4885-.019147*(y-158.449)
def pos(u,y,z):return (cx(y)+u,y,z)
def zsurf(y):
    return min(OLD_ROAD_Z+(.082-OLD_ROAD_Z)*max(0,min(1.,(y-Y0)/1.5)), .056+.026*max(0,min(1.,(Y1-y)/1.2)))
# Three clearly visible grids from the 114/b image. Relative positions are
# fitted to junction, not exact drainage survey. No underground pipe modeled.
PITS=((-0.08,162.0,.47,.31),(-.1,166.05,.40,.27),(1.73,159.35,.46,.42))
# centerline, nominal corridor, logical spur extents and explicit recesses
def pit_at(u,y):
    return any(abs(u-p)<a-1e-8 and abs(y-q)<b-1e-8 for p,q,a,b in PITS)
def bounds(u,y):
    return abs(u)<HALF or WEST[0]<y<WEST[1] and WEST[2]<u<-HALF or EAST[0]<y<EAST[1] and HALF<u<EAST[2]

def material(n,rgb,width=None,row=None):
    m=mat('学9／学15西侧 · '+n,rgb)
    if width:
        ns=m.node_tree.nodes; l=m.node_tree.links
        g=ns.new('ShaderNodeNewGeometry');b=ns.new('ShaderNodeTexBrick');b.offset=.5;b.offset_frequency=2
        b.inputs['Color1'].default_value=(*(v*.94 for v in rgb),1)
        b.inputs['Color2'].default_value=(*(min(.95,v*1.07) for v in rgb),1)
        b.inputs['Mortar'].default_value=(.35,.35,.33,1);b.inputs['Scale'].default_value=1
        b.inputs['Brick Width'].default_value=width;b.inputs['Row Height'].default_value=row
        b.inputs['Mortar Size'].default_value=.0035;b.inputs['Mortar Smooth'].default_value=.001
        l.new(g.outputs['Position'],b.inputs['Vector']);p=ns['Principled BSDF'];l.new(b.outputs['Color'],p.inputs['Base Color'])
        bb=ns.new('ShaderNodeBump');bb.inputs['Strength'].default_value=.28;bb.inputs['Distance'].default_value=.003;bb.invert=True
        l.new(b.outputs['Fac'],bb.inputs['Height']);l.new(bb.outputs['Normal'],p.inputs['Normal'])
    return m

def slab(col,m):
    us=sorted(set([WEST[2],-HALF,HALF,EAST[2]]+[p+d*a for p,q,a,b in PITS for d in (-1,1)]))
    ys=sorted(set([Y0,Y0+1.5,Y1-1.2,Y1,158.449,*WEST[:2],*EAST[:2]]+[q+d*b for p,q,a,b in PITS for d in (-1,1)]))
    n=len(us);vs=[];fs=[];verts={}
    cells={(i,j) for i in range(n-1) for j in range(len(ys)-1) if bounds((us[i]+us[i+1])/2,(ys[j]+ys[j+1])/2) and not pit_at((us[i]+us[i+1])/2,(ys[j]+ys[j+1])/2)}
    def v(i,j,k):
        key=i,j,k
        if key not in verts:verts[key]=len(vs);vs.append(pos(us[i],ys[j],zsurf(ys[j]) if k else -.02))
        return verts[key]
    for i,j in sorted(cells):
        a,b,c,d=[v(ii,jj,1) for ii,jj in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
        A,B,C,D=[v(ii,jj,0) for ii,jj in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
        fs.extend(((a,b,c,d),(D,C,B,A)))
        for ii,jj,f in ((i,j-1,(A,B,b,a)),(i+1,j,(B,C,c,b)),(i,j+1,(C,D,d,c)),(i-1,j,(D,A,a,d))):
            if (ii,jj) not in cells:fs.append(f)
    return obj(col,SLAB,vs,fs,m)

def box(piece,u0,u1,y0,y1,z0,z1):
    piece.add([pos(u,y,z) for z in (z0,z1) for u,y in ((u0,y0),(u1,y0),(u1,y1),(u0,y1))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

def planting(col):
    # Two large evergreen-looking masses in the opposing panorama views
    # support planted strips, not a precise inventory. Model sparse separate
    # representative bushes/crowns; no species or actual stem count claim.
    rng=random.Random(915114);b=Batches(col)
    bark=material('灰褐枝干',(.28,.25,.19))
    dark=material('常绿深叶',(.09,.20,.058))
    med=material('常绿中叶',(.12,.27,.075))
    tip=material('常绿叶梢',(.19,.32,.105))
    for side,ys in ((-1,(166.4,171.7,178.9,186.8)),(1,(165.2,170.5,176.4,182.5,188.7))):
        for i,y in enumerate(ys):
            u=side*4.34;x,_,_=pos(u,y,0)
            h=rng.uniform(2.9,3.9) if side<0 else rng.uniform(3.6,5.0)
            b.tube(STEMS,bark,(x,y,.052),(x,y,h*.8),.075,.035,8)
            for j in range(5):
                z=h*(.35+j*.135)
                rad=1.08*(1-j*.135)
                for k in range(6):
                    a=math.tau*(k/6)+j*.67+rng.uniform(-.25,.25)
                    reach=rad*.65*(.88+rng.random()*.18)
                    px=x+math.cos(a)*reach;py=y+math.sin(a)*reach
                    rz=.53+(rad*.10)
                    b.ellipsoid(LEAF_DARK if k%3==0 else LEAF_MED,dark if k%3==0 else med,px,py,z,.48*rad+.09,.52*rad+.08,rz,8,5)
                    if k%3==1:b.ellipsoid(LEAF_TIP,tip,px,py,z+.17,.36*rad+.05,.38*rad+.05,.4,7,4)
                b.ellipsoid(LEAF_MED,med,x,y,z+.24,rad*.73,rad*.77,.52,8,5)
            b.ellipsoid(LEAF_MED,med,x,y,h*.97,.34,.33,.48,8,5)
        # Lower visible vegetation fills a few spaces without obstructing
        # access or artificially placing continuous large tree trunks.
        for y in range(164,190,2):
            if min(abs(y-z) for z in ys)<1.55:continue
            x,_,_=pos(side*4.02,y,0)
            b.ellipsoid(LEAF_DARK,dark,x,y,.51,.58,.53,.48,8,5)
            b.ellipsoid(LEAF_MED,med,x,y+.23,.73,.45,.44,.41,8,5)
    for o in b.flush():o['依据']=SOURCE+'；常绿绿量按影像估形，未识别逐株。'

def apply(scene):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['资料']=SOURCE
    slab(c,material('浅灰错缝石板',(.57,.56,.54),.88,.54))
    curb=Pieces();grass=Pieces();frame=Pieces();bars=Pieces()
    # The two photographed green edges; leave each entrance, junction, and
    # tree-obscured extent open rather than claiming an uninterrupted raised curb.
    for side in (-1,1):
        for a,b in ((163.0,190.7),):
            for i in range(math.ceil((b-a)/.75)):
                y=a+i*.75;end=min(y+.744,b)
                u0,u1=sorted((side*HALF,side*(HALF+.145)))
                box(curb,u0,u1,y,end,.025,.149)
        # Tight green strip next to curb inside witnessed tree-lined segment.
        u0,u1=sorted((side*(HALF+.145),side*(HALF+2.05)))
        box(grass,u0,u1,163.,190.7,-.023,.052)
    for u,y,a,b in PITS:
        # Flush rings and real bar gaps inside each recess; existing substrate
        # remains below. No claimed measured drain depth or sewer.
        t=.038
        for x0,x1 in ((u-a,u-a+t),(u+a-t,u+a)):
            box(frame,x0,x1,y-b,y+b,.054,.082)
        for p0,p1 in ((y-b,y-b+t),(y+b-t,y+b)):
            box(frame,u-a+t,u+a-t,p0,p1,.054,.082)
        n=max(5,round((2*a-2*t)/.048))
        for i in range(n):
            x=u-a+t+(.5+i)*(2*a-2*t)/n
            box(bars,x-.008,x+.008,y-b+t,y+b-t,.062,.082)
        for yy in (y-b*.47,y+b*.47): # lower cross supports
            box(bars,u-a+t,u+a-t,yy-.009,yy+.009,.054,.062)
    for name,piece,m in ((CURB,curb,material('浅灰石缘',(.63,.62,.58))),
                         (VERGE,grass,material('窄草带',(.18,.29,.08))),
                         (FRAME,frame,material('暗灰金属边框',(.20,.19,.17))),
                         (BARS,bars,material('暗灰格栅',(.16,.15,.145)))):
        obj(c,name,piece.v,piece.f,m)
    # The photographed west forecourt and the existing B024 west stair base:
    # only align a short connector with the already modeled access, no new door.
    f=dorm9_frame(scene);a=f.point(.765,2.825,0);b=f.point(7.175,2.825,0)
    poly=[(cx(a.y)+HALF,a.y),(a.x,a.y),(b.x,b.y),(cx(b.y)+HALF,b.y)]
    polygon_solid(c,ENTRY,poly,lambda x,y:.080,-.023,material('暖灰短石砖',(.56,.53,.47),.31,.16))
    planting(c)
    for o in c.objects:
        o['依据']=SOURCE+('；常绿绿量按影像估形，未识别逐株。' if o.name in (STEMS,LEAF_DARK,LEAF_MED,LEAF_TIP) else '')
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    c=bpy.data.collections[COL]
    assert {o.name for o in c.objects}=={SLAB,CURB,VERGE,FRAME,BARS,ENTRY,STEMS,LEAF_DARK,LEAF_MED,LEAF_TIP}
    for o in c.objects:
        assert str(o["依据"]).startswith(SOURCE),o.name
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
    d=bpy.context.evaluated_depsgraph_get()
    bv={o.name:BVHTree.FromObject(o,d) for o in c.objects}
    def height(name,u,y):
        p,n,f,dist=bv[name].ray_cast(Vector(pos(u,y,.35)),Vector((0,0,-1)),.5)
        return p.z if p is not None else None
    n=0
    for y in (126.05,126.5,127.0,130.,135.,140.,145.,149.,153.,157.,160.,163.,168.,175.,180.,185.,190.,193.7,196.,198.25):
        for u in (-2.6,-1.1,.75,2.5):
            if pit_at(u,y):continue
            assert abs(height(SLAB,u,y)-zsurf(y))<1e-5,(u,y);n+=1
    for y in (156.1,157.7,160.8):
        for u in (-5.95,-4.1,-2.85):
            assert abs(height(SLAB,u,y)-zsurf(y))<1e-5;n+=1
    for y in (193.55,195.9,197.9):
        for u in (2.9,4.6,7.8):
            assert abs(height(SLAB,u,y)-zsurf(y))<1e-5;n+=1
    for u,y,a,b in PITS:
        assert height(SLAB,u,y) is None
        assert abs(height(FRAME,u-a+.018,y)-.082)<1e-5
        n+=2
        # Every bar and every inter-bar gap is tested, away from crosssupports.
        k=max(5,round((2*a-.076)/.048));step=(2*a-.076)/k
        for i in range(k):
            xx=u-a+.038+(.5+i)*step
            assert abs(height(BARS,xx,y)-.082)<1e-5
            if i+1<k:assert height(BARS,xx+step/2,y) is None
            n+=2
    # Clear junctions, end patches, no curb barrier across the walkway.
    for y in (164.,170.,181.,189.):
        for side in (-1,1):
            assert abs(height(CURB,side*(HALF+.06),y)-.149)<1e-5
            assert abs(height(VERGE,side*(HALF+.6),y)-.052)<1e-5;n+=2
        assert height(CURB,0,y) is None;n+=1
    for y in (132.,135.5):
        assert abs(height(ENTRY,46-cx(y),y)-.080)<1e-5;n+=1
    f=dorm9_frame(scene)
    for t in (1.14,2.93,4.79,6.14,6.92):
        p=f.point(t,2.92,0)
        assert abs(height(ENTRY,p.x-cx(p.y),p.y)-.080)<1e-5;n+=1
    for y in (122.8,124.45,125.95,199.1):
        assert height(SLAB,0,y) is None;n+=1
    apron=scene.objects["摇篮路体育馆段 · 学9西口连通面"]
    assert abs(max((apron.matrix_world@v.co).y for v in apron.data.vertices)-OLD_GATE_MAX)<1e-4
    for u in (-2.,-1.,0.,1.,2.):
        hit,loc,normal,idx,obj0,mat0=scene.ray_cast(d,Vector(pos(u,Y0-.02,.4)),Vector((0,0,-1)))
        assert hit and obj0.name=="residential · w544569993" and abs(loc.z-OLD_ROAD_Z)<1e-5
        assert abs(height(SLAB,u,Y0+.02)-OLD_ROAD_Z)<.0005
        n+=2
    for u,y in ((-4.,153.),(4.,161.2),(4.,189.),(-4.2,194.)):
        assert height(SLAB,u,y) is None;n+=1
    # Actual new crown and stem vertices clear the nominal 5.6m aisle.
    for name in (STEMS,LEAF_DARK,LEAF_MED,LEAF_TIP):
        for v in c.objects[name].data.vertices:
            p=c.objects[name].matrix_world@v.co
            assert abs(p.x-cx(p.y))>HALF+.055,(name,p)
        n+=1
    for u,y in ((-4.34,166.4),(-4.34,171.7),(-4.34,178.9),(-4.34,186.8),
                (4.34,165.2),(4.34,170.5),(4.34,176.4),(4.34,182.5),(4.34,188.7)):
        assert abs(height(VERGE,u,y)-.052)<1e-5
        assert height(STEMS,u,y) is not None
        n+=1
    # Actual original roadway objects must still exist with nonempty geometry.
    for k in ('w544569993','w544569994','w544569991'):
        assert len(scene.objects['residential · '+k].data.vertices)>20
    return {'collection':COL,'meshes':len(c.objects),'probes':n,'nominal_width_m':HALF*2,'modeled_segment_m':Y1-Y0,'grates':len(PITS),'underlying_readback':'original road meshes retained'}
