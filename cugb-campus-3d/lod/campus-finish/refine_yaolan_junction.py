"""Rebuild the two measured Yaolan approaches to the Zhongbei junction."""
import bpy
import hashlib
from pathlib import Path
import sys
import bmesh
from math import ceil
from bisect import bisect_right
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL="摇篮路 · 中北路口东西接驳"
ROAD="摇篮路口 · 连续实景路幅"
OLD="摇篮路"
EAST="摇篮路东段 · 东段连续沥青双向轴"
E_KERB="摇篮路东段 · 分段低缘石，入口平降"
WEST_STONES="路沿石 · 与地图道路轮廓一致"
WEST_MASK_GROUP="摇篮路西口 · 四段旧道牙置换"
WEST_MASK="摇篮路西口 · 保留旧道牙网格的局部遮罩"
WEST_ORIGINAL="摇篮路西口 · 原道牙网格哈希"
ALREADY_SLOPED="摇篮路 · 降坡压边"
BASE_MARK="中北路斑马线 · 1"
FLAG="实景校准 · 摇篮路口"
SOURCE="校方085/f,b；Esri Wayback 34007/41468 z19/198503/431579；当前World Imagery补见南半"
# x, actual paved width modeled, offset from original mapped axis.
# The 7.60 m W and 8.40 m E checks are not individual traffic-lane widths.
P=((99.,5.502,0.),(110.75,7.60,0.),(117.6,7.60,0.),(120.15,9.0,.32),
   (122.5,11.62,.75),(125.8,13.10,1.15),(127.20,10.95,.88),
   (130.65,10.54,.31),(135.25,10.40,.24),(138.75,11.37,.24),
   (141.40,11.45,.22),(144.40,9.55,.10),(146.50,8.40,0.),(148.50,8.40,0.),
   (154.50,7.18,0.))
A,B=P[0][0],P[-1][0]

def fade(x):
    t=max(0.,min(1.,x));return t*t*(3-2*t)

def framing(x):
    q=max(A,min(B,x));i=max(0,min(len(P)-2,bisect_right([row[0] for row in P],q)-1))
    x0,w,c=P[i];x1,k,d=P[i+1]
    t=fade((q-x0)/(x1-x0))
    return (w+(k-w)*t,c+(d-c)*t)

def samples(points,step=.24):
    pts=[]
    for a,b in zip(points,points[1:]):
        n=max(1,ceil((b-a)/step))
        pts.extend(a+(b-a)*i/n for i in range(n))
    return pts+[points[-1]]

def world(o):
    return [o.matrix_world@v.co for v in o.data.vertices]

def axis(o):
    v=world(o)
    e=[(v[x.vertices[0]],v[x.vertices[1]]) for x in o.data.edges]
    def by(x):
        q=[a.y+(b.y-a.y)*(x-a.x)/(b.x-a.x) for a,b in e if min(a.x,b.x)<=x<max(a.x,b.x)]
        if len(q)<2:raise ValueError(("Road axis not found",o.name,x))
        return min(q),max(q)
    return by,v[0].z

def band(old,x):
    lo,hi=old(x);w,d=framing(x);c=(lo+hi)/2+d
    return c-w/2,c+w/2

def surf_z(x,base):
    return .063+(base+.0008-.063)*(1-fade((x-A)/1.2))+(.0567-.063)*fade((x-150.6)/(B-150.6))

def mesh(c,name,v,f,ma):
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],f)
    if m.validate(verbose=False):raise ValueError(("Invalid mesh",name))
    m.materials.append(ma);m.update()
    o=bpy.data.objects.new(name,m);c.objects.link(o);o[FLAG]=SOURCE
    return o

def sweep(c,name,ts,section,mat,flip=False):
    ps=[];fs=[]
    for t in ts:
        row=section(t);qs=len(row);ps.extend(row)
        if len(ps)>qs:
            i=len(ps)-2*qs
            for j in range(qs-1):
                f=(i+j,i+j+qs,i+j+qs+1,i+j+1)
                fs.append(f[::-1] if flip else f)
    return mesh(c,name,ps,fs,mat)

