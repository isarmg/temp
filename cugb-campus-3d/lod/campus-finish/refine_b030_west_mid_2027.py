"""B030 west side limited visible mid bays. No building-name attribution."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b030_low_hall import at,COL as OLD_COL,P as OLD_P,W,L,WALL,EAVE,D0,check as check_old
COL='B030 · 西长墙实见三窗与浅石柱'
MARK='B030西中实见2027'
MOD='B030西回面三窗 · 原长段砖墙可逆遮罩'
REPLACEMENT='B030西中实景 · 原长段实体开窗砖墙'
PREFIX='B030西中实景 · '
WINDOWS=((7.30,8.56),(9.72,10.98),(15.31,16.58))
PILLARS=((6.67,7.17),(8.84,9.36),(14.49,15.04),(16.77,17.26))
LOUVRE=(12.22,13.05)
Z0,Z1=.95,2.65
SRC='校方102/l西南侧可辨中段；2026-03校方照片旁证低红瓦、灰柱与同型百叶结构。照片旧图集非现场测绘。'
def mesh_batch(col,root,mark=True):
    data={}
    def box(name,mat,x0,x1,d0,d1,z0,z1):
        assert x1>x0 and d1>d0 and z1>z0
        v,f=data.setdefault((name,mat),([],[]));i=len(v);v.extend(at(x,d,z)for z in(z0,z1)for x,d in((x0,d0),(x1,d0),(x1,d1),(x0,d1)))
        f.extend(tuple(i+j for j in q)for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def flush():
        obs=[]
        for(name,mat),(v,f)in data.items():
            me=bpy.data.meshes.new(PREFIX+name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
            if mat:me.materials.append(mat)
            o=bpy.data.objects.new(PREFIX+name,me);col.objects.link(o);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted();o[MARK]=True;o['依据']=SRC;obs.append(o)
        return obs
    return box,flush

def apply_b030_west_mid_2027(scene):
    root,=[o for o in scene.objects if o.get('档案编号')=='B030'];assert root.get('地图ID')=='w436059504' and not bpy.data.collections.get(COL)
    old=scene.objects[OLD_P+'西回面砖体'];assert old.parent==root and len(old.data.vertices)==32 and not old.modifiers.get(MOD)
    col=bpy.data.collections.new(COL);scene.collection.children.link(col);col['证据']=SRC;col['范围']='西侧旧近角窗以北实见中段3窗、4浅石柱、1银灰条百叶；北端遮挡、其他立面、屋面及南门均保留。'
    mats={k:bpy.data.materials[OLD_P+v]for k,v in {'frame':'深灰铝合金框','glass':'深灰蓝玻璃','light':'淡灰石柱及浅门框','louvre':'横向灰银百叶','brick':'暖红砖墙'}.items()}
    # Original wall comprises four independent closed boxes which meet at
    # their boundaries; a multi-component volume Boolean is not reliable.
    # Select only the EXACT longer solid by actual native vertex coordinates.
    extent=(.25,.53,D0+4.0,L-.32,.18,WALL)
    wanted=[Vector(at(x,d,z))for z in(extent[4],extent[5])for x,d in((extent[0],extent[2]),(extent[1],extent[2]),(extent[1],extent[3]),(extent[0],extent[3]))]
    match=[i for i in range(0,len(old.data.vertices),8)if all(any((old.matrix_world@old.data.vertices[i+j].co-q).length<.00015 for j in range(8))for q in wanted)]
    assert len(match)==1,match
    vg=old.vertex_groups.new(name=MOD);vg.add(list(range(match[0],match[0]+8)),1.,'REPLACE');mod=old.modifiers.new(MOD,'MASK');mod.vertex_group=vg.name;mod.invert_vertex_group=True;mod.use_smooth=False
    box,done=mesh_batch(col,root)
    d=extent[2]
    for l,u in WINDOWS:
        box('原长段实体开窗砖墙',mats['brick'],.25,.53,d,l,.18,WALL)
        box('原长段实体开窗砖墙',mats['brick'],.25,.53,l,u,.18,Z0)
        box('原长段实体开窗砖墙',mats['brick'],.25,.53,l,u,Z1,WALL)
        d=u
    box('原长段实体开窗砖墙',mats['brick'],.25,.53,d,L-.32,.18,WALL)
    for i,(a,b)in enumerate(WINDOWS,1):
        name=f'第{i}组窗 · '
        box(name+'凹窗玻璃',mats['glass'],.276,.327,a+.07,b-.07,Z0+.075,Z1-.075)
        for x,y in ((a,a+.073),(b-.073,b),( (a+b)/2-.027,(a+b)/2+.027)):
            box(name+'实体窗框',mats['frame'],.219,.282,x,y,Z0,Z1)
        for za,zb in ((Z0,Z0+.073),(Z1-.073,Z1),(Z1-.43,Z1-.377)):
            box(name+'实体窗框',mats['frame'],.219,.282,a+.073,b-.073,za,zb)
        box(name+'浅石窗台',mats['light'],.155,.335,a-.045,b+.045,Z0-.06,Z0)
    for i,(a,b)in enumerate(PILLARS,1):
        box(f'实见浅石竖柱{i:02d}',mats['light'],.10,.265,a,b,.18,WALL)
    a,b=LOUVRE
    for i in range(22):
        z=.23+i*.158;box('实见银灰独立横百叶',mats['louvre'],.10,.223,a,b,z,z+.071)
    for p in(a+.065,b-.065):box('百叶靠墙固定小竖条',mats['louvre'],.205,.251,p-.027,p+.027,.21,3.63)
    done();bpy.context.view_layer.update();return check_b030_west_mid_2027(scene)

def check_b030_west_mid_2027(scene):
    root,=[o for o in scene.objects if o.get('档案编号')=='B030'];old=scene.objects[OLD_P+'西回面砖体'];co=bpy.data.collections[COL];obs=list(co.objects);replacement=scene.objects[REPLACEMENT]
    assert old.modifiers[MOD].type=='MASK'and old.modifiers[MOD].invert_vertex_group and old.modifiers[MOD].vertex_group==MOD
    vg=old.vertex_groups[MOD];assert sum(any(g.group==vg.index and g.weight==1. for g in p.groups)for p in old.data.vertices)==8
    assert all(o.parent==root and o.get(MARK)for o in obs)
    assert len(obs)==16
    for o in obs:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0,o.name;bm.free()
    dep=bpy.context.evaluated_depsgraph_get();ev=old.evaluated_get(dep)
    def volume(me):
        b=bmesh.new();b.from_mesh(me);v=b.calc_volume(signed=True);b.free();return v
    removed=volume(old.data)-volume(ev.data)-volume(replacement.data)
    assert abs(removed-.28*(Z1-Z0)*sum(b-a for a,b in WINDOWS))<.008,removed
    vs=[];fs=[]
    for ob in(ev,replacement):
        i=len(vs);vs.extend(ob.matrix_world@q.co for q in ob.data.vertices);fs.extend(tuple(i+j for j in f.vertices)for f in ob.data.polygons)
    bvh=BVHTree.FromPolygons(vs,fs)
    def ray(x,d,z,dist=.62):
        a=Vector(at(x,d,z));v=Vector(at(x+1,d,z))-a;return a,v.normalized(),dist
    def cast(x,d,z,word,depth_lo,depth_hi):
        a,v,_=ray(x,d,z);ok,p,n,k,o,_=scene.ray_cast(dep,a,v,distance=.60);assert ok and word in o.name,(d,z,o and o.name)
        p0=Vector(at(0,d,z));p1=Vector(at(1,d,z));u=(p-p0).dot(p1-p0)/(p1-p0).length_squared
        assert depth_lo<u<depth_hi,(d,z,u,o.name)
    openings=glass=frame=walls=pillars=0
    for i,(a,b)in enumerate(WINDOWS,1):
        for d in(a+(b-a)*.28,a+(b-a)*.72):
            for z in(1.35,1.95):
                p,v,_=ray(.20,d,z);q,*_=bvh.ray_cast(p,v,.40);assert q is None,(d,z,q);openings+=1
                cast(.04,d,z,f'第{i}组窗 · 凹窗玻璃',.274,.278);glass+=1
        cast(.04,(a+b)/2,1.55,f'第{i}组窗 · 实体窗框',.217,.222);frame+=1
        for z in(.43,3.15):
            p,v,_=ray(.19,(a+b)/2,z);q,*_=bvh.ray_cast(p,v,.30);assert q is not None;walls+=1
    for a,b in PILLARS:
        for z in(.36,1.7,3.31):cast(.02,(a+b)/2,z,'实见浅石竖柱',.098,.103);pillars+=1
    # Native mesh verifies every slat and actual gap without assuming an opening through original brick.
    lou=scene.objects[PREFIX+'实见银灰独立横百叶'];t=BVHTree.FromPolygons([lou.matrix_world@v.co for v in lou.data.vertices],[tuple(f.vertices)for f in lou.data.polygons])
    line=(LOUVRE[0]+LOUVRE[1])/2;lp=0
    for i in range(22):
        for z,hit in ((.23+i*.158+.035,True),(.23+i*.158+.10,False)):
            p,v,_=ray(.025,line,z);q,*_=t.ray_cast(p,v,.28);assert (q is not None)==hit;lp+=1
    for d in(3.9,6.48,11.55,17.75,20.,25.,30.,33.0):
        p,v,_=ray(.19,d,1.5);q,*_=bvh.ray_cast(p,v,.32);assert q is not None;walls+=1
    return {'visible_closed_meshes':len(obs),'old_masked_solids':1,'native_opening_rays':openings,'glass_rays':glass,'frame_rays':frame,'original_wall_retained':walls,'stone_pillar_rays':pillars,'louver_slat_and_gap_rays':lp,'native_removed_wall_m3':round(removed,4)}
