"""Photo-guided editable gym interiors; room-local dimensions, not survey data."""
import argparse
import math
from pathlib import Path
import random
import sys
import bpy
from mathutils import Vector

LOD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(LOD),str(LOD.parent)]
from build_east_gate import Batches, noise_mat, rgb
from build_blender import collection

R=random.Random(81848569)
PALETTE={
    "maple":("bc985f","edcb89",.39), "white":("dfe4df","fcfcf1",.55),
    "blue":("174179","1e5c99",.38), "lightblue":("2d75a4","458cb4",.44),
    "red":("97202b","ca3642",.42), "purple":("404982","626d9e",.49),
    "yellow":("bd8114","f2b63a",.5), "beige":("aaa28a","cfbea2",.63),
    "deck":("333d44","454f58",.61), "clear":("aad2d5","bfdbdc",.18),
    "steel":("9daaad","d3d6d0",.46), "green":("059e81","21b195",.5),
    "teal":("377b84","579ca1",.48), "water":("288c96","84d2d2",.17),
    "sand":("bb955b","ecd2a0",.57), "wallgreen":("adad74","c1c18c",.66)}
M={}
for key,(dark,light,rough) in PALETTE.items():
    M[key]=noise_mat(key,dark,light,rough,5,160,.0015)
# Fine maple grain in metres; boards are also independent in the scene mesh.
nodes=M["maple"].node_tree.nodes
for n in nodes:
    if n.bl_idname=="ShaderNodeTexNoise":
        inp=n.inputs["Vector"]
        for wire in list(inp.links): M["maple"].node_tree.links.remove(wire)
        coord=nodes.new("ShaderNodeTexCoord")
        scale=nodes.new("ShaderNodeVectorMath");scale.operation="MULTIPLY"
        scale.inputs[1].default_value=(.8,23,8)
        M["maple"].node_tree.links.new(coord.outputs["Object"],scale.inputs[0])
        M["maple"].node_tree.links.new(scale.outputs[0],inp)

def box(b,name,mat,x,y,z,dx,dy,dz,angle=0):
    b.box(name,M[mat],x,y,z,dx,dy,dz,angle)

def line(b,name,mat,v,w,width):
    b.between(name,M[mat],v,w,width,width)

def arc(b,name,mat,x,y,z,r,start,end,width=.047):
    steps=max(16,round(abs(end-start)*r*4))
    vs=[(x+r*math.cos(start+(end-start)*j/steps),y+r*math.sin(start+(end-start)*j/steps),z) for j in range(steps+1)]
    for a,c in zip(vs,vs[1:]): line(b,name,mat,a,c,width)

def disk(b,name,mat,x,y,z,r):
    b.surf(name,M[mat],[(x+r*math.cos(i*math.tau/96),y+r*math.sin(i*math.tau/96),z) for i in range(96)],[tuple(range(96))])

