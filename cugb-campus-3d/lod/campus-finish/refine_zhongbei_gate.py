"""Editable Zhongbei Gate; local art fit to 2022/23/25 photos, not survey."""
from pathlib import Path
from math import pi
import json, sys, gzip
import bpy
import bmesh
from mathutils import Vector
COL='37 · 中北门 · 成府路门廊'
GATE='n1827417333'
MARKER='中国地质大学中北门 · 地图标记'
NORTH='中國地質大學'
SOUTH='艱苦樸素　求真務實'
COL_X=(-5.13,-4.04,4.04,5.13)
SOURCE='https://commons.wikimedia.org/wiki/File:North_gate_of_CUGB_(20230206132054).jpg'
SOURCE_SOUTH='https://bm.cugb.edu.cn/70xq/upload/resources/image/2022/09/23/207783.jpg'


def apply_zhongbei_gate(scene,parent,layers):
    col=bpy.data.collections.new(COL)
    parent.children.link(col)
    pt=next(x for x in layers['points'] if x['key']==GATE)
    x0,y0=float(pt['x']),float(pt['y'])
    marker=scene.objects.get(MARKER)
    if marker is None: raise ValueError('Expected existing Zhongbei positional marker')
    marker.hide_render=marker.hide_viewport=True
    root=bpy.data.objects.new('中国地质大学中北门 · n1827417333',None); col.objects.link(root)
    root.location=(x0,y0,0)
    root['参考地图门点']=GATE
    root['场景尺寸']='照片拟合，非测绘。两侧宿舍、道路及地形未修改。'
    root['北立面照片']=SOURCE
    root['南立面照片']=SOURCE_SOUTH
    root['书法说明']='可编辑衬线字形近似；不复刻看不清的款字和牌面。'
    def mat(name,rgb,metal=0,stone=False):
        m=bpy.data.materials.new('中北门 · '+name)
        m.diffuse_color=(*rgb,1);m.use_nodes=True
        n=m.node_tree.nodes; l=m.node_tree.links
        b=n.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*rgb,1)
        b.inputs['Roughness'].default_value=.79 if stone else .39; b.inputs['Metallic'].default_value=metal
        if stone:
            g=n.new('ShaderNodeNewGeometry'); t=n.new('ShaderNodeTexNoise')
            t.inputs['Scale'].default_value=1.95;t.inputs['Detail'].default_value=4.1
            l.new(g.outputs['Position'],t.inputs['Vector'])
            c=n.new('ShaderNodeValToRGB')
            for e,fac,p in zip(c.color_ramp.elements,(.50,1.34),(.24,.77)):
                e.position=p;e.color=(*(v*fac for v in rgb),1)
            l.new(t.outputs['Fac'],c.inputs[0]);l.new(c.outputs[0],b.inputs['Base Color'])
            tex=n.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=68.0
            l.new(g.outputs['Position'],tex.inputs['Vector'])
            bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.21;bu.inputs['Distance'].default_value=.011
            l.new(tex.outputs['Fac'],bu.inputs['Height']);l.new(bu.outputs['Normal'],b.inputs['Normal'])
        return m
    ash=mat('深中灰大板石',(.231,.240,.229),stone=True)
    ash_b=mat('浅灰帽石及门梁',(.283,.291,.278),stone=True)
    dark=mat('近地深灰石勒脚',(.156,.163,.151),stone=True)
    lionstone=mat('灰白雕石',(.353,.355,.324),stone=True)
    gold=mat('古金字',(.74,.47,.148),.75)
    bronze=mat('空白深色题牌',(.071,.055,.043),.48)
    def obj(label,m,build,scale=(1,1,1),smooth=False):
        name='中北门 · '+label
        mesh=bpy.data.meshes.new(name)
        bm=bmesh.new();build(bm)
        for v in bm.verts:
            for i,k in enumerate(scale): v.co[i]*=k
        bm.normal_update();bm.to_mesh(mesh);bm.free()
        o=bpy.data.objects.new(name,mesh);col.objects.link(o);o.parent=root
        mesh.materials.append(m)
        if smooth:
            for p in mesh.polygons:p.use_smooth=True
        return o
    def box(label,m,x,y,z,a,b,c,bevel=.026):
        o=obj(label,m,lambda bm:bmesh.ops.create_cube(bm,size=1),scale=(a,b,c));o.location=(x,y,z)
        if bevel:
            q=o.modifiers.new('实物石边倒角','BEVEL');q.width=bevel;q.segments=2
            o.modifiers.new('平面法线','WEIGHTED_NORMAL')
        return o
    def cylinder(label,m,x,y,z,r,d):
        def build(bm): bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=32,radius1=r,radius2=r,depth=d)
        o=obj(label,m,build,smooth=True);o.location=(x,y,z)
        q=o.modifiers.new('圆柱石边','BEVEL');q.width=.023;q.segments=2
        o.modifiers.new('圆柱端面法线','WEIGHTED_NORMAL')
        return o
    def ball(label,m,x,y,z,s,angle=0):
        def build(bm):bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=1)
        o=obj(label,m,build,scale=s,smooth=True);o.location=(x,y,z);o.rotation_euler.y=angle
        return o
    for side,s in [('西',-1),('东',1)]:
        x=s*9.11
        box(side+'塔 · 石基层',dark,x,0,.31,4.04,3.63,.68)
        box(side+'塔 · 勒脚收边',ash_b,x,0,.703,4.09,3.66,.115)
        box(side+'塔 · 连续石墙底衬',ash,x,0,4.477,3.876,3.466,7.554,.006)
        for i in range(7):
            h=1.066
            box(side+f'塔 · 承重灰石层 {i+1}',ash,x,0,.75+(i+.5)*h,3.94,3.53,h-.008,.012)
        box(side+'塔 · 下帽檐',ash_b,x,0,8.334,4.19,3.76,.245)
        box(side+'塔 · 上帽檐',ash_b,x,0,8.579,4.31,3.87,.235)
        box(side+'塔 · 帽石第一阶',ash,x,0,8.849,3.92,3.49,.305)
        box(side+'塔 · 帽石第二阶',ash,x,0,9.108,3.53,3.12,.222)
        box(side+'矮翼 · 石基',dark,s*13.75,0,.25,5.40,2.12,.56)
        box(side+'矮翼 · 连续石墙底衬',ash,s*13.75,0,3.006,5.327,2.047,5.064,.006)
        for i in range(5):
            h=.984
            box(side+f'矮翼 · 大面板层 {i+1}',ash,s*13.75,0,.51+(i+.5)*h,5.38,2.10,h-.009,.01)
        box(side+'矮翼 · 顶压石',ash_b,s*13.75,0,5.55,5.55,2.24,.255)
        # Street-facing paired seated figures; softened stylized carved volumes.
        x=s*10.19; y=2.25
        box(side+'石狮 · 台脚',dark,x,y,.100,1.28,1.31,.255,.036)
        box(side+'石狮 · 基座',lionstone,x,y,.421,1.10,1.12,.405)
        box(side+'石狮 · 座台压边',ash_b,x,y,.676,1.18,1.19,.145)
        ball(side+'石狮 · 坐身',lionstone,x,y-.11,1.18,(.40,.40,.52))
        ball(side+'石狮 · 胸',lionstone,x,y+.10,1.38,(.32,.34,.45))
        for a in (-1,1):
            ball(side+'石狮 · 坐腿',lionstone,x+a*.23,y-.18,.999,(.22,.27,.23))
            ball(side+'石狮 · 前腿',lionstone,x+a*.215,y+.265,1.08,(.093,.112,.30),-a*.08)
            ball(side+'石狮 · 伏爪',lionstone,x+a*.215,y+.335,.807,(.15,.17,.072))
            ball(side+'石狮 · 竖耳',lionstone,x+a*.23,y+.075,1.911,(.08,.082,.107))
        ball(side+'石狮 · 鬃',lionstone,x,y+.075,1.678,(.355,.304,.373))
        ball(side+'石狮 · 顶鬃',lionstone,x,y+.142,1.878,(.25,.215,.147))
        ball(side+'石狮 · 吻',lionstone,x,y+.366,1.650,(.23,.128,.145))
        ball(side+'石狮 · 鼻',ash_b,x,y+.464,1.699,(.124,.049,.066))
        for a in (-1,1):
            ball(side+'石狮 · 眉鼓',ash_b,x+a*.13,y+.355,1.783,(.098,.073,.048))
            for i in range(3):
                ball(side+'石狮 · 鬃卷',lionstone,x+a*(.24+.019*(i%2)),y+.178,1.542+i*.113,(.104,.128,.099))
    # Face depth entirely outside road opening; four pillars sit at nave edges.
    box('门梁 · 主承重横梁',ash,0,0,5.782,14.41,2.03,1.876)
    box('门梁 · 题石面下压边',ash_b,0,0,5.248,14.38,2.13,.102)
    box('门梁 · 顶下线脚',ash_b,0,0,6.562,14.42,2.135,.127)
    box('门梁 · 顶压板',ash_b,0,0,6.763,14.49,2.245,.166)
    for sign in (-1,1):
        for i in range(29):
            box('门梁 · 檐下重复垂带',ash_b,-6.97+i*.498,sign*1.021,5.112,.066,.093,.365,.01)
    for i,x in enumerate(COL_X,1):
        p='圆柱 '+str(i)
        cylinder(p+' · 底盘',dark,x,0,.138,.475,.32)
        cylinder(p+' · 石柱',ash,x,0,2.525,.407,4.58)
        for z,r,h in [(.354,.451,.099),(.492,.431,.072),(4.487,.444,.118),(4.650,.454,.116),(4.783,.456,.13)]:
            cylinder(p+' · 构造圆箍',ash_b,x,0,z,r,h)
    box('南面东塔 · 深色空白牌边',ash_b,9.1,-1.786,3.603,1.98,.094,1.73)
    box('南面东塔 · 深色空白牌面',bronze,9.1,-1.849,3.603,1.84,.043,1.59)
    file=Path(__file__).resolve().with_name('ZhongbeiGoldSerif.otf')
    font=bpy.data.fonts.load(str(file),check_existing=True);font.pack()
    def inscription(label,body,y,size,spacing):
        curve=bpy.data.curves.new(label,'FONT')
        curve.body=body;curve.font=font;curve.align_x='CENTER';curve.align_y='CENTER'
        curve.space_character=spacing;curve.size=size;curve.extrude=.025;curve.bevel_depth=.0055
        curve.materials.append(gold)
        o=bpy.data.objects.new('中北门 · '+label,curve);col.objects.link(o);o.parent=root
        o.location=(0,y,5.867);o.rotation_euler=(pi/2,0,pi if y>0 else 0)
    inscription('北面金字',NORTH,1.041,.70,1.93)
    inscription('南面金字',SOUTH,-1.041,.70,1.81)
    bpy.context.view_layer.update()
    return col


def main():
    baseline=bpy.context.scene
    p=Path(sys.argv[sys.argv.index('--')+1]); out=Path(sys.argv[-1])
    with gzip.open(p,'rt') as f: layers=json.load(f)
    apply_zhongbei_gate(baseline,baseline.collection,layers)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

if __name__=='__main__':main()
