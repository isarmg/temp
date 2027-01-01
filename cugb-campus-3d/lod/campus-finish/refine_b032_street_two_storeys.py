"""B032 two-storey north street facade; 2019,2021,2023 evidence. Preserve source mesh datablocks and historical check."""
import bpy, math, hashlib, json, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
COL='B032 · 海业楼 · 跨期蓝色两层街面'
MARK='B032街面两层实景'
ROOT='B032 · 海业商务发展中心 · w436059507'
ROOF='B032屋面 · 可见长方凸体（非设备定义）'
LABEL='B032 · 屋顶编号'
TAG='B032原始网格存档'
TOP=9.30
# u measured east->west on north street and east->north on northeast chamfer.
P=((488.496,343.258),(437.642,341.434))
Q=((506.817,326.796),(488.496,343.258))
N=((.18,.88,1),(1.30,6.60,6),(6.95,12.85,7),(13.18,19.45,7),(19.90,26.35,7),(27.28,33.42,6),(33.82,36.94,3),(37.54,41.26,4),(41.53,45.45,4),(46.18,50.42,4))
E=((7.22,12.45,4),(13.07,17.10,4),(18.81,20.08,1),(20.49,24.27,3))
# 2023 north upper plane shows continuous real stripe; use shared z rather than noisy occluded wall feet.
Z0=6.22; Z1=7.72
def objects(scene):
    return tuple(scene.objects[n] for n in (ROOT,ROOT+' · 示意门窗',ROOF,LABEL))
def sig(mesh):
    a=([tuple(round(float(c),6) for c in v.co) for v in mesh.vertices],
       [(tuple(p.vertices),p.material_index) for p in mesh.polygons],
       [m.name if m else '' for m in mesh.materials])
    return hashlib.sha256(json.dumps(a,ensure_ascii=False).encode()).hexdigest()
def axes(p):
    a=Vector((*p[0],0));b=Vector((*p[1],0));t=(b-a).normalized();n=Vector((t.y,-t.x,0))
    return a,t,n,(b-a).length
def point(p,u,z,d=0):
    a,t,n,_=axes(p);return a+u*t+d*n+Vector((0,0,z))
def template_face(f,vs):
    q=sum((vs[i] for i in f.vertices),Vector())/len(f.vertices)
    found=[]
    for p in (P,Q):
        a,t,n,L=axes(p);v=q-a
        if -.15< v.dot(t)<L+.15 and abs(v.dot(n))<.25:found.append(p)
    return bool(found)
def mat(name,rgb):
    m=bpy.data.materials.new('B032街面实景 · '+name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*rgb,1)
    return m
