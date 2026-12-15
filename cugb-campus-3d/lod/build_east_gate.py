"""Reconstruct an editable East Gate street scene from openly cited visual evidence."""
import argparse, json, math, random, sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from build_blender import collection,cube,material,mesh,prism,surface
CFG=json.loads((HERE/"east_gate_config.json").read_text())
RNG=random.Random(20250317)
PI=math.pi

def lin(c):
    x=int(c,16)/255
    return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4

def rgb(h):return (*[lin(h[k:k+2]) for k in (0,2,4)],1)
def noise_mat(name, dark, light,rough=.72,scale=5,grain=90,bump=.008,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgb(light)
    n=m.node_tree.nodes;e=m.node_tree.links;p=n.get("Principled BSDF")
    p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
    pos=n.new("ShaderNodeNewGeometry")
    coarse=n.new("ShaderNodeTexNoise");coarse.inputs["Scale"].default_value=scale
    coarse.inputs["Detail"].default_value=3.7;coarse.inputs["Roughness"].default_value=.64
    ramp=n.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].position=.24;ramp.color_ramp.elements[0].color=rgb(dark)
    ramp.color_ramp.elements[1].position=.79;ramp.color_ramp.elements[1].color=rgb(light)
    fine=n.new("ShaderNodeTexNoise");fine.inputs["Scale"].default_value=grain;fine.inputs["Detail"].default_value=2.9
    bs=n.new("ShaderNodeBump");bs.inputs["Distance"].default_value=bump;bs.inputs["Strength"].default_value=.43
    e.new(pos.outputs["Position"],coarse.inputs["Vector"]);e.new(coarse.outputs["Fac"],ramp.inputs["Fac"])
    e.new(ramp.outputs["Color"],p.inputs["Base Color"]);e.new(pos.outputs["Position"],fine.inputs["Vector"])
    e.new(fine.outputs["Fac"],bs.inputs["Height"]);e.new(bs.outputs["Normal"],p.inputs["Normal"])
    return m
def pavement(name):
    m=noise_mat(name,"797a76","b5b1a3",.88,3,95,.004)
    n=m.node_tree.nodes;l=m.node_tree.links
    pos=next(o for o in n if o.type=="NEW_GEOMETRY")
    coarse=next(o for o in n if o.type=="TEX_NOISE")
    old=n.get("Principled BSDF")
    tx=n.new("ShaderNodeTexBrick");tx.offset=0.0
    tx.inputs["Scale"].default_value=1
    tx.inputs["Brick Width"].default_value=.56;tx.inputs["Row Height"].default_value=.34
    tx.inputs["Mortar Size"].default_value=.008;tx.inputs["Mortar Smooth"].default_value=.006
    tx.inputs["Color1"].default_value=rgb("9e9b91");tx.inputs["Color2"].default_value=rgb("c3bfb2")
    tx.inputs["Mortar"].default_value=rgb("77756c")
    l.new(pos.outputs["Position"],tx.inputs["Vector"])
    mix=n.new("ShaderNodeMixRGB");mix.blend_type="MULTIPLY";mix.inputs[0].default_value=.38
    l.new(tx.outputs["Color"],mix.inputs[1]);l.new(coarse.outputs["Color"],mix.inputs[2])
    l.new(mix.outputs[0],old.inputs["Base Color"])
    return m