def islands(o):
    row=world(o);toc=[[] for _ in row]
    for e in o.data.edges:
        a,b=e.vertices;toc[a].append(b);toc[b].append(a)
    pool=set(range(len(row)))
    while pool:
        q=[pool.pop()]
        for i in q:
            for j in toc[i]:
                if j in pool:pool.remove(j);q.append(j)
        yield q,[row[i] for i in q]

def targeted_west_curb(o):
    target=[];original=0
    for ids,p in islands(o):
        original+=1
        xs=[v.x for v in p];ys=[v.y for v in p]
        if min(xs)>=98.95 and max(xs)<=117.06 and 115.7<min(ys)<123.0:
            if len(ids)!=8:raise ValueError(("Expected an eight-point curb",len(ids)))
            target.extend(ids)
    if original!=46 or len(target)!=32:
        raise ValueError(("Legacy west curb geometry changed",original,len(target)))
    return frozenset(target)


def curb_signature(mesh,excluded=frozenset()):
    # Mask may renumber vertices; compare the full geometry with coordinates,
    # edges, face winding, material indices and shading instead of array order.
    co=[tuple(round(a,6) for a in v.co) for v in mesh.vertices]
    def omit(ids):
        n=sum(i in excluded for i in ids)
        if n not in (0,len(ids)):raise ValueError(("Partial curb island masked",tuple(ids)))
        return n!=0
    edges=sorted(tuple(sorted(co[i] for i in e.vertices)) for e in mesh.edges if not omit(e.vertices))
    faces=[]
    for p in mesh.polygons:
        if omit(p.vertices):continue
        loop=tuple(co[i] for i in p.vertices)
        faces.append((min(loop[i:]+loop[:i] for i in range(len(loop))),p.material_index,p.use_smooth))
    return (sorted(v for i,v in enumerate(co) if i not in excluded),edges,sorted(faces))


def signature_hash(signature):
    return hashlib.sha256(repr(signature).encode("ascii")).hexdigest()


def install_west_mask(o,target):
    if o.vertex_groups.get(WEST_MASK_GROUP) or o.modifiers.get(WEST_MASK):
        raise ValueError("Unexpected existing west curb mask on an unapplied junction")
    g=o.vertex_groups.new(name=WEST_MASK_GROUP)
    try:
        g.add(sorted(target),1.,'REPLACE')
        m=o.modifiers.new(WEST_MASK,"MASK")
        m.mode='VERTEX_GROUP';m.vertex_group=g.name;m.invert_vertex_group=True;m.threshold=.5
        return g,m
    except Exception:
        m=o.modifiers.get(WEST_MASK)
        if m:o.modifiers.remove(m)
        o.vertex_groups.remove(g)
        raise


def evaluated_ground_mesh(o,graph):
    if o.name==WEST_STONES and o.modifiers.get(WEST_MASK) is not None:
        return o.evaluated_get(graph).data
    return o.data


