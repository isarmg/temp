"""B017 north grey paved band; preserve original ramp, road and square tree pits."""
import math
import bpy,bmesh
from mathutils import Vector
from refine_yaolan_east_road import edge,ROAD
COL="B017 · 逸夫楼北侧实景灰砖人行带"
MARK="逸夫楼北侧实景灰砖"
RANGES=((439.65,450.40),(453.28,501.60))
PITS=((439.906,440.861,124.461,125.415),(451.197,452.151,124.775,125.729),(466.973,467.927,125.656,126.610),(480.977,481.931,126.456,127.410),(494.756,495.710,126.897,127.851))
BASE=-.025
TOP=.128
WIDTH=2.75
URL="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
SOURCE=URL+"63820738/imgs/mobile_l.jpg"
def road(layers):
    return next(o['polygon'][0] for o in layers['road_surfaces'] if o['key']==ROAD and o['name']=='摇篮路')
def limits(line,x):
    # Existing south road kerb is [edge-.15,edge]. No new vehicle-lane face.
    y=edge(line,-1,x)-.151
    return y-WIDTH,y
def height(x,a,b):
    # Match old low ramp connector in the opening; end transitions only.
    t=min(1.,(x-a)/.9,(b-x)/.9)
    return .044+(.128-.044)*max(0,t)
def material():
    m=bpy.data.materials.new("逸夫楼北侧 · 灰色细砖与浅细缝")
    m.diffuse_color=(.302,.307,.303,1);m.use_nodes=True
    n=m.node_tree.nodes;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.88
    g=n.new('ShaderNodeTexCoord')
    v=n.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[3].default_value=1.
    m.node_tree.links.new(g.outputs['Object'],v.inputs[0])
    t=n.new('ShaderNodeTexBrick');t.offset=.5;t.offset_frequency=2
    for k,val in [('Color1',(.25,.255,.25,1)),('Color2',(.33,.335,.329,1)),('Mortar',(.15,.155,.149,1)),('Scale',1.),('Brick Width',.22),('Row Height',.109),('Mortar Size',.005),('Mortar Smooth',.003)]:
        t.inputs[k].default_value=val
    m.node_tree.links.new(v.outputs[0],t.inputs['Vector'])
    m.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color'])
    return m
def patches(line):
    for a,b in RANGES:
        xs=sorted(set([a,a+.9,b-.9,b]+[x for pit in PITS for x in pit[:2] if a<x<b]))
        for l,r in zip(xs,xs[1:]):
            # clip exact actual original tree-pit rectangle from each strip
            pit=next((p for p in PITS if p[0]<(l+r)/2<p[1]),None)
            for band in (('whole',) if pit is None else ('below','above')):
                pairs=[]
                for x in (l,r):
                    lo,hi=limits(line,x)
                    if band=='below':hi=min(hi,pit[2])
                    if band=='above':lo=max(lo,pit[3])
                    assert hi>lo+.02,(x,lo,hi,band)
                    pairs.append((lo,hi))
                (ll,lh),(rl,rh)=pairs
                yield a,b,[(l,ll),(r,rl),(r,rh),(l,lh)]
def build(scene,layers):
    assert not bpy.data.collections.get(COL)
    line=road(layers)
    root,=[o for o in scene.objects if o.get("档案编号")=="B017"]
    assert root.get("地图ID")=="w244249228"
    for name in ('摇篮路东段 · 分段低缘石，入口平降','树池地块','B017 · 北墙推演 · 北侧铺地'):
        assert scene.objects.get(name),name
    c=bpy.data.collections.new(COL);root.users_collection[0].children.link(c)
    c["实证"]=SOURCE+" ; "+URL+"63820738/imgs/mobile_f.jpg"+" ; "+URL+"63820737/imgs/mobile_l.jpg"
    c["边界"]="仅原B017北墙道路南缘实见铺地和现存树池。旧外坡、道路、绿带、树池、所有树干均保留；材料、2.75m宽度及高度估配非测绘。"
    m=material()
    vs=[];fs=[]
    for a,b,poly in patches(line):
        k=len(vs);vs.extend([(x,y,z) for ceiling in (False,True) for x,y in poly for z in (height(x,a,b) if ceiling else BASE,)])
        fs.extend(tuple(k+i for i in f) for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    d=bpy.data.meshes.new(COL);d.from_pydata(vs,[],fs);d.update();d.materials.append(m)
    o=bpy.data.objects.new(COL+" · 真实挖口铺装体",d);c.objects.link(o);o[MARK]=True
    bpy.context.view_layer.update();return c
apply_yifu_north_walk_2027=build
def check(scene,layers):
    c=bpy.data.collections.get(COL);assert c
    o=next(o for o in c.objects if o.get(MARK));bm=bmesh.new();bm.from_mesh(o.data)
    assert all(e.is_manifold for e in bm.edges)
    volume=bm.calc_volume();bm.free();assert volume>15
    line=road(layers);area=0
    for a,b,p in patches(line):
        area+=abs(sum(x*v-u*y for (x,y),(u,v) in zip(p,p[1:]+p[:1])))/2
    assert 145<area<170,area
    return {'closed_objects':1,'faces':len(o.data.polygons),'area_m2':round(area,2),'volume_m3':round(volume,3)}
check_yifu_north_walk_2027=check