class Batches:
    def __init__(self,group):self.group=group;self.registry={};self.plants={}
    def surf(self,key,mat,v,f):
        name=(key,mat);vs,ps=self.registry.setdefault(name,([],[]));a=len(vs)
        vs.extend(v);ps.extend(tuple(a+k for k in face) for face in f)
    def box(self,key,mat,x,y,z,dx,dy,dz,angle=0):
        c,s=math.cos(angle),math.sin(angle)
        vs=[(x+c*i*dx/2-s*j*dy/2,y+s*i*dx/2+c*j*dy/2,z+k*dz/2)
            for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.surf(key,mat,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def between(self,key,mat,a,b,width,height):
        a,b=Vector(a),Vector(b)
        l=(b-a).length
        if l<1e-6:return
        m=(a+b)*.5
        if abs((b-a).z)<.001:
            self.box(key,mat,*m,l,width,height,math.atan2(b.y-a.y,b.x-a.x));return
        self.tube(key,mat,a,b,min(width,height)/2,min(width,height)/2,5)
    def tube(self,key,mat,a,b,r0,r1,n=8):
        a,b=Vector(a),Vector(b);delta=b-a
        if delta.length<.0005:return
        aim=delta.normalized()
        u=aim.cross(Vector((0,0,1)))
        if u.length<.05:u=aim.cross(Vector((0,1,0)))
        u.normalize();v=aim.cross(u)
        vs=[]
        for loc,r in ((a,r0),(b,r1)):
            for i in range(n):
                ang=math.tau*i/n;vs.append(tuple(loc+r*(math.cos(ang)*u+math.sin(ang)*v)))
        f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        f.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.surf(key,mat,vs,f)
    def ellipsoid(self,key,mat,x,y,z,rx,ry,rz,n=12,layers=8):
        vs=[(x,y,z+rz)]
        for j in range(1,layers):
            b=math.pi*j/layers
            for i in range(n):
                a=math.tau*i/n
                vs.append((x+rx*math.sin(b)*math.cos(a),y+ry*math.sin(b)*math.sin(a),z+rz*math.cos(b)))
        end=len(vs);vs.append((x,y,z-rz))
        f=[]
        for i in range(n):
            k=(i+1)%n
            f.extend(((0,1+i,1+k),(end,1+(layers-2)*n+k,1+(layers-2)*n+i)))
            for j in range(layers-2):
                s=1+j*n
                f.append((s+i,s+i+n,s+k+n,s+k))
        self.surf(key,mat,vs,f)
    def leaf(self,key,mat,x,y,z,rx,ry,rz):
        self.plants.setdefault((key,mat),[]).append(((x,y,z),(rx,ry,rz)))
    def instances(self,key,mat,values):
        data=bpy.data.meshes.new(key)
        data.from_pydata([p for p,s in values],[],[])
        scales=data.attributes.new("cugb_leaf_scale","FLOAT_VECTOR","POINT")
        scales.data.foreach_set("vector",[v for p,s in values for v in s])
        object=bpy.data.objects.new(key,data);self.group.objects.link(object)
        graph=bpy.data.node_groups.new(key+" · 实例","GeometryNodeTree")
        graph.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry")
        graph.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
        n=graph.nodes;l=graph.links
        gi=n.new("NodeGroupInput");go=n.new("NodeGroupOutput")
        sphere=n.new("GeometryNodeMeshIcoSphere");sphere.inputs["Subdivisions"].default_value=2
        material=n.new("GeometryNodeSetMaterial");material.inputs["Material"].default_value=mat
        named=n.new("GeometryNodeInputNamedAttribute");named.data_type="FLOAT_VECTOR";named.inputs["Name"].default_value="cugb_leaf_scale"
        inst=n.new("GeometryNodeInstanceOnPoints")
        l.new(sphere.outputs["Mesh"],material.inputs["Geometry"])
        l.new(material.outputs["Geometry"],inst.inputs["Instance"])
        l.new(gi.outputs["Geometry"],inst.inputs["Points"])
        l.new(named.outputs["Attribute"],inst.inputs["Scale"])
        l.new(inst.outputs["Instances"],go.inputs["Geometry"])
        mod=object.modifiers.new("可编辑叶簇实例","NODES");mod.node_group=graph
        return object
    def flush(self):
        created=[]
        for (key,mat),values in self.plants.items():
            created.append(self.instances(key,mat,values))
        for (k,m),(v,f) in self.registry.items():
            o=mesh(k,v,f,self.group,[m]);created.append(o)
            if o and (k.startswith("树") or k.startswith("雕像")):
                for p in o.data.polygons:p.use_smooth=True
        return created

def place_text(label,x,y,z,size,col,mat,font):
    f=bpy.data.curves.new("石牌字形 "+label,"FONT")
    f.body=label;f.align_x="CENTER";f.align_y="CENTER";f.size=size
    f.extrude=.008;f.bevel_depth=.003
    f.font=font
    ob=bpy.data.objects.new("石牌文字 · "+label,f);col.objects.link(ob)
    ob.location=(x,y,z);ob.rotation_euler=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_euler()
    ob.data.materials.append(mat)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    bpy.ops.object.convert(target="MESH");ob.select_set(False)
    ob["文字说明"]="依照片按左右对称阅读顺序；使用开放许可字体普通排印，不仿刻原字。"
    return ob

def wing(sign,group,m,font):
    y0=CFG["gate_centre_y_local_m"];xi=CFG["gate_inner_x_local_m"];xo=CFG["gate_outer_x_local_m"]
    yi=CFG["inner_open_halfwidth_m"];yo=CFG["outer_end_halfwidth_m"]
    base=.34
    side="北" if sign>0 else "南"
    q=Batches(group)
    def pos(t):
        return (xi+(xo-xi)*t**1.64, y0+sign*(yi+(yo-yi)*t),base)
    def height(t):return 7.48+2.47*t**1.74
    def tangent(t):
        return (Vector(pos(min(1,t+.005)))-Vector(pos(max(0,t-.005)))).normalized()
    # The horizontal joints are constructed as three independent granite courses.
    for k in range(28):
        a,b=k/28,(k+1)/28
        pa,pb=Vector(pos(a)),Vector(pos(b))
        v=(pb-pa).normalized();n=Vector((abs(v.y),-v.x if v.y>0 else v.x,0)).normalized()
        if n.x<0:n=-n
        pa+=v*.009;pb-=v*.009
        for row in range(3):
            f0,f1=row/3,(row+1)/3
            ha=height(a)-2.18;hb=height(b)-2.18
            zs=(ha+2.18*f0+.016,hb+2.18*f0+.016,ha+2.18*f1-.016,hb+2.18*f1-.016)
            vtx=[tuple(p+n*offset+Vector((0,0,z))) for offset in (-.45,.45)
                 for p,z in ((pa,zs[0]),(pb,zs[1]),(pb,zs[3]),(pa,zs[2]))]
            mat=m["granite"+str((k+row+1)%3)]
            q.surf(side+"翼弧形梁 · 独立石材分块",mat,vtx,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for j in range(7):
        t=j/6;x,y,z=pos(t);v=tangent(t)
        top=height(t)-2.17
        angle=math.atan2(v.y,v.x)
        breadth=1.08 if j==6 else (.86 if j==0 else .59)
        q.box(side+"翼第%02d柱 · 阴缝芯体"%(j+1),m["joint"],x,y,base+top/2,breadth*.91,.795,top,angle)
        rows=max(1,math.ceil(top/1.02))
        for k in range(rows):
            bottom=k*top/rows;high=(k+1)*top/rows
            q.box(side+"翼第%02d柱 · 花岗岩面板"%(j+1),m["granite"+str((k+j)%3)],x,y,base+(bottom+high)/2,
                  breadth,.86,high-bottom-.017,angle)
        q.box(side+"翼柱脚石",m["plinth"],x,y,base+.075,breadth+.22,1.06,.17,angle)
    for j,char in enumerate("学大质地国中"):
        t=(j+.53)/6
        x,y,z=pos(t);v=tangent(t);angle=math.atan2(v.y,v.x)
        x+=.49
        ph=1.25+.085*t
        q.box(side+"翼字牌 · 赭红石材",m["redstone"],x,y,base+ph/2,.98,.29,ph,angle)
        place_text(char,x+.167,y,base+ph*.50,.82,group,m["letter"],font)
    q.flush()

def porch_and_road(group,m):
    q=Batches(group)
    y=CFG["gate_centre_y_local_m"]
    # Two walkable levels; joints are shader-based on metre coordinates.
    q.box("学院路 · 干燥沥青",m["asphalt"],571,y,-.16,109,320,.52)
    q.box("东门内轴线 · 暖灰步道",m["pavers"],469,y,-.16,104,48,.28)
    q.box("门前下层踏步 · 深色石鼻",m["plinth"],512.1,y,.072,8.8,39.9,.17)
    q.box("门前下层铺面",m["pavers"],511.76,y,.109,8.48,39.7,.14)
    q.box("门前上层踏步 · 深色石鼻",m["plinth"],510.8,y,.23,9.8,38.9,.16)
    q.box("门前上层灰石铺地",m["pavers"],510.49,y,.286,9.46,38.68,.107)
    q.box("连通内轴灰石地面",m["pavers"],491.1,y,.226,29.9,14.7,.182)
    for k in range(-18,19,2):
        for n in range(2):
            length=1.97+RNG.uniform(-.05,.05)
            q.box("褪色人行道标线 · 示意",m["paint"],525.4+n*1.77,y+k,.108,length,.39,.012)
    # A low pedestrian separator, matching the white/blue typology in the photo.
    x=530.00
    for j in range(-28,29):
        yy=y+j
        q.box("学院路护栏 · 上横杆",m["railwhite"],x,yy+.5,.82,.045,1.01,.043)
        q.box("学院路护栏 · 下横杆",m["railwhite"],x,yy+.5,.194,.045,1.01,.043)
        for step in (.08,.29,.50,.71,.92):
            yyy=yy+step
            q.box("学院路护栏 · 白色立杆",m["railwhite"],x,yyy,.51,.039,.043,.615)
            q.box("学院路护栏 · 蓝色反光段",m["railblue"],x+.025,yyy,.31,.014,.047,.24)
        if j%4==0:
            q.box("护栏支座 · 混凝土",m["asphalt"],x,yy,.073,.49,.42,.16)
            q.box("护栏支柱 · 白色",m["railwhite"],x,yy,.48,.102,.12,.77)
            q.box("护栏柱帽 · 橙色反光",m["orange"],x,yy,.874,.121,.143,.045)
    # Sculpture and avenue visible through the open top of the central portal.
    for sign in (-1,1):
        q.box("门后两侧绿地",m["lawn"],464,y+sign*20,-.12,91,13,.25)
        for j in range(12):
            q.box("绿地混凝土缘石",m["granite1"],420+j*6.3,y+sign*13.52,.075,6.2,.20,.15)
    q.flush()

def security_fence(group,m):
    q=Batches(group);x=504.98;y=CFG["gate_centre_y_local_m"];base=.33
    half=4.24;n=19;dy=2*half/n
    for i in range(n+1):
        yy=y-half+i*dy
        xx=x+(.27 if i%2 else 0)
        q.box("中轴黑色伸缩栅门 · 立杆",m["steel"],xx,yy,base+.94,.036,.057,1.87)
        if i==n:continue
        nx=x+(.27 if not i%2 else 0);ny=yy+dy
        for f in (0,.39,.78):
            q.between("中轴伸缩栅门 · 交叉剪叉",m["steel"],(xx,yy,base+.24+f),(nx,ny,base+.63+f),.039,.034)
            q.between("中轴伸缩栅门 · 交叉剪叉",m["steel"],(xx,yy,base+.63+f),(nx,ny,base+.24+f),.039,.034)
        q.between("栅门顶栏",m["steel"],(xx,yy,base+1.78),(nx,ny,base+1.78),.051,.046)
    q.box("中轴栅门服务立柜",m["steel"],x,y,.97,.26,.55,1.56)
    q.box("立柜见光面",m["railwhite"],x+.135,y,1.02,.015,.34,1.03)
    q.flush()

def sculpture(group,m):
    q=Batches(group);x=474.9;y=CFG["gate_centre_y_local_m"]-.2
    q.box("中轴雕像 · 深赭红基座",m["redstone"],x,y,1.51,4.9,4.85,3.02)
    q.box("基座压顶",m["plinth"],x,y,3.00,5.04,4.96,.20)
    q.box("基座底座台阶",m["granite1"],x,y,.19,6.9,7.1,.37)
    q.box("雕像石台",m["statue"],x,y,3.17,2.31,2.3,.3)
    mat=m["statue"]
    for side,dx in ((-1,.17),(1,-.28)):
        q.tube("雕像剪影 · 站姿",mat,(x+dx,y+side*.32,3.31),(x,y+side*.37,5.29),.27,.40,9)
        q.ellipsoid("雕像剪影 · 鞋",mat,x+dx+.20,y+side*.30,3.43,.29,.25,.17,8,6)
    rings=[(4.30,.45,.57),(4.55,.46,.60),(5.10,.47,.62),(5.60,.55,.68),
           (6.30,.51,.70),(6.88,.5,.85),(7.41,.35,.65),(7.69,.27,.3)]
    n=15;verts=[];faces=[]
    for z,a,b in rings:
        for i in range(n):
            t=i*math.tau/n;fold=1+.071*math.sin(5*t+z*.76)
            verts.append((x+fold*a*math.cos(t),y+fold*b*math.sin(t),z))
    for j in range(len(rings)-1):
        for i in range(n):faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    q.surf("雕像剪影 · 可编辑衣褶",mat,verts,faces)
    q.tube("雕像剪影 · 颈项",mat,(x,y,7.47),(x-.02,y,7.85),.23,.22,11)
    q.ellipsoid("雕像剪影 · 头部",mat,x+.075,y-.02,8.01,.40,.34,.47,15,10)
    q.ellipsoid("雕像剪影 · 鼻型",mat,x+.424,y-.01,7.94,.119,.10,.120,9,7)
    for A,B,C in [((x+.01,y+.7,7.08),(x+.126,y+.98,6.22),(x+.25,y+.66,5.42)),
                  ((x-.02,y-.65,7.13),(x+.3,y-.82,6.49),(x+.59,y-.41,6.11))]:
        q.tube("雕像剪影 · 手臂",mat,A,B,.27,.225,11);q.tube("雕像剪影 · 手臂",mat,B,C,.225,.15,10)
        q.ellipsoid("雕像剪影 · 手部",mat,*C,.20,.17,.23,10,8)
    q.flush()

def teaching_5(scene,group,m,font,summer):
    building=next(o for o in scene.objects if o.get("地图ID")=="w171762249")
    for ob in building.children_recursive:
        if ob.type=="MESH":ob.hide_render=True
    building.data.materials[0]=m["teachbrick"];building.data.materials[1]=m["roof"]
    corners=[building.matrix_world@Vector(p) for p in building.bound_box]
    x=max(p.x for p in corners)-.62
    y=(max(p.y for p in corners)+min(p.y for p in corners))/2
    w=max(p.y for p in corners)-min(p.y for p in corners)-1.2
    z=building["高度 m"]
    a=Batches(group)
    a.box("教五楼朝东主立面 · 淡石板围护",m["teachsand"],x+.31,y,z/2,.98,w,z-.20)
    a.box("教五楼 · 花岗岩勒脚",m["plinth"],x+.88,y,.66,.56,w+.35,1.18)
    a.box("教五楼 · 檐口石条",m["teachsand"],x+.92,y,z-.33,.79,w+.76,.78)
    a.box("教五楼 · 顶部压边",m["roof"],x+.91,y,z+.10,.93,w+1.04,.11)
    count=30
    for iy in range(count):
        yc=y+((iy+.5)/count-.5)*w
        for j in range(5):
            zlo=1.25+j*((z-2.07)/5)
            a.box("教五楼 · 红砖窗间墙",m["teachbrick"],x+.86,yc,zlo+2.11,.17,2.24,2.85)
            a.box("教五楼 · 暗色窗洞",m["steel"],x+.959,yc,zlo+1.96,.055,1.53,2.01)
            a.box("教五楼 · 蓝灰窗玻璃",m["wingglass"],x+.992,yc,zlo+1.96,.045,1.43,1.90)
            for dy in (-.74,0,.74):
                a.box("教五楼 · 铝合金窗框",m["railwhite"],x+1.028,yc+dy,zlo+1.96,.072,.054,1.98)
            for dz in (-.95,.20,.95):
                a.box("教五楼 · 铝合金窗框",m["railwhite"],x+1.034,yc,zlo+1.96+dz,.074,1.53,.050)
            if (iy+2*j)%3==0 and j>0:
                a.box("教五楼 · 窗下空调外机示意",m["granite2"],x+1.17,yc-.20,zlo+.53,.34,.48,.39)
                a.box("教五楼 · 外机格栅",m["steel"],x+1.35,yc-.20,zlo+.53,.021,.36,.29)
    a.box("教五楼 · 居中门廊雨棚",m["teachsand"],x+3.14,y,4.54,6.33,14.36,.56)
    for d in (-5.69,-1.99,1.99,5.69):
        a.box("教五楼 · 门廊浅色方柱",m["granite2"],x+5.03,y+d,2.28,.62,.63,4.56)
    for i in range(5):
        h=.22*(5-i);a.box("教五楼 · 门前台阶",m["teachsand"],x+5.9+.42*i,y,h/2,.46,14.6,h)
    a.flush()
    if summer:
        for i,c in enumerate("中国地质大学"):
            place_text(c,x+.9,y+(i-2.5)*3.0,z+1.45,2.1,group,m["redstone"],font)

def branches(group,m,summer):
    q=Batches(group)
    tr=m["bark"];leaf=m["leaf"]
    positions=[
       (511.0,-8.4,13.4),(509.8,-3.6,14.2),(504.2,-11.7,12.1),
       (513.1,34.5,14.1),(507.7,30.5,13.5),(506.0,25.9,14.8),
       (491.4,-5.2,12.0),(494.4,29.2,12.8),(479.6,29.4,11.8),
       (459.8,-3.3,13.2),(447.6,27.9,12.3),(453.5,2.17,9.5),
       (497.8,1.3,10.7),(487.0,27.8,11.9)]
    def sprout(start,direction,l,rad,depth,shade):
        start=Vector(start);d=Vector(direction).normalized()
        z=Vector((0,0,1));human=Vector((RNG.uniform(-.25,.25),RNG.uniform(-.25,.25),.16))
        mid=start+d*l*.51
        last=mid+(d+human).normalized()*l*.50
        q.tube("树干与可编辑分枝",tr,start,mid,rad,rad*.73,7 if depth>1 else 5)
        q.tube("树干与可编辑分枝",tr,mid,last,rad*.73,rad*.44,6 if depth>1 else 4)
        if depth<1:
            if summer and RNG.random()<.71:
                for j in range(3):
                    center=last+Vector(tuple(RNG.uniform(-.65,.65) for _ in range(3)))
                    q.leaf("树冠 · 夏季可编辑实例",leaf[(shade+j)%3],*center,
                       RNG.uniform(.35,1.05),RNG.uniform(.4,1),RNG.uniform(.32,.75))
            return
        theta=RNG.uniform(0,math.tau)
        for i in range(3 if depth>1 else 2):
            angle=theta+i*(math.tau/3)+RNG.uniform(-.41,.42)
            radial=Vector((math.cos(angle), math.sin(angle), RNG.uniform(.30,.98)))
            new=(d*.43+radial*.74+z*.2).normalized()
            sprout(mid.lerp(last,RNG.uniform(.05,.97)),new,l*RNG.uniform(.51,.70),rad*.43,depth-1,shade+i)
    for k,(x,y,h) in enumerate(positions):
        q.tube("树干与可编辑分枝",tr,(x,y,0),(x-.15,y+.14,h*.56),.29,.137,12)
        for j in range(8):
            az=j*math.tau/8+k*1.91
            d=(.81*math.cos(az),.81*math.sin(az),.61)
            sprout((x-.14,y+.12,h*(.34+RNG.uniform(0,.22))),d,h*RNG.uniform(.34,.52),RNG.uniform(.09,.165),3,k+j)
    for side in (-1,1):
        for i in range(19):
            x=457+i*2.1;y=CFG["gate_centre_y_local_m"]+side*(8.4+RNG.uniform(.4,2))
            q.ellipsoid("轴线绿篱 · 示意",leaf[i%3],x,y,.57,.92,.53,.64,10,6)
    q.flush()

def setup_sun(scene,group,summer):
    world=bpy.data.worlds.new("春日大气散射")
    world.use_nodes=True;scene.world=world
    n=world.node_tree.nodes;l=world.node_tree.links
    sky=n.new("ShaderNodeTexSky");sky.sky_type="NISHITA"
    sky.sun_elevation=math.radians(CFG["sun_altitude_degrees"]);sky.sun_rotation=math.radians(-69);sky.sun_disc=False
    sky.altitude=.085;sky.air_density=1.02;sky.dust_density=1.12;sky.ozone_density=1.0
    bg=n.get("Background");bg.inputs["Strength"].default_value=.23;l.new(sky.outputs["Color"],bg.inputs["Color"])
    camera_bg=n.new("ShaderNodeBackground");camera_bg.inputs["Strength"].default_value=.72
    coord=n.new("ShaderNodeTexCoord");sep=n.new("ShaderNodeSeparateXYZ")
    l.new(coord.outputs["Normal"],sep.inputs[0])
    ramp=n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=.0;ramp.color_ramp.elements[0].color=rgb("89b6e4")
    ramp.color_ramp.elements[1].position=.43;ramp.color_ramp.elements[1].color=rgb("3a7fc4")
    l.new(sep.outputs["Z"],ramp.inputs["Fac"]);l.new(ramp.outputs["Color"],camera_bg.inputs["Color"])
    ray=n.new("ShaderNodeLightPath");composite=n.new("ShaderNodeMixShader")
    l.new(ray.outputs["Is Camera Ray"],composite.inputs[0]);l.new(bg.outputs[0],composite.inputs[1])
    l.new(camera_bg.outputs[0],composite.inputs[2]);l.new(composite.outputs[0],n.get("World Output").inputs["Surface"])
    sun=bpy.data.lights.new("三月东门 · 太阳约161°","SUN")
    sun.energy=3.35 if not summer else 2.9;sun.angle=math.radians(.62);sun.color=(1,.91,.83)
    light=bpy.data.objects.new(sun.name,sun);group.objects.link(light)
    tosun=Vector((.222,-.649,.728));light.rotation_euler=(-tosun).to_track_quat("-Z","Y").to_euler()

def create_materials():
    names={
      "granite0":("花岗岩板浅灰","b0afaa","e4e2d8",.74,9,165,.006),
      "granite1":("花岗岩板暖灰","a3a49f","d2d2c8",.78,8.5,175,.006),
      "granite2":("花岗岩板中性","b7b8b4","deddd3",.68,8.9,160,.005),
      "plinth":("深灰台阶石","43474b","7c7a71",.81,7,140,.006),
      "redstone":("赭红抛光花岗岩","563334","855548",.42,10,235,.0035),
      "joint":("石缝阴影","6b6d69","8b8c84",.89,9,100,.002),
      "steel":("深色金属栏杆","242930","515455",.48,10,100,.002,.2),
      "letter":("石牌金属字","b6a77b","eee0ac",.28,14,160,.002,.52),
      "asphalt":("旧干沥青","242528","585957",.92,13,190,.012),
      "paint":("磨损的白色道路漆","a5a39a","e6e2d5",.85,8,230,.003),
      "railwhite":("路栏白色粉末涂层","aeb6b3","dcdcd5",.48,12,110,.003),
      "railblue":("交通蓝漆","284e72","5275a0",.53,9,110,.003),
      "orange":("道路橙色反光件","ad503e","ec7864",.49,22,90,.002),
      "lawn":("早春草坪","435541","788466",.95,9,190,.009),
      "statue":("雕像浅灰白大理石","b7b8b1","e6e6dd",.69,9,170,.004),
      "teachsand":("教五楼老浅石墙","aa9c89","ede1c9",.87,4,115,.006),
      "teachbrick":("教五楼暖红砖","7c4d3a","ae7860",.89,5,140,.008),
      "roof":("教五楼灰色檐口","6d7265","a5a595",.79,8,180,.004),
      "wingglass":("旧窗蓝灰反光","324f63","779cae",.25,5,80,.002,.25),
      "bark":("褐色树皮","342b23","776453",.91,16,185,.023)}
    m={k:noise_mat(*v) for k,v in names.items()}
    m["pavers"]=pavement("方块铺装 / 按米制坐标")
    m["leaf"]=[noise_mat("早春绿篱"+str(i),a,b,.94,8,130,.015) for i,(a,b) in enumerate(
        [("233321","677547"),("35462b","728951"),("3b542e","839666")])]
    return m

def main(args):
    bpy.ops.wm.open_mainfile(filepath=str(args.base.resolve()))
    scene=bpy.context.scene
    scene.name="学院路东门 · 参照实拍的街景样板"
    studio=bpy.data.collections.get("90 · 相机、灯光与渲染台")
    if studio:studio.hide_render=True;studio.hide_viewport=True
    for ob in bpy.data.objects:
        if ob.name.startswith("东门 · 弧形石柱列") or ob.name.startswith("中国地质大学东门 ·"):
            ob.hide_render=True;ob.hide_set(True)
    L=collection("LOD · 东门街景 / 照片佐证 + 推定细节")
    gate=collection("A · 14根花岗岩柱、两翼曲梁、红棕字牌",L)
    ground=collection("B · 台阶、路面、校门后绿化",L)
    fence=collection("C · 护栏与伸缩栅门",L)
    art=collection("D · 人物雕像剪影（示意）",L)
    mainfront=collection("E · 教五楼东立面局部",L)
    plants=collection("F · 春季枝干；夏季叶片可选",L)
    camera_group=collection("G · 实拍位置参照与昼光",L)
    m=create_materials()
    font=bpy.data.fonts.load(str(HERE/"campus-plaque-glyphs.otf"))
    porch_and_road(ground,m)
    for sign in (-1,1):wing(sign,gate,m,font)
    security_fence(fence,m);sculpture(art,m);teaching_5(scene,mainfront,m,font,args.summer)
    branches(plants,m,args.summer);setup_sun(scene,camera_group,args.summer)
    cd=bpy.data.cameras.new("2025 地面相机参照 · 24 mm")
    cd.lens=CFG["camera_lens_mm"];cd.sensor_width=CFG["camera_sensor_width_mm"];cd.clip_end=1800
    cam=bpy.data.objects.new(cd.name,cd);camera_group.objects.link(cam)
    cam.location=CFG["camera_local_utm_m"]
    target=Vector((502,CFG["gate_centre_y_local_m"],4.28))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    cam["位置"]="来自照片经纬度投影；眼高推定。"
    cam["姿态"]="保留近西方向，微调中心线和俯仰；不是相机标定结果。"
    scene.camera=cam;scene["研究范围"]="东门—教五楼的照片参照样板。其他建筑保留底图精度。"
    scene.render.engine="CYCLES";scene.cycles.use_denoising=False;scene.cycles.samples=args.samples
    scene.cycles.max_bounces=7
    scene.render.resolution_x=args.width;scene.render.resolution_y=round(args.width*2/3)
    scene.render.resolution_percentage=100;scene.render.threads_mode="FIXED";scene.render.threads=12
    scene.render.image_settings.file_format="JPEG";scene.render.image_settings.quality=94
    scene.view_settings.view_transform="AgX"
    try:scene.view_settings.look="AgX - Medium High Contrast"
    except TypeError:pass
    scene.view_settings.exposure=.34
    scene.render.film_transparent=False
    args.out.mkdir(parents=True,exist_ok=True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.region_3d.view_perspective="CAMERA"
                area.spaces.active.shading.type="SOLID"
                area.spaces.active.shading.color_type="MATERIAL"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out/"cugb-east-gate-street.blend"),compress=True)
    scene.render.filepath=str(args.out/"cugb-east-gate-street.jpg")
    if not args.no_render:bpy.ops.render.render(write_still=True)
    print("East Gate: 14 piers, 12 plaque bays, procedural geometry and materials, no reference image used in the scene.")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base",type=Path,default=ROOT/"model/cugb-xueyuan.blend")
    p.add_argument("--out",type=Path,default=HERE)
    p.add_argument("--width",type=int,default=1440)
    p.add_argument("--samples",type=int,default=56)
    p.add_argument("--summer",action="store_true")
    p.add_argument("--no-render",action="store_true")
    main(p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []))