def check_west_mask(s,c):
    o=s.objects[WEST_STONES]
    removed=targeted_west_curb(o)
    g=o.vertex_groups.get(WEST_MASK_GROUP)
    m=o.modifiers.get(WEST_MASK)
    if not (g and m and m.type=='MASK' and m.mode=='VERTEX_GROUP' and m.vertex_group==g.name
            and m.show_render and m.show_viewport and m.invert_vertex_group and abs(m.threshold-.5)<1.e-6):
        raise ValueError("West curb replacement mask missing or disabled")
    marked={v.index for v in o.data.vertices if any(a.group==g.index and abs(a.weight-1.)<1.e-6 for a in v.groups)}
    assert marked==removed
    assert signature_hash(curb_signature(o.data))==c[WEST_ORIGINAL],"Legacy editable curb mesh changed"
    bpy.context.view_layer.update()
    extra=frozenset()
    # The independent Dongri link may mask ten more original closed curb
    # islands, entirely west of this verified junction. Validate both exact
    # masks and still compare the entire remaining live topology.
    if (s.collection.children.get("摇篮路西段 · 冬日广场北缘接续") or
            o.modifiers.get("摇篮路西段 · 冬日广场北沿旧道牙遮罩")):
        root=str(Path(__file__).resolve().parent)
        if root not in sys.path:sys.path.insert(0,root)
        from refine_yaolan_west_square_link import checked_legacy_mask
        extra=checked_legacy_mask(s,o)
    far=frozenset()
    if (s.collection.children.get("摇篮路 · 体育馆北至学9西口") or
            o.modifiers.get("摇篮路体育馆段 · 原三十二块道牙遮罩")):
        root=str(Path(__file__).resolve().parent)
        if root not in sys.path:sys.path.insert(0,root)
        from refine_yaolan_gym_corridor import checked_legacy_mask as checked_gym_mask
        far=checked_gym_mask(s,o)
    assert not removed.intersection(extra|far) and not extra.intersection(far)
    live=evaluated_ground_mesh(o,bpy.context.evaluated_depsgraph_get())
    if curb_signature(live)!=curb_signature(o.data,removed|extra|far):
        raise ValueError("Non-target west curb geometry changed after evaluation")
    report=dict(legacy_curb_islands_preserved=46,legacy_curb_islands_visible=42-(len(extra)+len(far))//8,
                legacy_curbs_masked=4)
    if extra:report["bounded_dongri_curb_islands_masked"]=len(extra)//8
    if far:report["bounded_gym_curb_islands_masked"]=len(far)//8
    return report

def translate_section(o,line,kind):
    v=world(o);a=o.data.copy()
    inv=o.matrix_world.inverted();n=0
    for i,p in enumerate(v):
        x=p.x
        if x<116.94 or x>B:continue
        lo,hi=line(x);c=(lo+hi)/2;j=0 if p.y<c else 1
        low,high=band(line,x);target=(low,high)[j]
        if kind=="east":
            if x<149.15:continue
            f=fade((x-144.18)/10.2)
            old_edge=(lo,hi)[j]+(1 if j else -1)*f*(7.18-(hi-lo))*.5
        else:
            if x>144.06:continue
            old_edge=(lo,hi)[j]
        p.y+=target-old_edge
        a.vertices[i].co=inv@p;n+=1
    if n<12:raise ValueError((o.name,"No expected curb segment",n))
    a.update()
    return a,n


RAMP_NAMES=tuple(prefix+" · "+rest for prefix in ("西侧","东侧")
    for rest in ("日常步道","林下步道","馆前接入铺面","收边砖","深色伸缩缝",
                 "倒角分块缘石","倒角分块缘石.001","倒角分块缘石.002","地面侧收口"))

def approach_ramps(s,line):
    """Regrade just the existing two paved returns, protecting trees and buildings."""
    edits=[]
    xs=samples([119.75,121.05,122.5,125.8,127.20,130.65,
                135.25,138.75,141.4,141.74,142.60],.28)
    ys=samples([123.30,124.10,124.85,125.65,126.5,127.4,128.2,129.5],.21)
    for name in RAMP_NAMES:
        o=s.objects.get(name)
        if not o:continue
        p=world(o)
        if not any(119.<v.x<143 and 123.3<v.y<129.6 for v in p):continue
        old=o.data;a=old.copy()
        bm=bmesh.new();bm.from_mesh(a)
        M=o.matrix_world;inv=M.inverted()
        for k,rr in [(0,xs),(1,ys)]:
            n=[0.,0.,0.];n[k]=1.
            for e in rr:
                # Only the material channels of these sidewalk/curb objects are cut.
                q=[0.,0.,0.];q[k]=e
                bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                   plane_co=inv@Vector(q),plane_no=M.to_3x3().transposed()@Vector(n),dist=.00005)
        count=0
        for v in bm.verts:
            p=M@v.co
            x,y,z=p
            if not(119.75<x<142.60 and 123.30<y<129.50 and z>.0599):continue
            hi=band(line,x)[1]
            f=fade((x-119.75)/1.1)*(1-fade((x-141.74)/.86))*(1-fade((y-hi-.15)/.93))
            if f>0:
                p.z=z-(z-.0599)*f;v.co=inv@p;count+=1
        if not count:
            bm.free();bpy.data.meshes.remove(a);continue
        bm.normal_update();bm.to_mesh(a);bm.free();a.update()
        if a.validate(verbose=False):raise ValueError(("Invalid walk regrade",name))
        edits.append((o,old,a))
    if len(edits)<4:raise ValueError(("Expected both existing entries to grade",len(edits)))
    return edits

