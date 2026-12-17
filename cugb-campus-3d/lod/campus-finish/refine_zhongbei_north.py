"""Calibrated paved width, verge, rails and speed bump north of Zhongbei crossing #3."""
from bisect import bisect_right
from math import ceil
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TITLE = "中北路 · 校史馆北向接驳"
ROAD = "北向接驳 · 可编辑沥青路幅"
EDGE = "北向接驳 · 白色边线"
CURB = "北向接驳 · 两侧缘石"
WEST = "北向接驳 · 西侧短护栏"
SRC = "CUGB 082/b + 081/f; Esri Wayback 34007/41468; DB11/T1116—2024 only a scale check"
START, END = 210.56, 239.
# y, half paved width; marked/fenced usable interval is 8.5–8.8 m, not motor-exclusive.
WIDTH = [(START,5.72), (212.78,5.72), (215.72,4.52),(227.,4.52),(END,2.75)]
GUIDES = ("慢行低护栏 · 边线","慢行低护栏 · 下边","慢行低护栏 · 立柱","护栏蓝漆底段")
BASE = "中北路"
OLD_BUMPS = ("橡胶减速带 · 黄黑分块","橡胶减速带 · 黄黑分块.001")

def smooth(t):
    t=max(0.,min(1.,t));return t*t*(3-2*t)

def half(y):
    if y<=START:return WIDTH[0][1]
    i=min(len(WIDTH)-2,bisect_right([p[0] for p in WIDTH],y)-1)
    a,m=WIDTH[i];b,n=WIDTH[i+1]
    return m+(n-m)*smooth((y-a)/(b-a))

def grade(y,z0):
    return .06125-(.06125-(z0+.0008))*smooth((y-213.1)/(END-213.1))

def wd(o):
    return [o.matrix_world@v.co for v in o.data.vertices]

def base_axis(o):
    vs=wd(o)
    edges = [(vs[e.vertices[0]],vs[e.vertices[1]]) for e in o.data.edges]
    z0=vs[0].z
    def cross(y):
        xs=[p.x+(q.x-p.x)*(y-p.y)/(q.y-p.y) for p,q in edges if min(p.y,q.y)<=y<max(p.y,q.y)]
        if not xs:raise ValueError(("Base road missing at y",y))
        lo,hi=min(xs),max(xs)
        if abs(hi-lo-5.5)>.12:raise ValueError(("Base road width changed",y,hi-lo))
        return (lo+hi)/2
    return cross,z0

def mesh(c,name,pts,fs,m):
    if not fs:raise ValueError(name)
    a=bpy.data.meshes.new(name)
    a.from_pydata(pts,[],fs)
    if a.validate(verbose=False): raise ValueError(("Generated invalid mesh",name))
    a.materials.append(m)
    a.update()
    o=bpy.data.objects.new(name,a);c.objects.link(o)
    o["参考"]=SRC
    return o

def rows_from(anchors,step):
    result=[]
    for a,b in zip(anchors,anchors[1:]):
        n=max(1,ceil((b-a)/step))
        result.extend(a+(b-a)*i/n for i in range(n))
    return result+[anchors[-1]]

def ribbon(c,name,rng,section,m):
    p=[];f=[]
    for iy,y in enumerate(rng):
        p.extend((x,y,z) for x,z in section(y))
        if iy:
            k=len(p)-4;f.append((k,k+1,k+3,k+2))
    return mesh(c,name,p,f,m)

def block(p,f,x,y,lo,hi,u,v):
    i=len(p)
    p.extend((x+a*u/2,y+b*v/2,z) for z in (lo,hi) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)))
    f.extend(tuple(i+j for j in q) for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),
                                          (1,2,6,5),(2,3,7,6),(3,0,4,7)))

