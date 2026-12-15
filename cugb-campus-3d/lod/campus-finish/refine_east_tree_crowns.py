"""Editable East Gate broadleaf silhouettes using the fourteen existing tree anchors."""
from __future__ import annotations
import hashlib,math,random,struct
import bpy
from mathutils import Vector
from build_east_gate import Batches

SCOPE="08b · 东门原位阔叶树冠"
PROTOS="东门阔叶 · 折叶枝簇母版（仅供实例）"
OLD="东门树带 · 不同大小的叶簇"
BRANCH="东门树带 · 主枝"
STEM="东门树带 · 树干、刷白和色带"
ROOTS=((508.9,33.7,13.5,2.55),(502.7,31.9,12.9,2.25),(495.1,35.7,13.6,2.4),
       (489.2,38.9,12.7,2.58),(482.1,33.2,11.5,2.5),(507.5,-12.6,12.1,2.5),
       (500.5,-14.0,13.7,2.42),(492.4,-12.2,13.4,2.36),(486.0,-14.8,12.9,2.7),
       (479.8,-8.8,11.2,2.18),(475.1,24.3,11.7,2.25),(469.7,-6.8,10.6,2.32),
       (508.3,39.5,13.1,2.2),(512.0,-15.9,12.3,2.3))
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/"
VIEWS={"east-gate-crowns":("东门内庭 · 多层阔叶与透光枝冠",(500.9,20.1,4.6),(490.6,38.8,8.4),23),
       "east-gate-crown-close":("东门内庭 · 折叶轮廓与细枝",(499.0,30.0,6.1),(495.1,35.8,8.9),38)}

def _mean(v):
    return sum(v,Vector())/len(v)

def _points(o):
    return [o.matrix_world@v.co for v in o.data.vertices]

def _fingerprint(scene):
    v=bytearray()
    for o in sorted([x for x in scene.objects if x.name==BRANCH or x.name.startswith(STEM)],key=lambda x:x.name):
        for p in _points(o):v.extend(struct.pack("<fff",*p))
    return hashlib.sha256(v).hexdigest()

def _instances(line,points,factory,live):
    mesh=bpy.data.meshes.new(line)
    mesh.from_pydata([tuple(p) for p,_,_ in points],[],[])
    for name,ind in (("cugb_scale",1),("cugb_rot",2)):
        data=mesh.attributes.new(name,"FLOAT_VECTOR","POINT")
        data.data.foreach_set("vector",[x for p in points for x in p[ind]])
    ob=bpy.data.objects.new(line,mesh);live.objects.link(ob)
    ng=bpy.data.node_groups.new(line+" · 原生几何节点","GeometryNodeTree")
    ng.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    n,l=ng.nodes,ng.links
    gi,go=n.new("NodeGroupInput"),n.new("NodeGroupOutput")
    info=n.new("GeometryNodeObjectInfo");info.transform_space="ORIGINAL"
    info.inputs["Object"].default_value=factory
    info.inputs["As Instance"].default_value=True
    inc=n.new("GeometryNodeInstanceOnPoints")
    l.new(gi.outputs["Geometry"],inc.inputs["Points"])
    l.new(info.outputs["Geometry"],inc.inputs["Instance"])
    for name,inp in (("cugb_scale","Scale"),("cugb_rot","Rotation")):
        attr=n.new("GeometryNodeInputNamedAttribute");attr.data_type="FLOAT_VECTOR";attr.inputs["Name"].default_value=name
        l.new(attr.outputs["Attribute"],inc.inputs[inp])
    l.new(inc.outputs["Instances"],go.inputs["Geometry"])
    mod=ob.modifiers.new("共享折叶母版","NODES");mod.node_group=ng
    return ob

