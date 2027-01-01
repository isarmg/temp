"""B026 north outer return, not the existing inner courtyard; 081/b and 082/r."""
import bpy,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_dorm15_east_visible import root_for,observed_old_quads,check as old_east
from refine_dorm15_east_more081 import check as old_east_more
from refine_dorm15_north_court import check as old_court
GROUP="B026 · 学15东北外返081 · 门与窄窗"
TAG="学15东北外返081"
P1="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820800/imgs/mobile_b.jpg"
P2="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820801/imgs/mobile_r.jpg"
A=Vector((108.981,193.540,0));B=Vector((94.225,193.072,0));U=(B-A).normalized();Z=Vector((0,0,1));N=U.cross(Z);L=(B-A).length
AXIS=L*5/8
DOOR=(AXIS-.72,AXIS+.72)
WINDOW=(AXIS-.27,AXIS+.27)
WRAP=(.075,.80);ROWS=(4.75,10.67,13.63);PIPE=2.20;PIPE_BOTTOM=.053
FACES={124,125,126,127,132,133}
MATS=("学15 · 蓝灰封窗","学15 · 稍浅封窗","学15 · 淡灰铝窗框","学15 · 暗灰门窗退缝")
def pt(s,d,z):return A+U*s+N*d+Z*z
def bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons],all_triangles=False)
class Batch:
    def __init__(self):self.v=[];self.f=[]
    def box(self,a,b,c,d,e,f):
        k=len(self.v);self.v.extend(pt(s,y,z)for z in(e,f)for s,y in((a,c),(b,c),(b,d),(a,d)))
        self.f.extend(tuple(k+i for i in q)for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def pipe(self,s,d,r,z0,z1):
        k=len(self.v);n=16
        self.v.extend(pt(s+r*math.cos(i*math.tau/n),d+r*math.sin(i*math.tau/n),z)for z in(z0,z1)for i in range(n))
        self.f.extend(tuple(k+i for i in q)for q in [tuple(range(n-1,-1,-1)),tuple(range(n,2*n)),*((i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n))])
    def install(self,c,label,m,root,i):
        n=f"学15北外返081 · {label}";me=bpy.data.meshes.new(n);me.from_pydata(self.v,[],self.f);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
        o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m);o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted()
        o[TAG]=True;o["部件"]=i;o["依据"]=P1+" ; "+P2
        return o
def parts():
    skin=Batch();glass=Batch();trans=Batch();frame=Batch();door=Batch();pipe=Batch()
    # Hide only the photo-proven blank corner band and incorrect broad old
    # template on the lower door/window axis. Original template not edited.
    skin.box(.84,2.86,.043,.052,1.10,14.32)
    skin.box(AXIS-1.04,AXIS+1.04,.043,.052,1.10,6.72)
    a,b=DOOR
    door.box(a,b,.057,.10,.04,2.35)
    # Dark narrow exterior door reveals, not an actual internal passage.
    for s in (a,b):door.box(s-.025,s+.025,.103,.142,.04,2.37)
    door.box(a,b,.103,.142,2.32,2.37)
    door.box(a+.04,b-.04,.103,.128,.55,.585)
    a,b=WINDOW
    glass.box(a+.026,b-.026,.057,.115,4.11,5.37)
    for s in (a,b):frame.box(s-.024,s+.024,.117,.165,4.08,5.40)
    for z in (4.10,4.97,5.38):frame.box(a,b,.117,.165,z-.025,z+.025)
    a,b=WRAP
    for z in ROWS:
        glass.box(a+.032,b-.032,.057,.115,z-.58,z+.37)
        trans.box(a+.032,b-.032,.058,.117,z+.423,z+.83)
        for s in (a,b):frame.box(s-.027,s+.027,.117,.176,z-.62,z+.86)
        for h in (z-.62,z+.397,z+.86):frame.box(a,b,.117,.176,h-.026,h+.026)
    # Exposed external downpipe only. No assumed plumbing behind the wall.
    pipe.pipe(PIPE,.125,.045,PIPE_BOTTOM,14.72)
    for z in (.55,3.30,6.25,9.22,12.18,14.30):
        pipe.box(PIPE-.030,PIPE+.030,.051,.127,z-.018,z+.018)
        pipe.pipe(PIPE,.125,.052,z-.022,z+.022)
    return skin,glass,trans,frame,door,pipe
def old_faces(scene):
    root=root_for(scene);old,_=observed_old_quads(root,scene)
    coords=[old.matrix_world@v.co for v in old.data.vertices];p=[]
    for f in old.data.polygons:
        q=sum((coords[i]for i in f.vertices),Vector())/len(f.vertices)
        s,d=(q-A).dot(U),(q-A).dot(N)
        if abs(d-.042)<.006 and ((.8<s<2.9)or(AXIS-1.04<s<AXIS+1.04 and q.z<6.7)):
            p.append(f.index)
    assert set(p)==FACES,(p,FACES)
    return old
