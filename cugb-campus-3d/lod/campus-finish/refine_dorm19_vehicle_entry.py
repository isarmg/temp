"""Public exterior of the two road-facing vehicle portals of B012; no B2 interior."""
from __future__ import annotations

from math import cos, pi, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from refine_dorm19_south_east_return import Return
from refine_dorm19_b1_side_stairs import grade_surfaces
from refine_dorm19_south_entry import Parts, mat, root_of
from refine_zhongbei_approach_road import ASPH, HI, LO, ROAD, SIDE_ADD, cuts, ramp, wfrac

SCOPE = "23n · 学19楼 · 西侧车库进出口"
TAG = "学19西车口 · "
CUT = "B012 · 两个临街车口分开的局部开洞"
MASK = "B012 · 西端实见车口后的低模板窗停显"
WALKCUT = "B012 · 车道出入口局部人行缘降口"
THROATCUT = "B012 · 西侧两车口可见浅坡局部地坪停显"
BLADE = TAG+"两个独立洞口裁刀"
ROAD_FRAG = TAG+"原路保留 · "
ROAD_RECT = (-.724,10.637,9.280,16.42)
GROUND = TAG+"与中北路无台阶接缝的浅灰前坪"
SIDEWALK = "中北路北段 · 两侧灰砖人行空间"
CURB = "中北路北段 · 外缘低道牙 · 斑马线降口"
FLOOR = .011
TOP = 4.522
DEPTH = -3.380
# u runs from the north corner towards south, d increases towards the road.
# Nominal model estimates, anchored to the 088 proportions and existing west wall,
# not recorded dimensions. EXIT is physically north of INBOUND.
EXIT, INBOUND = (1.126, 4.412), (5.349, 8.978)
U0,U1 = ROAD_RECT[:2]
APPROACH_MARK = (.301,1.587,4.30,7.65,10.70)
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
PHOTOS = tuple(PANO+f"{k}/imgs/mobile_{h}.jpg" for k,h in (
    (63820807,"f"),(63820807,"r"),(63820807,"u"),(63820808,"l"),
))
FACTS = "https://www.cugb.edu.cn/xyfg2/39118.jhtml"
COLORS={
    "mortar":("同色细分缝","8d573c",.86,0.,None),
    "door_soffit":("车口阴影中的浅冷灰抹面","777672",.84,0.,"838581"),
    "rear":("影像可见尽头以后的消隐面","41423f",.92,0.,None),
    "road":("浅灰平整车坪细骨料面","9d9e9a",.83,0.,"a7aba7"),
    "slope":("车口灰色薄坡水泥","7b7d76",.87,0.,"8f908a"),
    "join":("水泥伸缩细暗缝","6f726f",.85,0.,None),
    "rail":("门屏落灰的铝调银色","c2c3b8",.60,.25,None),
    "booth":("靠墙旧值守岗亭骨架","b6b7aa",.67,.10,None),
    "glass":("岗亭旧玻璃深灰反射","454e49",.36,.10,None),
    "white":("车口旧反光白色","e4e9e8",.56,.05,None),
    "blue":("照片标示群的蓝底","1f598d",.62,.03,None),
    "blue_dark":("门牌深蓝字","17406b",.65,0.,None),
    "red":("停止车牌的脱饱和红","b03933",.58,.04,None),
    "black":("橡胶与黄黑防撞柱黑色","333531",.84,0.,None),
    "yellow":("减速带和短柱旧黄","bb963d",.72,0.,None),
    "green":("照片道闸装饰的青绿","4d7066",.63,.10,None),
}

def frame(root):
    a,b=(root.matrix_world@root.data.vertices[i].co for i in (0,1))
    assert (a-Vector((146.659,326.792,.04))).length<.00009
    assert (b-Vector((147.631,280.255,.04))).length<.00009
    f=Return(a,b)
    assert 46.54<f.w<46.56 and f.n.x<-.999
    return f