def bvh(s,omit=()):
    pts=[];fs=[];obj=[];graph=bpy.context.evaluated_depsgraph_get()
    for o in s.objects:
        if o.type!="MESH" or o.hide_render or not o.visible_get() or o.name in omit:continue
        bb=[o.matrix_world@Vector(t) for t in o.bound_box]
        if any(min(p[i] for p in bb)>b or max(p[i] for p in bb)<a for i,a,b in [(0,98.6,155.),(1,109.4,130.2),(2,-.10,.24)]):continue
        data=evaluated_ground_mesh(o,graph)
        v=[o.matrix_world@p.co for p in data.vertices];q={}
        for f in data.polygons:
            pp=[v[i] for i in f.vertices]
            if any(min(p[i] for p in pp)>b or max(p[i] for p in pp)<a for i,a,b in [(0,98.6,155.),(1,109.4,130.2),(2,-.10,.24)]):continue
            row=[]
            for i in f.vertices:
                if i not in q:q[i]=len(pts);pts.append(v[i])
                row.append(q[i])
            fs.append(row);obj.append(o.name)
    return BVHTree.FromPolygons(pts,fs),obj

def floor(q,x,y,zz=.23):
    t,h=q
    p,n,i,d=t.ray_cast(Vector((x,y,zz)),Vector((0,0,-1)),.335)
    return (h[i],p.z,n.z) if p is not None else (None,None,None)

def inspect(scene):
    line,base=axis(scene.objects[OLD]);q=bvh(scene,(BASE_MARK,))
    staged=[]
    for x in samples([110.,117.,121.,123.,126.3,129.,132.,135.,139.,142.,145.,149.,154.42],.55):
        a,b=band(line,x)
        for frac in (.018,.04,.09,.15,.25,.40,.50,.60,.75,.85,.91,.96,.982):
            y=a+frac*(b-a)
            name,z,n=floor(q,x,y)
            if z is None or z>.070:
                staged.append((round(x,3),round(y,3),round(z,4) if z is not None else None,name))
    return staged