def prepare_guards(s,cx):
    out=[]
    for name in GUIDES:
        o=s.objects[name]
        vs=wd(o);d={}
        for i,p in enumerate(vs):
            if 216.94<=p.y<=232.07:
                delta=(half(p.y)-.20)-2.55
                d[i]=p+Vector((delta,0,0))
        if not 108<=len(d)<=136:raise ValueError(("One north rail branch expected",name,len(d)))
        fs=[tuple(int(j) for j in q.vertices) for q in o.data.polygons if all(j in d for j in q.vertices)]
        if sum(len(q)==4 for q in fs)!=len(fs):raise ValueError(name)
        out.append((o,d,fs))
    return out

def bvh(scene,max_z=.27):
    # Scope to low faces along this exact strip; mirror evaluated coordinate transforms
    # only, without repeatedly traversing the campus's leaf instances.
    pts=[];fs=[];labels=[]
    for o in scene.objects:
        if o.type!="MESH" or not o.visible_get() or o.hide_render:continue
        bb=[o.matrix_world@Vector(p) for p in o.bound_box]
        if max(p.x for p in bb)<122 or min(p.x for p in bb)>137:continue
        if max(p.y for p in bb)<START or min(p.y for p in bb)>END:continue
        if min(p.z for p in bb)>max_z or max(p.z for p in bb)<-.11:continue
        raw=wd(o);mp={}
        for f in o.data.polygons:
            vv=[raw[i] for i in f.vertices]
            if max(p.x for p in vv)<122 or min(p.x for p in vv)>137:continue
            if max(p.y for p in vv)<START or min(p.y for p in vv)>END:continue
            if min(p.z for p in vv)>max_z or max(p.z for p in vv)<-.11:continue
            pf=[]
            for i in f.vertices:
                if i not in mp:
                    mp[i]=len(pts);pts.append(raw[i])
                pf.append(mp[i])
            fs.append(pf);labels.append(o.name)
    return BVHTree.FromPolygons(pts,fs),labels

def ray(terrain,x,y,start=.211,dist=.34):
    tree,labels=terrain
    p,n,i,t=tree.ray_cast(Vector((x,y,start)),Vector((0,0,-1)),dist)
    return (labels[i],p.z) if p is not None else (None,None)

def _clear(s,cx,rng):
    terrain=bvh(s);hits=0
    loose=GUIDES+("橡胶减速带 · ",)
    for y in rng[:-1]:
        if abs(y-START)<.004:y+=.009
        h=half(y)
        for t in (-.98,-.8,-.65,-.50,-.32,0,.32,.50,.65,.8,.98):
            x=cx(y)+t*h
            name,z=ray(terrain,x,y)
            if z is None or z>.071 and not name.startswith(loose):
                raise ValueError(("Not an open low terrain at corridor",x,y,z,name))
            hits+=1
    return hits

def bump_info(s):
    centers=[]
    for name in OLD_BUMPS:
        o=s.objects[name]; v=wd(o)
        if len(v)%8:raise ValueError(name)
        for i in range(0,len(v),8):
            u=v[i:i+8]
            y=sum(p.y for p in u)/8
            if y>211.9:centers.append((sum(p.x for p in u)/8,y))
    centers.sort()
    if len(centers)!=14:raise ValueError(("North approach existing pads",centers))
    if max(abs(b[0]-a[0]-.325) for a,b in zip(centers,centers[1:]))>1e-4:
        raise ValueError(("North approach existing pad pitch",centers))
    return centers

