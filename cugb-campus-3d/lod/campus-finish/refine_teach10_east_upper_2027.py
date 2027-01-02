"""B033 Academy Road visible east upper two window rows (2023 photographs).
Station entrance obscures ground floor; no reconstruction below.
"""
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_teach10_north_upper import CUBE
COL='B033 · 南翼楼 | 学院路东短墙中上两排'
MARK='B033学院路东墙实景'
CORNERS=((504.389,-94.132),(502.828,-57.847))
AXES=(3.23,7.62,12.03,16.62,21.03,25.52,30.02)
ROW=((7.90,10.10),(12.42,14.12))
LOW,TOP=7.18,15.22
PIERS=(.32,9.47,29.0,36.0)
class EastFace:
    def __init__(self,scene):
        self.root,=[o for o in scene.objects if o.get('档案编号')=='B033']
        assert self.root.get('地图ID')=='w437731456'
        pts=[self.root.matrix_world@v.co for v in self.root.data.vertices]
        def corner(q):
            q=Vector((*q,0));p=min((Vector((v.x,v.y,0))for v in pts),key=lambda p:(p-q).length)
            assert (p-q).length<.08
            return p
        self.a,self.b=[corner(p)for p in CORNERS]
        self.u=(self.b-self.a).normalized();self.n=Vector((self.u.y,-self.u.x,0));self.length=(self.b-self.a).length
        assert 36.3<self.length<36.35 and self.n.x>.99
    def p(self,s,d,z):return self.a+self.u*s+self.n*d+Vector((0,0,z))
    def local(self,p):p=p-self.a;return p.dot(self.u),p.dot(self.n),p.z
def apply_teach10_east_upper_2027(scene):
    f=EastFace(scene);r=f.root;assert COL not in bpy.data.collections
    col=bpy.data.collections.new(COL);r.users_collection[0].children.link(col)
    col['证据']='学院路辅路2023-01-06三个独立街景站；非2026测量，地铁遮挡首层保持原样'
    col['精度']='原短墙及楼高不动。两排七轴窗和白石横/竖带视觉比例估配；原地铁、周边建筑及旧排除范围不变'
    brick=bpy.data.materials['教10 · 旧暖红细砖和灰缝'].copy();brick.name='教10东 · 暖红砖东向走纹'
    axis,=[n for n in brick.node_tree.nodes if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='DOT_PRODUCT'];axis.inputs[1].default_value=f.u
    m={'brick':brick,'cream':bpy.data.materials['教10 · 旧米白油漆边'],'dark':bpy.data.materials['教10 · 勒脚石缝或窗槽'],'glass':bpy.data.materials['教10 · 淡灰绿外围玻璃'],'frame':bpy.data.materials['教10 · 深灰铝金属']}
    inv=r.matrix_world.inverted()
    def box(label,k,s0,s1,d0,d1,z0,z1):
        assert s1>s0 and d1>d0 and z1>z0
        verts=[inv@f.p(s,d,z) for z in(z0,z1)for s,d in((s0,d0),(s1,d0),(s1,d1),(s0,d1))]
        name='B033东上部 · '+label;mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],CUBE);mesh.materials.append(m[k]);mesh.update()
        o=bpy.data.objects.new(name,mesh);col.objects.link(o);o.parent=r;o[MARK]=True;o['实景材质']=k
    L=f.length;lo,hi=.012,L-.012
    box('中层下砖带','brick',lo,hi,.018,.172,LOW,ROW[0][0])
    box('中上层横砖带','brick',lo,hi,.018,.172,ROW[0][1],ROW[1][0])
    box('顶窗上砖带','brick',lo,hi,.018,.172,ROW[1][1],14.36)
    for i,(p,q) in enumerate(ROW):
        cur=lo
        for j,s in enumerate(AXES):
            w=1.93 if j not in(1,3) else 1.82
            a,b=s-w/2,s+w/2
            box(f'层{i+1}窗间砖{j+1}','brick',cur,a,.018,.172,p,q);cur=b
            # Actual opening in new stone layer with recessed glazing, not texture.
            tag=f'层{i+1}轴{j+1} · '
            box(tag+'暗衬','dark',a,b,.018,.067,p,q)
            box(tag+'玻璃','glass',a+.04,b-.04,.09,.117,p+.055,q-.048)
            for k,x in enumerate((a+.04,s,b-.04)):box(tag+f'竖梃{k+1}','cream',x-.026,x+.026,.118,.193,p+.018,q-.018)
            for k,z in enumerate((p+.032,q-.46,q-.032)):box(tag+f'横梃{k+1}','cream',a,b,.118,.193,z-.028,z+.028)
            box(tag+'浅窗台','cream',a-.035,b+.035,.077,.245,p-.067,p)
        box(f'层{i+1}末端砖','brick',cur,hi,.018,.172,p,q)
    # The white edge bands are seen consistently across the three station views.
    for j,z in enumerate((LOW,11.67)):
        box(f'跨墙米白横带{j+1}','cream',lo,hi,.136,.263,z-.155,z+.025)
    box('屋檐米白连续肩带','cream',lo,hi,.045,.225,14.36,TOP-.07)
    box('屋顶浅灰边缘','dark',lo,hi,.126,.287,TOP-.07,TOP)
    # Both corners, and visible slender strip between groups. Restrict clear visual evidence.
    for j,s in enumerate(PIERS):
        half=.265 if j in (0,3) else .105
        box(f'浅米竖肋{j+1}','cream',max(lo,s-half),min(hi,s+half),.174,.265,LOW+.025,14.36)
    return check_teach10_east_upper_2027(scene)
