"""B014 independently observed tripartite flat roof and continuous narrow rim.
Roof colours from latest greyscale-looking aerial; no unmeasured changes to shell levels.
"""
import bpy,bmesh,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='B014 · 学14楼三段平屋面与薄屋缘'
POLY=((31.291,227.424),(33.088,168.005),(1.731,167.072),(1.271,182.237),(17.855,182.725),(16.999,211.247),(1.183,210.775),(.71,226.507))
P=[Vector(x) for x in POLY];A=P[1];N=(P[0]-A).normalized();W=Vector((-N.y,N.x)); Z=Vector((0,0,1))
CUTS=(16.7,41.0) # nominal positions northward from SE corner; not surveyed
WIDTH=.23; HEIGHT=.16; SKIN=.016
SRC='Esri Wayback 34007/41468/49999/12718, z19 (431577,198502–198503); 49999 2025-04-23 and 12718 2026-01-11. Ground view 2026-05-12 https://www.cugb.edu.cn/u/cms/www/202605/13161042jn2e.jpg; official panorama 104.'

def area(poly):return sum(a.x*b.y-b.x*a.y for a,b in zip(poly,poly[1:]+poly[:1]))/2

def inset(poly,d):
    orientation=1 if area(poly)>0 else -1;out=[]
    for i,b in enumerate(poly):
        a=poly[i-1];c=poly[(i+1)%len(poly)];q=(b-a).normalized();r=(c-b).normalized();n=Vector((-q.y,q.x))*orientation;m=Vector((-r.y,r.x))*orientation
        # two parallel offsets, line intersection by 2-D determinant
        den=q.x*r.y-q.y*r.x; assert abs(den)>.2
        diff=(m-n)*d;t=(diff.x*r.y-diff.y*r.x)/den;out.append(b+n*d+q*t)
    return out

def coord(v):return (v-A).dot(N)

def clip(poly,cut,keep_low):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        x,y=coord(a)-cut,coord(b)-cut; ia=(x<=1e-8) if keep_low else (x>=-1e-8);ib=(y<=1e-8) if keep_low else (y>=-1e-8)
        if ia:out.append(a.copy())
        if ia!=ib:out.append(a+(b-a)*(x/(x-y)))
    assert len(out)>=3
    return out

def original(scene):
    r,=[o for o in scene.objects if (o.get('档案编号'),o.get('地图ID'))==('B014','w244249225')];assert r.type=='MESH'
    vs=[r.matrix_world@v.co for v in r.data.vertices];top=max(v.z for v in vs);assert abs(top-15.24)<.02
    for q in P:assert min((Vector((v.x,v.y))-q).length for v in vs)<.025,(r.name,q)
    return r,top

def signature(r):
    return hashlib.sha256(repr((tuple(tuple(round(x,7) for x in (r.matrix_world@v.co)) for v in r.data.vertices),tuple((tuple(p.vertices),p.material_index) for p in r.data.polygons),tuple(s.material.name if s.material else '' for s in r.material_slots))).encode()).hexdigest()

def material(name,c):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.93;return m

def mesh(c,name,verts,faces,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.materials.append(mat)
    o=bpy.data.objects.new(name,me);c.objects.link(o);o['档案关联']='B014/w244249225';o['来源']=SRC;return o

def point(v,z):return (v.x,v.y,z)

def slab(c,name,poly,z0,z1,mat):
    n=len(poly);verts=[point(v,z) for z in (z0,z1) for v in poly];faces=[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)];return mesh(c,name,verts,faces,mat)

def ring(c,name,outer,inner,z0,z1,mat):
    n=len(outer);v=[point(p,z) for z in (z0,z1) for ring in (outer,inner) for p in ring];f=[]
    for i in range(n):
        j=(i+1)%n;f.extend(((i,j,j+n,i+n),(i+2*n,i+3*n,j+3*n,j+2*n),(i,i+2*n,j+2*n,j),(i+n,j+n,j+3*n,i+3*n)))
    return mesh(c,name,v,f,mat)

def parts():
    inner=inset(P,WIDTH);return inner,(clip(inner,CUTS[0],True),clip(clip(inner,CUTS[0],False),CUTS[1],True),clip(inner,CUTS[1],False))

