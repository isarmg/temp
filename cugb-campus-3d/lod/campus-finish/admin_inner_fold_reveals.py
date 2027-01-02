"""B018 inner courtyard short north-facing return; official panorama 057/r,b and 058/f,r.
Nominal photo-fit apertures, no measured widths or building interior claim."""
import bpy,bmesh
from mathutils import Vector
from refine_admin_building import Wall,BASE,BELT,CAP,PITCH,grille,UP
COL="B018 · 内折四窗轴及首层入口实景"
P="行政楼内折实景 · "
MOD="实景替代内折旧窗"
MASK="保留原内折网格"
LEGACY=("竖向浅板","窗下浅板","深窗","窗后衬","铝窗外框","玻璃分扇","窗扇搭接","石灰挑边","下缘折缝","栏格竖梃","栏格横杆","深灰勒脚")
M={"panel":"雾白铝板","side":"内折暖灰","edge":"氟碳压边","joint":"凹缝","base":"灰黑花岗石","dark":"阴角","frame":"米白烤漆","shade":"格栅后衬","blue":"校名牌蓝底","riser":"门前浅灰石","seal":"黑色压胶","steel":"拉丝不锈钢"}
BAYS=((.12,.145),(.365,.15),(.625,.155),(.88,.15))
GROUND=((.12,.15),(.365,.15),(.88,.15))
DOOR=(.625,.19)
BACK=-.92
def wall(scene,data):
    root,=[o for o in scene.objects if o.get("档案编号")=="B018"]
    lot,=[r for r in data["buildings"] if r["archive_code"]=="B018"]
    mats={k:bpy.data.materials["行政 · "+v] for k,v in M.items()}
    mats.update({i:bpy.data.materials["行政 · 窗玻璃%02d"%i] for i in range(7)})
    f=Wall(root,lot,"内折",mats);assert 12.65<f.length<12.67
    f.name=lambda key:P+key
    return f
def ranges(f,which):
    return [(f.length*(u-w/2),f.length*(u+w/2)) for u,w in which]
def old_objects(scene):
    return [o for o in scene.objects if o.name.startswith("政楼 · 内折 · ") and o.name.split(" · ")[-1].startswith(LEGACY)]
def apply(scene,data):
    assert bpy.data.collections.get(COL) is None
    f=wall(scene,data);old=old_objects(scene);assert len(old)==21,len(old)
    for o in old:
        g=o.vertex_groups.new(name=MASK);g.add(list(range(len(o.data.vertices))),1.0,"REPLACE")
        m=o.modifiers.new(MOD,"MASK");m.vertex_group=g.name;m.invert_vertex_group=True
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]="校方官方全景057/r,b、058/f,r。六层四窗轴，底层三组白框窗、蓝灰双扇门；尺寸为相对照片拟合。"
    f.start(c)
    for n in range(6):
        y=BELT+PITCH*n;head=y+PITCH-.196;sill=y+.648;left=0
        for i,(a,b) in enumerate(ranges(f,BAYS)):
            u=(a+b)/2;w=b-a
            f.facing("竖向浅板","panel",left,a,y,head,max(1,round((a-left)/.98)),2)
            f.facing("窗下浅板","panel",a,b,y,sill,max(1,round(w/.98)))
            f.return_wall("深窗",a,b,sill,head,BACK-.055)
            f.block("窗后衬","shade",a,b,BACK-.135,BACK-.064,sill,head)
            f.block("铝窗外框","frame",a,b,BACK-.062,BACK-.019,sill,head)
            count=2 if i!=2 else 3;lo=sill+.121;hi=head-.132
            for j in range(count):
                x0=a+.072+j*(w-.144)/count;x1=a+.072+(j+1)*(w-.144)/count
                f.block("玻璃分扇",(3*n+4*i+2)%7,x0+.017,x1-.017,BACK-.012,BACK+.017,lo,hi)
                if j:f.box("窗扇搭接","frame",x0,BACK+.025,(lo+hi)/2,.053,.057,hi-lo+.05)
            f.block("石灰挑边","edge",a-.028,b+.028,-.18,.139,sill-.039,sill+.164)
            for j in range(3):
                f.box("栏格竖梃","frame",a+.043+j*(w-.086)/2,.018,sill+.481,.041,.064,.674)
            for j in range(5):
                f.box("栏格横杆","frame",u,.027,sill+.25+j*.14,w-.034,.049,.024 if j<4 else .045)
            left=b
        f.facing("竖向浅板","panel",left,f.length,y,head,max(1,round((f.length-left)/.98)),2)
    left=0.
    def plinth(a,b,lo=BASE,hi=BELT):
        if b>=a+.022:f.facing("深灰勒脚","base",a,b,lo,hi,max(1,round((b-a)/1.1)),max(1,round((hi-lo))),0,.012)
    ground=sorted([(a,b,"window") for a,b in ranges(f,GROUND)]+[(a,b,"door") for a,b in ranges(f,[DOOR])])
    for a,b,kind in ground:
        plinth(left,a)
        if kind=="window":
            plinth(a,b,BASE,1.05);plinth(a,b,3.34,BELT)
            f.return_wall("首层实际窗洞",a,b,1.05,3.34,-.38,"base")
            grille(f,a,b,1.05,3.34,-.325,2)
        else:
            plinth(a,b,2.76,BELT)
            f.return_wall("双门石口",a,b,BASE,2.76,-.365,"base")
            f.block("双门后衬","shade",a,b,-.43,-.355,BASE,2.76)
            f.block("双门外框","steel",a,b,-.355,-.30,.20,2.70)
            u=(a+b)/2
            for l,r in ((a+.063,u-.015),(u+.015,b-.063)):
                f.block("蓝灰双扇门","blue",l,r,-.295,-.255,.21,2.63)
            for u0 in (u-.091,u+.091):f.box("双门拉手","seal",u0,-.225,1.35,.019,.032,.135)
            f.block("门槛","riser",a,b,-.36,.025,BASE,.20)
        left=b
    plinth(left,f.length)
    f.finish();bpy.context.view_layer.update()
    # New independent scene collection avoids mutating previous archive's own collection.
    for o in c.objects:
        transform=o.matrix_world.copy();o.parent=None;o.matrix_world=transform
        o["证据范围"]="内折短墙；不改变长内院墙、屋顶、地面"
    bpy.context.view_layer.update()
    return check(scene,data)
