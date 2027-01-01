"""Visible intact stepping-stone branch and adjacent square garden light at panorama 070.
No claimed continuation to occluded end and no reconstructed damaged tile fragments.
"""
import math
import bpy
from mathutils import Vector
from refine_miaoyuan_platform067 import ccw,mat,solid_batch
from refine_miaoyuan_platform068 import bvh,_mesh_check
from refine_miaoyuan_north_walk import pavement_at,WALK,EDGES,PARK

COL="淼园 · 070园侧踏板和方柱灯"
STONES="淼园070 · 七块完整石踏板"
POST="淼园070 · 深灰方柱灯主壳"
CAPS="淼园070 · 方柱灯底座及顶封"
PANELS="淼园070 · 两侧可辨淡色灯罩"
# Pano map x from seven-anchor affine, y translated to modeled path center
# rather than using the 10.9m inaccurate north-south diagram offset.
STATION_X=390.40375316
STATION_Y=pavement_at(STATION_X)[0]
H=1.55
B=math.radians(116.25) # official 070 north=63.75, b face center=116.25
F=(math.sin(B),math.cos(B));R=(math.cos(B),-math.sin(B))
# 070/b 2500 native pixels as 1150x600 crop at (1350,1450).
# Seven fully seen tile centers. Eighth slab enters cropped right edge; omitted.
PICKS=[(270,440),(400,365),(505,309),(650,275),(765,255),(886,235),(993,222)]
def project(u,v,h):
    x=h*(u-625)/(v-625);y=h*625/(v-625)
    return STATION_X+x*R[0]+y*F[0], STATION_Y+x*R[1]+y*F[1]
CENTERS=[project((x+1350)/2,(y+1450)/2,1.50) for x,y in PICKS]
# Dimensions fitted from fully observed first slab's four corners.
DIMS=(.59,.28)
Z=.071
BASE=project(697,855,H)
TOP=2.95
POST_W=.235
def rectangle(c,dx,dy,a=0):
    x,y=c;s,k=math.sin(a),math.cos(a)
    return [(x+u*k-v*s,y+u*s+v*k) for u,v in ((-dx/2,-dy/2),(dx/2,-dy/2),(dx/2,dy/2),(-dx/2,dy/2))]
def slab_ring(i):
    # The observed chain changes bearing gently. Orient slab's long axis
    # across local centerline, without extrapolating to other garden routes.
    p=CENTERS[max(0,i-1)];q=CENTERS[min(len(CENTERS)-1,i+1)]
    angle=math.atan2(q[0]-p[0],-(q[1]-p[1]))
    return rectangle(CENTERS[i],*DIMS,angle)
def apply_miaoyuan_stepping070(scene,layers=None):
    assert not bpy.data.collections.get(COL)
    assert all(scene.objects.get(n) for n in (WALK,PARK,*EDGES))
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["证据"]="校方070/b原图下右、同站070/l侧视；069/l独立园灯类型。"
    c["定位"]="070路径园侧边线与原北步道实际几何拟配；官网沙盘x，y锚定原已建步道；非测绘。"
    c["范围"]="完整可见7块踏板及其旁一根方柱灯，止于图幅边，未补遮挡连接，不画碎瓷砖。"
    solid_batch(c,STONES,[slab_ring(i) for i in range(7)],.023,Z,mat("淼园070 · 完整浅色石踏板",(.48,.48,.45)))
    solid_batch(c,POST,[rectangle(BASE,POST_W,POST_W)],.05,TOP-.045,mat("淼园070 · 方柱暗灰哑面",(.075,.079,.078)))
    solid_batch(c,CAPS,[rectangle(BASE,.30,.30)],.024,.068,mat("淼园070 · 灯座石灰暗灰",(.13,.13,.12)))
    solid_batch(c,"淼园070 · 方柱灯顶盖",[rectangle(BASE,POST_W+.014,POST_W+.014)],TOP-.045,TOP,mat("淼园070 · 暗灰顶盖",(.085,.09,.085)))
    x,y=BASE
    # Two directly visible vertical panes, each on its own adjacent face;
    # do not claim the occluded faces have the same configuration.
    w=POST_W/2
    solid_batch(c,PANELS,[rectangle((x-w-.003,y),.012,.105),
                         rectangle((x,y+w+.003),.105,.012)],1.26,TOP-.23,
                mat("淼园070 · 乳灰浅灯罩（不模拟照度）",(.55,.58,.55)))
    return c

