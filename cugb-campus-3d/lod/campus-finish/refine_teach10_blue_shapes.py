"""B033 southwest court: three weathered industrial-shaped exhibits visible in 038/r.
Exterior visual geometry only; function, identity and internal structure not inferred.
"""
import math
import bpy
from mathutils import Vector
COL="教10楼西南庭院 · 青蓝旧构件陈列"
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820757/imgs/mobile_r.jpg"
ORIGIN=(444.7,-91.1)
GRADE=-.02
BOUNDS=(-1.80,1.80,-4.40,3.90)
FACES=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def inside(x,y,r):
    hit=False
    for (a,b),(c,d) in zip(r,r[1:]+r[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:hit=not hit
    return hit

def check_site(data):
    root,=[b for b in data["buildings"] if b["archive_code"]=="B033"]
    assert root["key"]=="w437731456" and root["campus"]
    X,Y=ORIGIN;a,b,c,d=BOUNDS
    rings=[r["polygon"][0] for k in ("road_surfaces","buildings") for r in data[k]]
    for i in range(19):
        for j in range(43):
            x=X+a+(b-a)*i/18;y=Y+c+(d-c)*j/42
            assert inside(x,y,data["campus"][0]) and not any(inside(x,y,r) for r in rings),(x,y)
    return 19*43

def mat(name,base,dark,metal,rough):
    m=bpy.data.materials.new(name);m.diffuse_color=(*base,1);m.use_nodes=True
    t=m.node_tree;p=t.nodes.get("Principled BSDF")
    p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
    coord=t.nodes.new("ShaderNodeTexCoord");noise=t.nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=11
    t.links.new(coord.outputs["Object"],noise.inputs["Vector"])
    ramp=t.nodes.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].position=.20
    ramp.color_ramp.elements[0].color=(*dark,1);ramp.color_ramp.elements[1].position=.65
    ramp.color_ramp.elements[1].color=(*base,1)
    t.links.new(noise.outputs["Fac"],ramp.inputs[0]);t.links.new(ramp.outputs[0],p.inputs["Base Color"])
    return m

def apply_teach10_blue_shapes(scene,parent,data):
    assert check_site(data)>0 and not bpy.data.collections.get(COL)
    root,=[o for o in scene.objects if o.get("档案编号")=="B033"];assert root.get("地图ID")=="w437731456"
    c=bpy.data.collections.new(COL);parent.children.link(c)
    c["源图"]=SOURCE
    c["定位"]="038/f可见教10蓝牌；同站038/r中西南院内三青蓝旧构件与短护栏。相对布局估配，绝对落位为模型近似。"
    c["尺度边界"]="仅照片可见外形和灰暗凹面；无机械用途/内部结构/现存年代推测；不加管路、建筑、围墙。"
    paint=mat("教10院 · 风化青蓝涂层",(.19,.36,.40),(.14,.20,.19),.35,.58)
    rim=mat("教10院 · 青蓝环沿",(.20,.34,.38),(.18,.19,.14),.42,.58)
    recess=mat("教10院 · 不透明深暗凹面",(.027,.048,.056),(.016,.022,.025),.17,.75)
    stone=mat("教10院 · 旧褐灰石台",(.39,.30,.23),(.24,.19,.15),0,.91)
    gravel=mat("教10院 · 碎石土面",(.30,.29,.26),(.15,.15,.14),0,.93)
    rail=mat("教10院 · 深棕低护栏",(.19,.19,.16),(.08,.09,.08),.36,.67)
    def mesh(name,v,f,m,bevel=0):
        ob=bpy.data.objects.new("教10院旧构件 · "+name,bpy.data.meshes.new(name));c.objects.link(ob)
        ob.data.from_pydata([(x+ORIGIN[0],y+ORIGIN[1],z+GRADE) for x,y,z in v],[],f);ob.data.update();ob.data.materials.append(m)
        if bevel:
            mod=ob.modifiers.new("外轮廓微倒角","BEVEL");mod.width=bevel;mod.segments=3
        return ob
    def box(name,center,dim,m,bev=0):
        x,y,z=center;a,b,h=[q/2 for q in dim]
        v=[(x+dx*a,y+dy*b,z+dz*h) for dz in (-1,1) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]
        return mesh(name,v,FACES,m,bev)
    def profile(name,p,axis,sections,m,closed=True,n=48):
        p=Vector(p);a=Vector(axis).normalized();u=a.cross(Vector((0,0,1)))
        if u.length<.001:u=a.cross(Vector((1,0,0)))
        u.normalize();v=a.cross(u)
        verts=[tuple(p+t*a+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*v)) for t,r in sections for i in range(n)]
        faces=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(sections)-1) for i in range(n)]
        if closed:faces += [tuple(range(n-1,-1,-1)),tuple(range((len(sections)-1)*n,len(sections)*n))]
        ob=mesh(name,verts,faces,m,.006)
        for poly in ob.data.polygons:
            if len(poly.vertices)==4:poly.use_smooth=True
        return ob
    def tube(name,a,b,r,m):
        return profile(name,a,Vector(b)-Vector(a),((0,r),((Vector(b)-Vector(a)).length,r)),m,n=12)
    # The ground strip exists only in the photographed display space, below all objects.
    box("碎石地带",(0,-.25,.032),(3.46,8.10,.064),gravel,.025)
    # Near horizontal flanged cylinder. The dark dish behind rim is simply an
    # opaque surface for the visible mouth; it is not a working bore.
    box("近件独立承台",(-.18,2.56,.30),(1.28,1.54,.60),stone,.045)
    p=(-.18,2.60,1.05);axis=(0,1,0)
    profile("近件鼓形外轮廓",p,axis,((-1.0,.28),(-.92,.39),(-.56,.36),(-.46,.25),(-.14,.25),(-.04,.34),(.33,.30),(.53,.26),(.92,.27)),paint)
    for k,t in enumerate((-.92,-.51,-.12,.5,.88)):
        profile("近件外沿环"+str(k+1),p,axis,((t-.042,.38),(t+.042,.38)),rim)
    profile("近件前缘厚环",p,axis,((.88,.26),(.88,.40),(.96,.40),(.96,.26),(.88,.26)),rim,False)
    profile("近件暗凹底",p,axis,((.889,.253),(.903,.253)),recess)
    # Tall central double-column silhouette on stone pedestal.
    box("中件方石台",(0,.20,.39),(1.36,1.38,.78),stone,.05)
    profile("中件底部外轮廓",(0,.20,.79),(0,0,1),((0,.63),(.10,.63),(.19,.49),(.33,.51)),rim)
    for sign in (-1,1):
        x=sign*.29
        profile("中件分体竖壳",(x,.20,1.03),(0,0,1),((0,.28),(.12,.31),(.82,.27),(.92,.28),(1.48,.27),(1.60,.24)),paint)
        for z in (1.12,1.65,2.24):
            profile("中件分体横环",(x,.20,z),(0,0,1),((0,.325),(.083,.325)),rim)
        profile("中件上端短颈",(x,.20,2.58),(0,0,1),((0,.16),(.29,.16),(.32,.12)),paint)
    profile("中件中央竖形连接面",(0,.19,1.06),(0,0,1),((0,.14),(1.62,.14)),paint)
    profile("中件顶部轮廓",(0,.20,2.71),(0,0,1),((0,.30),(.15,.28),(.23,.18),(.46,.22),(.68,.22),(.74,.29)),rim)
    # Rear horizontal barrel-like silhouette, with obvious side recess disks.
    box("后件低石台",(.10,-2.52,.26),(1.60,1.46,.52),stone,.04)
    p=(.12,-2.43,.99);ax=(1,0,0)
    profile("后件横置圆壳外表",p,ax,((-.83,.20),(-.69,.34),(-.49,.44),(.30,.43),(.50,.32),(.68,.24)),paint)
    for i,(x,z) in enumerate(((-.46,.99),(.53,1.01),(.50,.68))):
        if i==0:
            a=(x,-2.76,z);d=(0,-1,0)
        else:
            a=(x,-2.77,z);d=(0,-1,0)
        profile("后件侧面暗凹轮廓"+str(i+1),a,d,((0,.125),(.028,.125)),recess)
    tube("后件细短突出外形",(.68,-2.43,.99),(1.20,-2.43,.99),.095,paint)
    tube("后件短立枝",(.87,-2.43,.98),(.87,-2.43,1.70),.064,paint)
    # Short freestanding boundary rail west of strip. Planting and unknown
    # perimeter remain intact; no fences around the whole courtyard.
    for y in (-3.90,-2.30,-.70,.90,2.50,3.50):
        box("短栏落地柱",(-1.69,y,.29),(.065,.065,.58),rail,.006)
        profile("短栏球帽",(-1.69,y,.58),(0,0,1),((0,.034),(.030,.042),(.061,.026)),rail)
    for a,b in zip((-3.90,-2.30,-.70,.90,2.50),(-2.30,-.70,.90,2.50,3.50)):
        for z in (.13,.50):
            box("短栏横档",(-1.69,(a+b)/2,z),(.044,b-a,.048),rail,.004)
    return c

def check_teach10_blue_shapes(scene,data):
    col=bpy.data.collections.get(COL);assert col
    assert check_site(data)==817
    assert len([o for o in col.objects if "承台" in o.name or "石台" in o.name])==3
    assert len([o for o in col.objects if "落地柱" in o.name])==6
    assert all(o.type=="MESH" and o.data.vertices for o in col.objects)
    for o in col.objects:
        for q in o.data.vertices:
            x=q.co.x-ORIGIN[0];y=q.co.y-ORIGIN[1]
            assert BOUNDS[0]-.01<=x<=BOUNDS[1]+.01 and BOUNDS[2]-.01<=y<=BOUNDS[3]+.01,(o.name,x,y)
    return {"mesh_parts":len(col.objects),"independent_exteriors":3,"plinths":3,"short_rail_posts":6,"site_samples":817}
