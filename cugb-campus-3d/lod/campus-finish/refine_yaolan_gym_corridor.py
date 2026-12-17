"""Road envelope, two existing access mouths, and measured crossing west of Dongri."""
from bisect import bisect_right
from math import ceil, floor, hypot
import bpy
import refine_yaolan_junction as j
import refine_yaolan_west_square_link as w

COL="摇篮路 · 体育馆北至学9西口"
A,SEAM,END=-90.,54.,61.60
ROAD="摇篮路体育馆段 · 连续沥青"
CURBS={-1:"摇篮路体育馆段 · 南侧曲接路缘",1:"摇篮路体育馆段 · 北侧曲接路缘"}
WALK={-1:"摇篮路体育馆段 · 体育馆侧沥青外步道",1:"摇篮路体育馆段 · 学10侧沥青外步道"}
APRON={-1:"摇篮路体育馆段 · 体育馆东院连通面",1:"摇篮路体育馆段 · 学9西口连通面"}
RAIL="摇篮路体育馆段 · 白色低护栏"
FEET="摇篮路体育馆段 · 低护栏底座"
BLUE="摇篮路体育馆段 · 护栏蓝衬"
PAINT="摇篮路体育馆段 · 分段单黄线与北口黄框"
ZEBRA="摇篮路体育馆段 · 学9西侧七道白线"
MASK="摇篮路体育馆段 · 原三十二块道牙遮罩"
GROUP="摇篮路体育馆段 · 原三十二块道牙"
SOURCE=("校方全景 111/6664807 f/l/b/r、113/6664805 f/l/b/r、115/6664803 r/b；"
        "Google z19 原生影像与 Esri Wayback 34007；不是全段现场测绘。")
REMAP=(w.ROAD,*w.CURBS.values(),*w.WALK.values())
NAMES={ROAD,*CURBS.values(),*WALK.values(),*APRON.values(),RAIL,FEET,BLUE,PAINT,ZEBRA}
CROSS=(50.70,57.94)
BAR_N=7
# Local x, south asphalt half-width, north asphalt half-width. West join
# fades to the earlier map-only road; rails and sidewalks are not carriageway.
P=((A,2.751,2.751),(-80.,4.16,4.20),(-64.,4.40,4.37),(-37.,4.33,4.32),
   (-12.,4.30,4.34),(13.,4.24,4.31),(24.5,4.27,4.23),(33.7,4.19,4.19),
   (41.0,4.15,4.37),(48.9,4.15,4.22),(SEAM,4.15,4.17))
MOUTHS={-1:(20.15,29.45),1:(36.80,45.60)}
# north gate's widened threshold is narrower than the rail-free visual flare
GATE={-1:(24.91,3.05,1.66,"service · w658100016"),
       1:(41.17,3.32,2.28,"residential · w544569993")}
LIMITS={-1:((-18.1,19.45),(30.15,49.85)),1:((-80.25,-15.0),(-3.8,36.05),(46.18,49.88))}
CUBE=w.CUBE

def half(side,x):
    if x>=SEAM:
        # Blend the already published taper to this measured section without
        # disturbing its first rail feet or material vertices further east.
        t=w.smooth((x-SEAM)/(END-SEAM))
        end=w.shoulder(side,END)
        return w.mix(P[-1][1 if side<0 else 2],end,t) if x<END else w.shoulder(side,x)
    i=max(0,min(len(P)-2,bisect_right([r[0] for r in P],x)-1))
    a,b=P[i:i+2];k=1 if side<0 else 2
    return w.mix(a[k],b[k],w.smooth((x-a[0])/(b[0]-a[0])))

def edge(line,side,x):
    return w.center(line,x)+side*half(side,x)

def wear(x,z):
    # Smooth, same datum as both old asphalt surfaces at either end.
    return z + .00055*w.smooth((x-A)/1.35) if x<SEAM else w.wear(x,z)

def targeted(o):
    a=j.targeted_west_curb(o)
    b=w.blocks(o)
    hits=[]
    for ids,p in j.islands(o):
        x,y,z=zip(*(tuple(q) for q in p))
        if A-.0031<=min(x)<SEAM-2. and max(x)<=SEAM+.0031:
            assert len(ids)==8 and not (set(ids)&(a|b)) and min(z)>.015 and max(z)<.222
            assert 111.5<min(y)<121.1,(min(x),min(y))
            hits.append(ids)
    assert len(hits)==32
    return frozenset(k for h in hits for k in h)