def check_miaoyuan_stepping070(scene,layers=None):
    c=bpy.data.collections[COL];assert len(c.objects)==5
    bpy.context.view_layer.update()
    for o in c.objects:_mesh_check(o)
    def ray(t,p,h=4):return t.ray_cast(Vector((*p,h)),Vector((0,0,-1)),h+.1)[0]
    new={o.name:bvh(o) for o in c.objects}
    grass=bvh(scene.objects[PARK]);walk=bvh(scene.objects[WALK]);edges=[bvh(scene.objects[n]) for n in EDGES]
    count=0
    for i,center in enumerate(CENTERS):
        for q in [center]+[tuple((a+b)/2 for a,b in zip(center,v)) for v in slab_ring(i)]:
            assert ray(new[STONES],q) and abs(ray(new[STONES],q).z-Z)<1e-5
            assert ray(grass,q) is not None and ray(walk,q) is None
            count+=1
    # Gaps remain actual grass between the slabs, not continuous paving.
    for a,b in zip(CENTERS,CENTERS[1:]):
        m=tuple((x+y)/2 for x,y in zip(a,b))
        assert ray(new[STONES],m) is None and ray(grass,m) is not None
    # New object bounds never collide with the established north walk/curb.
    for t in new.values():
        assert not t.overlap(walk)
        assert not any(t.overlap(ed) for ed in edges)
    old_probes=0
    for x in (389.5,390.5,391.5,392.5,393.5,394.5):
        y,w=pavement_at(x)
        for u in (0,-.30*w,.30*w):
            q=(x,y+u)
            h=ray(walk,q)
            assert h and abs(h.z-.073)<.001
            assert all(ray(t,q) is None for t in new.values())
            old_probes+=1
    assert ray(grass,BASE) and ray(walk,BASE) is None
    assert abs(ray(new["淼园070 · 方柱灯顶盖"],BASE).z-TOP)<1e-5
    # Each pale face is hit independently from outside the cabinet.
    x,y=BASE;w=POST_W/2
    for origin,d in ((Vector((x-w-.20,y,2.08)),Vector((1,0,0))),
                     (Vector((x,y+w+.20,2.08)),Vector((0,-1,0)))):
        h=new[PANELS].ray_cast(origin,d,.35)[0]
        assert h and (h-origin).length<.22
    near=[]
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render or o.name in c.objects:continue
        if not (o.name.startswith('树干 ') or o.name=='自然分枝树干' or o.name.startswith('淼园') or o.name.startswith("校园长椅 ·") or o.name.startswith("分段绿篱")):continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box];xx,yy,zz=zip(*bb)
        if max(xx)<389 or min(xx)>395 or max(yy)<269 or min(yy)>275:continue
        t=bvh(o)
        for n in new.values(): assert not n.overlap(t),('existing overlap',o.name)
        if o.name.startswith('树干 ') or o.name=='自然分枝树干':
            for v in o.data.vertices:
                p=o.matrix_world@v.co
                if 389<=p.x<=395 and 269<=p.y<=275 and p.z<.35:
                    assert all(ray(n,(p.x,p.y)) is None for n in new.values()),('trunk footprint',o.name,tuple(p))
        near.append(o.name)
    assert len(near)>=3
    return {'editable_meshes':5,'visible_slabs':7,'slab_surface_probes':count,'gaps':6,
            'old_walk_probes':old_probes,'lamp_faces':2,'nearby_old_meshes':len(near),
            'branch_length_m_approx':round(sum(math.dist(a,b) for a,b in zip(CENTERS,CENTERS[1:])),2)}
