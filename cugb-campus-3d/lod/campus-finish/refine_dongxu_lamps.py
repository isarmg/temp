"""The photographed pair of decorative lamps flanking the Dongxu statue."""
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PHOTO="https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314522.jpg"
PAIR="https://www.cugb.edu.cn/u/cms/www/202512/15213150yyb4.jpg"
SCOPE="冬旭广场 · 像旁成对卷臂球灯"
BASES=((477.30,21.80),(477.15,1.60))
OLD={"多球灯主干","多球灯基座","多球灯弯曲分枝","多球灯乳白灯罩","多球灯中央灯罩"}


def add_lamps(scene,parent):
    import bpy
    from build_blender import collection
    from build_east_gate import Batches
    from refine_east_signs import metal
    stale={o.name:o for o in scene.objects if o.name in OLD}
    assert set(stale)==OLD
    r=collection(SCOPE,parent)
    r["照片来源"]=PHOTO
    r["雕塑两侧同时可见"]=PAIR
    r["边界"]="仅替换原工程雕像旁一对灯的造型；灯位沿用旧模型，罩径、纹花及杆高为估计。没有通电模拟。"
    alabaster=metal("冬旭双灯 · 浅石漆杆",(.64,.64,.565),.30,.52)
    trim=metal("冬旭双灯 · 灰白结构饰圈",(.45,.45,.405),.54,.42)
    dark=metal("冬旭双灯 · 灰黑铁卷臂",(.077,.080,.071),.58,.46)
    gold=metal("冬旭双灯 · 琥珀透光罩",(.79,.44,.126),.07,.27)
    ball=metal("冬旭双灯 · 乳黄磨砂球",(.92,.798,.46),.04,.26)
    for x,y in BASES:
        title="北侧" if y>11 else "南侧"
        c=collection("冬旭双灯 · "+title,r)
        g=Batches(c)
        def ztube(name,m,q1,q2,r1,r2,k=16):
            g.tube(name,m,(x,y,q1),(x,y,q2),r1,r2,k)
        def polar(r,a,z):
            return Vector((x+math.cos(a)*r,y+math.sin(a)*r,z))
        def tube(name,m,p,q,a,b=None):
            g.tube(name,m,p,q,a,a if b is None else b,8)
        ztube("淡色基柱",trim,.145,.296,.172,.148,12)
        ztube("淡色基柱",alabaster,.29,3.01,.086,.069,16)
        # Elongated ornamental open metal lattice above the plain shaft.
        ztube("下段饰箍",trim,2.96,3.055,.098,.132,12)
        ztube("下段饰箍",trim,3.054,3.108,.131,.12,12)
        ztube("上段饰箍",trim,3.609,3.68,.151,.159,12)
        ztube("上段饰箍",trim,3.678,3.722,.159,.174,12)
        for k in range(6):
            a=math.pi/6+k*math.tau/6;b=a+math.tau/6
            n=polar(.126,a,3.10);q=polar(.156,a,3.61)
            t=polar(.126,b,3.10);p=polar(.156,b,3.61)
            tube("六格立体裙罩边框",trim,n,q,.012)
            for j in range(5):
                u=(j+.19)/5;v=(j+.81)/5
                tube("裙罩交叉细格",dark,n.lerp(q,u),t.lerp(p,v),.007)
                tube("裙罩交叉细格",dark,t.lerp(p,u),n.lerp(q,v),.007)
            tube("裙罩交叉细格",trim,n.lerp(t,.5),q.lerp(p,.5),.008)
        # Amber crown, six color panels with a dark metal border.
        low,high=3.763,4.235
        rb,rt=.227,.301
        for k in range(6):
            a=math.pi/6+k*math.tau/6;b=a+math.tau/6
            p=(polar(rb,a,low),polar(rb,b,low),polar(rt,b,high),polar(rt,a,high))
            g.surf("琥珀大六棱罩",gold,p,[(0,1,2,3)])
            tube("六棱罩薄边框",dark,p[0],p[3],.014)
            tube("六棱罩薄边框",dark,p[0],p[1],.019)
            tube("六棱罩薄边框",dark,p[3],p[2],.021)
            # Each exterior lamp is supported by a curved U arm under the globe.
            h=4.259+(.025 if k%2 else 0)
            arm=[polar(r0,a,z) for r0,z in ((.285,4.195),(.347,4.16),(.408,4.01),
                        (.450,3.899),(.499,3.844),(.568,3.825),(.638,3.844),(.704,3.889),
                        (.743,3.956),(.763,4.049),(.761,h-.112))]
            for j,(v,w) in enumerate(zip(arm,arm[1:])):
                tube("六根铁制回卷臂",dark,v,w,.016-.005*j/len(arm))
            socket=polar(.761,a,h-.132)
            tube("球颈与短铝收边",trim,socket,socket+Vector((0,0,.063)),.062,.071)
            ck=polar(.761,a,h);g.ellipsoid("六盏乳黄球形灯罩",ball,*ck,.114,.114,.113,16,12)
        ztube("多棱灯座衔接",trim,3.716,3.769,.167,.237,6)
        ztube("多棱冠顶",trim,4.232,4.272,.306,.288,6)
        ztube("中央小杆",dark,4.269,4.559,.039,.033,12)
        ztube("球颈与短铝收边",trim,4.550,4.605,.049,.073,12)
        g.ellipsoid("中央乳黄球形灯罩",ball,x,y,4.664,.123,.123,.124,16,12)
        made=g.flush()
        for ob in made:ob["灯具点位"]=title
    for o in stale.values():
        data=o.data
        bpy.data.objects.remove(o,do_unlink=True)
        if data and not data.users:bpy.data.meshes.remove(data)
    return r