def front_existing(scene,r,f):
    old,=[o for o in r.children if o.name.endswith(" · 示意门窗")]
    # Old templates are single-faced quads with no visibility outside the
    # bounded face when selected. Do not mask any independently refined item.
    ids=set()
    for p in old.data.polygons:
        q=[f.local(old.matrix_world@old.data.vertices[i].co) for i in p.vertices]
        us,ds,zs=zip(*q)
        if .05<min(us) and max(us)<10.84 and max(abs(d) for d in ds)<.10 and min(zs)<TOP:
            ids.update(p.vertices)
    roads=tuple(scene.objects[n] for n in (SIDEWALK,CURB))
    assert ids and all(o.type=="MESH" and any(m.type=="SOLIDIFY" for m in o.modifiers) for o in roads)
    return old,ids,roads

def _clip(loop,axis,edge,side):
    if not loop:return []
    result=[]
    for p,q in zip(loop,loop[1:]+loop[:1]):
        pin,qin=(p[axis]-edge)*side<=1.e-9,(q[axis]-edge)*side<=1.e-9
        if pin:result.append(p)
        if pin!=qin:
            k=(edge-p[axis])/(q[axis]-p[axis])
            result.append(tuple(a+(b-a)*k for a,b in zip(p,q)))
    dedup=[]
    for p in result:
        if not dedup or sum((a-b)**2 for a,b in zip(dedup[-1],p))>1.e-16:dedup.append(p)
    if len(dedup)>2 and sum((a-b)**2 for a,b in zip(dedup[0],dedup[-1]))<1.e-16:dedup.pop()
    return dedup

def _area(loop):
    return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(loop,loop[1:]+loop[:1])))*.5

def road_patches(roads,f):
    # Raw sidewalk quads each have four exclusive indices; they are not a
    # closed union after SOLIDIFY. Never BOOLEAN the whole road object.
    # Partition only intersecting raw quads using four deterministic halfspaces.
    u0,u1,d0,d1=ROAD_RECT
    planes=((0,u0,-1),(0,u1,1),(1,d0,-1),(1,d1,1))
    out=[]
    for o in roads:
        assert len(o.data.polygons)*4==len(o.data.vertices)
        assert len(o.data.materials)==1
        pts=[f.local(o.matrix_world@v.co) for v in o.data.vertices]
        old_ids=set();rest=[];n=0;area=0.;delta=0.
        for face in o.data.polygons:
            qi=list(face.vertices)
            raw=[pts[i] for i in qi];inside=raw
            if max(x[0] for x in raw)<u0 or min(x[0] for x in raw)>u1 or max(x[1] for x in raw)<d0 or min(x[1] for x in raw)>d1:continue
            before=_area(raw);outer=[]
            for dim,value,side in planes:
                piece=_clip(inside,dim,value,-side)
                if len(piece)>=3 and _area(piece)>1.e-10:outer.append(piece)
                inside=_clip(inside,dim,value,side)
                if len(inside)<3:break
            if len(inside)<3 or _area(inside)<1.e-10:continue
            removed=_area(inside)
            conservation=abs(before-removed-sum(_area(q) for q in outer))
            assert conservation<2.e-8 and not old_ids.intersection(qi),(o.name,before,removed,conservation)
            delta=max(delta,conservation)
            area+=removed;rest.extend(outer);old_ids.update(qi);n+=1
        assert 0<n<len(o.data.polygons) and rest and area>0.
        out.append((o,old_ids,rest,n,area,delta))
    return out

def road_frag_name(o):
    return ROAD_FRAG+('人行' if o.name==SIDEWALK else '道牙')

def road_fragments(scene):
    c=bpy.data.collections.get(SCOPE)
    return [o for o in c.objects if o.name.startswith(ROAD_FRAG)] if c else []