def apply_yaolan_junction(s):
    if s.collection.children.get(COL):return verify_yaolan_junction(s)
    if EAST not in s.objects or abs(axis(s.objects[OLD])[0](113.)[1]-axis(s.objects[OLD])[0](113.)[0]-5.5)>.05:
        raise ValueError("Require rebuilt Yaolan East to preserve the downstream endpoint")
    m=s.objects[EAST].data.materials[0]
    line,z0=axis(s.objects[OLD])
    repairs=[]
    ow=s.objects[WEST_STONES]
    target=targeted_west_curb(ow)
    initial=signature_hash(curb_signature(ow.data))
    for name,kind in ((ALREADY_SLOPED,"join"),(E_KERB,"east")):
        o=s.objects[name]
        a,n=translate_section(o,line,kind)
        repairs.append((o,o.data,a))
    repairs.extend(approach_ramps(s,line))
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    c[FLAG]=SOURCE
    c[WEST_ORIGINAL]=initial
    c["邻接调整"]="只重切路幅相交处原人行铺面的低坡，保留原建筑网格、树木与远端双向道路。"
    c["宽度口径"]="西向常段铺装7.60m；东口平码8.40m后接原7.18m；站外既有道路不改。不是机动车道宽。"
    rows=samples([x for x,w,c0 in P])
    west_mask=None
    try:
        west_mask=install_west_mask(ow,target)
        for o,old,new in repairs:o.data=new
        street=sweep(c,ROAD,rows,lambda x:[(x,y,surf_z(x,z0)) for y in band(line,x)],m)
        street["姿态"]="原轴过渡；影像可见西口有减速与护栏、东口为短柱。位置误差不得当作实地尺寸。"
        for side in (0,1):
            sg=(1 if side else -1)
            def section(x):
                y=band(line,x)[side]
                z=.218  # original west and west slope tops share this seam
                return [(x,y,-.023),(x,y,z),(x,y+sg*.20,z),(x,y+sg*.27,-.024)]
            sweep(c,"摇篮路西口 · 缘石"+("·北" if side else "·南"),samples([A,104.,111.,117.],.24),section,ow.data.materials[0],flip=(side==0))
        bpy.context.view_layer.update()
        return verify_yaolan_junction(s)
    except Exception:
        if west_mask is not None:
            g,m=west_mask
            ow.modifiers.remove(m)
            ow.vertex_groups.remove(g)
        for o,old,new in repairs:
            o.data=old
            if new.users==0:bpy.data.meshes.remove(new)
        for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.collections.remove(c)
        bpy.context.view_layer.update()
        raise

def verify_yaolan_junction(s):
    c=s.collection.children[COL]
    retained=check_west_mask(s,c)
    o=c.objects[ROAD];v=world(o)
    pairs={}
    for p in v:pairs.setdefault(p.x,[]).append(p.y)
    props={x:max(y)-min(y) for x,y in pairs.items()}
    for w,lo,hi in [(7.6,111.,117.5),(8.4,146.7,148.4)]:
        assert sum(lo<x<hi for x in props)>1
        assert all(abs(val-w)<.0001 for x,val in props.items() if lo<x<hi)
    assert abs(props[max(props)]-7.18)<.0001
    additional_paint=()
    if s.collection.children.get("摇篮路西段 · 冬日广场北缘接续"):
        from refine_yaolan_west_square_link import proved_junction_paint
        additional_paint=proved_junction_paint(s)
    # A verified thin paint ribbon is not the road surface; all furniture,
    # curbs and unknown objects still participate in this old ground test.
    q=bvh(s,(BASE_MARK,)+tuple(o.name for o in s.objects if o.get('摇篮路口 · 航影标线'))+additional_paint);n=0;bad=[]
    line,z0=axis(s.objects[OLD])
    for x in samples([99.28,110.,117.,121.,124.,128.,131.,135.,139.,143.,147.,154.40],.37):
        lo,hi=band(line,x)
        for t in (.027,.056,.13,.21,.31,.5,.69,.79,.87,.944,.973):
            y=lo+(hi-lo)*t;name,z,nz=floor(q,x,y)
            if name!=ROAD or abs(z-surf_z(x,z0))>.003:
                bad.append((round(x,2),round(y,2),round(z,4) if z is not None else None,name))
            n+=1
    if bad:raise ValueError(("Asphalt surface interrupted",len(bad),bad[:24]))
    return {"west_paving_m":7.6,"east_mouth_m":8.4,"existing_outbound_m":7.18,"asphalt_probes":n,**retained}

if __name__=="__main__":
    import sys
    args=sys.argv[sys.argv.index("--")+1:]
    s=bpy.context.scene
    if args[0]=="audit":
        print("YAOLAN EXISTING",inspect(s),flush=True)
    elif args[0]=="verify":
        print("YAOLAN REOPEN",verify_yaolan_junction(s),flush=True)
    else:
        print("YAOLAN APPLIED",apply_yaolan_junction(s),flush=True)
        if args[0]==bpy.data.filepath:raise ValueError("Won't overwrite input")
        bpy.ops.wm.save_as_mainfile(filepath=args[0],compress=True)
