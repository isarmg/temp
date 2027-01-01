"""2026 repaired western Summer Plaza roofed pergola termination."""
import math,hashlib,struct,json
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_summer_plaza import Geometry,mat
import refine_pergola105 as old
COL="夏日广场西端 · 实景修缮红瓦亭"
P="夏广西亭 · "
SRC=("校方2026后勤凉亭屋面修缮原照314520；校方106/f西南侧与105/f南侧反向见屋檐。"
     "西端首跨名义尺寸，2026修缮端跨饰件绝对端位未证；不复制另一端或北侧红顶门廊。")
A,B=-41.22,-33.80
Y0,Y1=164.78,170.67
EAVE,RIDGE=3.57,4.15
COVER="暗红波纹瓦闭合四坡屋面"
EDGE="木质连续檐板"
RAFTER="可见端跨斜木承托"
HIP="红瓦斜脊及中心屋脊"
POST_X=(-40.5,-34.1)
MARK="红瓦西端实体修缮"
CUT=-34.01
ARCH="屋面修缮前原网格"
def is_covered_x(x):return A<=x<=CUT

def components(o):
    m=o.data;n=len(m.vertices);parent=list(range(n))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for e in m.edges:
        a,b=(root(v) for v in e.vertices)
        if a!=b:parent[b]=a
    groups={}
    for i in range(n):groups.setdefault(root(i),[]).append(i)
    return list(groups.values())

def digest(vs,fs,mi):
    h=hashlib.sha256()
    for v in vs:h.update(struct.pack("<3f",*v))
    for f,i in zip(fs,mi):h.update(struct.pack("<II",len(f),i));h.update(struct.pack("<"+"I"*len(f),*f))
    return h.hexdigest()

def extract(o,keep):
    m=o.data;vs=[tuple(m.vertices[i].co)for i in keep];ix={j:i for i,j in enumerate(keep)};fs=[];mi=[]
    for f in m.polygons:
        flags=[j in ix for j in f.vertices]
        assert all(flags) or not any(flags),(o.name,f.index)
        if all(flags):fs.append(tuple(ix[j]for j in f.vertices));mi.append(f.material_index)
    return vs,fs,mi

def rewrite(o,keep,extra=None,material=None):
    orig=o.data;orig.use_fake_user=True
    o[ARCH]=orig.name
    vs,fs,mi=extract(o,keep)
    o["未涉网格SHA256"]=digest(vs,fs,mi)
    o["未涉旧点数"]=len(vs);o["未涉旧面数"]=len(fs)
    m=bpy.data.meshes.new(orig.name+" · 真实红瓦端跨")
    for x in orig.materials:m.materials.append(x)
    if extra:
        h=len(vs);v,f=extra;vs+=v;fs += [tuple(h+j for j in q)for q in f]
        m.materials.append(material);mi += [len(m.materials)-1]*len(f)
    m.from_pydata(vs,[],fs);m.update()
    m.polygons.foreach_set("material_index",mi)
    o.data=m
    return len(orig.vertices)-len(keep)

def geometry():
    M=dict(wood=mat(P+"褐色实木",(.26,.14,.082),(.15,.078,.05),13,.0015,.83),
           tile=mat(P+"修缮暗红波纹瓦",(.42,.074,.083),(.25,.036,.042),16,.0005,.74),
           cap=mat(P+"暗红脊瓦",(.30,.058,.06),(.18,.025,.03),12,.0004,.74))
    return M

def roof_z(x,y):
    # Same underlying continuous rectangular hipped timber roof. The
    # ridge length equals the difference in sides; individual slopes have
    # shallow transverse wave relief with a smooth hip/ridge seam.
    a=min(x-A,B-x);b=min(y-Y0,Y1-y);run=(Y1-Y0)/2
    d=min(a,b);s=max(0,min(1,d/run))
    if a<b:along=y-Y0
    else:along=x-A
    fade=min(1,abs(a-b)/.13,(1-s)*8)
    # At actual eaves waves are continuous except at their hip junction.
    wave=.018*(1-math.cos(math.tau*along/.19))*fade
    return EAVE+(RIDGE-EAVE)*s+wave