def road_edge(f,line,u):
    d=14.5
    for _ in range(7):
        p=f.p(u,d,0)
        q=cuts(line,p.y)[1]+SIDE_ADD[1]*wfrac(p.y)
        d+=(q-p.x)/f.n.x
    y=f.p(u,d,0).y
    z=(.0521+(ASPH-.0521)*min(ramp((y-LO)/1.64),ramp((HI-y)/1.64))
       if LO<y<HI else .0534)
    return d,z

def line_data(layers):
    q,=[x["polygon"][0] for x in layers["road_surfaces"] if x["key"]==ROAD]
    return q

def apron_heights(d,z):
    def h(y):
        t=y/d
        return FLOOR+(z-FLOOR)*max(0.,min(1.,t))
    return h

def span_slab(g,name,material,a,b,da,db,z0a,z0b,z1a,z1b,t):
    loop=[(a,da[0],z0a),(a,da[1],z1a),(b,db[1],z1b),(b,db[0],z0b)]
    g.shell(name,material,[(u,d,z-t) for u,d,z in loop]+loop)

def paving(g,line):
    # Real curb and bike/vehicle origin are from current model road geometry.
    # Local asphalt stays untouched; here the concrete ends on that road edge.
    f=g.f
    U=[U0+(U1-U0)*i/26 for i in range(27)]
    scan=[road_edge(f,line,u) for u in U]
    assert all(13.9<d<15.7 and .051<=z<.062 for d,z in scan)
    for i,(a,b) in enumerate(zip(U,U[1:])):
        (da,za),(db,zb)=scan[i:i+2]
        ha,hb=apron_heights(da,za),apron_heights(db,zb)
        span_slab(g,GROUND,"road",a,b,(-.089,da+.035),(-.089,db+.035),
                  ha(-.089),hb(-.089),za+.0015,zb+.0015,.188)
    # Thin construction seams, detached from actual lane markings.
    for d in APPROACH_MARK:
        u=(U0+.082,U1-.065)
        z=[apron_heights(*road_edge(f,line,x))(d) for x in u]
        g.rod(TAG+"路坪局部水泥缝","join",(u[0],d,z[0]+.0008),(u[1],d,z[1]+.0008),.006,6)
    for u in (1.532,4.861,8.232):
        d,z=road_edge(f,line,u)
        g.rod(TAG+"路坪局部水泥缝","join",(u,.38,FLOOR+.002),(u,d-.12,z),.006,6)
    # Observable exit-side seam trunk, represented without inventing piping.
    u0,u1=1.458,2.108
    d,z=road_edge(f,line,(u0+u1)*.5);near=d-.478
    h=apron_heights(d,z)(near)
    g.box(TAG+"出车口路缘前的浅灰格栅","join",u0,u1,near-.173,near+.097,h+.001,h+.019)
    for i in range(13):
        u=u0+.025+i*.050
        g.box(TAG+"格栅铸铁细肋","black",u,u+.021,near-.151,near+.078,h+.019,h+.024)
    # The photo shows a low radiused cheek on the south pavement past the new approach.
    for a,b in zip((1.42,2.48,4.14,6.14,8.92,11.56), (2.48,4.14,6.14,8.92,11.56,13.40)):
        def tip(d):return U1+.052+.314*(d/13.4)**3
        u,v=tip(a),tip(b)
        g.shell(TAG+"南边缘低矮圆折石牙","rail",
                [(x,d,z) for z in (.002,.114) for x,d in ((u,a),(v,b),(v+.104,b),(u+.104,a))])
    for u,d in ((10.52,1.82),(10.62,4.0),(10.73,6.13),(10.92,8.63),(11.07,11.95)):
        z0=apron_heights(*road_edge(f,line,u))(d)
        for h0,h1,m in ((0,.13,"black"),(.13,.23,"yellow"),(.23,.33,"black"),(.33,.43,"yellow"),(.43,.51,"black")):
            g.rod(TAG+"入车口旁短黄黑隔车桩",m,(u,d,z0+h0),(u,d,z0+h1),.088,12)