def checked_legacy_mask(s,o):
    c=s.collection.children.get(COL);g=o.vertex_groups.get(GROUP);m=o.modifiers.get(MASK)
    if c is None and g is None and m is None:return frozenset()
    assert c and g and m and m.type=='MASK' and m.mode=='VERTEX_GROUP' and m.vertex_group==g.name
    assert m.show_viewport and m.show_render and m.invert_vertex_group and abs(m.threshold-.5)<1e-6
    members={v.index for v in o.data.vertices if any(u.group==g.index and abs(u.weight-1.)<1e-6 for u in v.groups)}
    assert members==targeted(o),(len(members),len(targeted(o)))
    return members

def kerb_top(side,x,z,old=None):
    hi=(w.mix(.218,.125,w.smooth((x-A)/5.)) if old is None else old)
    break_at=[CROSS]
    if x<=SEAM:break_at.append(MOUTHS[side])
    h=hi
    for a,b in break_at:
        d=max(a-x,x-b,0.)
        h=min(h,w.mix(wear(x,z)+.006,hi,w.smooth(d/1.62)))
    return h

def seam_vertex(o,line,z,p):
    x,y,z0=p
    if x<SEAM-.00002 or x>=END-1.e-5:return p.copy()
    c=w.center(line,x)
    side=(-1 if y<c else 1)
    if o==w.CURBS[side]:
        top0=w.curb_height(side,x,w.wear(x,z))
        if z0>.080 and abs(z0-top0)<.001:
            z0=kerb_top(side,x,z,top0)
    return type(p)((x,y+side*(half(side,x)-w.shoulder(side,x)),z0))

def remap_existing(s,line,z):
    report={}
    for n in REMAP:
        o=s.objects[n]
        assert o.type=='MESH' and len(o.data.vertices)>200 and not o.data.shape_keys,n
        v=j.world(o); d=o.data.copy(); d.name=o.data.name+" · 学9西侧连续接头"
        inv=o.matrix_world.inverted()
        k=0
        for i,q in enumerate(v):
            v0=seam_vertex(n,line,z,q)
            if v0!=q:
                d.vertices[i].co=inv@v0;k+=1
        assert k>9,(n,k)
        o.data=d;d.update();report[n]=k
    return report

def rail_offset(side,x):
    # Station-based approx. 6.4–6.6 m clear when both rows are present.
    return min(half(side,x)-.34,3.20 if side<0 else 3.28)

def eased_ranges(a,b,cuts):
    cur=a
    for lo,hi in sorted(cuts):
        if hi<=cur or lo>=b:continue
        if cur<lo:yield cur,lo
        cur=max(cur,hi)
    if cur<b:yield cur,b

def surface_strip(c,n,ranges,make,mat,step=.22,knots=()):
    pp=[];ff=[]
    for a,b in ranges:
        k=len(pp)
        for ii,x in enumerate(w.rows(a,b,step,knots)):
            row=sorted(make(x),key=lambda item:item[0])
            nc=len(row)
            pp.extend((x,y,z) for y,z in row)
            if ii:
                q=k+(ii-1)*nc
                ff.extend((q+i,q+i+nc,q+i+nc+1,q+i+1)for i in range(nc-1))
    return w.mesh(c,n,pp,ff,mat)

def make_apron(c,s,line,z,side,mat):
    xc,wide,thin,key=GATE[side]; old=s.objects[key]
    assert old.type=='MESH' and len(old.data.vertices)>20
    flat=min(v.z for v in j.world(old))
    assert .047<flat<.057
    pp=[];ff=[];nc=11
    for iy in range(37):
        t=iy/36.
        center=xc + (.09*t if side>0 else .08*t)
        half0=w.mix(wide,thin,w.smooth(t))
        distance=w.mix(half(side,xc)-.19,half(side,xc)+3.86,t)
        for ix in range(nc):
            x=center+(2*ix/(nc-1)-1)*half0
            y=w.center(line,x)+side*distance
            z0=w.mix(wear(x,z) + .00023,flat-.0018,w.smooth((t-.03)/.97))
            pp.append((x,y,z0))
        if iy:
            k=(iy-1)*nc
            for ix in range(nc-1):
                f=(k+ix,k+ix+1,k+ix+nc+1,k+ix+nc)
                ff.append(f if side>0 else f[::-1])
    return w.mesh(c,APRON[side],pp,ff,mat)

