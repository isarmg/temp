"""Rebuild the photographed evergreen and fence backdrop behind Jinshiping 052–055."""
import math
from random import Random

import bpy
from mathutils import Quaternion, Vector

COL = "金石坪 · 051至055展位后的常绿树与围网"
LIB = "金石坪 · 常绿枝叶母版（供实例）"
SOURCE = "https://www.cugb.edu.cn/pano/qjxy/b/"
SLOPE = .034
CENTER = 247.49
FENCE_Y = 107.87
HEDGE_Y = 108.89
WEST, JOIN = 193.93, 239.90
GAPS = ((196.10,1.17),(209.0,1.31),(221.90,1.22),(234.8,1.19))

# Photo-fit silhouette anchors, not surveyed trees or botanical identifications.
# Station, x, offset from fence, height, lateral span, crown habit, seed.
TREES=(
    (55,197.6,.94,7.63,1.55,"full",5504),
    (54,202.0,.76,6.39,1.28,"open",5407),
    (54,205.8,1.11,8.58,1.70,"spire",5408),
    (54,211.4,1.20,7.60,1.66,"full",5412),
    (53,214.5,1.30,6.71,1.20,"spire",5312),
    (53,217.7,.89,6.29,1.25,"open",5313),
    (53,221.0,1.06,7.79,1.55,"spire",5314),
    (53,224.3,1.20,9.56,1.87,"full",5318),
    (52,227.0,1.12,8.47,1.76,"spire",5202),
    (52,230.0,.92,6.28,1.25,"open",5203),
    (52,232.7,1.29,7.84,1.50,"open",5205),
    (52,236.0,1.11,9.32,1.83,"full",5209),
    (51,239.6,.99,6.21,1.28,"open",5104),
    (51,243.1,1.09,9.06,1.65,"spire",5106),
    (51,246.4,.95,7.51,1.12,"open",5109),
)

UP=Vector((0,0,1))

def q(x,y,z):
    return x, y+(x-CENTER)*SLOPE, z


def mat(name, color, tone=None, scale=11.):
    choice=bpy.data.materials.new("金石坪后缘 · "+name)
    choice.diffuse_color=(*color,1.)
    choice.use_nodes=True
    n,l=choice.node_tree.nodes,choice.node_tree.links
    p=n.get("Principled BSDF")
    p.inputs["Roughness"].default_value=.78
    p.inputs["Base Color"].default_value=(*color,1.)
    if tone:
        tc=n.new("ShaderNodeTexCoord")
        tex=n.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value=scale
        tex.inputs["Detail"].default_value=2.6
        l.new(tc.outputs["Object"],tex.inputs["Vector"])
        ramp=n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position=.22
        ramp.color_ramp.elements[0].color=(*color,1.)
        ramp.color_ramp.elements[1].position=.81
        ramp.color_ramp.elements[1].color=(*tone,1.)
        l.new(tex.outputs["Fac"],ramp.inputs[0])
        l.new(ramp.outputs["Color"],p.inputs["Base Color"])
    return choice


class Batch:
    def __init__(self):
        self.v,self.f,self.mi=[],[],[]
    def push(self,vs,fs,m=0):
        i=len(self.v);self.v.extend(vs)
        self.f.extend(tuple(j+i for j in f) for f in fs)
        self.mi.extend([m]*len(fs))
    def prism(self,a,b,lo,hi,z0,z1,m=0):
        xy=((a,lo),(b,lo),(b,hi),(a,hi))
        self.push([q(x,y,z) for z in (z0,z1) for x,y in xy],
          [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def tube(self,ps,rs,n,m=0):
        k=len(ps)
        vs=[]
        for j,(p,r) in enumerate(zip(ps,rs)):
            d=(ps[min(j+1,k-1)]-ps[max(0,j-1)]).normalized()
            h=d.cross(UP)
            if h.length_squared<.0001:h=d.cross(Vector((0,1,0)))
            h.normalize()
            w=d.cross(h).normalized()
            vs.extend(tuple(p+r*(h*math.cos(a*math.tau/n)+w*math.sin(a*math.tau/n))) for a in range(n))
        fs=[tuple(reversed(range(n)))]
        for j in range(k-1):
            fs.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n))
        fs.append(tuple(range((k-1)*n,k*n)))
        self.push(vs,fs,m)
    def object(self,c,name,mats):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        me.update()
        for m in mats:me.materials.append(m)
        for f,i in zip(me.polygons,self.mi):f.material_index=i
        ob=bpy.data.objects.new(name,me)
        c.objects.link(ob)
        return ob