def round_face(g,name,m,u,z,d,r,n=24):
    vertices=[g.f.p(u+r*cos(i*2*pi/n),d,z+r*sin(i*2*pi/n)) for i in range(n)]
    g.mesh(name,m,vertices,[tuple(range(n))])

def gate_finish(g):
    strips=((0.012,EXIT[0]),(EXIT[1],INBOUND[0]),(INBOUND[1],10.884))
    for a,b in strips:
        g.box(TAG+"原洞间暖赭色真实通地柱墙","wall",a,b,-.022,.127,-.027,TOP+.031)
        for h in (1.191,2.393,3.586):
            g.box(TAG+"立柱上接近原材色的横缝","mortar",a+.036,b-.050,.126,.131,h-.007,h+.006)
    g.box(TAG+"两门楣连续的原赭色覆面","wall",.014,10.899,-.019,.127,TOP,5.054)
    for (a,b),kind in ((EXIT,"出口"),(INBOUND,"入口")):
        # Interior geometry deliberately terminates behind the visible mouth.
        # Its far face is a neutral dark occlusion, not a garage wall survey.
        for x0,x1 in ((a-.011,a+.039),(b-.039,b+.011)):
            g.box(TAG+kind+"抹灰侧壁短返边","door_soffit",x0,x1,DEPTH,.072,FLOOR,TOP)
        g.box(TAG+kind+"贴结构深处的暗灰顶面","door_soffit",a+.001,b-.001,DEPTH,.057,TOP-.054,TOP+.008)
        g.box(TAG+kind+"未见车库内段暗景","rear",a+.001,b-.001,DEPTH-.033,DEPTH+.006,-.265,TOP)
        # Only a shallow visible lead-in, with estimated slope, no turn or B2 depth.
        span_slab(g,TAG+kind+"可见灰路短入场坡","slope",a+.040,b-.040,
                  (DEPTH,-.086),(DEPTH,-.086),-.207,-.207,FLOOR+.002,FLOOR+.002,.156)
        for h in (3.024,3.672):
            g.rod(TAG+kind+"照片双横向牌架","rail",(a+.015,.121,h),(b-.016,.121,h),.025,10)
        # Closed gate is behind the exterior threshold, as documented by 088.
        post=b-.295 if kind=="出口" else a+.529
        g.box(TAG+kind+"浅银车闸箱","rail",post-.121,post+.121,-1.211,-.917,-.092,.933)
        g.box(TAG+kind+"白色横置道闸臂","white",a+.099,b-.102,-1.058,-.993,.827,.910)
        for p in range(5):
            x=a+.209+(b-a-.38)*p/5
            g.box(TAG+kind+"道闸臂上的青绿窄节","green",x,x+.281,-.997,-.990,.839,.898)
        for p in range(8):
            x=a+.095+(b-a-.19)*p/8
            g.box(TAG+kind+"可见侧撞墩防撞条","yellow" if p%2==0 else "black",x,x+.22,
                  DEPTH+.067,DEPTH+.199,-.218,-.019)
    # Warm recess jambs are brick at the exposed edge, grey further inside.
    for a,b in (EXIT,INBOUND):
        for x0,x1 in ((a-.019,a+.018),(b-.018,b+.019)):
            g.box(TAG+"暖砖洞边初段","wall",x0,x1,-.366,.127,-.012,TOP)
    for u in (4.55,5.15):
        g.rod(TAG+"真实夹柱两条细乳白管","rail",(u,.113,.049),(u,.113,4.617),.023,9)
    # The white booth appears just to the left inside the entry, not in the exit.
    a=INBOUND[0]
    g.box(TAG+"入口浅色岗亭本体","booth",a+.048,a+.598,-2.548,-1.333,-.119,2.595)
    g.box(TAG+"岗亭向街可见窄深窗","glass",a+.165,a+.513,-1.339,-1.324,1.288,2.271)
    g.box(TAG+"岗亭向车道的小窗","glass",a+.594,a+.607,-2.290,-1.521,1.241,2.222)
    g.box(TAG+"入口岗亭薄灰顶","rail",a+.029,a+.629,-2.572,-1.305,2.555,2.648)
    for i in range(14):
        a1=a+.089+(INBOUND[1]-a-.178)*i/14
        b=a+.089+(INBOUND[1]-a-.178)*(i+1)/14
        c="yellow" if i%2==0 else "black"
        # Shoulder bevel and troughs remain small and do not project above the .062 m estimate.
        g.shell(TAG+"只在入口前的黄黑减速带",c,[
            (a1,.376,FLOOR),(a1,.588,FLOOR),(b,.588,FLOOR),(b,.376,FLOOR),
            (a1,.418,.063),(a1,.546,.063),(b,.546,.063),(b,.418,.063)])
    # Pictograms and board fields are separately editable. Hidden tiny notice
    # glyphs or the obstructed far-right pictogram are not inferred.
    g.box(TAG+"出口原蓝色牌面","blue",1.613,3.967,.141,.187,3.033,3.638)
    g.box(TAG+"入口原蓝色牌面","blue",5.790,8.358,.141,.187,3.034,3.641)
    round_face(g,TAG+"北口实见禁止驶入红盘","red",2.790,3.350,.198,.159)
    g.box(TAG+"禁入红盘内白横杠","white",2.664,2.918,.196,.205,3.330,3.372)
    round_face(g,TAG+"南口实见圆形5字标志","white",6.028,3.346,.199,.139)
    round_face(g,TAG+"南口实见禁鸣小标底","white",6.402,3.346,.199,.139)
    g.box(TAG+"禁鸣小标简化的喇叭喉","black",6.344,6.389,.199,.206,3.327,3.365)
    g.mesh(TAG+"禁鸣小标简化喇叭口","black",
           [g.f.p(u,.206,z) for u,z in ((6.382,3.325),(6.466,3.304),(6.466,3.387),(6.382,3.366))],[(0,1,2,3)])
    g.rod(TAG+"禁鸣小标已见的斜线","red",(6.316,.209,3.432),(6.492,.209,3.258),.011,8)
    g.box(TAG+"仅按可读的西北19号蓝底门牌","blue",.263,1.648,.080,.131,5.178,5.585)
    g.box(TAG+"仅按可读的西北19号浅底大号区","white",1.272,1.649,.120,.139,5.182,5.580)