def rail(c,s,line,z):
    m={RAIL:w.mat(s,"慢行低护栏 · 边线"),FEET:w.mat(s,"橡胶减速带 · 黄黑分块"),
       BLUE:w.mat(s,"护栏蓝漆底段")}
    v,f,g,h,u,k=[],[],[],[],[],[]
    for side,ranges in LIMITS.items():
        for a,b in ranges:
            aa=w.rows(a,b,1.92)
            yy=lambda x:w.center(line,x)+side*rail_offset(side,x)
            for l,r in zip(aa,aa[1:]):
                for zz,t in ((.483,.046),(.177,.034)):
                    w.beam(v,f,l,r,yy(l),yy(r),.029,zz,t)
                for it in range(1,6):
                    x=w.mix(l,r,it/6.)
                    w.block(v,f,x,yy(x),.026,.025,.18,.486)
                    w.block(u,k,x,yy(x),.028,.027,.181,.250)
            for x in aa:
                y=yy(x)
                w.block(v,f,x,y,.056,.056,.111,.536)
                w.block(g,h,x,y,.206,.180,wear(x,z),.124)
    for n,pp,ff in ((RAIL,v,f),(FEET,g,h),(BLUE,u,k)):w.mesh(c,n,pp,ff,m[n])

def zebra_shape(line,z):
    pts=[];faces=[]
    for i in range(BAR_N):
        off=(i-(BAR_N-1)*.5)*1.195
        for a,b in ((0,-.245),(1,-.245),(1,.245),(0,.245)):
            xx=w.mix(51.63,56.71,a) + .031*(off+b)
            yy=w.center(line,xx)+off+b + .085
            pts.append((xx,yy,wear(xx,z)+.00425))
        k=i*4;faces.append((k,k+1,k+2,k+3))
    return pts,faces

def markings(c,s,line,z):
    ma=w.mat(s,"断口清楚的两道黄线")
    v=[];f=[]
    pairs=[(-83.1+5.19*i, min(-80.81+5.19*i,49.16),0) for i in range(26)]
    pairs.append((59.12,61.15,0))
    # Local yellow edge segments, not a claimed campus parking rule.
    pairs.extend(((31.1,49.10,-1),(-29.2,-20.4,-1),(46.07,49.25,1),(32.25,35.72,1)))
    def line_stroke(x0,y0,x1,y1,width):
        dx,dy=x1-x0,y1-y0
        ll=hypot(dx,dy)
        if ll<.05:return
        dx,dy=-dy/ll*width*.5,dx/ll*width*.5
        e=len(v)
        for x,y in ((x0-dx,y0-dy),(x1-dx,y1-dy),(x1+dx,y1+dy),(x0+dx,y0+dy)):
            v.append((x,y,wear(x,z)+.0038))
        f.append((e,e+1,e+2,e+3))
    for a,b,s0 in pairs:
        if b-a<.10:continue
        xs=w.rows(a,b,.30)
        yy=lambda x:w.center(line,x) if not s0 else edge(line,s0,x)-s0*.19
        for u,v0 in zip(xs,xs[1:]):
            line_stroke(u,yy(u),v0,yy(v0),.100 if not s0 else .074)
    # Photographed painted yellow hatched throat, no objects placed on it.
    a,b=37.55,44.52
    y0=w.center(line,41.18)+2.52;y1=y0+1.36
    for x0,z0,x1,z1 in((a,y0,b,y0),(a,y1,b,y1),(a,y0,a,y1),(b,y0,b,y1)):
        line_stroke(x0,z0,x1,z1,.10)
    for n in range(-1,6):
        aa=a+n*1.27
        xa=max(a,aa)
        xb=min(b,aa+1.37)
        if xb>xa:
            line_stroke(xa,y0+(xa-aa)*(y1-y0)/1.37,xb,y0+(xb-aa)*(y1-y0)/1.37,.075)
    w.mesh(c,PAINT,v,f,ma)
    pts,faces=zebra_shape(line,z)
    w.mesh(c,ZEBRA,pts,faces,w.mat(s,"慢行低护栏 · 边线"))

def proved_marks(s):
    c=s.collection.children.get(COL)
    if c is None and all(not s.objects.get(n) for n in (ZEBRA,PAINT)):return ()
    assert c and all(c.objects.get(n)==s.objects.get(n) for n in (ZEBRA,PAINT))
    line,z=j.axis(s.objects[j.OLD])
    white=s.objects[ZEBRA];exact,_=zebra_shape(line,z)
    assert white.data.materials[0]==w.mat(s,"慢行低护栏 · 边线") and len(white.data.polygons)==BAR_N
    assert len(white.data.vertices)==len(exact)
    assert all((abs(q.x-e[0])+abs(q.y-e[1])+abs(q.z-e[2]))<.00003 for q,e in zip(j.world(white),exact))
    yellow=s.objects[PAINT]
    assert yellow.data.materials[0]==w.mat(s,"断口清楚的两道黄线")
    for q in j.world(yellow):
        x,y,z0=q
        assert A<x<END and abs(z0-wear(x,z)-.0038)<.00006
        if x>=SEAM:
            assert 59.08<x<61.19 and abs(y-w.center(line,x))<.061,(x,y)
    return (ZEBRA,PAINT)

