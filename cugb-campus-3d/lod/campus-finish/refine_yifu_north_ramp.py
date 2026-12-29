"""B017 north rear accessible approach: actual graded slab and railings, based on 019/f.
Do not move the old documented rear door aperture or the existing connector strip.
"""
import math
import bpy
from mathutils import Vector
from refine_yifu import frame, MAP_ID

COL="B017 · 逸夫楼北侧后门 | 实景坡道与双栏杆"
MARK="逸夫北门坡道实证"
MASK="北侧旧简化门阶可逆遮罩"
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820738/imgs/mobile_f.jpg"
CENTER=11.54
W=2.28
HI=.32
LOW=.046
LAND=.68
END=3.48
OLD=("B017 · 北墙推演 · 北侧后门","B017 · 北墙推演 · 门玻璃","B017 · 北墙推演 · 小台阶")

FACES=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def material(name,color,metal=0,rough=.5):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough
    return m

def rise(n):
    return HI if n<=LAND else max(LOW,HI-(HI-LOW)*(n-LAND)/(END-LAND))

def corners(x,n,z,dx,dn,dz):
    return [(x+a*dx/2,n+b*dn/2,z+c*dz/2) for c in (-1,1)
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]

def build(scene,data):
    col=bpy.data.collections.new(COL)
    root,=[o for o in scene.objects if o.get("档案编号")=="B017"]
    assert root["地图ID"]==MAP_ID
    root.users_collection[0].children.link(col)
    col["参照"]=SOURCE
    col["边界"]="019/f 可辨连续灰石坡面、双道斜扶手、暖灰格栅门；019/l 衔接道路。坡道尺寸估配；旧门洞轴位和长条接地板不改，不建车辆。"
    c,u,v=frame(data)
    inv=root.matrix_world.inverted()
    def pt(x,n,z):
        return c+u*(CENTER+x)-v*n+Vector((0,0,z))
    def mesh(name,verts,faces,mat,bevel=0):
        ob=bpy.data.objects.new("逸夫北门 · "+name,bpy.data.meshes.new(name));col.objects.link(ob)
        ob.data.from_pydata([inv@pt(*p) for p in verts],[],faces);ob.data.update()
        ob.parent=root;ob.data.materials.append(mat);ob[MARK]=True
        if bevel:
            mod=ob.modifiers.new("轻微边缘倒角","BEVEL");mod.width=bevel;mod.segments=2
        return ob
    def box(name,x,n,z,dx,dn,dz,mat,bevel=0):
        return mesh(name,corners(x,n,z,dx,dn,dz),FACES,mat,bevel)
    def boxes(name,spec,mat):
        vs=[];fs=[]
        for x,n,z,dx,dn,dz in spec:
            off=len(vs);vs.extend(corners(x,n,z,dx,dn,dz))
            fs.extend(tuple(j+off for j in face) for face in FACES)
        return mesh(name,vs,fs,mat)
    def tube(name,a,b,r,mat):
        axis=Vector(b)-Vector(a);axis.normalize()
        side=axis.cross(Vector((0,0,1)))
        if side.length<.001:side=axis.cross(Vector((1,0,0)))
        side.normalize();up=axis.cross(side).normalized()
        n=12;vs=[]
        for p in (Vector(a),Vector(b)):
            vs += [tuple(p+r*(side*math.cos(j*math.tau/n)+up*math.sin(j*math.tau/n))) for j in range(n)]
        fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        return mesh(name,vs,fs,mat)
    grey=material("逸夫北门 · 灰石坡面",(.225,.232,.237),0,.83)
    seam=material("逸夫北门 · 石板细缝",(.135,.14,.145),0,.92)
    steel=material("逸夫北门 · 旧灰铝护栏",(.40,.41,.40),.65,.39)
    door=material("逸夫北门 · 暖灰金属门",(.275,.236,.178),.38,.55)
    recess=material("逸夫北门 · 栅后暗衬",(.043,.046,.043),0,.74)
    # A continuous built-up wedge, not multiple impossible flat boxes.
    for j,(a,b) in enumerate(((-.045,LAND),(LAND,END))):
        vs=[(x,n,h) for upper in (False,True) for x,n in ((-W/2,a),(W/2,a),(W/2,b),(-W/2,b))
                  for h in (rise(n) if upper else .020,)]
        mesh("实石平台" if j==0 else "连续实坡",vs,FACES,grey)
    # Separate panel joint lines lie on the very same affine slope.
    for k in range(1,6):
        n=LAND+(END-LAND)*k/6
        vv=[(-W/2,n-.007,rise(n-.007)+.001),(W/2,n-.007,rise(n-.007)+.001),
            (W/2,n+.007,rise(n+.007)+.001),(-W/2,n+.007,rise(n+.007)+.001)]
        mesh("灰石坡板横缝",vv,[(0,1,2,3)],seam)
    # Door remains directly on original aperture and shares new platform level.
    box("原门洞内石槛",0,-.105,HI-.035,1.44,.18,.07,grey)
    box("门下完整暖灰实板",0,-.097,.88,1.30,.065,1.12,door,.006)
    for side in (-1,1):
        box("原门洞内侧框",side*.675,-.094,1.91,.06,.12,3.18,door,.005)
    for zz in (.35,1.445,2.56,2.68,3.45):
        box("门扇横档",0,-.086,zz,1.30,.10,.056,door,.005)
    for panel,(lo,hi) in enumerate(((1.475,2.53),(2.71,3.42))):
        box("上半部格栅后暗衬",0,-.24,(lo+hi)/2,1.27,.035,hi-lo,recess)
        spec=[]
        for j in range(13):
            x=-.6+j*.10;spec.append((x,-.067,(lo+hi)/2,.021,.038,hi-lo))
        for k in range(1,round((hi-lo)/.085)):
            z=lo+(hi-lo)*k/round((hi-lo)/.085)
            spec.append((0,-.041,z,1.23,.026,.020))
        boxes("上门格栅实条" if panel else "中门格栅实条",spec,door)
    # Four stanchions each side; horizontal protective level and sloped runs.
    for label,sign in (("西",-1),("东",1)):
        x=sign*(W/2-.065)
        ns=(.13,LAND,1.62,2.58,END-.08)
        for n in ns:
            z=rise(n)
            box(label+"栏柱底脚",x,n,z+.014,.105,.105,.028,steel,.006)
            tube(label+"扶手立柱",(x,n,z+.022),(x,n,z+.94),.025,steel)
        for h in (.47,.94):
            for a,b in zip(ns,ns[1:]):
                tube(label+"双道斜扶手",(x,a,rise(a)+h),(x,b,rise(b)+h),.024,steel)
    # Preserve old source meshes, old material count and old independent check
    # semantics; change only evaluated visibility of redundant old parts.
    for name in OLD:
        ob=scene.objects.get(name)
        assert ob and ob.parent==root and ob.type=="MESH",name
        group=ob.vertex_groups.new(name=MASK)
        group.add(list(range(len(ob.data.vertices))),1.,"REPLACE")
        mod=ob.modifiers.new(MASK,"MASK");mod.vertex_group=group.name
        mod.invert_vertex_group=True;mod.use_smooth=False
    return col

