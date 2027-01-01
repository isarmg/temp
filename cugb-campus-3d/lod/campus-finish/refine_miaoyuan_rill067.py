"""Part of the visible curved rill immediately north of Miaoyuan platform 067.
No claims about construction depth, hydraulic continuity or present water level.
Original 067 platform and all existing ground/trees are untouched.
"""
import math
import bpy
from mathutils import Vector
from refine_miaoyuan_platform067 import ccw, mat, solid_batch, PANO, F, R
from refine_miaoyuan_platform068 import bvh, _mesh_check

COL='淼园 · 067北侧实见曲渠'
BED='淼园067 · 北侧弧渠深灰底'
COPING='淼园067 · 北侧双深灰压边'
WATER='淼园067 · 实见反光水面示意'
# 1250-square 067/f photograph. Far bank points at water/stone edge.
# Final numbers are nominal cross-section widths in metres, constrained by
# the orthoprojected near edge and the already-registered 067 plaza.
PIX=[(100,735,.90),(200,754,.80),(320,765,.69),(450,766,.55),
     (620,763,.48),(780,752,.67),(880,734,.84),(937,708,1.02),(937,690,.93)]
H=1.65
PAD=.115
LOW=.026
BOTTOM=.043
WATER_Z=.064
TOP=.132
FAR=[]
for u,v,w in PIX:
    y=H*625/(v-625); x=(u-625)*H/(v-625)
    FAR.append((PANO[0]+x*R[0]+y*F[0],PANO[1]+x*R[1]+y*F[1],w))

def trace():
    """Smooth photographed edge, exact interpolated knots; no curve extrapolation."""
    v=[Vector(p) for p in FAR]
    res=[]
    for i in range(len(v)-1):
        p0=v[max(i-1,0)];p1=v[i];p2=v[i+1];p3=v[min(i+2,len(v)-1)]
        for j in range(8):
            t=j/8
            p=.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
            res.append(tuple(p))
    res.append(tuple(v[-1]))
    return res
TRACK=trace()

def edge(f):
    xy=[Vector(t[:2]) for t in TRACK]
    normals=[]
    for a,b in zip(xy,xy[1:]):
        d=(b-a).normalized()
        normals.append(Vector((d.y,-d.x)))
    out=[]
    for i,p in enumerate(xy):
        if i==0:n=normals[0];factor=1.
        elif i==len(xy)-1:n=normals[-1];factor=1.
        else:
            n=(normals[i-1]+normals[i]).normalized()
            factor=min(1.2,1/max(.8,n.dot(normals[i])))
        out.append(tuple(p+f*TRACK[i][2]*factor*n))
    return out

def band(lo,hi):
    # f=0 far coping, f=1 near coping; proportions, not survey measurements.
    return ccw(edge(lo)+edge(hi)[::-1])

def apply_miaoyuan_rill067(scene,layers=None):
    assert not bpy.data.collections.get(COL)
    assert scene.objects.get('花园 · 原边界草皮') and scene.objects.get('淼园067 · 连续石板平台')
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['定位']='校方067/f 原生全景，沿既有068/067报告的七锚配准。2022竣工照片支持淼园水与曲渠。'
    c['边界']='地面投影估配；仅可识别片段，视觉水面，不宣称槽深、运行、连通或现时水位。'
    solid_batch(c,BED,[band(0,1)],LOW,BOTTOM,mat('淼园067 · 深灰渠底',(.041,.043,.043)))
    solid_batch(c,COPING,[band(0,PAD),band(1-PAD,1)],BOTTOM,TOP,mat('淼园067 · 深灰石质双压边',(.16,.16,.145)))
    m=mat('淼园067 · 可见水面棕绿暗反光',(.14,.155,.10))
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value=.17
    p.inputs['Coat Weight'].default_value=.35
    solid_batch(c,WATER,[band(PAD,1-PAD)],BOTTOM,WATER_Z,m)
    return c

def check_miaoyuan_rill067(scene,layers=None):
    c=bpy.data.collections[COL];assert len(c.objects)==3
    bpy.context.view_layer.update()
    for o in c.objects:_mesh_check(o)
    bed, coping,water=[bvh(c.objects[n]) for n in (BED,COPING,WATER)]
    trees=(bed,coping,water)
    garden=bvh(scene.objects['花园 · 原边界草皮'])
    platform=bvh(scene.objects['淼园067 · 连续石板平台'])
    def down(t,p,h=.7):return t.ray_cast(Vector((*p,h)),Vector((0,0,-1)),h+.1)[0]
    # Water and both stone tops agree at 64 segments. Every point on the new
    # footprint has existing grass underneath, and never overlays the old 067.
    n=0
    for f,t,z in ((0.5,water,WATER_Z),(PAD/2,coping,TOP),(1-PAD/2,coping,TOP)):
        p=edge(f)
        for a,d in zip(p,p[1:]):
            q=tuple((u+v)/2 for u,v in zip(a,d))
            h=down(t,q)
            assert h and abs(h.z-z)<1e-5,(f,q,h)
            assert down(garden,q) and down(platform,q) is None,(f,q,'ground/platform')
            n+=1
    assert not any(x.overlap(platform) for x in trees)
    # Dense actual candidate vertices also stay above the original lawn and
    # outside every pre-existing patio/prior garden element in this region.
    vs=0
    for v in c.objects[BED].data.vertices:
        q=tuple(v.co[:2])
        assert down(garden,q) and down(platform,q) is None,(q,'old support')
        vs+=1
    nearby=[]
    for o in scene.objects:
        if o.type!='MESH' or o.hide_render or o.name in c.objects:continue
        if not (o.name.startswith('树干 ') or o.name=='自然分枝树干' or (o.name.startswith('淼园') and '原边界草皮' not in o.name)):continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box];x,y,z=zip(*bb)
        if max(x)<416 or min(x)>435 or max(y)<238 or min(y)>254:continue
        t=bvh(o)
        for q in trees: assert not q.overlap(t),('mesh overlap',o.name)
        # The landscape tree tubes start slightly above z=.13. Checking their
        # real low vertices from above also detects an XY penetration.
        if o.name.startswith('树干 ') or o.name=='自然分枝树干':
            for v in o.data.vertices:
                p=o.matrix_world@v.co
                if 416<=p.x<=435 and 238<=p.y<=254 and p.z<.35:
                    assert down(bed,(p.x,p.y)) is None,('existing trunk footprint',o.name,tuple(p))
        nearby.append(o.name)
    assert len(nearby)>=4
    mid=edge(.5)
    length=sum(math.dist(a,b) for a,b in zip(mid,mid[1:]))
    return {'editable_meshes':3,'partial_rill_m_approx':round(length,2),'cross_section_probes':n,
            'ground_vertices':vs,'old_nearby_meshes_checked':len(nearby),
            'width_m_approx':(round(min(x[2] for x in TRACK),2),round(max(x[2] for x in TRACK),2))}
