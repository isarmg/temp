"""Verified 2026 visible partition near the east end of the teaching lane.
Only the published front elements are represented; do not extend the enclosure
or use it to infer paths, interior, hardware, or a surveyed lot boundary.
"""
import bpy
from mathutils import Vector
from build_blender import collection
from build_east_gate import Batches, noise_mat
from refine_teaching_lane import contains

COL='教2教3夹道东端 · 2026灰墙与直纹隔板'
TAG='夹道东端2026照证'
SRC='https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314527.jpg'
PANO='https://www.cugb.edu.cn/pano/qjxy/b/'
X=461.58
Z0=-.026
# Orientation and edge-fit are visual estimates. Keep the modeled short span
# separate from the already verified 2026 pavement at x <= 451.4.
WALL=(182.77,184.15)
PILLARS=(179.93,182.71)
PANEL=(180.11,182.53)
MINY,MAXY=179.75,184.15

def apply_lane_terminal(scene,parent,layers):
    assert not bpy.data.collections.get(COL)
    keys={r['archive_code']:r['key'] for r in layers['buildings']}
    assert keys['B008']=='w171762555' and keys['B009']=='w171762556'
    blockers=[p for row in layers['buildings']+layers['road_surfaces'] for p in row['polygon']]
    for x in (X-.22,X,X+.22):
        for i in range(21):
            y=MINY+(MAXY-MINY)*i/20
            assert any(contains(x,y,p) for p in layers['campus'])
            assert not any(contains(x,y,p) for p in blockers)
    col=collection(COL,parent)
    col['新实景来源']=SRC
    col['早期对照']=PANO+' · 015 / 6664903 b、016 / 6664902 f/b/l；旧拱形图只用于定位'
    col['范围']='仅复建实际照片能看到的浅灰墙、两浅色柱与深色直纹不透板。宽高为估值，不作通行或测绘资料。'
    g=Batches(col)
    smooth=noise_mat('夹道端灰墙 · 浅灰抹面','848b8e','acb1b0',.87,21,122,.001)
    edge=noise_mat('夹道端灰墙 · 淡灰石柱','a1a8aa','d2d4ce',.75,23,180,.001)
    seam=noise_mat('夹道端灰墙 · 石柱浅缝','7d868a','a7a9a7',.86,45,196,.001)
    metal=noise_mat('夹道端灰墙 · 冷灰隔板','343d45','515b60',.66,29,185,.001,.15)
    dark=noise_mat('夹道端灰墙 · 深色直边','2d363d','596267',.60,32,165,.001,.19)
    def slab(label,mat,x,a,b,l,h,dx):
        g.box(label,mat,x,(a+b)*.5,(l+h)*.5,dx,b-a,h-l)
    slab('夹道端 · 浅灰短墙',smooth,X,*WALL,Z0,2.29,.23)
    slab('夹道端 · 轻薄灰压顶',edge,X,WALL[0]-.025,WALL[1],2.29,2.35,.30)
    for y in PILLARS:
        slab('夹道端 · 淡石柱',edge,X,y-.17,y+.17,Z0,2.55,.33)
        slab('夹道端 · 淡石柱帽',edge,X,y-.18,y+.18,2.55,2.63,.36)
        for z in (.53,1.01,1.50,2.00,2.48):
            slab('夹道端 · 淡石柱横缝',seam,X-.167,y-.158,y+.158,z-.007,z+.007,.012)
    a,b=PANEL
    slab('夹道端 · 实体冷灰板',metal,X+.026,a,b,.015,2.31,.11)
    width=(b-a)/24
    for i in range(1,24):
        y=a+width*i
        slab('夹道端 · 可编辑直纹',dark,X-.043,y-.006,y+.006,.045,2.285,.030)
    for y in (a+.020,b-.020):
        slab('夹道端 · 板端立边',dark,X-.058,y-.015,y+.015,.027,2.31,.052)
    slab('夹道端 · 板顶细边',dark,X-.037,a,b,2.29,2.32,.065)
    objs=g.flush()
    for o in objs:
        o[TAG]=True
        o['参考照片']=SRC
    return len(objs)

def check_lane_terminal(scene):
    c=bpy.data.collections[COL]
    assert c['新实景来源']==SRC
    obs=set(c.objects)
    assert len(obs)==9 and all(o.type=='MESH' and o.get(TAG) and o.data.polygons and not o.hide_render for o in obs)
    bbox=[o.matrix_world@v.co for o in obs for v in o.data.vertices]
    assert min(v.x for v in bbox)>461.32 and max(v.x for v in bbox)<461.82
    assert min(v.y for v in bbox)>=MINY-0.0001 and max(v.y for v in bbox)<=MAXY+.0001
    assert abs(min(v.z for v in bbox)-Z0)<.0001 and abs(max(v.z for v in bbox)-2.63)<.0001
    if bpy.context.window:bpy.context.window.scene=scene
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    oak=[(183.10,1.21,'浅灰短墙'),(183.87,.75,'浅灰短墙'),(183.42,2.31,'轻薄灰压顶'),
         (182.71,1.22,'淡石柱'),(179.93,.91,'淡石柱'),(182.71,2.60,'淡石柱帽')]
    a,b=PANEL; w=(b-a)/24
    oak.extend((a+i*w,1.29,'可编辑直纹') for i in (4,10,18,22))
    oak.extend((a+(i+.5)*w,1.29,'实体冷灰板') for i in (3,10,20))
    for y,z,n in oak:
        ok,_,_,_,o,_=scene.ray_cast(dg,Vector((X-.75,y,z)),Vector((1,0,0)),distance=.88)
        assert ok and o in obs and o.name=='夹道端 · '+n,(y,z,n,o.name if o else None)
    for y in (178.2,179.28,184.8):
        ok,_,_,_,o,_=scene.ray_cast(dg,(X-.75,y,1.35),(1,0,0),distance=1.02)
        assert not ok or o not in obs
    for x,y in ((438.2,180.00),(445.2,180.05),(450.6,180.15)):
        ok,where,_,_,o,_=scene.ray_cast(dg,(x,y,.5),(0,0,-1),distance=.7)
        assert ok and o.name=='教2教3夹道 · 浅灰交错长石板' and abs(where.z+.013)<.0002
    ok,where,_,_,o,_=scene.ray_cast(dg,(X-.40,182.71,.40),(0,0,-1),distance=.6)
    assert ok and o not in obs and abs(where.z+.02)<.0002
    return {'editable_meshes':len(obs),'facade_probes':len(oak),'no_extension_probes':3,
            'preserved_paving_probes':3,'adjacent_terrain_probes':1}