def make_leaf_bundle(name,leaf_materials,library,seed=1,form="oval"):
    """Three-dimensional leaflet cluster. Fan option explicitly depicts ginkgo only."""
    r=random.Random(seed);verts=[];faces=[];mats=[]
    for leaf in range(19 if form=="fan" else 16):
        phi=r.uniform(0,math.tau); rad=.48*math.sqrt(r.random())
        start=Vector((math.cos(phi)*rad,math.sin(phi)*rad*.81,r.gauss(.015,.157)))
        start.z=min(.47,max(-.45,start.z))
        d=Vector((math.cos(phi+r.uniform(-.74,.74)),math.sin(phi+r.uniform(-.74,.74)),
                  r.uniform(-.49,.69))).normalized()
        side=d.cross(Vector((0,0,1))).normalized()
        side.rotate(__import__("mathutils").Quaternion(d,r.uniform(-.85,.85)))
        upper=d.cross(side).normalized()
        L=r.uniform(.18,.37)*(1 if form=="fan" else 1.27)
        W=L*(r.uniform(.38,.68) if form=="fan" else r.uniform(.49,.70))
        tip=start+d*L+upper*r.uniform(-.032,.038)
        center=start+d*(L*.54)+upper*(.089*L)
        if form=="fan":
            arc=[tip-side*W*.91-d*L*.17,tip-side*W*.63+d*L*.042,tip-side*W*.29+d*L*.116,
                 tip-d*L*.010,tip+side*W*.27+d*L*.116,tip+side*W*.63+d*L*.038,
                 tip+side*W*.91-d*L*.17]
            boundary=[start,*arc]
        else:
            boundary=[start,start+d*L*.37-side*W*.53,start+d*L*.70-side*W*.38,
                      tip,start+d*L*.70+side*W*.39,start+d*L*.34+side*W*.56]
        idx=len(verts)
        verts.extend([tuple(center),*(tuple(v) for v in boundary)])
        faces.extend((idx,idx+1+j,idx+1+(j+1)%len(boundary)) for j in range(len(boundary)))
        m=r.choices(range(4),weights=(4,6,4,2))[0]
        mats += [m]*len(boundary)
    geo=bpy.data.meshes.new(name)
    geo.from_pydata(verts,[],faces);geo.update()
    ob=bpy.data.objects.new(name,geo);library.objects.link(ob)
    for mat in leaf_materials:geo.materials.append(mat)
    for p,m in zip(geo.polygons,mats):p.material_index=m;p.use_smooth=True
    return ob

def _stem_anchors(scene):
    trunk=scene.objects[STEM]
    vs=_points(trunk)
    assert len(vs)==14*48
    xy=[_mean(vs[i:i+12]) for i in range(0,len(vs),48)]
    assert all((p-Vector((x,y,.015))).length<.004 for (x,y,_,_),p in zip(ROOTS,xy))
    b=_points(scene.objects[BRANCH])
    assert len(b)==14*13*14
    return xy,[
        [(_mean(b[j+k:j+k+7]),_mean(b[j+k+7:j+k+14])) for k in range(0,13*14,14)]
        for j in range(0,len(b),13*14)
    ]