def apply(scene):
    root=root_for(scene);old_faces(scene);old_east(scene);old_east_more(scene);old_court(scene)
    assert not bpy.data.collections.get(GROUP)
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c);c["来源"]=P1+" ; "+P2
    c["限制"]="外侧北返仅近角红实墙、可辨三条短玻璃返回、低暗门及上方窄窗、外露管。非内庭、非入楼，未见高轴窗不填。尺寸估配。"
    m=(root.data.materials[0],*(bpy.data.materials[n]for n in MATS),bpy.data.materials[MATS[2]])
    for i,(p,label,material)in enumerate(zip(parts(),("原色实墙薄面","窄窗及角返主玻璃","角返上亮窗","浅白窗框","低位暗门表面","角部明装落水管"),m)):
        p.install(c,label,material,root,i)
    bpy.context.view_layer.update();return check(scene)
def check(scene):
    root=root_for(scene);old=old_faces(scene);c=scene.collection.children[GROUP];assert len(c.objects)==6
    obs=sorted(c.objects,key=lambda o:o["部件"]);trees=[]
    for o,p in zip(obs,parts()):
        assert o.parent==root and o[TAG] and not o.hide_render and len(o.data.vertices)==len(p.v)
        assert all((o.matrix_world@v.co-q).length<.00008 for v,q in zip(o.data.vertices,p.v))
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        finally:bm.free()
        trees.append(bvh(o))
    skin,g,t,f,door,pipe=trees;rt=bvh(root)
    def dep(tree,s,z):
        q=tree.ray_cast(pt(s,.9,z),-N,1.2)[0];return None if q is None else (q-A).dot(N)
    rays=masked=clear=neighbor=road_probes=0
    road=scene.objects.get("residential · w544569991")
    if road is not None:
        gr=bvh(road)
        for s in (PIPE-.026,PIPE,PIPE+.026):
            for d in (.105,.125,.145):
                hit=gr.ray_cast(pt(s,d,.25),-Z,.5)[0]
                end=pipe.ray_cast(pt(s,d,.02),Z,.25)[0]
                assert hit is not None and end is not None and abs(hit.z-.05196)<.0002 and abs(end.z-PIPE_BOTTOM)<.0001 and .0008<end.z-hit.z<.0013,(s,d,hit,end)
                road_probes+=1
    for j in FACES:
        vs=[old.matrix_world@old.data.vertices[i].co for i in old.data.polygons[j].vertices];centre=sum(vs,Vector())/len(vs)
        for q in [centre]+[centre*.18+v*.82 for v in vs]:
            s=(q-A).dot(U);assert abs(dep(skin,s,q.z)-.052)<.003 and (q-A).dot(N)<.043;masked+=1
    for z in ROWS:
        s=sum(WRAP)/2
        assert abs(dep(g,s,z)-.115)<.003 and abs(dep(t,s,z+.62)-.117)<.003 and abs(dep(rt,s,z))<.003
        rays+=3
        for s in WRAP:assert abs(dep(f,s,z)-.176)<.003;rays+=1
    for z in (.3,1.25,2.20):
        assert abs(dep(door,AXIS,z)-.10)<.003 and abs(dep(rt,AXIS,z))<.003;rays+=2
    assert abs(dep(g,AXIS,4.5)-.115)<.003 and abs(dep(rt,AXIS,4.5))<.003;rays+=2
    for z in (.12,1.0,4.6,8.2,12.8,14.50):
        assert abs(dep(pipe,PIPE,z)-.170)<.003;rays+=1
    # Leave the unknown farther axes and remaining high door axis truly clear,
    # and preserve the inner courtyard and newly built east wall.
    for s in (4.1,5.54,7.1,11.7,12.91,14.2):
        for z in (2.0,5.8,9.6,13.4):
            assert all(dep(t,s,z)is None for t in trees);clear+=1
    for z in (8.9,9.6,12.9,13.4):assert all(dep(t,AXIS,z)is None for t in trees);clear+=1
    # Genuine neighboring meshes, excluding only intentionally covered generic
    # template and the nonphysical satellite reference if it is ever sampled.
    for o,t in zip(obs,trees):
        bounds=[o.matrix_world@Vector(p)for p in o.bound_box];lo=[min(v[k]for v in bounds)for k in range(3)];hi=[max(v[k]for v in bounds)for k in range(3)]
        for n in scene.objects:
            if n.type!="MESH" or n.get(TAG) or n==old or n.hide_render:continue
            v=[n.matrix_world@Vector(p)for p in n.bound_box]
            if any(max(p[k]for p in v)<lo[k]-.0005 or min(p[k]for p in v)>hi[k]+.0005 for k in range(3)):continue
            if n.name=="S2B_50TMK_20260923_0_L2A":
                from refine_dorm9_se_lower2025 import satellite_overlay
                assert satellite_overlay(n);continue
            q=t.overlap(bvh(n));assert not q,(o.name,n.name,len(q));neighbor+=1
    return {"new_meshes":6,"confirmed_low_door":1,"confirmed_narrow_low_window":1,"visible_corner_returns":3,"visible_downpipe":1,"old_template_faces_physically_covered":len(FACES),"actual_rays":rays,"old_template_rays":masked,"unknown_axes_clear":clear,"neighbor_collision_checks":neighbor,"existing_road_pipe_clearance_rays":road_probes,"old_east":old_east(scene)["objects"],"old_east_more":old_east_more(scene)["new_meshes"],"old_court":old_court(scene),"unknown_high_windows_not_added":True}
