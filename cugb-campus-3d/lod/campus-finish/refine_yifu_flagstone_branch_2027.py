"""Visible flagstone branch only, independently seen in official 028/b and 026/l."""
import bpy,bmesh,math,random
from mathutils import Vector
COL='逸夫南园 · 实见块石支径 2027'
BASE='逸夫南园 · 块石支径连续实体基层'
STONE='逸夫南园 · 块石支径自然板块'
MAIN='逸夫南园 · 灰石主步道与深灰贴面边'
ALLOW=(MAIN,'OSM 校园地表','B017 · 树下草地')
P=((469.4,58.),(468.85,60.05),(468.55,61.42),(468.27,63.09),(467.94,65.93),(467.88,71.12),(467.76,77.40))
W=1.48;BOT=-.027;BASE_Z=.026;TOP=.042

def stations():
    ps=list(map(Vector,P));out=[]
    for i,(a,b) in enumerate(zip(ps,ps[1:])):
        A=ps[max(0,i-1)];B=ps[min(len(ps)-1,i+2)];L=(b-a).length
        m=(b-A).normalized()*L;n=(B-a).normalized()*L;count=max(2,math.ceil(L/.44))
        for j in range(count):
            t=j/count;t2=t*t;t3=t2*t
            out.append(a*(2*t3-3*t2+1)+b*(-2*t3+3*t2)+m*(t3-2*t2+t)+n*(t3-t2))
    out.append(ps[-1]);rows=[]
    for i,p in enumerate(out):
        t=(out[min(len(out)-1,i+1)]-out[max(0,i-1)]).normalized();n=Vector((-t.y,t.x));rows.append((p,n))
    return rows

def ray(scene,p,z=.60):
    ok,q,_,_,o,_=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((*p,z)),Vector((0,0,-1)),distance=z+.12)
    return o,q.z if ok else None

def material(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.86;return m

def append_prism(v,f,mi,plan,z0,z1,mat):
    a=len(v);n=len(plan);v.extend([(q.x,q.y,z) for z in (z0,z1) for q in plan]);f.append(tuple(a+i for i in reversed(range(n))));mi.append(mat);f.append(tuple(a+n+i for i in range(n)));mi.append(mat)
    for i in range(n):
        j=(i+1)%n;f.append((a+i,a+j,a+n+j,a+n+i));mi.append(mat)
def mesh(c,name,v,f,mi,mats):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    for m in mats:me.materials.append(m)
    for p,i in zip(me.polygons,mi):p.material_index=i
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(name,me);c.objects.link(o);return o
def points(rows):
    for i,(p,n) in enumerate(rows):
        if i==len(rows)-1:p=p+(rows[i-1][0]-p).normalized()*.012
        if i==0:p=p+(rows[1][0]-p).normalized()*.012
        for a in (-.65,-.32,0,.32,.65):yield p+n*a

def build(scene,layers):
    assert not bpy.data.collections.get(COL);main=scene.objects[MAIN];rows=stations()
    for p in points(rows):
        h,z=ray(scene,p);assert h and h.name in ALLOW and -.025<z<.06,(tuple(p),h.name if h else None,z)
    # The old main path remains the top surface at the junction.
    assert all(ray(scene,rows[0][0]+rows[0][1]*a)[0]==main for a in (-.35,0,.35))
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['定位']='校方028/b真实分岔、026/l独立远景同材质块石径，41468航影林间亮带；前19m位置视觉估配，遮挡后不推测。'
    c['边界']='仅实见支径段，无灯树、无完整未知去向；主灰石路保留且顶面略高。'
    # One continuous closed base ribbon; individual top stones are closed editable components with narrow joints.
    v=[];f=[];mi=[];N=len(rows);v=[(*tuple(p+n*a),z) for z in (BOT,BASE_Z) for p,n in rows for a in (-W/2,W/2)]
    J=2*N
    for i in range(N-1):
        a=2*i;b=a+2;f.extend(((a,b,b+1,a+1),(J+a,J+a+1,J+b+1,J+b),(a,J+a,J+b,b),(a+1,b+1,J+b+1,J+a+1)));mi.extend((0,0,0,0))
    f.extend(((0,1,J+1,J),(J-2,2*J-2,2*J-1,J-1)));mi.extend((0,0))
    base=mesh(c,BASE,v,f,mi,[material('逸夫支径 · 暗灰石缝基层',(.17,.18,.15))])
    rng=random.Random(28026);v=[];f=[];mi=[]
    # Vary zig-zag dividing line, without reproducing exact individual photographed stones.
    cut=[rng.uniform(-.24,.24) for _ in rows]
    for i in range(N-1):
        p,a=rows[i];q,b=rows[i+1]
        for left in (True,False):
            L,R=(-W/2,cut[i]) if left else (cut[i],W/2)
            K,T=(-W/2,cut[i+1]) if left else (cut[i+1],W/2)
            plan=[p+a*L,p+a*R,q+b*T,q+b*K]
            center=sum(plan,Vector((0,0)))/4
            # ~1cm shared joints, flat slabs without fictitious chips.
            plan=[center+(pt-center)*.962 for pt in plan]
            append_prism(v,f,mi,plan,BASE_Z-.002,TOP,rng.randrange(3))
    mats=[material('逸夫支径 · 自然浅灰块石 '+str(i),rgb) for i,rgb in enumerate(((.47,.46,.40),(.40,.42,.37),(.50,.49,.43)))]
    stone=mesh(c,STONE,v,f,mi,mats)
    bpy.context.view_layer.update();return c

def check(scene,layers):
    c=bpy.data.collections[COL];base=c.objects[BASE];stone=c.objects[STONE];main=scene.objects[MAIN];rows=stations();n=0
    volumes=[]
    for o in (base,stone):
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);volumes.append(bm.calc_volume(signed=True));bm.free();assert volumes[-1]>0
    for p in points(rows):
        h,z=ray(scene,p);assert h in (base,stone,main) and BASE_Z-.001<z<.055,(tuple(p),h.name if h else None,z);n+=1
    for a in (-.35,0,.35):assert ray(scene,rows[0][0]+rows[0][1]*a)[0]==main
    outside=0
    for p,t in rows[7::4]:
        for k in (-1.05,1.05):
            h,z=ray(scene,p+t*k);assert h not in (base,stone),(tuple(p),k,h.name if h else None);outside+=1
    length=sum((a[0]-b[0]).length for a,b in zip(rows,rows[1:]))
    return {'editable_closed_meshes':2,'length_m':round(length,2),'nominal_width_m':W,'stone_count':2*(len(rows)-1),'actual_surface_rays':n,'main_junction_controls':3,'outside_controls':outside,'volume_m3':round(sum(volumes),3)}
apply_yifu_flagstone_branch_2027=build
check_yifu_flagstone_branch_2027=check