def folded(batch,o,d,side,ll,ww,bend,i):
    tip=o+d*ll+UP*bend
    base=o+d*(ll*.22)
    crest=o+d*(ll*.47)+UP*(ww*.51+bend*.47)
    batch.push([o,base-side*ww*.64,tip,base+side*ww*.64,crest],
               [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],i)


def twig_prototype(c,bark,greens,i):
    r=Random(71033+i*719)
    b=Batch()
    root=Vector()
    top=Vector((.84+i*.05,r.uniform(-.075,.075),.12+i*.018))
    b.tube([root,top*.50,top],[.014,.010,.004],5,0)
    for k in range(8):
        o=top*((k+1.)/10)
        side=(-1 if k%2 else 1)
        theta=side*(.45+r.uniform(.22,.74))
        d=Vector((math.cos(theta),math.sin(theta),r.uniform(-.23,.36))).normalized()
        spray_end=o+d*(.25+r.uniform(.08,.26))*(1-.041*k)
        b.tube([o,spray_end],[.008,.0028],4,0)
        for j in range(5):
            sgn=(-1 if j%2 else 1)
            s=o.lerp(spray_end,(j+.62)/5.6)
            flank=Vector((-d.y,d.x,r.uniform(-.38,.30))).normalized()
            leaf=(d*.79+flank*(sgn*r.uniform(.35,.75))).normalized()
            leafside=Vector((-leaf.y,leaf.x,r.uniform(-.47,.48))).normalized()
            folded(b,s,leaf,leafside,r.uniform(.118,.194)*(1-.058*j),r.uniform(.021,.052),r.uniform(.02,.091),1+r.randrange(3))
    out=b.object(c,f"金石坪常绿枝梢母版 {i+1}",[bark]+greens)
    out["可编辑"]="围绕长枝分叉的折面叶簇"
    return out


def instancer_graph(proto,i):
    gr=bpy.data.node_groups.new(f"金石坪针鳞叶枝 · 轻量版 {i+1}","GeometryNodeTree")
    gr.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry")
    gr.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    nn,lk=gr.nodes,gr.links
    gi,go=nn.new("NodeGroupInput"),nn.new("NodeGroupOutput")
    gi.location=(-500,120);go.location=(440,140)
    oi=nn.new("GeometryNodeObjectInfo")
    oi.transform_space="ORIGINAL"
    oi.inputs["Object"].default_value=proto
    oi.location=(-495,-65)
    ri=nn.new("GeometryNodeInputNamedAttribute")
    si=nn.new("GeometryNodeInputNamedAttribute")
    ri.data_type=si.data_type="FLOAT_VECTOR"
    ri.inputs["Name"].default_value="timber_spray_rotation"
    si.inputs["Name"].default_value="timber_spray_scale"
    ri.location=(-495,-320);si.location=(-495,-540)
    rt=nn.new("FunctionNodeEulerToRotation")
    rt.location=(-190,-293)
    ii=nn.new("GeometryNodeInstanceOnPoints")
    ii.location=(175,143)
    lk.new(gi.outputs["Geometry"],ii.inputs["Points"])
    lk.new(oi.outputs["Geometry"],ii.inputs["Instance"])
    lk.new(ri.outputs["Attribute"],rt.inputs["Euler"])
    lk.new(rt.outputs["Rotation"],ii.inputs["Rotation"])
    lk.new(si.outputs["Attribute"],ii.inputs["Scale"])
    lk.new(ii.outputs["Instances"],go.inputs["Geometry"])
    return gr