def rect(b,name,mat,x,y,z,dx,dy,w=.047):
    v=[(x+a*dx/2,y+c*dy/2,z) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for a,c in zip(v,v[1:]+v[:1]):line(b,name,mat,a,c,w)

def enclosure(b,L,W,H,floor,walls,ceil):
    box(b,"地坪",floor,0,0,-.23,L,W,.45)
    box(b,"顶板",ceil,0,0,H+.16,L+.2,W+.2,.34)
    for sign in (-1,1):
        box(b,"侧墙",walls,0,sign*W/2,H/2,L,.25,H)
        box(b,"端墙",walls,sign*L/2,0,H/2,.28,W,H)

def light(col,x,y,z,watts,size=3):
    lamp=bpy.data.lights.new("顶棚灯具","AREA");lamp.energy=watts
    lamp.shape="DISK"; lamp.size=size
    obj=bpy.data.objects.new("顶棚灯具",lamp); col.objects.link(obj); obj.location=(x,y,z)

def basketball(col):
    b=Batches(col);enclosure(b,42,29.6,13.8,"maple","beige","deck")
    for j in range(162):
        y=-8.9+(j+.5)*.11
        xx=-16.6+R.uniform(0,2.3)
        while xx<16.6:
            w=min(R.uniform(1.45,2.9),16.6-xx)
            if w>.02:
                box(b,"交错拼接木地板","maple",xx+w/2,y,.004,w-.006,.106,.015)
            xx+=w
    rim=.16
    for s in (-1,1):
        box(b,"蓝色端线缓冲区","blue",s*15.18,0,.015,2.29,17.99,.02)
        box(b,"蓝色边线缓冲区","blue",0,s*8.20,.016,28,1.38,.021)
        box(b,"蓝漆三秒区","blue",s*11.05,0,.021,5.8,4.9,.012)
        disk(b,"红色罚球圆心","red",s*8.2,0,.029,1.75)
        rect(b,"白色三秒区线","white",s*11.05,0,.040,5.8,4.9)
        arc(b,"白色远投弧线","white",s*12.43,0,.041,6.75,math.acos(.233) if s>0 else -math.acos(.233),math.tau-math.acos(.233) if s>0 else math.acos(.233))
        for t in (-1,1):
            line(b,"三分线直段","white",(s*12.43+s*1.57,t*6.565,.042),(s*14,t*6.565,.042),.048)
        box(b,"篮球架蓝色移动底座","blue",s*14.65,0,.45,1.35,.83,.89)
        line(b,"篮球架斜支撑","blue",(s*14.64,0,.69),(s*12.95,0,2.96),.18)
        box(b,"篮球板白框","white",s*12.78,0,3.43,.072,1.82,1.06)
        box(b,"篮板内面","clear",s*12.72,0,3.44,.043,1.64,.86)
        arc(b,"红橙篮圈","red",s*12.43,0,3.05,.228,0,math.tau,.028)
        for i in range(12):
            a=i*math.tau/12
            line(b,"篮网","white",(s*12.43+.22*math.cos(a),.22*math.sin(a),3.045),(s*12.43+.13*math.cos(a+.12),.13*math.sin(a+.12),2.70),.008)
        box(b,"端墙顶部深色观赛窗","deck",s*20.82,0,9.28,.15,4.8,1.90)
        for y in (-10,-4,4,10):
            box(b,"竖向蓝色立柱","lightblue",s*20.75,y,7,.30,.28,13.42)
        box(b,"木饰面设备凹廊","sand",s*20.76,0,3.9,.24,20.9,.66)
        box(b,"红色安全门","red",s*20.80,-11.4,1.28,.11,1.45,2.56)
    rect(b,"白色标准化边线","white",0,0,.028,28,15)
    line(b,"中线","white",(0,-7.5,.035),(0,7.5,.035),.05)
    arc(b,"中圈蓝边","blue",0,0,.04,1.80,0,math.tau,.08)
    arc(b,"中圈内白线","white",0,0,.04,1.72,0,math.tau,.04)
    # Blue lower retractable rows; upper concourse with purple and red chair blocks.
    for sign in (-1,1):
        def seat(x,y,z,k):
            box(b,"坐板",k,x,y,z,.438,.365,.067)
            box(b,"靠背",k,x,y+sign*.168,z+.195,.435,.078,.36)
            box(b,"座椅钢架","steel",x,y,z-.122,.045,.258,.23)
        for row in range(4):
            y=sign*(9.10+row*.43);z=.50+row*.22
            for x in (-11.7,11.7):
                box(b,"低位伸缩看台地台","steel",x,y,z-.27,8.6,.45,.30)
                for k in range(18): seat(x-4.08+k*.47,y,z,"lightblue")
        for row in range(8):
            y=sign*(10.3+row*.52);z=3.21+row*.356
            box(b,"高位看台水泥踏步","steel",0,y,z-.43,31.2,.54,.36)
            for k in range(62):
                x=(k-30.5)*.49
                if (5.0<abs(x)<5.85) or (11.2<abs(x)<12.0):continue
                seat(x,y,z,"yellow" if abs(x)<3 and row>=5 else ("red" if abs(x)<4.8 else "purple"))
        box(b,"看台外缘白色挑台","white",0,sign*10.02,2.85,32,.39,.61)
        line(b,"挑台护栏","steel",(-15,sign*9.95,3.80),(15,sign*9.95,3.80),.045)
        for n in range(22):
            x=n*1.42-14.91
            line(b,"挑台栏杆立柱","steel",(x,sign*9.95,3.20),(x,sign*9.95,3.80),.045)
        box(b,"中央通道红色壁面","red",0,sign*14.60,1.62,5.2,.15,2.92)
        for s in (-1,1):
            line(b,"通向下层的斜楼梯","steel",(s*6,sign*10.22,2.9),(s*1.4,sign*14.12,.22),.32)
    for j in range(7):
        x=-18+j*6
        for y in (-13,13):
            box(b,"灯排槽道","steel",x,y,10.74,5.82,.26,.22);light(col,x,y,10.45,1950)
        for k in range(12):
            y=-14.3+k*2.6
            for z in (11.69,13.56):
                line(b,"白色钢桁架弦杆","steel",(x,y,z),(x,y+2.6,z),.155)
            line(b,"桁架斜腹杆","steel",(x,y,11.69),(x,y+2.6,13.56),.105)
            line(b,"桁架竖腹杆","steel",(x,y,11.69),(x,y,13.56),.14)
    for y in range(-12,13,3):
        line(b,"纵向屋面檩条","steel",(-20.7,y,13.42),(20.7,y,13.42),.125)
    b.flush()
    return (17.0,-6.35,3.05),(-2.7,4.3,4.55),21

def setup(args):
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    s=bpy.context.scene;s.name="中国地质大学（北京） · 体育馆篮球馆"
    s.unit_settings.system="METRIC"
    gym=collection("体育馆 · 篮球馆室内（独立参照坐标）")
    eye,target,lens=basketball(gym)
    gym["官方全景"]="https://www.cugb.edu.cn/pano/tyg/"
    gym["场景 ID"]=81848569
    gym["精度"]="场地采用 28 × 15 m 作为尺度锚点，建筑跨度、高度及座椅数量为照片比例估计；不是建筑测绘。"
    cd=bpy.data.cameras.new("篮球馆三分线旁");cd.lens=lens
    cam=bpy.data.objects.new("篮球馆三分线旁",cd);gym.objects.link(cam)
    cam.location=eye;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler();s.camera=cam
    s.world.color=(.12,.12,.12)
    s.render.engine="CYCLES";s.cycles.samples=args.samples
    s.cycles.use_denoising=False
    s.render.resolution_x=args.width;s.render.resolution_y=round(args.width*2/3)
    s.render.resolution_percentage=100;s.render.threads_mode="FIXED";s.render.threads=8
    s.render.image_settings.file_format="JPEG";s.render.image_settings.quality=92
    s.view_settings.view_transform="AgX";s.view_settings.exposure=.46
    args.out.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out/"gym-basketball.blend"),compress=True)
    if not args.no_render:
        s.render.filepath=str(args.out/"gym-basketball.jpg")
        bpy.ops.render.render(write_still=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=LOD/"panorama"/"gym")
    p.add_argument("--samples",type=int,default=28)
    p.add_argument("--width",type=int,default=1104)
    p.add_argument("--no-render",action="store_true")
    setup(p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []))