def check_lamps(scene):
    import bpy
    r=bpy.data.collections[SCOPE]
    assert len(r.children)==2 and not (set(scene.objects.keys())&OLD)
    assert all(o.type=="MESH" and not o.library and not o.animation_data and not o.hide_render for o in r.all_objects)
    samples=0;bulbs=0
    def tree(o):
        return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
                                   [tuple(f.vertices) for f in o.data.polygons])
    for x,y in BASES:
        suffix="北侧" if y>11 else "南侧"
        c=r.children["冬旭双灯 · "+suffix]
        base=next(o for o in c.objects if o.name.startswith("淡色基柱") and len(o.data.vertices)==24)
        amber=next(o for o in c.objects if o.name.startswith("琥珀大六棱罩"))
        sphere=next(o for o in c.objects if o.name.startswith("六盏乳黄球形灯罩"))
        top=next(o for o in c.objects if o.name.startswith("中央乳黄球形灯罩"))
        assert len(amber.data.polygons)==6
        assert len(sphere.data.vertices)==6*len(top.data.vertices)
        assert abs(min((base.matrix_world@v.co).z for v in base.data.vertices)-.145)<.001
        foundation=tree(base)
        island=tree(scene.objects["校门内绿岛 · 3"])
        for dx,dy in ((0,0),(.08,.06),(-.07,.04),(-.04,-.08)):
            p=Vector((x+dx,y+dy,.61));down=Vector((0,0,-1))
            ped,*_=foundation.ray_cast(p,down,.5)
            ground,*_=island.ray_cast(p,down,.5)
            assert ped is not None and ped.z>.27 and ground is not None
            # The original idealized hedge overlaps some camera sight lines.
            # Probe the actual pedestal against actual underlying terrain separately.
            assert abs(ground.z-.163)<.002 and min(v.co.z for v in base.data.vertices)<ground.z
            samples+=1
        globe=tree(sphere)
        for k in range(6):
            a=math.pi/6+k*math.tau/6
            q,*_=globe.ray_cast(Vector((x+.761*math.cos(a),y+.761*math.sin(a),5.0)),Vector((0,0,-1)),1)
            assert q is not None and 4.36<q.z<4.44,(k,q)
            bulbs+=1
        q,*_=tree(top).ray_cast(Vector((x,y,5.0)),Vector((0,0,-1)),1)
        assert q is not None and abs(q.z-4.788)<.002
        bulbs+=1
    return {"lamp_locations_preserved":len(BASES),"visible_globes":bulbs,"mount_and_ground_probes":samples}
