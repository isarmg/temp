"""Internal diagonal south segment: trace only two independently photographed parking-edge separators."""
import math
import bpy
from mathutils import Vector
COL="教10至教11南侧内部斜路 · 实景停车界线"
ROAD="residential · w437731458"
MARK="教10至教11南端 · 旧白线实证"
# Bounds limited to the already mapped road; no additional paved lanes.
RANGES=((-91.4,-78.5,.20),(-91.4,-79.2,.80))
W=.11
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
def sides(P,y):
    xs=[p[0]+(q[0]-p[0])*(y-p[1])/(q[1]-p[1]) for p,q in zip(P,P[1:]+P[:1]) if min(p[1],q[1])<=y<max(p[1],q[1])]
    if len(xs)!=2:raise ValueError((y,xs))
    return min(xs),max(xs)
def outline(layers):
    return next(r['polygon'][0] for r in layers['road_surfaces'] if r['key']=='w437731458')
def center(P,y,f):
    a,b=sides(P,y);return a+(b-a)*f
def points(P,lo,hi,f):
    n=math.ceil((hi-lo)/.5)
    for j in range(n+1):
        y=lo+(hi-lo)*j/n
        x=center(P,y,f);slope=(center(P,y+.01,f)-center(P,y-.01,f))/.02
        # Normal to the sloped lane axis, paint exactly .11m wide.
        nx=1/math.hypot(1,slope);ny=-slope*nx
        yield [(x+k*nx*W/2,y+k*ny*W/2) for k in (-1,1)]
def paint():
    m=bpy.data.materials.new("教10教11内路 · 旧灰白道路漆")
    m.use_nodes=True;m.diffuse_color=(.68,.67,.615,1)
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.88
    return m
def ray(scene,x,y):
    g=bpy.context.evaluated_depsgraph_get()
    h,p,n,i,o,m=scene.ray_cast(g,Vector((x,y,.30)),Vector((0,0,-1)),distance=.6)
    assert h,(x,y)
    return o,p.z
def build(scene,layers):
    assert not bpy.data.collections.get(COL)
    road=scene.objects.get(ROAD);assert road and road.type=='MESH'
    P=outline(layers);c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['依据']=SOURCE+'63820755/imgs/mobile_b.jpg ; '+SOURCE+'63820755/imgs/mobile_f.jpg ; '+SOURCE+'63820756/imgs/mobile_l.jpg'
    c['范围']='原校内w437731458，y−91.4至−78.5已见道路短段；两侧线距边/线宽估配，保持原车行铺装和低屋，排除车辆、周界、未证终点/停车位数量/交通管制。'
    m=paint()
    for j,(lo,hi,f) in enumerate(RANGES):
        vs=[];faces=[]
        for pair in points(P,lo,hi,f):
            for x,y in pair:
                o,z=ray(scene,x,y);assert o.name==ROAD,(x,y,o.name)
                vs.append((x,y,z+.0015))
        for k in range(0,len(vs)-2,2):
            faces.append((k,k+1,k+3,k+2))
        d=bpy.data.meshes.new(COL+' · '+str(j));d.from_pydata(vs,[],faces);d.update();d.materials.append(m)
        o=bpy.data.objects.new(COL+' · '+('西' if j==0 else '东')+'侧连续浅白线',d);c.objects.link(o);o[MARK]=True
    bpy.context.view_layer.update();return c
apply_teach11_south_road_edges_2027=build
def check(scene,layers):
    c=bpy.data.collections.get(COL);assert c and len(c.objects)==2
    P=outline(layers);probes=0;clear=0;total=0
    for lo,hi,f in RANGES:
        total+=math.hypot(center(P,hi,f)-center(P,lo,f),hi-lo)
        rows=list(points(P,lo,hi,f))
        for a,b in zip(rows,rows[1:]):
            x=sum(p[0] for p in (*a,*b))/4;y=sum(p[1] for p in (*a,*b))/4
            o,z=ray(scene,x,y);assert o.get(MARK) and .051<z<.054,(o.name,z)
            probes+=1
            for off in (-.25,.25):
                o,z=ray(scene,x+off,y);assert o.name==ROAD,(o.name,z)
                clear+=1
    return {'new_editable_paint_meshes':2,'length_m':round(total,2),'paint_probes':probes,'clear_road_probes':clear}
check_teach11_south_road_edges_2027=check