TEXT=(
    ("车场出口",2.127,3.451,.166,.829,"white",.204),
    ("禁止驶入",3.384,3.451,.165,.849,"white",.204),
    ("CAR PARK",2.127,3.208,.122,.797,"white",.204),
    ("NO ENTERING",3.388,3.208,.119,.907,"white",.204),
    ("入口",7.260,3.452,.211,.690,"white",.204),
    ("ENTRANCE",7.260,3.214,.121,.775,"white",.204),
    ("学19楼",.783,5.387,.146,.830,"white",.144),
    ("19",1.462,5.384,.255,.317,"blue_dark",.145),
    ("5",6.027,3.346,.149,.198,"blue_dark",.208),
)

def labels(scene,c,r,f,palette):
    font=bpy.data.fonts.load(str(Path(__file__).with_name("B012VehicleSigns.otf")),check_existing=True)
    if not font.packed_file:font.pack()
    font.filepath="//B012VehicleSigns.otf"
    rotation=Matrix((f.t,Vector((0.,0.,1.)),f.n)).transposed().to_euler()
    targets=[]
    for t,u,z,s,w,m,d in TEXT:
        q=bpy.data.curves.new(TAG+t,"FONT");q.font=font;q.body=t;q.size=s
        q.align_x="CENTER";q.align_y="CENTER";q.extrude=.0013;q.materials.append(palette[m])
        o=bpy.data.objects.new(q.name,q);c.objects.link(o);o.parent=r
        o.matrix_parent_inverse=r.matrix_world.inverted();o.location=f.p(u,d,z);o.rotation_euler=rotation
        o["来源"]="官方校园全景088同机位前右两面可辨文字"
        targets.append((o,w,s,u,d,z))
    v=scene.view_layers[0];v.update()
    for o,w,h,u,d,z in targets:
        # Fit the ink, not Blender’s nominal typography units or a font box.
        # Explicit world axes preserve real plate proportions through reopening.
        ev=o.evaluated_get(v.depsgraph);mesh=ev.to_mesh()
        try:
            xx,_,yy=zip(*(f.local(ev.matrix_world@p.co) for p in mesh.vertices))
        finally:ev.to_mesh_clear()
        sx,sy=w/(max(xx)-min(xx)),h/(max(yy)-min(yy))
        o.scale.x*=sx;o.scale.y*=sy
        o.location=f.p(u-sx*((max(xx)+min(xx))/2-u),d,z-sy*((max(yy)+min(yy))/2-z))
    v.update()

