"""Three northern landmark conifers, confirmed from 2023 and 2024–26 photos."""
import hashlib,math,random,struct
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_summer_plaza import Geometry,mat

COL="夏日广场北缘 · 三株实景塔形常绿乔木"
SRC=("校方103/6664815 b、099/6664819 b、098/6664820 l；2024书画展46927、"
     "2026实验室安全文化月52377和材料文化节52964；Esri Wayback 34007/41468/49999。"
     "冠形、三株相对次序及北侧位置有证；位置和尺寸为影像估配，非测绘。")
OLD="04 · 树池及周边绿化"
ORIGINAL_ROOTS=((-31.7,223.1),(-21.,223.2))
# Three stable aerial crown maxima; trees' northern feet constrained to
# current platform edge (not canopy top centres; view displacement).
TREES=((-32.25,225.18,9.65,2.48),(-26.75,225.70,10.30,2.26),(-21.20,225.91,9.30,1.78))
SOURCE_SUFFIX=" · 原南北六树占位备份"
PREFIX="夏广北缘常绿树 · "

def sha(mesh):
    h=hashlib.sha256()
    for v in mesh.vertices:h.update(struct.pack('<3f',*v.co))
    for f in mesh.polygons:h.update(struct.pack('<I',len(f.vertices))+struct.pack('<'+'I'*len(f.vertices),*f.vertices))
    return h.hexdigest()

def partition(mesh):
    # Existing deterministic Geometry stem/leaf/stone meshes have no
    # connectivity crossing this empty band between the two north-row
    # placeholders and the four independent other trees. Do not edit
    # individual branches/leaves or move any of the four surviving trees.
    keep=[i for i,v in enumerate(mesh.vertices) if v.co.y<220]
    rem=set(range(len(mesh.vertices)))-set(keep)
    assert keep and rem
    for f in mesh.polygons:
        n=sum(i in rem for i in f.vertices)
        assert n in (0,len(f.vertices)),("Unexpected cross-tree face",mesh.name,f.index)
    # Only the two old northern placeholder trees, including old square pits.
    for i in rem:
        p=mesh.vertices[i].co
        assert min(math.hypot(p.x-x,p.y-y)for x,y in ORIGINAL_ROOTS)<3.3,(mesh.name,p)
    ids={j:i for i,j in enumerate(keep)}
    vs=[tuple(mesh.vertices[i].co) for i in keep]
    fs=[tuple(ids[i]for i in f.vertices)for f in mesh.polygons if f.vertices[0]not in rem]
    ms=[(f.material_index,f.use_smooth)for f in mesh.polygons if f.vertices[0]not in rem]
    return vs,fs,ms,len(rem)

def replace_old():
    old=bpy.data.collections[OLD]
    assert len(old.objects)==8,[(o.name,len(o.data.vertices))for o in old.objects]
    for o in old.objects:
        assert o.type=="MESH" and o.matrix_world.to_3x3().is_identity and abs(o.matrix_world.translation.x)<1e-6 and abs(o.matrix_world.translation.y)<1e-6,(o.name,o.matrix_world)
        assert not o.get("北缘占位部分移除")
        src=o.data
        vs,fs,ms,n=partition(src)
        src.name=o.name+SOURCE_SUFFIX;src.use_fake_user=True
        new=bpy.data.meshes.new(o.name+" · 保留原四树");new.from_pydata(vs,[],fs);new.update()
        for m in src.materials:new.materials.append(m)
        for f,(mi,smooth) in zip(new.polygons,ms):f.material_index=mi;f.use_smooth=smooth
        o.data=new
        o["北缘占位部分移除"]=n;o["旧完整网格SHA256"]=sha(src);o["旧保留网格SHA256"]=sha(new)
        o["依据"]=SRC

def surface(scene,x,y):
    d=bpy.context.evaluated_depsgraph_get()
    yes,p,no,ii,ob,_=scene.ray_cast(d,Vector((x,y,1.0)),Vector((0,0,-1)),distance=1.2)
    assert yes and -.03<=p.z<=.65,(x,y,p,ob)
    return p.z,ob.name

def material_set():
    bark=mat(PREFIX+"灰褐粗皮",(.27,.23,.17),(.12,.10,.075),14,.012,.93)
    white=mat(PREFIX+"白涂树基",(.73,.72,.66),(.48,.46,.42),16,.005,.94)
    leaves=[mat(PREFIX+"鳞针扇枝 "+str(i),light,dark,29,.0015,.90) for i,(light,dark) in enumerate((
       ((.18,.255,.116),(.074,.12,.05)),((.225,.29,.142),(.092,.144,.068)),
       ((.30,.345,.184),(.13,.188,.077)),((.25,.303,.15),(.105,.164,.064))))]
    return bark,white,leaves