def check_teach10_east_upper_2027(scene):
    bpy.context.view_layer.update()
    f=EastFace(scene);r=f.root;objs=list(bpy.data.collections[COL].objects);assert len(objs)>140
    old=BVHTree.FromPolygons([r.matrix_world@v.co for v in r.data.vertices],[tuple(p.vertices)for p in r.data.polygons])
    vv=[];ff=[];owners=[];supports=0
    for o in objs:
        assert o.parent==r and o.get(MARK)
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=False)>0;bm.free()
        off=len(vv);vs=[o.matrix_world@v.co for v in o.data.vertices];vv.extend(vs)
        for p in o.data.polygons:ff.append(tuple(off+i for i in p.vertices));owners.append(o['实景材质'])
        for v in vs:
            s,d,z=f.local(v);assert -.003<s<f.length+.003 and .015<d<.30 and LOW-.16<z<TOP+.004,(o.name,s,d,z)
            q,*_=old.ray_cast(f.p(s,.8,z),-f.n);assert q is not None and abs(f.local(q)[1])<.006
            supports+=1
    bvh=BVHTree.FromPolygons(vv,ff);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
    def hit(s,z,kind):
        q,_,i,_=bvh.ray_cast(f.p(s,.8,z),-f.n);assert q is not None and owners[i]==kind,(s,z,kind,owners[i]if i is not None else None)
        ok,q,_,_,o,_=scene.ray_cast(deps,f.p(s,.8,z),-f.n,distance=.8)
        assert ok and o.get(MARK) and o['实景材质']==kind,(s,z,kind,o.name if o else None)
    n=0
    for p,q in ROW:
        for s in AXES:
            for x in (s-.43,s+.43):
                for z in (p+.37,q-.21):hit(x,z,'glass');n+=1
    for s in (1.0,5.4,14.5,19.0,23.6,33.1):
        for p,q in ROW:hit(s,(p+q)/2,'brick');n+=1
    assert all(bvh.ray_cast(f.p(s,.8,6.6),-f.n)[0]is None for s in AXES)
    return dict(editable_meshes=len(objs),windows=len(AXES)*len(ROW),support_probes=supports,facade_probes=n,unmodified_lower_probes=len(AXES))