def boolean(obj,name,blade):
    m=obj.modifiers.new(name,"BOOLEAN")
    m.operation="DIFFERENCE";m.solver="EXACT";m.object=blade
    return m

def apply_dorm19_vehicle_entry(scene,parent,layers):
    assert bpy.data.collections.get(SCOPE) is None
    r=root_of(scene);f=frame(r);old,ids,roads=front_existing(scene,r,f)
    line=line_data(layers)
    c=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(c)
    c["公开照片来源"]="\n".join(PHOTOS+(FACTS,))
    c["分流"]="相对于楼体，车辆北口出口、南口入口。与南庭双行人梯井分开。"
    c["范围"]="只到照片可辨的车口与浅进深；格局、深度和室内停车层未建模；尺寸为照片比例拟合。"
    palette={k:mat(v[0],*v[1:]) for k,v in COLORS.items()}
    # Match the adjoining upper warm finish; plain root material was pale here.
    palette["wall"]=bpy.data.materials["学19 暖红细砖"]
    g=Parts(f,c,r,palette)
    for a,b in (EXIT,INBOUND):g.box(BLADE,None,a,b,DEPTH-.021,.338,-.259,TOP)
    panels=road_patches(roads,f)
    for i,(o,_,loops,_,_,_) in enumerate(panels):
        k=f"old_road_{i}";palette[k]=o.data.materials[0]
        for q in loops:g.mesh(road_frag_name(o),k,[f.p(*v) for v in q],[tuple(range(len(q)))])
    paving(g,line);gate_finish(g)
    out=g.flush()
    blade=out[BLADE];blade.hide_render=True;blade.hide_set(True,view_layer=scene.view_layers[0]);blade.display_type="WIRE"
    boolean(r,CUT,blade)
    for host in grade_surfaces(scene):boolean(host,THROATCUT,blade)
    for o,verts,loops,n,area,delta in panels:
        original,=[m for m in o.modifiers if m.type=="SOLIDIFY"]
        vg=o.vertex_groups.new(name=WALKCUT);vg.add(sorted(verts),1.,"REPLACE")
        m=o.modifiers.new(WALKCUT,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True
        o.modifiers.move(len(o.modifiers)-1,0)
        q=out[road_frag_name(o)];m=q.modifiers.new(original.name,"SOLIDIFY")
        for attr in ("thickness","offset","use_even_offset","use_quality_normals","use_rim","use_rim_only"):
            setattr(m,attr,getattr(original,attr))
        q["旧道路原件"]=o.name;q["旧局部路片数量"]=n;q["边界真实保留片数量"]=len(loops)
        q["实际裁掉地表面积 m²"]=area;q["裁片数值面积误差 m²"]=delta
    vg=old.vertex_groups.new(name=MASK);vg.add(sorted(ids),1.,"REPLACE")
    m=old.modifiers.new(MASK,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True
    labels(scene,c,r,f,palette)
    scene.view_layers[0].update()
    return c