def anchor_cloud(c,root,name,rec,graph):
    b=Batch()
    b.v=[tuple(v[0]) for v in rec]
    o=b.object(c,name,[])
    o.parent=root
    for j,name in enumerate(("timber_spray_rotation","timber_spray_scale"),1):
        at=o.data.attributes.new(name,"FLOAT_VECTOR","POINT")
        at.data.foreach_set("vector",[float(v) for row in rec for v in row[j]])
    m=o.modifiers.new("枝梢实例 · 保留变换","NODES")
    m.node_group=graph
    return o


def tree_geometry(c,spec,index,bark,graphs):
    station,x,offset,h,span,habit,seed=spec
    r=Random(seed)
    root=bpy.data.objects.new(f"金石坪后缘 · 常绿 {index:02d}",None)
    c.objects.link(root)
    root.empty_display_type="PLAIN_AXES"
    root.empty_display_size=.29
    root.location=q(x,FENCE_Y-offset,-.027)
    root["实景站点"]=6664918-station
    root["轮廓"]="偏宽塔形" if habit=="full" else "细长尖冠" if habit=="spire" else "枝间透空"
    root["比例基准"]="围网、矿石台位及相邻校方全景，非逐株测绘"
    b=Batch()
    drift=Vector((r.uniform(-.38,.47),r.uniform(-.28,.28),0))
    def trunk(t):
        return Vector((drift.x*t*t+.094*math.sin(t*7+seed)*t,
                       drift.y*t*t-.084*math.sin(t*5.3+seed)*t,h*t))
    trunk_steps=[j/13 for j in range(14)]
    rad=r.uniform(.125,.202)
    b.tube([trunk(t) for t in trunk_steps],[max(.009,rad*(1-t)**.79+(.036 if j==0 else 0)) for j,t in enumerate(trunk_steps)],10)
    if habit=="full":
        ft=r.uniform(.45,.64)
        f=trunk(ft);g=trunk(.91)+Vector((.23,.27,-.045))
        b.tube([f,f.lerp(g,.42)+Vector((.18,-.03,.06)),g],[.052,.026,.0065],7)
    groups=[[] for g in graphs]
    floor={"full":.26,"spire":.33,"open":.32}[habit]
    tiers={"full":17,"spire":16,"open":14}[habit]
    period=r.uniform(2.07,2.82)
    tilt=r.uniform(-.14,.40)
    for j in range(tiers):
        t=floor+(.981-floor)*(j/(tiers-1))
        prof=(1-((t-floor)/(1-floor)))**(.67 if habit=="full" else .89 if habit=="spire" else .72)
        prof*=min(1.,.56+(t-floor)*8.0)
        for k in range(r.randrange(4,8) if j<tiers-2 else r.randrange(3,5)):
            a=period*j+math.tau*k/6+r.uniform(-.37,.37)
            if (math.sin(a+seed)+.34*math.sin(4.9*a+j))>1.18 and r.random()<.55:
                continue
            t0=t+r.uniform(-.016,.019)
            a0=trunk(t0)
            d=Vector((math.cos(a),math.sin(a),0.))
            across=Vector((-d.y,d.x,0.))
            variation=(1+.16*math.sin(a*2.1+seed)+.10*math.cos(a+seed))
            reach=span*max(.10,prof)*variation*r.uniform(.74,1.20)
            a1=a0+d*(reach*.48)+across*r.uniform(-.13,.13)*reach+UP*r.uniform(-.15,.10)
            # Below the panel cap keep new branches on the field side of the wire.
            if a0.z<3.40 and d.y>0:
                reach=min(reach,max(.32,(offset-.20)/max(.25,d.y)))
                a1=a0+d*(reach*.48)+UP*r.uniform(-.08,.10)
            a2=a0+d*reach+across*r.uniform(-.18,.20)*reach+UP*(r.uniform(.04,.34)+tilt*.21)
            rs=max(.016,.059*(1-t0)**.67*max(.4,reach))
            b.tube([a0,a1,a2],[rs,rs*.55,.005],6)
            for m in range(4 if habit!="open" else 3):
                f=(m+.85)/(4.43 if habit!="open" else 3.48)
                s=a0.lerp(a1,f*2) if f<.49 else a1.lerp(a2,max(0.,(f-.49)*1.96))
                if m and (m+j+k)%3!=0:
                    e=s+across*(r.choice((-1,1))*.14*reach)+d*.125*reach+UP*r.uniform(.08,.231)
                    b.tube([s,e],[.012,.004],5)
                    s=e
                yaw=a+r.uniform(-.79,.79)
                heading=Vector((math.cos(yaw),math.sin(yaw),r.uniform(.08,.88)))
                if s.z<3.52 and s.y>offset-.32:
                    heading.y=min(heading.y,-.41)
                rot=heading.to_track_quat('X','Z') @ Quaternion((1,0,0),r.uniform(-.52,.52))
                size=r.uniform(.32,.56) if j>=tiers-3 else r.uniform(.49,.96)*min(1.2,.62+.28*reach)
                if s.z<3.50 and (s.y+max(0.,heading.y)*size) > offset-.16:
                    size=min(size,.34)
                groups[(j+k+m+seed)%len(graphs)].append((s,rot.to_euler(),(size,size*r.uniform(.76,1.17),size*r.uniform(.82,1.22))))
    woody=b.object(c,f"常绿 {index:02d} · 可编辑树干与分枝",[bark])
    woody.parent=root
    for p in woody.data.polygons:p.use_smooth=True
    for i,(grp,graph) in enumerate(zip(groups,graphs),1):
        anchor_cloud(c,root,f"常绿 {index:02d} · 枝梢点位 {i}",grp,graph)
    root["实例点数"]=sum(map(len,groups))
    return root["实例点数"]