def spray(g,key,m,p,ang,length,width,rise):
    # Small, tapered, irregularly folded foliar spray with five actual
    # faces, not a sprite, ellipsoid canopy or texture. Repeated sprigs
    # form the dense irregular pyramidal silhouette at building scale.
    u=Vector((math.cos(ang),math.sin(ang),rise));u.normalize()
    n=Vector((-math.sin(ang),math.cos(ang),0))
    z=u.cross(n).normalized()
    a=Vector(p)
    vs=[a,a+u*length*.25+n*width*.5,a+u*length*.66+n*width*.37,
        a+u*length,a+u*length*.69-n*width*.32,a+u*length*.27-n*width*.48,
        a+u*length*.51+z*width*.22]
    g.add(key,m,vs,[(i,(i+1)%6,6)for i in range(6)])

def envelope(t):
    # Relative height from lower crown to tip, image-derived proportions.
    if t<.20:return .55+2.25*t
    if t<.34:return 1.-.30*(t-.20)/.14
    return .70*(max(0,1-t)/.66)**.86

def plant(c,index,x,y,base,h,r,bark,white,leaves):
    rng=random.Random(512290+index*73)
    g=Geometry();key=f"{PREFIX}{index:02d} · "
    root=Vector((x,y,base-.012))
    def axis(z):return root+Vector((.07*math.sin(z*.70+index),.065*math.sin(z*1.1),z))
    # Stem tapers and persists from white-painted base to leader.
    g.stem(key+"白涂树基",white,root,axis(.82),.155,.122,12)
    for j in range(14):
        a=.82+(h-.82)*j/14;b=.82+(h-.82)*(j+1)/14
        g.stem(key+"真实树干与分枝",bark,axis(a),axis(b),.122*(1-a/h)**.70+.008,.122*max(0,1-b/h)**.70+.007,10)
    start=1.03
    levels=21
    for lev in range(levels):
      t=(lev+.6)/levels;z=start+(h-start-.22)*t
      er=r*envelope(t)
      for j in range(9 if lev<15 else 6):
        a=lev*2.39996+j*math.tau/(9 if lev<15 else 6)+rng.uniform(-.16,.16)
        L=er*rng.uniform(.76,1.02)
        a0=axis(z+rng.uniform(-.13,.13))
        tip=a0+Vector((math.cos(a)*L,math.sin(a)*L,rng.uniform(.04,.36)*(1-t)))
        mid=a0.lerp(tip,.55)+Vector((0,0,-.10*(1-t)))
        g.stem(key+"真实树干与分枝",bark,a0,mid,.028*(1-t)+.007,.015*(1-t)+.003,6)
        g.stem(key+"真实树干与分枝",bark,mid,tip,.015*(1-t)+.003,.003,5)
        for k in range(7):
          q=mid.lerp(tip,k/6)
          aa=a+rng.choice((-1,1))*rng.uniform(.48,1.16)
          side=(.12+.25*(1-t))*rng.uniform(.65,1.35)
          end=q+Vector((math.cos(aa)*side,math.sin(aa)*side,rng.uniform(.02,.22)))
          g.stem(key+"真实树干与分枝",bark,q,end,.006,.002,5)
          for s in range(17):
            pp=q.lerp(end,rng.uniform(.10,1.0))+Vector((rng.uniform(-.10,.10),rng.uniform(-.10,.10),rng.uniform(-.115,.13)))
            aa2=aa+rng.uniform(-1.10,1.10)
            spray(g,key+"真实鳞叶状枝簇",leaves[(lev+j+k+s)%len(leaves)],pp,aa2,rng.uniform(.10,.28)*(1-.35*t),rng.uniform(.08,.18)*(1-.3*t),rng.uniform(-.75,.95))
      # Dense interior volume (same geometric sprays, not hollow outer shells).
      for j in range(650 if t<.78 else 340):
        a=rng.uniform(0,math.tau);rho=er*rng.random()**.48*.88
        pp=axis(z)+Vector((rho*math.cos(a),rho*math.sin(a),rng.uniform(-.28,.28)))
        spray(g,key+"真实鳞叶状枝簇",leaves[(lev+j)%4],pp,a+rng.uniform(-1.7,1.7),rng.uniform(.12,.31)*(1-.35*t),rng.uniform(.085,.19)*(1-.35*t),rng.uniform(-.85,.9))
    for j in range(360):
        t=rng.uniform(.91,1);a=rng.uniform(0,math.tau);rr=r*(1-t)*rng.uniform(.15,.9)
        p=axis(h*t)+Vector((rr*math.cos(a),rr*math.sin(a),0))
        spray(g,key+"真实鳞叶状枝簇",leaves[j%4],p,a,rng.uniform(.08,.15),rng.uniform(.055,.09),rng.uniform(.35,.85))
    for ob in g.flush(c):
        ob["依据"]=SRC;ob["估配定位"]=list((x,y,base,h,r));ob["植株序号"]=index