def roof(c,m):
    nx=128;ny=104;n=(nx+1)*(ny+1)
    v=[]
    for dz in (0.,-.065):
        for j in range(ny+1):
            y=Y0+(Y1-Y0)*j/ny
            for i in range(nx+1):
                x=A+(B-A)*i/nx;v.append((x,y,roof_z(x,y)+dz))
    f=[]
    for j in range(ny):
        for i in range(nx):
            a=j*(nx+1)+i;b=a+nx+1
            f.extend(((a,a+1,b+1,b),(a+n,b+n,b+1+n,a+1+n)))
    edges=[list(range(nx+1)),[j*(nx+1)+nx for j in range(ny+1)],
           list(reversed(range(ny*(nx+1),n))),[j*(nx+1)for j in range(ny,-1,-1)]]
    for e in edges:
        for a,b in zip(e,e[1:]):f.append((b,a,a+n,b+n))
    return obj(c,P+COVER,v,f,m)

def obj(c,n,v,f,m):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.0001,n
    bm.to_mesh(me);bm.free();me.materials.append(m)
    ob=bpy.data.objects.new(n,me);c.objects.link(ob);ob["依据"]=SRC;return ob

def apply(s):
    assert COL not in bpy.data.collections
    root=bpy.data.collections[old.ROOT];assert root.get(old.MARK)==old.SOURCE
    scol=root.children[old.STR];vcol=root.children[old.VEG]
    M=geometry();col=bpy.data.collections.new(COL);s.collection.children.link(col)
    col["依据"]=SRC;root[MARK]=SRC
    o=scol.objects[old.name("西段",old.POST)]
    keep=[];removed=0
    for group in components(o):
        x=sum(o.data.vertices[i].co.x for i in group)/len(group)
        if any(abs(x-v)<.22 for v in POST_X):removed+=1
        else:keep+=group
    assert removed==8
    g=Geometry()
    for x in POST_X:
        for y in (old.YA,old.YB):
            g.box("square",M["wood"],x,y,1.94,.315,.315,2.56)
    extra=next(iter(g.items.values()))
    rewrite(o,sorted(keep),extra,M["wood"])
    # The real repaired roof leaves the central canopy open. Remove only
    # wholly enclosed artificial leafy/branch components in the replaced
    # span; keep rooted trunks and crossing fringe, not neighbouring roof.
    trimmed=0
    for o in vcol.objects:
        if not o.name.startswith(old.P+"西段") or o.name==old.name("西段",old.VINE):continue
        keep=[]
        for group in components(o):
            if max(o.data.vertices[i].co.x for i in group)<=CUT and min(o.data.vertices[i].co.z for i in group)>3.06:continue
            keep+=group
        if len(keep)<len(o.data.vertices):
            assert keep
            trimmed+=rewrite(o,sorted(keep))
    col["原屋面区域删去旧叶/细枝点数"]=trimmed
    roof(col,M["tile"])
    g=Geometry();mx=(A+B)/2;my=(Y0+Y1)/2;w=B-A;h=Y1-Y0
    for y in (Y0+.12,Y1-.12):g.box(EDGE,M["wood"],mx,y,EAVE-.125,w-.16,.14,.22)
    for x in (A+.12,B-.12):g.box(EDGE,M["wood"],x,my,EAVE-.125,.14,h-.16,.22)
    # Rafter line ends are seated into original upper beam/cross-lattice.
    for i in range(9):
        x=A+.28+(w-.56)*i/8
        for y in (Y0+.14,Y1-.14):g.stem(RAFTER,M["wood"],(x,y,EAVE-.13),(x,my,roof_z(x,my)-.12),.055,.055,4)
    for i in range(7):
        y=Y0+.28+(h-.56)*i/6
        for x in (A+.14,B-.14):
            xx=min(B-h/2,max(A+h/2,mx));g.stem(RAFTER,M["wood"],(x,y,EAVE-.13),(xx,y,roof_z(xx,y)-.12),.055,.055,4)
    # Roof hips and ridge solid cap strips. Small decorative finial only
    # at roof ridge centre as directly visible in repair photo.
    l=A+h/2;r=B-h/2
    for x in (A,B):
        xx=l if x==A else r
        for y in (Y0,Y1):g.stem(HIP,M["cap"],(x+.04*(1 if x==A else -1),y+.04*(1 if y==Y0 else -1),EAVE+.04),(xx,my,RIDGE+.035),.085,.085,12)
    g.stem(HIP,M["cap"],(l,my,RIDGE+.04),(r,my,RIDGE+.04),.092,.092,12)
    g.stem(HIP,M["cap"],(mx,my,RIDGE+.04),(mx,my,RIDGE+.26),.092,.076,16)
    g.stem(HIP,M["cap"],(mx,my,RIDGE+.26),(mx,my,RIDGE+.285),.076,.069,16)
    for (k,m),(v,f) in g.items.items():
        if k==RAFTER:
            # Geometry.stem is closed, disconnected structural rafters.
            pass
        obj(col,P+k,v,f,m)
    bpy.context.view_layer.update();return col