def proved_seam(s):
    marks=proved_marks(s)
    if not marks:return ()
    c=s.collection.children[COL]
    o=c.objects.get(ROAD); l,z=j.axis(s.objects[j.OLD])
    assert o and o.type=='MESH' and o.data.materials[0]==w.mat(s,j.ROAD)
    for q in j.world(o):
        if q.x<SEAM-.43:continue
        assert SEAM-.431<=q.x<=SEAM+.00003
        assert min(abs(q.y-edge(l,k,q.x)) for k in(-1,1))<.00006
        assert min(abs(q.z-wear(q.x,z)),abs(q.z+.048))<.00004
    return (ROAD,*marks)


def apply_yaolan_gym_corridor(s):
    if s.collection.children.get(COL):raise ValueError("Yaolan gym corridor already built")
    assert s.collection.children.get(w.COL) and s.collection.children.get(j.COL)
    old=s.objects[j.WEST_STONES];l,z=j.axis(s.objects[j.OLD])
    cut=targeted(old)
    assert w.checked_legacy_mask(s,old)
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    c["范围"]="摇篮路体育馆北至学9西口：工程局部 x=-90.0～61.6 m。东端只在 x54～61.6 补全已发版的过渡；不碰学16支口。"
    c["口径"]="体育馆常段沥青及路肩约 8.5～8.8 m；隔离栏净空间有栏段约 6.4 m；旧未定宽西端做平顺退接。"
    c["依据"]=SOURCE
    g=old.vertex_groups.new(name=GROUP);g.add(sorted(cut),1.,'REPLACE')
    m=old.modifiers.new(MASK,'MASK');m.mode='VERTEX_GROUP';m.vertex_group=g.name
    m.threshold=.5;m.invert_vertex_group=True
    report=remap_existing(s,l,z)
    c["接缝局部原顶点"]=sum(report.values())
    knots=tuple(v[0] for v in P)+CROSS+tuple(k for j0 in MOUTHS.values() for k in j0)
    mat=w.mat(s,j.ROAD)
    w.strip(c,ROAD,w.rows(A,SEAM,.19,knots),
            lambda x:tuple((edge(l,k,x),wear(x,z))for k in(-1,1)),mat,-.048)
    for side in (-1,1):
        def curb_sect(x):
            y=edge(l,side,x);h=kerb_top(side,x,z)
            raw=((y,.022),(y,h),(y+side*.20,h),(y+side*.297,.023))
            return raw if side>0 else raw[::-1]
        # Continuous curb outside the two real entrances, with no protruding
        # cuts across either roadway. Only shaped flanks remain.
        surface_strip(c,CURBS[side],eased_ranges(A,SEAM,(MOUTHS[side],)),curb_sect,old.data.materials[0],.176,knots)
        def walk_sect(x):
            y=edge(l,side,x)+side*.213
            d=min(abs(x-(t+.14)) for t in range(-93,67,16))
            width=.58+.77*w.smooth(d/1.05)
            if x< -84.:width*=w.mix(.43,1.,w.smooth((x-A)/6.))
            if x>57.65:width*=w.mix(1.,.06,w.smooth((x-57.65)/1.43))
            h=kerb_top(side,x,z) if x<SEAM else kerb_top(side,x,z,w.curb_height(side,x,w.wear(x,z)))
            inside=min(.116,max(wear(x,z)+.005,h-.004))
            outside=w.mix(inside,.101,.66)
            return ((y,inside),(y+side*width,outside))
        surface_strip(c,WALK[side],eased_ranges(A,59.08,((MOUTHS[side][0]-.43,MOUTHS[side][1]+.45),)),
                      walk_sect,w.mat(s,"连续浅暖人行道"),.27,knots)
        make_apron(c,s,l,z,side,mat)
    rail(c,s,l,z)
    markings(c,s,l,z)
    bpy.context.view_layer.update()
    assert set(o.name for o in c.objects)==NAMES
    assert checked_legacy_mask(s,old)==cut and proved_marks(s)
    return c