def apply_zhongbei_north(s):
    if s.collection.children.get(TITLE):return verify_zhongbei_north(s)
    cx,z0=base_axis(s.objects[BASE])
    rails=prepare_guards(s,cx)
    cs=bump_info(s)
    backing=s.objects.get("中北路 · 路面细骨料").data.materials[0]
    pale=s.objects["中心线两侧白色收边"].data.materials[0]
    stone=s.objects["东侧 · 倒角分块缘石"].data.materials[0]
    black=s.objects[OLD_BUMPS[0]].data.materials[0]
    yellow=s.objects["橡胶减速带 · 每块五枚黄嵌条"].data.materials[0]
    rng=rows_from(sorted(set([x for x,w in WIDTH]+[211.48,212.,213.1,215.72,232.])),.25)
    danger=_clear(s,cx,rng)
    overlap=s.objects["中北路斑马线 · 3"]
    assert max(p.y for p in wd(overlap))<START
    c=bpy.data.collections.new(TITLE);s.collection.children.link(c)
    c["依据与口径"]=SRC+"; 仅此支段；含路缘和骑行空间的铺装宽度，不能等同于机动车道净宽"
    c["地面复核点数"]=danger
    c["模型取值"]="f/b 同一姿态两面；横纹 1.06 m 标定；沿边白线间距约 8.5–8.8 m；铺装取 9.04 m，约 ±0.4 m"
    c["未测接驳"]="y=227 以北以 12 m 渐变接回既有建模边界，未作现场量测。"
    asphalt=ribbon(c,ROAD,rng,lambda y: [(cx(y)-half(y),grade(y,z0)),(cx(y)+half(y),grade(y,z0))],backing)
    asphalt["常规铺装宽度（m）"]=9.04
    asphalt["过街接驳铺装宽度（m）"]=11.44
    for side in (-1,1):
        name=EDGE+("·西" if side<0 else "·东")
        a=rows_from([213.05,215.72,227.,232.],.30)
        def paint(y):
            center=cx(y)+side*min(4.25,half(y)-.24)
            return [(center-.052,grade(y,z0)+.004),(center+.052,grade(y,z0)+.004)]
        ribbon(c,name,a,paint,pale)
        pts=[];fs=[]
        for y in rng:
            x=cx(y)+side*half(y)
            at=grade(y,z0)
            z=at+.094*smooth((y-212.78)/2.76)*(1-smooth((y-230.0)/(END-230.0)))
            if abs(z-at)<.001:z=at+.001
            pts.extend([(x,y,-.023),(x,y,z),(x+side*.18,y,z),(x+side*.31,y,-.021)])
        for i in range(len(rng)-1):
            for j in range(3):
                k=4*i+j;f=(k,k+1,k+5,k+4)
                fs.append(f if side>0 else f[::-1])
        mesh(c,CURB+("·西" if side<0 else "·东"),pts,fs,stone)
    for o,d,fs in rails:
        inv=o.matrix_world.inverted()
        for i,p in d.items():o.data.vertices[i].co=inv@p
        o.data.update()
        ids=sorted(d);im={v:i for i,v in enumerate(ids)}
        p=[(2*cx(d[i].y)-d[i].x,d[i].y,d[i].z) for i in ids]
        f=[tuple(im[i] for i in reversed(q)) for q in fs]
        mesh(c,WEST+" · "+o.name,p,f,o.data.materials[0])
    # The two near rail ends are already visible at the speed hump in 082/b.
    # Join them to the retained/mirrored branches without leaving a 4 m opening.
    ra=s.objects[GUIDES[0]].data.materials[0]
    for side in (-1,1):
        q=[];f=[]
        def rail_x(y):return cx(y)+side*min(4.32,half(y)-.20)
        ns=rows_from([213.10,217.],.25)
        for plane_height,size in ((.48,.046),(.17,.037)):
            for ya,yb in zip(ns,ns[1:]):
                i=len(q)
                for y in (ya,yb):
                    x=rail_x(y)
                    q.extend((x+xx*.017,y,plane_height+zz*size/2)
                       for xx,zz in ((-1,-1),(1,-1),(1,1),(-1,1)))
                f.extend(tuple(i+j for j in w) for w in
                   ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
        for i in range(16):
            y=213.10+i*(217.-213.10)/16.
            if i%4==0:
                block(q,f,rail_x(y),y,grade(y,z0),.52,.047,.045)
            else:
                block(q,f,rail_x(y),y,.171,.480,.024,.028)
        rail=mesh(c,"北向接驳 · 近减速带护栏"+("·西" if side<0 else "·东"),q,f,ra)
        rail["形态依据"]="082/b 可见白色分隔栏端柱抵近减速带；小构件高度沿用场景。"
    # Extend the existing 14 center pads; keep the .325 m pitch and five inserts.
    pp=[];pf=[];mp=[];mf=[]
    for side,anchor in ((-1,cs[0]),(1,cs[-1])):
        x,y=anchor
        for k in range(1,11):
            xx=x+side*k*.325
            if abs(xx-cx(y))+.17>=half(y):raise ValueError(("North bump end",xx,y))
            block(pp,pf,xx,y,.060,.104,.31,.39)
            for j in range(-2,3):block(mp,mf,xx,y+j*.068,.104,.1056,.212,.054)
    mesh(c,"北向接驳 · 减速带补齐橡胶分块",pp,pf,black)
    mesh(c,"北向接驳 · 五道黄嵌条",mp,mf,yellow)
    bpy.context.view_layer.update()
    return verify_zhongbei_north(s)

def verify_zhongbei_north(s):
    c=s.collection.children.get(TITLE)
    assert c and len(c.objects)==13
    cx,z0=base_axis(s.objects[BASE])
    a=s.objects[ROAD]
    rows={}
    for p in wd(a):rows.setdefault(p.y,[]).append(p.x)
    widths={y:max(x)-min(x) for y,x in rows.items()}
    assert abs(max(widths.values())-11.44)<2e-4
    assert all(abs(w-9.04)<2e-4 for y,w in widths.items() if 216.<=y<=226.98)
    assert abs(min(widths.values())-5.50)<2e-4
    assert max(abs(b[1]-a[1]) for a,b in zip(sorted(widths.items()),sorted(widths.items())[1:]))<.33
    terrain=bvh(s);curbs=0
    for y in (211.1,211.81,212.91,215.8,216.8,219.2,223.15,226.75,229.0,233.1,237.3):
        h=half(y)
        for f in (-.96,-.81,-.65,0,.65,.81,.96):
            n,z=ray(terrain,cx(y)+f*h,y,start=.091,dist=.174)
            assert n and .052<z<.073 and (n.startswith(("北向接驳","断口清楚","中心线")) or n==BASE), (n,z,y,f)
        if 216.<=y<=227.:
            for e in (-1,1):
                n,z=ray(terrain,cx(y)+e*(h+.087),y,start=.21,dist=.24)
                assert n.startswith(CURB) and z>.140,(y,e,n,z)
                curbs+=1
    v=wd(s.objects["北向接驳 · 减速带补齐橡胶分块"])
    assert len(v)==20*8 and len(s.objects["北向接驳 · 五道黄嵌条"].data.vertices)==100*8
    for ids in (range(72,80),range(152,160)):
        x=sum(v[i].x for i in ids)/8; y=sum(v[i].y for i in ids)/8
        assert abs(x-cx(y))>5.25,(x,y)
        n,z=ray(terrain,x,y,start=.14,dist=.12)
        assert n=="北向接驳 · 五道黄嵌条" and .104<z<.107,(x,y,n,z)
    rail_terrain=bvh(s,.63)
    for side in (-1,1):
        for y in (213.61,214.83,216.70,217.5,220.5,227.5):
            x=cx(y)+side*min(4.32,half(y)-.20)
            n,z=ray(rail_terrain,x,y,start=.59,dist=.055+.11)
            assert n and ("护栏" in n) and z>.49,(side,y,n,z)
    return {"paved_m":9.04,"flare_m":11.44,"reconnected_old_m":5.5,
            "road_probes":77,"curb_probes":curbs,"new_pads":20,"objects":len(c.objects)}

if __name__=="__main__":
    import sys
    args=sys.argv[sys.argv.index("--")+1:]
    scene=bpy.context.scene
    print("ZHONGBEI-NORTH",verify_zhongbei_north(scene) if args[0]=="verify" else apply_zhongbei_north(scene),flush=True)
    if args[0]!="verify":
        if args[0]==bpy.data.filepath:raise ValueError("Do not overwrite input")
        bpy.ops.wm.save_as_mainfile(filepath=args[0],compress=True)