def check(scene,data):
    f=wall(scene,data);c=bpy.data.collections[COL]
    dg=bpy.context.evaluated_depsgraph_get()
    old=old_objects(scene);assert len(old)==21 and all(len(o.evaluated_get(dg).data.vertices)==0 for o in old)
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges),o.name
        assert abs(bm.calc_volume(signed=True))>0,o.name;bm.free()
    def ray(u,z,prefix,lo,hi):
        ok,q,_,_,o,_=scene.ray_cast(dg,f.point(u,1.5,z),-f.n,distance=3)
        assert ok and o.name.startswith(prefix),(u,z,o.name if ok else None)
        d=(q-f.a).dot(f.n);assert lo<=d<=hi,(u,z,d,o.name)
        return o.name
    a0=ranges(f,BAYS);count=0;solid=0
    for n in range(6):
        y=BELT+PITCH*n
        for a,b in a0:
            for i in (.15,.25,.55,.82):
                for z in (y+1.57,y+2.10,y+2.42):
                    ray(a+(b-a)*i,z,P+"玻璃分扇",-.93,-.88);count+=1
        for u in (a0[0][0]/2,(a0[0][1]+a0[1][0])/2,(a0[1][1]+a0[2][0])/2,(a0[2][1]+a0[3][0])/2,(a0[3][1]+f.length)/2):
            for z in (y+1.1,y+2.3):
                ray(u,z,P+"竖向浅板",-.14,.01);solid+=1
    base=0; actual_glass=0
    for a,b in ranges(f,GROUND):
        glass=0
        for i in (.12,.19,.24,.28,.42,.55,.65,.75,.85):
            for z in (1.4,2.9):
                name=ray(a+(b-a)*i,z,(P+"首层上下亮",P+"回折细栏",P+"首层窗中竖梃"),-.40,-.22);base+=1
                glass+=name.startswith(P+"首层上下亮")
        assert glass>=8,glass;actual_glass+=glass
    a,b=ranges(f,[DOOR])[0]
    for i in (.15,.32,.68,.85):
        for z in (.7,1.7,2.3):
            ray(a+(b-a)*i,z,P+"蓝灰双扇门",-.28,-.24);base+=1
    return {"upper_true_recesses":24,"upper_glass_rays":count,"upper_panel_rays":solid,"base_windows":3,"base_double_door":1,"base_rays":base,"base_actual_glass_rays":actual_glass,"new_manifold_meshes":len(c.objects),"masked_legacy_meshes":len(old),"width_m":round(f.length,4)}