def apply(scene):
    assert COL not in bpy.data.collections
    bpy.context.window.scene=scene
    replace_old();bpy.context.view_layer.update()
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SRC;c["范围"]="只替换原北侧两株阔叶示意和树池，四株无关原树保留；三株北缘塔形真乔木，不建无证北缘阶或临时展板。"
    mats=material_set()
    for i,(x,y,h,r) in enumerate(TREES,1):
        z,ground=surface(scene,x,y)
        p=bpy.data.collections.new(f"{PREFIX}{i:02d}")
        c.children.link(p);p["依据"]=SRC;p["落地面"]=ground;p["落地Z"]=z;p["估配位置"]=list((x,y,h,r))
        plant(p,i,x,y,z,h,r,*mats)
    bpy.context.view_layer.update()
    return c

def check(scene):
    c=bpy.data.collections[COL]
    assert len(c.children)==3
    old=bpy.data.collections[OLD];removed=kept=0
    for o in old.objects:
        src=bpy.data.meshes[o.name+SOURCE_SUFFIX];assert src.use_fake_user and sha(src)==o["旧完整网格SHA256"]
        vs,fs,ms,n=partition(src)
        assert len(o.data.vertices)==len(vs) and len(o.data.polygons)==len(fs)
        assert all(tuple(v.co)==q for v,q in zip(o.data.vertices,vs))
        assert all(tuple(f.vertices)==q for f,q in zip(o.data.polygons,fs))
        assert all((f.material_index,f.use_smooth)==m for f,m in zip(o.data.polygons,ms))
        assert [m.name for m in src.materials]==[m.name for m in o.data.materials]
        assert sha(o.data)==o["旧保留网格SHA256"] and n==o["北缘占位部分移除"]
        removed+=n;kept+=len(vs)
    bpy.context.window.scene=scene;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
    tips=[];probes=0;counts=[]
    for i,(x,y,h,r) in enumerate(TREES,1):
        p=c.children[f"{PREFIX}{i:02d}"];z=p["落地Z"]
        assert len(p.objects)==6,[(o.name,len(o.data.vertices))for o in p.objects]
        stem=next(o for o in p.objects if o.name.endswith("白涂树基"))
        branches=next(o for o in p.objects if o.name.endswith("真实树干与分枝"))
        leaves=[o for o in p.objects if "真实鳞叶状枝簇"in o.name]
        assert len(leaves)==4 and all(len(o.data.polygons)>5000 for o in leaves)
        assert z-.045<min(v.co.z for v in stem.data.vertices)<=z
        assert abs(max(v.co.z for v in stem.data.vertices)-(z+.82))<.05
        assert abs(max(v.co.z for v in branches.data.vertices)-(z+h))<.09
        maxz=max(v.co.z for o in leaves for v in o.data.vertices)
        assert z+h-.16<=maxz<=z+h+.22
        tips.append(round(maxz,2));counts.append(sum(len(o.data.polygons)for o in leaves))
        for ob in (stem,branches):
            bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_manifold for e in bm.edges);bm.free()
        b=BVHTree.FromObject(stem,d)
        for th in [j*math.tau/12 for j in range(12)]:
            origin=Vector((x+.38*math.cos(th),y+.38*math.sin(th),z+.4))
            hit,*_=b.ray_cast(origin,Vector((-math.cos(th),-math.sin(th),0)),.60)
            assert hit is not None;probes+=1
        bb=[BVHTree.FromObject(o,d)for o in leaves]
        # Real dense crown, measured internally from downward rays through
        # low/middle footprint. Not simply a cylindrical or bbox assertion.
        strikes=0
        for dx in (-.6,-.3,0,.3,.6):
          for dy in (-.6,-.3,0,.3,.6):
            q=Vector((x+dx*r,y+dy*r,z+h+.5))
            if any(v.ray_cast(q,Vector((0,0,-1)),h)[0]is not None for v in bb):strikes+=1
        assert strikes>=20,(i,strikes)
        probes+=strikes
        assert all(o.get("依据")==SRC and o.type=="MESH" for o in p.objects)
    return dict(real_conifers=3,mesh_objects=len(c.all_objects),removed_two_placeholder_vertices=removed,preserved_four_tree_vertices=kept,foliage_faces=counts,apex_z_m=tips,physical_stem_and_crown_probes=probes,full_old_meshes_retained_as_hidden_datablocks=True)
