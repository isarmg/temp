"""Three additional editable gym rooms, reconstructed from the public tour."""
import argparse, math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_gym import M, Batches, box, line, rect, enclosure

R=random.Random(81848581)
SOURCES={"pool":(81848581,"游泳馆"),"badminton":(81848582,"羽毛球馆"),"climbing":(81848579,"三层攀岩区")}

def lamps(c,x,y,z,power,size):
    d=bpy.data.lights.new("顶灯","AREA");d.energy=power;d.size=size
    ob=bpy.data.objects.new("顶灯",d);c.objects.link(ob);ob.location=(x,y,z)

def pool(c):
    b=Batches(c)
    # Dimensions use an assumed pool scale. The panorama confirms appearance, not length.
    L,W,H=59,27,6.8
    for side in (-1,1):
        box(b,"侧墙 · 浅灰蓝瓷砖","lightblue",0,side*W/2,H/2,L,.28,H)
        box(b,"端墙","lightblue",side*L/2,0,H/2,.26,W,H)
        box(b,"蓝色防滑步道","lightblue",0,side*11.3,-.07,L,4.4,.14)
        box(b,"端线蓝色防滑步道","lightblue",side*27.2,0,-.07,4.4,W,.14)
        box(b,"黄色池沿细瓷砖","sand",0,side*9.82,.018,50.1,1.0,.047)
        box(b,"黄色短边池沿","sand",side*25.13,0,.017,1.25,20.8,.046)
        for j in range(75):
            box(b,"池边排水格栅","white",j*.66-24.4,side*9.91,.050,.58,.043,.019)
        for j in range(8):
            yy=j*2.34-8.16
            box(b,"深蓝出发台","blue",side*25.0,yy,.3,.4,.56,.62)
            box(b,"出发台踏板","lightblue",side*24.83,yy,.65,.64,.61,.10,-side*.05)
        for j in range(9):
            x=-24+j*6
            box(b,"沿池长椅木色座板","sand",x,side*12.75,.51,1.95,.37,.062)
            for k in (-.69,.69):
                box(b,"长椅白腿","white",x+k,side*12.75,.255,.077,.29,.47)
    box(b,"池底","teal",0,0,-.88,50,19.6,.22)
    for j in range(8):
        box(b,"池底泳道黑蓝中线","blue",0,j*2.34-8.16,-.749,47.5,.19,.019)
    # Slightly clear, rippled water. Dark lines underneath remain actual geometry.
    water=M["water"].copy();n=water.node_tree.nodes.get("Principled BSDF")
    n.inputs["Transmission Weight"].default_value=.58
    n.inputs["Roughness"].default_value=.115;n.inputs["IOR"].default_value=1.333
    b.box("泳池水面",water,0,0,-.085,50,18.62,.025)
    for j in range(9):
        y=(j-4)*2.325
        for k in range(200):
            x=(k-99.5)*.245
            color="blue" if k<22 or k>177 else ("yellow" if j%2 else "teal")
            b.tube("浮标泳道线",M[color],(x-.105,y,-.012),(x+.105,y,-.012),.042,.042,6)
    for j in range(14):
        x=-26+j*4
        box(b,"浅色跨池梁","white",x,0,H-.23,.18,W,.43)
        for y in (-8.3,8.3):lamps(c,x,y,H-.49,1550,2.0)
    box(b,"青灰吊顶","teal",0,0,H+.05,L,W,.16)
    b.flush()
    return (21.1,11.92,1.64),(-7.0,-2.8,2.36),24

def badminton(c):
    b=Batches(c);enclosure(b,41,25,9.4,"green","wallgreen","deck")
    for ox in (-14,0,14):
        for oy in (-6.15,6.15):
            z=.018; rect(b,"白色双打边线","white",ox,oy,z,13.4,6.10,.042)
            for side in (-1,1):
                x=ox+side*1.98
                line(b,"短发球线","white",(x,oy-3.05,z),(x,oy+3.05,z),.042)
                line(b,"单打侧线","white",(ox-6.7,oy+side*2.59,z),(ox+6.7,oy+side*2.59,z),.042)
                line(b,"半场分线","white",(x,oy,z),(ox+side*6.7,oy,z),.042)
                y=oy+side*3.05
                box(b,"黄色网柱底座","yellow",ox,y,.10,.45,.29,.2)
                line(b,"黄色网柱","yellow",(ox,y,.18),(ox,y,1.55),.042)
            for j in range(47):
                y=oy+(j-23)*.132
                line(b,"细网竖线","steel",(ox,y,.80),(ox,y,1.53),.006)
            for z in (.80,.95,1.10,1.25,1.40,1.53):
                line(b,"网横线","white" if z==1.53 else "steel",(ox,oy-3.05,z),(ox,oy+3.05,z),.017 if z==1.53 else .006)
    for x in range(-18,19,4):
        box(b,"青绿色主钢梁","teal",x,0,9.05,.24,25,.44)
        for y in (-8,0,8): lamps(c,x,y,8.65,1270,1.3)
        box(b,"上部高窗","clear",x,12.30,7.88,2.6,.065,.96)
    for y in range(-11,12,2):
        box(b,"青绿色次梁","teal",0,y,9.18,41,.15,.19)
    b.flush()
    return (8.3,-4.4,1.71),(-9.2,4.4,3.16),22

