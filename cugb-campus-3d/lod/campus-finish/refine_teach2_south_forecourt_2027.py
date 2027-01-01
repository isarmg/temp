"""B009 south door apron and link to existing B008/B009 lane, evidence-bounded."""
import bpy,bmesh,math
from mathutils import Vector
from refine_teaching_lane import PAVERS,EDGES,tiling
COL="B009 · 教2南门至夹道西口实景连续石板"
MARK="教2南院实景连通铺地"
ROAD="residential · w437731460"
OLD="教2 · 南院石铺局部衔接"
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
BASE=-.027
X0=393.12;XK=409.40;X1=436.80
Y0=179.849;YS=178.00;YN=180.72
TOP=.050
def polygon(layers):
    return next(r['polygon'][0] for r in layers['road_surfaces'] if r['key']=='w437731460')
def edge(P,y):
    xs=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(P,P[1:]+P[:1]) if min(a[1],b[1])<=y<max(a[1],b[1])]
    if y==max(p[1] for p in P):return max(p[0] for p in P if p[1]==y)
    assert len(xs)>=2,(y,xs)
    return max(xs)
def main_north(x):return 184.331+(x-X0)*.03262
def top(x,part):
    if part<2:return TOP
    # Match already-verified old 2026 lane's western JOIN elevation.
    if x<=435.50:return TOP
    if x<=436.35:return TOP+(-.0198-TOP)*(x-435.50)/.85
    return -.0198+.0008*(x-436.35)/.45
def rings(layers):
    P=polygon(layers)
    # Main entrance platform remains on original step; this is the ground
    # between its front edge and actual mapped road cap.
    yield 0,[(X0,Y0),(XK,Y0),(XK,main_north(XK)),(X0,main_north(X0))]
    ys=sorted(set([YS,Y0]+[p[1] for p in P if YS<p[1]<Y0]))
    # Right-hand turn from the actual road cap; use the GIS polygon, not
    # a detached straight approximation through the rounded road end.
    yield 1,[(edge(P,YS),YS),(XK,YS),(XK,Y0)]+[(edge(P,y),y) for y in reversed(ys[1:])]
    # Continuous link under the already mapped southern green bed.
    for a,b in ((XK,435.50),(435.50,436.35),(436.35,X1)):
        yield 2,[(a,YS),(b,YS),(b,YN),(a,YN)]
def area(p):return abs(sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1])))/2
def contains(p,x,y):
    return bool(sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(p,p[1:]+p[:1]))%2)
def hit(s,x,y,g=None):
    if g is None:g=bpy.context.evaluated_depsgraph_get()
    h,p,n,i,o,m=s.ray_cast(g,Vector((x,y,.85)),Vector((0,0,-1)),distance=1.)
    assert h,(x,y);return o,p.z
def samples(layers):
    for part,p in rings(layers):
        for i in range(1,math.ceil((max(x for x,y in p)-min(x for x,y in p))/.48)):
            x=min(x for x,y in p)+i*.48
            for j in range(1,math.ceil((max(y for x,y in p)-min(y for x,y in p))/.48)):
                y=min(y for x,y in p)+j*.48
                if contains(p,x,y):yield part,x,y
def use_material(scene):
    o=scene.objects.get(PAVERS);assert o and o.data.materials
    return o.data.materials[0]
def build(scene,layers):
    assert not bpy.data.collections.get(COL)
    assert scene.objects.get(OLD) and scene.objects.get(PAVERS) and scene.objects.get(ROAD)
    roots=[o for o in scene.objects if o.get("档案编号")=="B009"];assert len(roots)==1 and roots[0].get("地图ID")=="w171762556"
    count=0;dg=bpy.context.evaluated_depsgraph_get()
    for part,x,y in samples(layers):
        o,z=hit(scene,x,y,dg)
        assert o.name=='OSM 校园地表' and abs(z+.02)<.002,(part,x,y,o.name,z)
        count+=1
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["原裸地探针"]=count
    c["实景"]=SOURCE+"63820733/imgs/mobile_b.jpg ; "+SOURCE+"63820734/imgs/mobile_f.jpg ; https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml"
    c["范围"]="保守补教2南门旧短台接到原北行斜路终端、再至原2026夹道西端的连续浅灰石板。保持原路、草带、四樱树、门台及未知广场外缘。坐标估配非测绘。"
    mat=use_material(scene)
    for k,(part,p) in enumerate(rings(layers)):
        n=len(p);v=[(x,y,top(x,part) if h else BASE) for h in (0,1) for x,y in p]
        fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        d=bpy.data.meshes.new(COL+' · '+str(k));d.from_pydata(v,[],fs);d.update();d.materials.append(mat)
        bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges);assert bm.calc_volume(signed=True)>0;bm.to_mesh(d);bm.free()
        o=bpy.data.objects.new(COL+' · '+('南门实景石铺' if part==0 else '道路圆端接驳' if part==1 else '东向原夹道接驳'),d);c.objects.link(o);o[MARK]=True
    bpy.context.view_layer.update();return c
apply_teach2_south_forecourt_2027=build
def check(scene,layers):
    c=bpy.data.collections.get(COL);assert c and len(c.objects)==5
    n=0;vol=0;dg=bpy.context.evaluated_depsgraph_get()
    for o in c.objects:
        assert o.get(MARK) and o.data.materials[0]==use_material(scene)
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);vol+=bm.calc_volume();bm.free()
    for part,x,y in samples(layers):
        o,z=hit(scene,x,y,dg);assert o.get(MARK) and abs(z-top(x,part))<.001,(part,x,y,o.name,z);n+=1
    assert n==c["原裸地探针"]
    clear=0
    for x,y in [(395,185),(402,185),(408,185),(416,182.5),(420,183.5),(426,183.5),(430,182.5),(402,178.5),(402,177.5),(437.3,179),(436.95,180),(420,177.4),(430,181.3),(392.2,183)]:
        o,z=hit(scene,x,y,dg);assert not o.get(MARK),(x,y,o.name,z);clear+=1
    seam=0
    for x,y in [(XK-.01,180.2),(XK+.01,180.2),(XK-.01,178.9),(XK+.01,178.9),(435.49,179),(435.51,179),(436.34,179),(436.36,179),(436.79,179),(436.81,179)]:
        o,z=hit(scene,x,y,dg);assert o.get(MARK) or o.name in (PAVERS,EDGES),(x,y,o.name,z);seam+=1
    return {'closed_meshes':5,'area_m2':round(sum(area(p) for _,p in rings(layers)),2),'volume_m3':round(vol,3),'native_pavement_probes':n,'old_clear_controls':clear,'seam_controls':seam}
check_teach2_south_forecourt_2027=check