def edge_fence(c,metal):
    poles,rails,mesh=Batch(),Batch(),Batch()
    spans=15
    posts=[WEST+(JOIN-WEST)*i/spans for i in range(spans+1)]
    for x in posts[:-1]:
        poles.prism(x-.033,x+.033,FENCE_Y-.034,FENCE_Y+.034,-.026,3.117)
    for lo,hi in zip(posts,posts[1:]):
        for zz in (.135,1.58,3.071):
            rails.prism(lo+.030,hi-.028,FENCE_Y-.027,FENCE_Y+.027,zz,zz+.034)
        for direction in (-1,1):
            for j in range(-41,49):
                x=lo+j*.131
                ext=direction*(3.055-.168)/1.18
                t=sorted([(lo+.045-x)/ext,(hi-.045-x)/ext])
                a,b=max(0.,t[0]),min(1.,t[1])
                if b<=a:continue
                a0,b0=x+ext*a,x+ext*b
                za,zb=.168+a*(3.055-.168),.168+b*(3.055-.168)
                y=FENCE_Y+.005*direction
                r=.0051
                mesh.push([q(a0-r,y,za),q(a0+r,y,za),q(b0+r,y,zb),q(b0-r,y,zb)],[(0,1,2,3)])
    poles.object(c,"金石坪后缘 · 绿钢立柱",[metal])
    rails.object(c,"金石坪后缘 · 横档收边",[metal])
    mesh.object(c,"金石坪后缘 · 可透视菱形网丝",[metal])
    return spans