def climbing(c):
    b=Batches(c);enclosure(b,16,10,6.7,"blue","white","white")
    # Three overhanging wall faces observed in the panorama, made as editable sheet geometry.
    for k,(x,mat,tilt) in enumerate(((-5.5,"lightblue",.30),(0,"red",.46),(5.5,"yellow",.42))):
        y=3.65;z0=.55;z1=5.78
        b.surf("分色外倾攀岩墙",M[mat],[(x-2.75,y,z0),(x+2.75,y,z0),
                 (x+2.75,y-(z1-z0)*tilt,z1),(x-2.75,y-(z1-z0)*tilt,z1)],[(0,1,2,3)])
        for i in range(135):
            px=x+R.uniform(-2.57,2.57);z=R.uniform(z0+.12,z1-.12)
            py=y-(z-z0)*tilt-.065
            b.ellipsoid("墙上色块岩点",M[R.choice(("yellow","white","teal","blue","red","green"))],
                px,py,z,R.uniform(.045,.145),R.uniform(.035,.085),R.uniform(.038,.113),8,5)
        for i in range(3):
            z=2.1+i*1.05;px=x+R.uniform(-2,2)
            b.ellipsoid("突出训练造型",M["green"],px,y-(z-z0)*tilt-.18,z,.38,.16,.29,12,8)
    for j in range(106):
        x=-7.8+j*.145
        line(b,"侧面防护网竖线","steel",(x,-4.35,.30),(x,-4.35,4.6),.008)
    for i in range(24):
        z=.30+i*.18
        line(b,"侧面防护网横线","steel",(-7.9,-4.35,z),(7.9,-4.35,z),.008)
    for j in range(7):
        for k in range(4):
            box(b,"蓝色厚保护垫","blue",j*2.22-6.66,k*2.02-3.11,.15,2.20,1.99,.30)
    for x in (-5,0,5):
        lamps(c,x,-1.7,6.15,940,2)
        box(b,"墙上部透光窗","clear",x,4.83,6.05,3.5,.07,.92)
    b.flush()
    return (6.76,-3.74,1.66),(-2.55,1.9,2.65),22

def scene_for(kind,build,width,samples):
    sid,name=SOURCES[kind]
    scene=bpy.data.scenes.new(name)
    bpy.context.window.scene=scene
    scene.unit_settings.system="METRIC"
    c=bpy.data.collections.new(name+" · 可编辑室内")
    scene.collection.children.link(c)
    c["官方全景"]="https://www.cugb.edu.cn/pano/tyg/"
    c["全景场景 ID"]=sid
    c["精度说明"]="颜色、构件类型与主要布局来自全景；具体尺寸、数量和房间相对位置为估设。"
    eye,target,lens=build(c)
    d=bpy.data.cameras.new(name+" · 参照视角");d.lens=lens
    cam=bpy.data.objects.new(name+" · 参照视角",d);c.objects.link(cam)
    cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
    scene.camera=cam
    scene.world=bpy.data.worlds.new(name+" · 环境");scene.world.color=(.10,.10,.10)
    scene.render.engine="CYCLES";scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.render.resolution_x=width;scene.render.resolution_y=round(width*2/3)
    scene.render.resolution_percentage=100;scene.render.threads_mode="FIXED";scene.render.threads=8
    scene.render.image_settings.file_format="JPEG";scene.render.image_settings.quality=92
    scene.view_settings.view_transform="AgX";scene.view_settings.exposure=.55
    return scene

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path(__file__).resolve().parent/"gym")
    p.add_argument("--width",type=int,default=960)
    p.add_argument("--samples",type=int,default=20)
    p.add_argument("--views",nargs="*",choices=SOURCES,default=list(SOURCES))
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    old=bpy.context.scene
    scenes={k:scene_for(k,f,a.width,a.samples) for k,f in {"pool":pool,"badminton":badminton,"climbing":climbing}.items()}
    bpy.context.window.scene=scenes["pool"];bpy.data.scenes.remove(old)
    a.out.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out/"gym-other-rooms.blend"),compress=True)
    for k in a.views:
        s=scenes[k];s.render.filepath=str(a.out/(k+".jpg"))
        bpy.ops.render.render(scene=s.name,write_still=True)