def apply(scene,parent=None,layers=None):
    root,top=original(scene);assert bpy.data.collections.get(COL) is None
    c=bpy.data.collections.new(COL);(parent if parent is not None else scene.collection).children.link(c);c['来源']=SRC;c['旧屋壳签名']=signature(root);c['估设']='仅三块屋面颜色与窄连续轮廓边，现有基准平顶不改变；16mm表皮与160mm薄屋缘为显示估配非测绘。无高度差估计、屋面设备或屋内工程。'
    inner,fields=parts();light=material('B014 · 2026 平屋面浅灰',(.30,.32,.31));dark=material('B014 · 2026 平屋面中央中灰',(.24,.26,.25));rim=material('B014 · 深灰屋缘',(.125,.140,.139))
    for poly,name,m in zip(fields,('南翼','中央连接段','北翼'),(light,dark,light)):
        slab(c,'B014 · '+name+'屋面表皮',poly,top,top+SKIN,m)
    ring(c,'B014 · 完整八边形薄屋缘',P,inner,top,top+HEIGHT,rim);bpy.context.view_layer.update();return c

def inside(p,poly):
    # even/odd ray; rings are validated separately.
    return sum((a.y>p.y)!=(b.y>p.y) and p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x for a,b in zip(poly,poly[1:]+poly[:1]))%2==1

def bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],all_triangles=False)

def check(scene,layers=None):
    root,top=original(scene);c=bpy.data.collections[COL];assert c['旧屋壳签名']==signature(root);assert len(c.objects)==4
    inner,fields=parts();assert abs(sum(abs(area(x)) for x in fields)-abs(area(inner)))<.007;assert abs(area(P))-abs(area(inner))>30
    new=[]
    for o in c.objects:
        assert o.type=='MESH' and not o.modifiers and not o.hide_render and not o.hide_get()
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,(o.name,bm.calc_volume(signed=True))
        finally:bm.free()
        new.append((o,bvh(o)))
    # actual real ray coverage and exterior no-spill; polygons have no overlap away from exact seams.
    valid=0;outside=0;rim=0;byfield=[0]*3; actual=0;dg=bpy.context.evaluated_depsgraph_get();old=bvh(root)
    for xi in range(-1,70):
        for yi in range(-1,124):
            p=Vector((.25+xi*.49,166.25+yi*.50));is_outer=inside(p,P);is_inner=inside(p,inner)
            # exact seam/edge floating precision excluded only inside 1cm.
            dist=min(abs((b-a).normalized().cross(p-a)) for po in (P,inner) for a,b in zip(po,po[1:]+po[:1]));
            if dist<.009 or min(abs(coord(p)-x) for x in CUTS)<.009:continue
            hits=[(o,b.ray_cast(Vector((p.x,p.y,top+1)),-Z,2)[0]) for o,b in new];hits=[(o,x) for o,x in hits if x is not None]
            if not is_outer:assert not hits,(p,hits);outside+=1;continue
            assert len(hits)==1,(p,hits)
            o,x=hits[0]
            if (xi%5==0 and yi%5==0):
                old_hit=old.ray_cast(Vector((p.x,p.y,top+1)),-Z,2)[0];assert old_hit is not None and abs(old_hit.z-top)<.002,(p,old_hit)
                ok,hit,_,_,obj,_=scene.ray_cast(dg,Vector((p.x,p.y,top+.6)),-Z,distance=1.)
                assert ok and obj==o and abs(hit.z-x.z)<.002,(p,hit,obj,o.name);actual+=1
            if not is_inner:assert '薄屋缘' in o.name and abs(x.z-top-HEIGHT)<.002;rim+=1
            else:
                i=0 if coord(p)<CUTS[0] else 1 if coord(p)<CUTS[1] else 2;assert ('南翼','中央连接段','北翼')[i] in o.name and abs(x.z-top-SKIN)<.002;byfield[i]+=1
            valid+=1
    assert all(n>650 for n in byfield) and rim>100 and outside>500 and actual>100,(byfield,rim,outside)
    # each physical original building mesh below original top remains exact; no elevated original overlap.
    return {'roof_closed_meshes':4,'area_total_m2':round(abs(area(P)),3),'rim_plan_m2':round(abs(area(P))-abs(area(inner)),3),'fields_m2':[round(abs(area(p)),3) for p in fields],'field_rays':byfield,'rim_rays':rim,'actual_scene_and_old_support_rays':actual,'outside_rays':outside,'actual_roof_top':top,'new_estimated_rim_top':top+HEIGHT,'old_shell_unchanged':signature(root)}