def make_boxes(c,name,p,boxes,material):
    v=[];f=[]
    for u0,u1,z0,z1,d0,d1 in boxes:
        k=len(v)
        v.extend(tuple(point(p,u,z,d)) for d in (d0,d1) for u,z in ((u0,z0),(u1,z0),(u1,z1),(u0,z1)))
        # normal t,n axis orientation clockwise: ensure winding via bmesh recalc.
        f.extend(tuple(k+i for i in a) for a in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    m.materials.append(material);o=bpy.data.objects.new(name,m);c.objects.link(o);o[MARK]=True;return o
def archive(o):
    old=o.data;old.use_fake_user=True
    o[TAG]=old.name;o[TAG+'哈希']=sig(old)
    new=old.copy();new.name=old.name+' · 两层现状估配';o.data=new;return old
def apply_b032_street_two_storeys(scene,parent,layers):
    bpy.context.view_layer.update();root,templ,roof,label=objects(scene)
    assert root['地图ID']=='w436059507' and abs(root['高度 m']-15.2)<.01
    assert COL not in bpy.data.collections
    oldtop=max((root.matrix_world@v.co).z for v in root.data.vertices);bottom=min((root.matrix_world@v.co).z for v in root.data.vertices)
    assert abs(oldtop-15.24)<.002 and abs(bottom+.027)<.002
    root['原高度估配 m']=root['高度 m'];root['原高度来源']=root['高度来源'];root['原屋面标高']=oldtop
    archive(root)
    for v in root.data.vertices:
        q=root.matrix_world@v.co
        if q.z>oldtop-.01:q.z=TOP;v.co=root.matrix_world.inverted()@q
    root.data.update();root['高度 m']=TOP-float(root.location.z);root['高度来源']='2019/2021/2023同位街景两层外观及墙面比例视觉估配（非测绘）'
    # Original schematic facade stored intact. Keep only two old-plan proxy rows on unobserved other walls.
    old=archive(templ);verts=[templ.matrix_world@v.co for v in old.vertices];v=[];f=[];drop=keep=0
    for face in old.polygons:
        zmin=min(verts[i].z for i in face.vertices);zmax=max(verts[i].z for i in face.vertices)
        if template_face(face,verts) or not (abs(zmin-1.142)<.01 or abs(zmin-8.742)<.01):
            drop+=1;continue
        lo,hi=(1.10,2.85) if zmin<2 else (Z0,Z1)
        k=len(v)
        for i in face.vertices:
            q=verts[i].copy();q.z=lo+(q.z-zmin)/(zmax-zmin)*(hi-lo);v.append(tuple(templ.matrix_world.inverted()@q))
        f.append(tuple(range(k,k+len(face.vertices))));keep+=1
    assert drop+keep==len(old.polygons) and keep>0
    m=templ.data;m.clear_geometry();m.from_pydata(v,[],f);m.update()
    templ['状态']='其余未核面仅保留原平面示意窗位的两排占位；北街与东北切角清除原四排占位。'
    templ['旧面数']=len(old.polygons);templ['保留非街面占位数']=keep;templ['移除示意面数']=drop
    archive(roof)
    for v in roof.data.vertices:v.co.z+=TOP-oldtop
    roof.data.update()
    label['原屋顶编号标高']=label.location.z;label.location.z+=TOP-oldtop
    c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
    c['关联楼体']='B032 / w436059507';c['说明']='2019/2021/2023同位实证的蓝色两层临街外皮、十个北窗带组和切角四组可辨窗带。原楼底、平面和屋面凸体相对屋面均保留；门招、首层店装、遮挡面不补。'
    blue=mat('蓝色外墙',(.075,.23,.36));black=mat('深灰窗框',(.055,.065,.070));glass=mat('灰蓝玻璃',(.22,.26,.29));pale=mat('浅灰玻璃',(.35,.40,.41))
    for title,p,groups in (('北街',P,N),('东北切角',Q,E)):
        L=axes(p)[-1]
        make_boxes(c,title+' · 蓝色连续二层外墙',p,[(.02,L-.02,4.75,TOP,-.025,.11)],blue)
        make_boxes(c,title+' · 上排长窗深色边框',p,[(a,b,Z0,Z1,.111,.145) for a,b,k in groups],black)
        g=[[],[]]
        for a,b,k in groups:
            for i in range(k):
                l=a+(b-a)*i/k; r=a+(b-a)*(i+1)/k
                # slight vertical segmentation no precise pane count claimed (model approx).
                g[(i//3)%2].append((l+.045,r-.045,Z0+.06,Z1-.06,.146,.165))
        for i,boxes in enumerate(g):
            if boxes:make_boxes(c,title+' · 长窗玻璃'+str(i+1),p,boxes,(glass,pale)[i])
    bpy.context.view_layer.update()
    return check_b032_street_two_storeys(scene,layers)
def old_rollback(scene,layers):
    from refine_b032_roof_projection import check_b032_roof_projection
    root,templ,roof,label=objects(scene);c=bpy.data.collections[COL];old=[bpy.data.meshes[o[TAG]] for o in (root,templ,roof)]
    now=[o.data for o in (root,templ,roof)];hh=root['高度 m'];hs=root['高度来源'];z=label.location.z
    for o,m in zip((root,templ,roof),old):assert sig(m)==o[TAG+'哈希'] and m.use_fake_user
    try:
        for o,m in zip((root,templ,roof),old):o.data=m
        root['高度 m']=root['原高度估配 m'];root['高度来源']=root['原高度来源'];label.location.z=label['原屋顶编号标高']
        for o in c.objects:o.hide_render=True;o.hide_set(True)
        bpy.context.view_layer.update();return check_b032_roof_projection(scene,layers)
    finally:
        for o,m in zip((root,templ,roof),now):o.data=m
        root['高度 m']=hh;root['高度来源']=hs;label.location.z=z
        for o in c.objects:o.hide_render=False;o.hide_set(False)
        bpy.context.view_layer.update()
def check_b032_street_two_storeys(scene,layers,check_old=True):
    bpy.context.view_layer.update();root,templ,roof,label=objects(scene);c=bpy.data.collections[COL]
    oldroot=bpy.data.meshes[root[TAG]];oldt=bpy.data.meshes[templ[TAG]];oldroof=bpy.data.meshes[roof[TAG]]
    for o,m in zip((root,templ,roof),(oldroot,oldt,oldroof)):assert sig(m)==o[TAG+'哈希'] and m.use_fake_user
    assert [(tuple(v.co.xy)) for v in root.data.vertices]==[(tuple(v.co.xy)) for v in oldroot.vertices]
    assert min(v.co.z for v in root.data.vertices)==min(v.co.z for v in oldroot.vertices)
    assert abs(max((root.matrix_world@v.co).z for v in root.data.vertices)-TOP)<.001
    assert len(templ.data.polygons)==templ['保留非街面占位数'] and len(oldt.polygons)==196
    assert all(not template_face(f,[templ.matrix_world@v.co for v in templ.data.vertices]) for f in templ.data.polygons)
    assert len({round((templ.matrix_world@v.co).z,2) for v in templ.data.vertices})==4
    for a,b in zip(roof.data.vertices,oldroof.vertices):
        assert tuple(a.co.xy)==tuple(b.co.xy) and abs((a.co.z-b.co.z)-(TOP-root['原屋面标高']))<.001
    assert abs(label.location.z-label['原屋顶编号标高']-(TOP-root['原屋面标高']))<.001
    parts=list(c.objects);assert len(parts)==8
    for ob in parts:
        bm=bmesh.new();bm.from_mesh(ob.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0;bm.free()
    dg=bpy.context.evaluated_depsgraph_get();cnt=neg=roofcnt=0
    for title,p,groups in (('北街',P,N),('东北切角',Q,E)):
        _,_,n,L=axes(p)
        for a,b,k in groups:
            for i in range(k):
                u=a+(b-a)*(i+.5)/k
                ok,q,_,_,o,_=scene.ray_cast(dg,point(p,u,(Z0+Z1)/2,.5),-n,distance=.60)
                assert ok and o in parts and '玻璃' in o.name,(title,u,o.name if o else None);cnt+=1
            for u,z in ((a+.02,(Z0+Z1)/2),((a+b)/2,Z1-.025)):
                ok,q,_,_,o,_=scene.ray_cast(dg,point(p,u,z,.5),-n,distance=.6)
                assert ok and o in parts and '边框' in o.name;cnt+=1
        for u in (L*.20,L*.40,L*.60,L*.80):
            for z in (5.1,8.5):
                ok,q,_,_,o,_=scene.ray_cast(dg,point(p,u,z,.5),-n,distance=.7)
                assert ok and o in parts and '外墙' in o.name;neg+=1
    # New actual roof support and retained footprint, plus original complete old roof QA by temporary rollback.
    for xx in (-1.2,0,1.2):
        for yy in (-3,0,3):
            p=Vector((479.3+xx,329.43+yy,TOP+3))
            ok,q,_,_,o,_=scene.ray_cast(dg,p,Vector((0,0,-1)),distance=4)
            assert ok and o==roof and abs(q.z-TOP-1.6)<.001;roofcnt+=1
    old=old_rollback(scene,layers) if check_old else {}
    return dict(evidence_meshes=len(parts),north_groups=len(N),chamfer_groups=len(E),nominal_top=TOP,
                window_glass_and_frame_rays=cnt,blue_wall_rays=neg,roof_top_rays=roofcnt,
                retained_proxy_faces=templ['保留非街面占位数'],archived_original_faces=196,old_roof_check=old)
