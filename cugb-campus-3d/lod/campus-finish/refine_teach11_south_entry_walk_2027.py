"""B025 southeastern physical entry: documented paved connection to existing road."""
import math,bpy,bmesh
from mathutils import Vector
from refine_teach11_southeast import Face,SCOPE as DOOR_SCOPE,STAIRS_FRONT
COL="B025 · 教11东南门实景接路硬地"
MARK="教11东南门前连续灰铺装"
ROAD="residential · w437731458"
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOUTH=-95.10
NORTH=-91.10
U_SOUTH=33.96
U_NORTH=29.12
D=STAIRS_FRONT+.019
BASE=-.055
def road(layers):return next(r['polygon'][0] for r in layers['road_surfaces'] if r['key']=='w437731458')
def west(P,y):
    xs=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(P,P[1:]+P[:1]) if min(a[1],b[1])<=y<max(a[1],b[1])]
    assert len(xs)==2,(y,xs);return min(xs)
def entrance_face(layers):
    q=next(b["polygon"][0] for b in layers["buildings"] if b["key"]=="w338591561")
    for a,b in zip(q,q[1:]+q[:1]):
        f=Face(a,b)
        if 34.13<f.w<34.15 and f.n.x>.999 and f.t.y<-.999:
            assert (f.p(31.65,2.46,0)-Vector((403.2224,-96.3898,0))).length<.012
            return f
    raise AssertionError("Expected original B025 east south-facing axis")
def strip(layers):
    P=road(layers);f=entrance_face(layers)
    ys=sorted(set([SOUTH,NORTH]+[p[1] for p in P if SOUTH<p[1]<NORTH]))
    def row(y):
        t=(y-SOUTH)/(NORTH-SOUTH);i=f.p(U_SOUTH+(U_NORTH-U_SOUTH)*t,D,0)
        return (i.x,i.y), (west(P,y),y)
    for a,b in zip(ys,ys[1:]):
        ia,oa=row(a);ib,ob=row(b);yield ia,oa,ob,ib
def top(t):return -.019+(.050-.019)*t
def area(p):return abs(sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1])))*.5
def contains(p,x,y):
    return bool(sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(p,p[1:]+p[:1]))%2)
def samples(layers):
    for poly in strip(layers):
        a,b,c,d=map(Vector,poly)
        for j in (.18,.5,.82):
            for k in range(1,10):
                t=k/10;p=a.lerp(b,t).lerp(d.lerp(c,t),j)
                yield tuple(p),t
def hit(scene,g,x,y,h=.65):
    yes,p,n,j,o,m=scene.ray_cast(g,Vector((x,y,h)),Vector((0,0,-1)),distance=1.)
    assert yes,(x,y);return o,p.z
def build(scene,layers):
    assert bpy.data.collections.get(DOOR_SCOPE) and not bpy.data.collections.get(COL)
    r=scene.objects.get(ROAD);assert r and r.data.materials
    assert scene.objects.get("测试楼东南 · 三级浅灰踩面")
    blockers=[p for b in layers['buildings']+layers['road_surfaces'] for p in b['polygon']]
    g=bpy.context.evaluated_depsgraph_get();n=0
    for (x,y),t in samples(layers):
        assert any(contains(p,x,y) for p in layers['campus']) and not any(contains(p,x,y) for p in blockers),(x,y)
        o,z=hit(scene,g,x,y);assert o.name=='OSM 校园地表' and abs(z+.02)<.002,(x,y,o.name,z);n+=1
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SOURCE+"63820756/imgs/mobile_b.jpg ; "+SOURCE+"63820755/imgs/mobile_l.jpg"
    c["范围"]="东南真实三级踏面外至原斜路圆端西边，保守4m连通硬面。非新车道、未确认整院范围，原花绿、道路、门及停车线不动。"
    c["旧裸地探针"]=n
    vs=[];fs=[]
    for p in strip(layers):
        k=len(vs);vs.extend([(x,y,(top(0) if j in (0,3) else top(1)) if up else BASE) for up in (False,True) for j,(x,y) in enumerate(p)])
        fs.extend(tuple(k+i for i in f) for f in ((3,2,1,0),(4,5,6),(4,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    d=bpy.data.meshes.new(COL);d.from_pydata(vs,[],fs);d.update();d.materials.append(r.data.materials[0])
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(d);bm.free()
    o=bpy.data.objects.new(COL+" · 连续接地实体",d);c.objects.link(o);o[MARK]=True
    bpy.context.view_layer.update();return c
apply_teach11_south_entry_walk_2027=build
def check(scene,layers):
    c=bpy.data.collections.get(COL);assert c and len(c.objects)==1
    o=next(iter(c.objects));assert o.get(MARK) and o.data.materials[0]==scene.objects[ROAD].data.materials[0]
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);vol=bm.calc_volume();bm.free()
    g=bpy.context.evaluated_depsgraph_get();n=0
    for (x,y),t in samples(layers):
        q,z=hit(scene,g,x,y);assert q==o and abs(z-top(t))<.002,(x,y,q.name,z,t);n+=1
    assert int(c["旧裸地探针"])==n
    f=entrance_face(layers);P=road(layers);join=0
    for frac in (.18,.5,.82):
        u=U_SOUTH+(U_NORTH-U_SOUTH)*frac
        for d,tag in ((D-.035,"三级浅灰踩面"),(D+.025,None)):
            x,y,_=f.p(u,d,0);q,z=hit(scene,g,x,y)
            assert q==o if tag is None else q.name.endswith(tag),(x,y,q.name)
        y=SOUTH+(NORTH-SOUTH)*frac
        for dx in (-.02,.02):
            q,z=hit(scene,g,west(P,y)+dx,y)
            assert q==o if dx<0 else q.name==ROAD,(y,dx,q.name)
        join+=2
    clear=0
    for x,y in ((404,-92.5),(407,-91.5),(410,-99.2),(412,-98.2),(416,-94.0),(415,-90.8),(402,-96.4),(405,-99.5)):
        q,z=hit(scene,g,x,y);assert q!=o,(x,y,q.name);clear+=1
    return {'closed_editable_meshes':1,'area_m2':round(sum(area(p) for p in strip(layers)),2),'volume_m3':round(vol,3),'native_paving_probes':n,'door_and_road_seams':join,'old_clear_probes':clear}
check_teach11_south_entry_walk_2027=check