apply_yifu_north_ramp=build

def check_yifu_north_ramp(scene,data):
    col=bpy.data.collections.get(COL);assert col
    root,=[o for o in scene.objects if o.get("档案编号")=="B017"]
    assert all(o.parent==root and o.type=="MESH" and o.get(MARK) for o in col.objects)
    assert len([o for o in col.objects if "扶手立柱" in o.name])==10
    assert len([o for o in col.objects if "双道斜扶手" in o.name])==16
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    for name in OLD:
        ob=scene.objects[name];assert ob.modifiers.get(MASK)
        assert ob.data.vertices and not ob.evaluated_get(deps).data.vertices
    c,u,v=frame(data)
    for n in (.10,LAND,1.1,1.9,2.75,END-.03):
        o=c+u*CENTER-v*n+Vector((0,0,1.1))
        hit,p,_,_,ob,_=scene.ray_cast(deps,o,Vector((0,0,-1)),distance=1.2)
        assert hit and ob.name.startswith(("逸夫北门 · 实石平台","逸夫北门 · 连续实坡","逸夫北门 · 灰石坡板横缝")),(n,ob.name if hit else None)
        assert abs((p-c).z-rise(n))<.004,(n,p.z)
    return {"editable_meshes":len(col.objects),"old_masked_pieces":len(OLD),
            "continuous_grade":round((HI-LOW)/(END-LAND),3),"clear_width_m":W-.18,
            "handrail_runs":16,"door_grille_panels":2}