def hedge(c,stone,green):
    ends=[];start=WEST
    for x,w in GAPS:
        ends.append((start,x-w/2))
        start=x+w/2
    ends.append((start,239.68))
    base,skirts,foliage,paths=Batch(),Batch(),Batch(),Batch()
    rng=Random(6664865)
    for lo,hi in ends:
        base.prism(lo,hi,HEDGE_Y-.165,HEDGE_Y+.155,.010,.324)
        skirts.prism(lo,hi,HEDGE_Y-.314,HEDGE_Y-.239,.015,.085)
        skirts.prism(lo,hi,HEDGE_Y+.236,HEDGE_Y+.302,.015,.076)
        for j in range(max(1,int((hi-lo)*151))):
            x=rng.uniform(lo+.028,hi-.028)
            y=HEDGE_Y+rng.uniform(-.244,.240)
            z=rng.uniform(.15,.485)+.031*math.sin(x*1.64)+rng.uniform(-.014,.018)
            if j%6==0:
                z=max(z,.464+.024*math.cos(x*.72)+rng.uniform(-.032,.023))
            angle=rng.uniform(-math.pi,math.pi)
            d=Vector((math.cos(angle),math.sin(angle),rng.uniform(-.28,.54)))
            side=Vector((-d.y,d.x,rng.uniform(-.23,.21)))
            o=Vector(q(x,y,z))
            folded(foliage,o,d,side,rng.uniform(.048,.098),rng.uniform(.014,.035),rng.uniform(-.009,.023),rng.randrange(len(green)))
    for x,w in GAPS:
        paths.prism(x-w/2+.060,x+w/2-.060,108.63,112.688,-.026,.051)
    base.object(c,"金石坪后缘 · 修剪篱体基底",green)
    skirts.object(c,"金石坪后缘 · 贴地石边",[stone])
    foliage.object(c,"金石坪后缘 · 矮篱折叶",green)
    paths.object(c,"金石坪后缘 · 四处石铺凹口",[stone])
    return len(ends)


def apply_jinshiping_sport_edge(scene,parent=None):
    for key in ("金石坪 · 矮绿篱修剪面 · 折叶","操场围网 · 七立柱","展位 053 · 红花岗岩座",
                "金石坪标本 · 西段草面 09"):
        if not scene.objects.get(key):
            raise ValueError("Missing the existing campus backdrop alignment: "+key)
    if bpy.data.collections.get(COL) or bpy.data.collections.get(LIB):
        raise ValueError("Jinshiping backdrop already present")
    c=bpy.data.collections.new(COL)
    (parent or scene.collection).children.link(c)
    lib=bpy.data.collections.new(LIB)
    lib.use_fake_user=True
    c["证据"]=SOURCE+" · 050–055 前脸、052/l、053/l、054/l、055/l"
    c["范围"]="只接既有金石坪围网以西；不搬旧展位、不改变道路/球场几何。"
    bark=mat("常绿乔木纵裂皮",(.071,.049,.027),(.157,.109,.068),17.)
    greens=[
        [mat("针鳞叶青色",(.048,.081,.024),(.111,.168,.064)),mat("针鳞叶黄绿梢",(.087,.128,.036),(.162,.213,.079)),mat("针鳞叶深芯",(.029,.053,.020),(.087,.116,.041))],
        [mat("针鳞叶秋橄榄",(.067,.088,.030),(.146,.151,.054)),mat("针鳞叶软尖",(.094,.120,.039),(.186,.192,.071)),mat("针鳞叶暗边",(.033,.057,.023),(.090,.112,.047))],
        [mat("针鳞叶灰生绿",(.069,.096,.048),(.132,.173,.094)),mat("针鳞叶稍亮侧",(.085,.119,.058),(.181,.203,.113)),mat("针鳞叶内芯",(.034,.061,.029),(.075,.105,.057))]
    ]
    graphs=[instancer_graph(twig_prototype(lib,bark,pal,i),i) for i,pal in enumerate(greens)]
    anchors=sum(tree_geometry(c,t,j,bark,graphs) for j,t in enumerate(TREES,1))
    green=[m for m in scene.objects["金石坪 · 矮绿篱修剪面 · 折叶"].data.materials]
    gray=bpy.data.materials.get("金石坪 · 浅灰窄砖与条石") or mat("灰砖",(.31,.30,.266),(.39,.39,.34),42.)
    metal=mat("灰绿烤漆细钢网",(.028,.070,.042),(.065,.123,.080),32.)
    spans=edge_fence(c,metal)
    hedge_segments=hedge(c,gray,green)
    c["独立树位"]=len(TREES);c["枝梢实例点"]=anchors;c["净空网跨"]=spans
    return {"trees":len(TREES),"twig_anchors":anchors,"hedge_segments":hedge_segments,"fence_bays":spans}
