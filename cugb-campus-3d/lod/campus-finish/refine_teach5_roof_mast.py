"""B006: visible crossbar roof silhouette and adjoining white form."""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teach5_roof import root_and_frame, mat, Z

COL = 'B006 · 教5楼 | 北退段屋面细杆及白色圆形外观'
MARK = 'B006北退段屋面实景'
PHOTO = 'https://www.cugb.edu.cn/u/cms/www/202604/20172532zp3x.jpg'
X,D = 29.65,-3.30
BASE,TOP=(X,D,Z-.015),(X,D,Z+4.30)
ROWS=((3.13,1.39),(2.44,1.02),(1.85,.92),(1.30,.87))
WHITE_X,WHITE_D=31.42,-1.92

def rod(verts,faces,a,b,radius,n=16):
    a,b=Vector(a),Vector(b)
    direction=(b-a).normalized()
    p=direction.cross(Vector((0,0,1)))
    if p.length<.01:p=direction.cross(Vector((1,0,0)))
    p.normalize()
    q=direction.cross(p).normalized()
    k=len(verts)
    for v in (a,b):
        verts.extend(v+radius*(math.cos(i*math.tau/n)*p+math.sin(i*math.tau/n)*q) for i in range(n))
    faces.extend([tuple(k+i for i in range(n-1,-1,-1)),tuple(k+n+i for i in range(n))])
    faces.extend((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for i in range(n))

def apply_teach5_roof_mast(scene,data):
    if any(c.name==COL for c in scene.collection.children_recursive):return check_teach5_roof_mast(scene,data)
    root,(c,u,v)=root_and_frame(scene,data)
    col=bpy.data.collections.new(COL);root.users_collection[0].children.link(col)
    col['资料']=PHOTO+'；学校全景 060/f、061/f、063/f。'
    col['范围']='只复原可辨细杆、四横杆及白色圆形外观；用途、精确高度、连接和内构未经核实。'
    inv=root.matrix_world.inverted()
    grey=mat('教5退段屋面 · 灰色细杆',(.27,.30,.30),.69,.22)
    white=mat('教5退段屋面 · 暖白圆形外观',(.76,.77,.73),.78)
    dark=mat('教5退段屋面 · 深灰圆面',(.18,.20,.19),.84)
    def obj(name,parts,material):
        verts=[];faces=[]
        for a,b,r,n in parts:rod(verts,faces,a,b,r,n)
        world=[inv@(c+u*p.x+v*p.y+Vector((0,0,p.z))) for p in verts]
        if u.cross(v).z<0:faces=[tuple(reversed(f)) for f in faces]
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(world,[],faces);mesh.materials.append(material);mesh.update()
        o=bpy.data.objects.new(name,mesh);col.objects.link(o);o.parent=root;o[MARK]=True
    obj('教5北退段屋面 · 细直立杆',[(BASE,TOP,.040,24)],grey)
    obj('教5北退段屋面 · 四根可辨横杆',[((X-w*.62,D,Z+z),(X+w*.38,D,Z+z),.018,12) for z,w in ROWS],grey)
    obj('教5北退段屋面 · 白色短圆形外观',[
        ((WHITE_X,WHITE_D,Z-.015),(WHITE_X,WHITE_D,Z+.36),.105,24),
        ((WHITE_X,WHITE_D-.10,Z+.42),(WHITE_X,WHITE_D+.16,Z+.42),.215,32)
    ],white)
    obj('教5北退段屋面 · 圆形深色正面',[
        ((WHITE_X,WHITE_D+.16,Z+.42),(WHITE_X,WHITE_D+.174,Z+.42),.121,32)
    ],dark)
    return check_teach5_roof_mast(scene,data)

def check_teach5_roof_mast(scene,data):
    root,(c,u,v)=root_and_frame(scene,data)
    col=bpy.data.collections[COL];objects=list(col.objects)
    assert len(objects)==4 and all(o.parent==root and o.type=='MESH' and o.get(MARK) and not o.hide_render and not o.hide_viewport for o in objects)
    bpy.context.view_layer.update()
    roofs=[o for o in scene.objects if o.type=='MESH' and '北退段平屋顶' in o.name and o.parent==root]
    assert len(roofs)==1,[o.name for o in roofs]
    roof=roofs[0];rverts=[roof.matrix_world@p.co for p in roof.data.vertices]
    rbvh=BVHTree.FromPolygons(rverts,[tuple(p.vertices) for p in roof.data.polygons])
    probes=0;highest=-1
    for o in objects:
        for p in o.data.vertices:
            w=o.matrix_world@p.co;q=w-c;x=q.dot(u);d=q.dot(v)
            assert 24.94+.20<x<32.10-.20 and -16.75+.20<d<-1.30-.20,(o.name,x,d)
            loc,_,_,_=rbvh.ray_cast(Vector((w.x,w.y,30)),Vector((0,0,-1)))
            assert loc is not None and abs(loc.z-Z)<.02,(o.name,loc)
            probes+=1;highest=max(highest,w.z)
        edges={}
        for p in o.data.polygons:
            for edge in p.edge_keys:
                e=tuple(sorted(edge));edges[e]=edges.get(e,0)+1
        assert edges and set(edges.values())=={2},o.name
    assert abs(highest-(Z+4.30))<.005,highest
    return {'visible_roof_silhouettes':2,'editable_meshes':4,'crossbars':4,'roof_support_probes':probes,'approx_visible_mast_height_m':4.30}
