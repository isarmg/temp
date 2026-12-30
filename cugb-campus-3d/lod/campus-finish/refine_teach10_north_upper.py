"""B033 north long wall: visible upper window band from geolocatable 2023 photo.
2024 garden photo confirms material/window type; do not infer obscured lower axes.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL='B033 · 南翼楼 | 北长墙上部可辨窗'
MARK='B033北墙上部实景'
PHOTO='https://xgh.cugb.edu.cn/upload/resources/image/2023/06/06/224864.jpg'
PHOTO2='https://www.cugb.edu.cn/u/cms/www/202404/07094838e8oq.jpg'
CORNERS=((451.08,-60.065),(502.828,-57.847))
LOW,WIN0,WIN1,BAND,TOP=11.67,12.42,14.12,14.36,15.22
# x image increases east->west. Clear windows only; vine/branches hide others.
WINDOWS=((3.55,1.78),(24.10,1.85),(31.95,.96),(39.30,1.83),(43.35,1.85))
CUBE=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))


class NorthFace:
    def __init__(self,scene):
        self.root,=[o for o in scene.objects if o.get('档案编号')=='B033']
        assert self.root.get('地图ID')=='w437731456'
        pts=[self.root.matrix_world@v.co for v in self.root.data.vertices]
        def corner(q):
            q=Vector((*q,0));p=min((Vector((v.x,v.y,0)) for v in pts),key=lambda p:(p-q).length)
            assert (p-q).length<.08,(p,q)
            return p
        self.a,self.b=[corner(q) for q in CORNERS]
        self.u=(self.b-self.a).normalized();self.n=Vector((-self.u.y,self.u.x,0));self.length=(self.b-self.a).length
        assert 51.7<self.length<52 and self.n.y>.99
    def p(self,s,d,z):return self.a+self.u*s+self.n*d+Vector((0,0,z))
    def local(self,p):p=p-self.a;return p.dot(self.u),p.dot(self.n),p.z


def apply_teach10_north_upper(scene):
    face=NorthFace(scene);root=face.root
    if any(q.name==COL for q in scene.collection.children_recursive):return check_teach10_north_upper(scene)
    col=bpy.data.collections.new(COL);root.users_collection[0].children.link(col)
    col['新实景']=PHOTO+'；2024北园植树近照 '+PHOTO2
    col['尺寸说明']='原北长边、屋高、下部旧粗模型不动。五处可辨上窗及连续红砖、米白肩带，轴和z均为照片视觉拟合。遮挡窗不外推。'
    original=bpy.data.materials['教10 · 旧暖红细砖和灰缝']
    brick=original.copy();brick.name='教10北 · 暖红砖北向走纹'
    axis,=[n for n in brick.node_tree.nodes if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='DOT_PRODUCT'];axis.inputs[1].default_value=face.u
    materials={'brick':brick,'cream':bpy.data.materials['教10 · 旧米白油漆边'],'dark':bpy.data.materials['教10 · 勒脚石缝或窗槽'],'glass':bpy.data.materials['教10 · 淡灰绿外围玻璃'],'frame':bpy.data.materials['教10 · 深灰铝金属']}
    inv=root.matrix_world.inverted()
    def box(label,k,s0,s1,d0,d1,z0,z1):
        assert s1>s0 and d1>d0 and z1>z0
        verts=[inv@face.p(s,d,z) for z in (z0,z1) for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1))]
        name='B033北上部 · '+label
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],CUBE);mesh.materials.append(materials[k]);mesh.update()
        o=bpy.data.objects.new(name,mesh);col.objects.link(o);o.parent=root;o[MARK]=True;o['实景材质']=k
        return o
    # Actual shallow red skin with separate window openings; original solid
    # envelope is retained behind the new visible façade pieces.
    lo,hi=.012,face.length-.012
    box('红砖下带','brick',lo,hi,.018,.172,LOW,WIN0)
    box('红砖上带','brick',lo,hi,.018,.172,WIN1,BAND)
    p=lo
    for i,(s,w) in enumerate(WINDOWS,1):
        a,b=s-w/2,s+w/2
        box(f'窗间红砖 {i:02d}','brick',p,a,.018,.172,WIN0,WIN1);p=b
        label=f'可辨上窗{i:02d} · '
        box(label+'暗衬','dark',a,b,.018,.067,WIN0,WIN1)
        box(label+'玻璃','glass',a+.04,b-.04,.090,.117,WIN0+.055,WIN1-.048)
        for j,x in enumerate((a+.035,s,b-.035)):
            box(label+f'竖梃{j+1}','cream',x-.027,x+.027,.118,.196,WIN0+.018,WIN1-.018)
        for j,z in enumerate((WIN0+.032,WIN1-.43,WIN1-.032)):
            box(label+f'横梃{j+1}','cream',a,b,.118,.196,z-.029,z+.029)
        box(label+'灰白窗台','cream',a-.043,b+.043,.077,.246,WIN0-.073,WIN0)
    box('最东侧窗间红砖','brick',p,hi,.018,.172,WIN0,WIN1)
    box('屋檐米白连续肩带','cream',lo,hi,.045,.225,BAND,TOP-.07)
    box('屋顶浅灰边缘','dark',lo,hi,.126,.287,TOP-.07,TOP)
    box('北墙上段浅石横带','cream',lo,hi,.136,.263,LOW-.155,LOW+.025)
    # 2023 aerial photo resolves a pale projecting pier just west of the
    # eastern visible pair; leave other vine-hidden piers unmodeled.
    box('可见浅米单竖肋','cream',37.72-.19,37.72+.19,.157,.265,LOW+.025,BAND)
    return check_teach10_north_upper(scene)


def check_teach10_north_upper(scene):
    f=NorthFace(scene);root=f.root;col=bpy.data.collections[COL];objs=list(col.objects)
    assert len(objs)==57 and all(o.type=='MESH' and o.parent==root and o.get(MARK) and not o.hide_render for o in objs)
    bpy.context.view_layer.update()
    verts=[root.matrix_world@p.co for p in root.data.vertices];faces=[tuple(q.vertices)for q in root.data.polygons]
    wall=BVHTree.FromPolygons(verts,faces)
    allv=[];allf=[];owners=[];support=0
    for o in objs:
        off=len(allv);wv=[o.matrix_world@p.co for p in o.data.vertices];allv.extend(wv)
        for p in o.data.polygons:allf.append(tuple(off+i for i in p.vertices));owners.append(o['实景材质'])
        # New façade geometry supports on original north long wall, not garden.
        for w in wv:
            s,d,z=f.local(w)
            assert -.003<s<f.length+.003 and .015<d<.30 and LOW-.16<z<TOP+.004
            loc,_,_,_=wall.ray_cast(f.p(s,.8,z),-f.n)
            assert loc is not None and abs(f.local(loc)[1])<.006,(o.name,s,z,loc)
            support+=1
    new=BVHTree.FromPolygons(allv,allf)
    def probe(s,z,expected):
        loc,_,i,_=new.ray_cast(f.p(s,1,z),-f.n)
        assert loc is not None and owners[i]==expected,(s,z,owners[i] if i is not None else None)
    views=0
    for s,w in WINDOWS:
        for ss in (s-w*.22,s+w*.22):
            for z in (WIN0+.37,WIN1-.2):probe(ss,z,'glass');views+=1
    for s in (1.,12.,27.,34.,50.):probe(s,(WIN0+WIN1)/2,'brick');views+=1
    return {'north_upper_windows':len(WINDOWS),'editable_meshes':len(objs),'original_wall_support_probes':support,'facade_probes':views,'obscured_lower_wall_unchanged':True}
