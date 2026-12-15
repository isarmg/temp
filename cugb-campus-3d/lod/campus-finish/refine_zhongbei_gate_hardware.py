"""Documented Zhongbei Gate elements in a representative static open configuration."""
from math import pi
from pathlib import Path
import sys
import bpy,bmesh
from mathutils import Vector

TITLE='39 · 中北门 · 开启态门具'
ROOT='中国地质大学中北门 · n1827417333'
SOUTH='https://bm.cugb.edu.cn/70xq/upload/resources/image/2022/09/23/207783.jpg'
WINTER='https://www.cugb.edu.cn/u/cms/www/202512/152131510f42.jpg'


def apply_zhongbei_gate_hardware(scene,parent,layers=None):
    arch=scene.objects.get(ROOT)
    if arch is None:raise ValueError('Apply Zhongbei Gate architecture first.')
    c=bpy.data.collections.new(TITLE);parent.children.link(c)
    r=bpy.data.objects.new('中北门门具 · 示意开启态',None);c.objects.link(r);r.parent=arch
    r['照片依据']='088/6664830 l（门内岛亭及白杆），089/6664829 f/l（街面剪叉栏），2025校方冬景。'
    r['表现选择']='参考各年照片的固定器具；以双侧开启、剪叉收折表示可通行，不声称此为常态或设备实际尺寸。'
    r['南面实照']=SOUTH;r['校方2025冬景']=WINTER
    def material(name,color,metal=0.,rough=.57):
        m=bpy.data.materials.new('中北门具 · '+name);m.diffuse_color=(*color,1);m.use_nodes=True
        shader=m.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value=(*color,1);shader.inputs['Metallic'].default_value=metal
        shader.inputs['Roughness'].default_value=rough
        return m
    gray=material('浅灰金属框',(.51,.52,.48),.58,.32)
    cream=material('暖灰设备箱体',(.63,.62,.56),.19)
    silver=material('折伸栏银灰管',(.65,.69,.70),.65,.32)
    base=material('深灰控箱和轮子',(.092,.106,.117),.23)
    yellow=material('磨损的路牙黄漆',(.67,.42,.092),.0,.82)
    white=material('灰白细抬杆',(.79,.81,.78),.29)
    red=material('抬杆红色短方',(.57,.039,.021),.15,.45)
    glazing=material('灰绿薄玻璃',(.24,.36,.30),0,.20)
    shader=glazing.node_tree.nodes.get('Principled BSDF');shader.inputs['Transmission Weight'].default_value=.57
    def mesh(name,build,mat,center,scale=(1,1,1)):
        b=bmesh.new();build(b)
        for v in b.verts:
            for i,s in enumerate(scale):v.co[i]*=s
        b.normal_update();name='中北门具 · '+name
        m=bpy.data.meshes.new(name);b.to_mesh(m);b.free();m.materials.append(mat)
        o=bpy.data.objects.new(name,m);c.objects.link(o);o.parent=r;o.location=center
        return o
    def box(name,mat,x,y,z,dims,bev=.014):
        o=mesh(name,lambda b:bmesh.ops.create_cube(b,size=1),mat,(x,y,z),dims)
        if bev:
            b=o.modifiers.new('边角微圆','BEVEL');b.segments=2;b.width=bev
            o.modifiers.new('法线','WEIGHTED_NORMAL')
        return o
    def stick(name,mat,a,b,w=.040,depth=None):
        a=Vector(a);b=Vector(b);d=(b-a)
        o=box(name,mat,*a.lerp(b,.5),(w,depth or w,d.length),bev=.003)
        o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    def tube(name,mat,x,y,z,radius,length,axle=False):
        def f(b):bmesh.ops.create_cone(b,cap_ends=True,cap_tris=False,segments=12,radius1=radius,radius2=radius,depth=length)
        o=mesh(name,f,mat,(x,y,z))
        if axle:o.rotation_euler.x=pi/2
    # Middle island sits campus side, separate from the masonry arch. Rounded ends narrow the approach.
    y=-3.33;x=0.
    box('中岛 · 黄色短基座',yellow,x,y,.076,(1.39,2.63,.20),bev=.092)
    box('车亭 · 深灰脚线',base,x,y,.244,(1.145,1.34,.143))
    box('车亭 · 奶灰底板',cream,x,y,.352,(1.092,1.29,.17))
    for a in (-1,1):
        for b in (-1,1):
            box('车亭 · 铝立柱',gray,x+a*.524,y+b*.619,1.351,(.051,.05,1.93))
        box('车亭 · 短端玻璃',glazing,x,y+a*.617,1.361,(1.04,.021,1.748),bev=.006)
        box('车亭 · 长侧玻璃',glazing,x+a*.523,y,1.361,(.021,1.235,1.748),bev=.006)
        box('车亭 · 长侧横梃',gray,x+a*.537,y,1.04,(.036,1.242,.044))
        box('车亭 · 短端横梃',gray,x,y+a*.626,1.04,(1.052,.036,.044))
        box('车亭 · 长侧中梃',gray,x+a*.538,y-.128,1.412,(.031,.037,1.755))
    box('车亭 · 垫石平檐',cream,x,y,2.394,(1.29,1.49,.135),bev=.025)
    box('车亭 · 薄顶压片',gray,x,y,2.464,(1.27,1.47,.035))
    for s in (-1,1):
        title='东' if s>0 else '西'
        pos=(-2.30 if s>0 else -4.28)
        xx=s*.49
        box(title+'车道 · 道杆箱',cream,xx,pos,.657,(.265,.32,.959),bev=.027)
        tube(title+'车道 · 转轴端盖',base,xx,pos,1.09,.088,.34,True)
        # In this visualization both arms are raised 89°. Arm swing length/automatic logic are not modeled.
        a=Vector((xx,pos-.19,1.095));b=a+Vector((s*.054,0,2.69))
        stick(title+'车道 · 白抬杆（竖直开启）',white,a,b,.066,.043)
        for i in range(6):
            u=.26+i*.375
            box(title+'车道 · 红短片',red,xx+s*.054*u/2.69,pos-.214,1.095+u,(.063,.006,.095),bev=.001)
        # Accordion stored by each flank. Collapse in the plane of travel of the gate, not across a through route.
        start=4.75; gap=.165; yy=1.37
        for j in range(6):
            x0=s*(start+gap*j);x1=s*(start+gap*(j+1))
            for plane in (-1,1):
                yp=yy+plane*.123
                stick(title+'侧 · 收折 X 型剪叉管',silver,(x0,yp,.21),(x1,yp,.864),.034)
                stick(title+'侧 · 收折 X 型剪叉管',silver,(x0,yp,.864),(x1,yp,.21),.034)
                box(title+'侧 · 收折活动铰杆',silver,x0,yp,.591,(.036,.042,.83),bev=.006)
            if j%2==0:
                tube(title+'侧 · 低位小轮',base,x0,yy-.131,.10,.075,.043,True)
                tube(title+'侧 · 低位小轮',base,x0,yy+.131,.10,.075,.043,True)
        fx=s*(start+gap*6+.087)
        box(title+'侧 · 剪叉栏端头',gray,fx,yy,.499,(.161,.296,.95),bev=.019)
    bpy.context.view_layer.update()
    return c


def main():
    p=Path(sys.argv[sys.argv.index('--')+1])
    scene=bpy.context.scene;apply_zhongbei_gate_hardware(scene,scene.collection)
    bpy.ops.wm.save_as_mainfile(filepath=str(p.resolve()),compress=True)

if __name__=='__main__':main()