def apply_east_tree_crowns(scene,parent=None,data=None):
    if bpy.data.collections.get(SCOPE):raise ValueError("东门树冠已升级")
    view=scene.view_layers[0];view.update()
    roots,branches=_stem_anchors(scene)
    old=[o for o in scene.objects if o.name.startswith(OLD)]
    assert len(old)==4 and sum(len(o.data.vertices) for o in old)==10934
    live=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(live)
    lib=bpy.data.collections.new(PROTOS)  # Dependency only: not directly linked to live scene.
    mats=[bpy.data.materials[f"东门阔叶 · 材质{i}"] for i in range(4)]
    bark=bpy.data.materials["东门粗沟树皮"]
    shapes=[make_leaf_bundle("东门椭圆阔叶母版 · "+str(i+1),mats,lib,6506+i*131) for i in range(3)]
    live["保留原株"]=len(roots)
    live["原树干和主枝签名"]=_fingerprint(scene)
    live["全景参照"]=SOURCE+" · 060/6664858、062/6664856 东门铺地内庭"
    live["说明"]="同一批14株原树干与主枝保留，只将其球形叶冠更换为卷折叶枝簇。树种未确认为银杏的位置不擅自改银杏；不动草、灌木、路、灯或建筑。"
    packs=[[],[],[]];tree_counts=[]
    g=Batches(live)
    for i,(root,links,(_,_,h,w)) in enumerate(zip(roots,branches,ROOTS)):
        r=random.Random(6664856+i*3137)
        orient=r.uniform(0,math.tau)
        style=(i*7)%5
        count=0
        def add(q,scale,roll=0):
            nonlocal count
            q=q.copy()
            # Slightly elongated crowns on selected trees, no geometrically
            # repeated template silhouette and no extension into the central passing lane.
            mx=1.93*w;my=(1.68+.07*style)*w
            d=math.hypot((q.x-root.x)/mx,(q.y-root.y)/my)
            if d>1.0:
                q.x=root.x+(q.x-root.x)/d;q.y=root.y+(q.y-root.y)/d
            scale*=r.uniform(.75,1.24)
            if q.z-scale<3.75 or (465<q.x<513 and 7.7<q.y<16.2 and q.z-scale<7.50):
                return
            rot=(r.uniform(-.5,.55),r.uniform(-.55,.61),roll+r.uniform(-.98,.98)+orient)
            size=(scale*r.uniform(.85,1.16),scale*r.uniform(.80,1.06),scale*r.uniform(.69,.98))
            packs[r.randrange(3)].append((q,size,rot))
            count+=1
        for k,(a,b) in enumerate(links):
            d=(b-a).normalized();lat=Vector((-d.y,d.x,0)).normalized()
            tmax=4 if (k+i)%6==0 and style<3 else 5
            for j in range(tmax):
                t=.37+j*.145
                s=a.lerp(b,t)
                spread=(-1 if (i+j+k)%2 else 1)*r.uniform(.48,.91)
                d2=(d*.81+lat*spread+Vector((0,0,r.uniform(.16,.69)))).normalized()
                ln=w*r.uniform(.23,.50)*(1.04 if k<7 else .86)
                v=s+d2*ln*.51
                end=v+(d2+Vector((r.uniform(-.16,.14),r.uniform(-.17,.15),.15))).normalized()*ln*.57
                g.tube("东门新树冠 · 接原主枝的渐细分叉",bark,s,v,.038,.021,7)
                g.tube("东门新树冠 · 接原主枝的渐细分叉",bark,v,end,.021,.008,6)
                for j0 in range(4):
                    q=v.lerp(end,.12+j0*.35)+Vector((r.uniform(-.42,.42),r.uniform(-.39,.39),r.uniform(-.22,.34)))
                    add(q,w*r.uniform(.24,.39),math.atan2(d.y,d.x))
            for j in range(3):
                add(a.lerp(b,.46+j*.24)+Vector((r.uniform(-.35,.32),r.uniform(-.35,.32),r.uniform(.1,.47))),
                    w*r.uniform(.33,.47),math.atan2(d.y,d.x))
        # An asymmetric leader fills crown height, with short terminal forks.
        tip=_mean(links[-1])
        for j in range(5):
            a=tip.lerp(Vector((root.x,root.y,h*.965)),.08+j*.157)
            angle=orient+j*2.39996
            end=a+Vector((math.cos(angle)*w*.58,math.sin(angle)*w*.44,w*(.23+j*.069)))
            mid=a.lerp(end,.46)
            g.tube("东门新树冠 · 龙头分枝",bark,a,mid,.043,.026,7)
            g.tube("东门新树冠 · 龙头分枝",bark,mid,end,.026,.010,6)
            for k in range(6):
                add(mid.lerp(end,k/6)+Vector((r.uniform(-.48,.46),r.uniform(-.45,.44),r.uniform(-.22,.57))),
                    w*r.uniform(.26,.39),angle)
        tree_counts.append(count)
    for i,(f,ps) in enumerate(zip(shapes,packs)):
        o=_instances("东门新树冠 · 原生折叶实例 "+str(i+1),ps,f,live)
        o["母版面数"]=len(f.data.polygons)
    g.flush()
    for o in old:
        o.hide_render=True;o.hide_set(True,view_layer=view)
    live["替代每株点量"]=tree_counts
    live["旧三角叶簇实例等效"]=sum(len(o.data.vertices) for o in old)*80
    live["新三角叶簇实例等效"]=sum(len(f.data.polygons)*len(ps) for f,ps in zip(shapes,packs))
    return live

def check_east_tree_crowns(scene,data=None):
    v=scene.view_layers[0];v.update()
    live=bpy.data.collections[SCOPE]
    rows=[o for o in live.objects if "原生折叶实例" in o.name]
    old=[o for o in scene.objects if o.name.startswith(OLD)]
    assert len(rows)==3 and len(old)==4 and all(o.hide_render and o.hide_get(view_layer=v) for o in old)
    anchors,branches=_stem_anchors(scene)
    assert _fingerprint(scene)==live["原树干和主枝签名"]
    assert len(live.objects)==5 and len(live["替代每株点量"])==14
    assert all(o.modifiers[0].type=="NODES" and not o.hide_render for o in rows)
    dep=v.depsgraph
    gen_names={o.name for o in rows}
    actual=sum(1 for i in dep.object_instances if i.is_instance and i.parent and i.parent.original.name in gen_names)
    expected=sum(len(o.data.vertices) for o in rows)
    assert actual==expected,(actual,expected)
    assert live["新三角叶簇实例等效"]<live["旧三角叶簇实例等效"]*.50
    low=min(q.co.z-max(s.vector) for o in rows for q,s in
            zip(o.data.vertices,o.data.attributes["cugb_scale"].data))
    assert low>3.55
    assert not any(465<q.co.x<513 and 7.7<q.co.y<16.2 and q.co.z-max(s.vector)<7.3
                   for o in rows for q,s in zip(o.data.vertices,o.data.attributes["cugb_scale"].data))
    return dict(original_trees=len(anchors),old_instances=sum(len(o.data.vertices) for o in old),new_instances=actual,
                prior_leaf_triangles=live["旧三角叶簇实例等效"],new_leaf_triangles=live["新三角叶簇实例等效"],
                low_road_buffer_m=round(low,2),editable_foliage_prototypes=len(rows))
