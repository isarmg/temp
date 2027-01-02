"""B033 south end of east wing, visible upper two rows in Jan 2023.
Independent from east wall and previous western south return.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teach10_north_upper import CUBE
COL='B033 · 南翼楼 | 东翼南端实景双窗'
MARK='B033东翼南端实景'
CORNERS=((488.298,-94.824),(504.389,-94.132))
AXIS=6.30
ROW=((7.90,10.10),(12.42,14.12))
LOW,TOP=7.18,15.22
class SouthTip:
    def __init__(self,scene):
        self.r,=[o for o in scene.objects if o.get('档案编号')=='B033']
        assert self.r.get('地图ID')=='w437731456'
        pts=[self.r.matrix_world@v.co for v in self.r.data.vertices]
        def corner(q):
            q=Vector((*q,0));p=min((Vector((v.x,v.y,0))for v in pts),key=lambda p:(p-q).length)
            assert (p-q).length<.08
            return p
        self.a,self.b=[corner(p)for p in CORNERS]
        self.u=(self.b-self.a).normalized();self.n=Vector((self.u.y,-self.u.x,0));self.length=(self.b-self.a).length
        assert 16.09<self.length<16.13 and self.n.y<-.99
    def p(self,s,d,z):return self.a+self.u*s+self.n*d+Vector((0,0,z))
    def local(self,p):p=p-self.a;return p.dot(self.u),p.dot(self.n),p.z
def apply_teach10_south_tip_2027(scene):
    f=SouthTip(scene);r=f.r;assert COL not in bpy.data.collections
    col=bpy.data.collections.new(COL);r.users_collection[0].children.link(col)
    col['实证']='2023-01-06 学院路近南站及主路更南两个独立站，仅东翼南窄边上两层；不是当前测量'
    col['估配']='16.11m旧原南短边保持，单轴双窄窗及连续浅白横带和边角白带；首层遮挡不猜'
    brick=bpy.data.materials['教10 · 旧暖红细砖和灰缝'].copy();brick.name='教10南端 · 暖红砖横向走纹'
    axis,=[n for n in brick.node_tree.nodes if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='DOT_PRODUCT'];axis.inputs[1].default_value=f.u
    mats={'brick':brick,'cream':bpy.data.materials['教10 · 旧米白油漆边'],'dark':bpy.data.materials['教10 · 勒脚石缝或窗槽'],'glass':bpy.data.materials['教10 · 淡灰绿外围玻璃']}
    inv=r.matrix_world.inverted()
    def box(label,key,a,b,d0,d1,z0,z1):
        assert a<b and d0<d1 and z0<z1
        vv=[inv@f.p(s,d,z)for z in(z0,z1)for s,d in((a,d0),(b,d0),(b,d1),(a,d1))]
        name='B033南短面 · '+label;mesh=bpy.data.meshes.new(name);mesh.from_pydata(vv,[],CUBE);mesh.materials.append(mats[key]);mesh.update()
        o=bpy.data.objects.new(name,mesh);col.objects.link(o);o.parent=r;o[MARK]=True;o['材质']=key
    lo,hi=.012,f.length-.012
    box('中窗下砖墙','brick',lo,hi,.018,.172,LOW,ROW[0][0])
    box('两层之间红砖','brick',lo,hi,.018,.172,ROW[0][1],ROW[1][0])
    box('顶窗上砖墙','brick',lo,hi,.018,.172,ROW[1][1],14.36)
    for i,(p,q)in enumerate(ROW):
        a,b=AXIS-.49,AXIS+.49
        box(f'层{i+1}西实砖墙','brick',lo,a,.018,.172,p,q)
        box(f'层{i+1}东实砖墙','brick',b,hi,.018,.172,p,q)
        label=f'窄窗{i+1} · '
        box(label+'暗衬','dark',a,b,.018,.067,p,q)
        box(label+'玻璃','glass',a+.04,b-.04,.09,.117,p+.055,q-.048)
        for j,x in enumerate((a+.035,AXIS,b-.035)):box(label+f'竖梃{j+1}','cream',x-.027,x+.027,.118,.196,p+.018,q-.018)
        for j,z in enumerate((p+.032,q-.43,q-.032)):box(label+f'横梃{j+1}','cream',a,b,.118,.196,z-.029,z+.029)
        box(label+'浅灰窗台','cream',a-.043,b+.043,.077,.246,p-.073,p)
    for j,z in enumerate((LOW,11.67)):box(f'横向白石带{j+1}','cream',lo,hi,.136,.263,z-.155,z+.025)
    box('屋檐连续米白肩带','cream',lo,hi,.045,.225,14.36,TOP-.07)
    box('屋顶浅灰边','dark',lo,hi,.126,.287,TOP-.07,TOP)
    for j,(a,b)in enumerate(((lo,.43),(f.length-.62,hi))):box(f'角部白石边{j+1}','cream',a,b,.174,.265,LOW+.025,14.36)
    bpy.context.view_layer.update()
    return check_teach10_south_tip_2027(scene)
def check_teach10_south_tip_2027(scene):
    f=SouthTip(scene);r=f.r;objs=list(bpy.data.collections[COL].objects);assert len(objs)==31
    old=BVHTree.FromPolygons([r.matrix_world@v.co for v in r.data.vertices],[tuple(p.vertices)for p in r.data.polygons]);vv=[];ff=[];support=0
    for o in objs:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=False)>0;bm.free()
        assert o.parent==r and o.get(MARK)
        off=len(vv);vs=[o.matrix_world@v.co for v in o.data.vertices];vv.extend(vs)
        for p in o.data.polygons:ff.append(tuple(off+i for i in p.vertices))
        for v in vs:
            s,d,z=f.local(v);assert -.003<s<f.length+.003 and .015<d<.30 and LOW-.16<z<TOP+.004
            q,*_=old.ray_cast(f.p(s,.8,z),-f.n);assert q is not None and abs(f.local(q)[1])<.006
            support+=1
    new=BVHTree.FromPolygons(vv,ff);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    def hit(s,z,key):
        ok,p,n,i,o,_=scene.ray_cast(dg,f.p(s,.8,z),-f.n,distance=.8)
        assert ok and o.get(MARK) and o['材质']==key,(s,z,key,o.name if o else None)
    n=0
    for p,q in ROW:
        for x in (AXIS-.22,AXIS+.22):
            for z in(p+.4,q-.22):hit(x,z,'glass');n+=1
        for s in (1.0,2.9,4.8,8.5,10.7,13.2,14.8):hit(s,(p+q)/2,'brick');n+=1
    for z in(11.60,14.75):
        for s in(1.5,5.2,8.4,12.5,15.0):hit(s,z,'cream');n+=1
    for s in (1,AXIS,12,15):assert new.ray_cast(f.p(s,.8,6.6),-f.n)[0]is None
    return dict(editable_meshes=len(objs),windows=2,wall_area_m2=round(f.length*(TOP-LOW),2),support=support,world_rays=n,lower_unchanged=4)