def check(s):
    root=bpy.data.collections[old.ROOT];col=s.collection.children[COL]
    assert root.get(MARK)==SRC and {o.name for o in col.objects}=={P+k for k in (COVER,EDGE,RAFTER,HIP)}
    deps=bpy.context.evaluated_depsgraph_get();scol=root.children[old.STR];vcol=root.children[old.VEG]
    preserved=0
    for o in (*scol.objects,*vcol.objects):
        if ARCH not in o:continue
        arc=bpy.data.meshes[o[ARCH]];assert arc.use_fake_user
        k=o["未涉旧点数"];n=o["未涉旧面数"]
        # Later 2026 photo-backed clearance removes only actual roof-
        # colliding artificial components. Preserve this historical exact
        # audit against the complete pre-clearance mesh, not a weaker
        # signature of a reconstructed approximation. The later checker
        # separately verifies every retained point/face and zero overlap.
        historical=o.data
        if root.get("西端红瓦真实藤枝避让复核") and "瓦面避让前原网格" in o:
            historical=bpy.data.meshes[o["瓦面避让前原网格"]]
            assert historical.use_fake_user
        vs=[tuple(v.co)for v in historical.vertices[:k]]
        fs=[tuple(f.vertices)for f in historical.polygons[:n]]
        mi=[f.material_index for f in historical.polygons[:n]]
        assert digest(vs,fs,mi)==o["未涉网格SHA256"]
        preserved+=k
    r=col.objects[P+COVER];b=BVHTree.FromObject(r,deps);count=0
    for i in range(25):
        x=A+.12+(B-A-.24)*i/24
        for j in range(19):
            y=Y0+.13+(Y1-Y0-.26)*j/18
            q,n,*_=b.ray_cast(Vector((x,y,5)),Vector((0,0,-1)),2)
            assert q is not None and abs(q.z-roof_z(x,y))<.023 and n.z>.5,(x,y,q)
            q2,*_=b.ray_cast(Vector((x,y,3.30)),Vector((0,0,1)),1.3)
            assert q2 is not None and abs(q.z-q2.z-.065)<.003,(x,y,q,q2)
            count+=2
    post=scol.objects[old.name("西段",old.POST)];pv=BVHTree.FromObject(post,deps);posts=0
    for x in POST_X:
        for y in (old.YA,old.YB):
            for z in (.70,1.60,2.80):
                for dx in (-1,1):
                    q,*_=pv.ray_cast(Vector((x+dx*.25,y,z)),Vector((-dx,0,0)),.23)
                    assert q is not None and abs(abs(q.x-x)-.1575)<.0001,(x,y,z,q)
                    posts+=1
    for o in col.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.0001;bm.free()
    return dict(roofed_west_termination=1,roof_footprint_m2=round((B-A)*(Y1-Y0),2),closed_meshes=len(col.objects),new_wood_posts=4,roof_surface_and_bottom_rays=count,post_section_rays=posts,preserved_old_mesh_vertices=preserved,old_artificial_canopy_vertices_removed=col["原屋面区域删去旧叶/细枝点数"])
