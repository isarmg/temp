"""2026 east short wall of B064: add two directly visible lower windows.
Replace only existing east brick cladding box by reversible mask and panels;
root, west/south/north walls, grass and trees unchanged. No structural penetration."""
import bpy,bmesh
from mathutils import Vector
from build_east_gate import Batches
from refine_teaching_1 import Front
from refine_b064_corner import GROUP,EAST
COL="B064 · 东短墙两处实见首层浅凹窗"
P="B064东低窗实景 · "
MASK=P+"仅替代原东侧连续覆板"
OLD="转角 · 暖红面砖"
AXES=(9.3,12.9)
LOW,HIGH=1.51,2.99
WIDTH=1.46
SOURCE="校方2026-09-04后勤综述原照314449：放大东短墙可直接辨第二、第三组首层双格银白框窗；第四窗片被密枝遮挡，不推尺寸或存在。2023全景083/r仅核对方位，不覆盖改造后外观。"
def frame(s,data):
    b=next(x for x in data["buildings"] if x["archive_code"]=="B064")
    assert b["key"]=="w980542745" and tuple(map(tuple,(b["polygon"][0][1],b["polygon"][0][0])))==EAST
    f=Front(*EAST);o=s.objects[OLD];assert len(o.data.vertices)==16 and o in bpy.data.collections[GROUP].objects.values()
    vs=[];idx=[]
    for i in range(0,16,8):
        vv=[o.matrix_world@o.data.vertices[j].co-f.a for j in range(i,i+8)]
        q=[(x.dot(f.v),x.dot(f.n),x.z)for x in vv]
        if abs(sum(x[1]for x in q)/8)<.16:vs=q;idx=list(range(i,i+8))
    assert len(vs)==8
    box=tuple((min(q[k]for q in vs),max(q[k]for q in vs))for k in range(3))
    assert all(abs(x-y)<.003 for (a,b),(c,d) in zip(box,((-.105,f.w),(0,.116),(.005,9.735)))for x,y in ((a,c),(b,d))),box
    return f,o,box,idx
def box(g,f,name,m,a,b,d0,d1,z0,z1):
    f.box(g,P+name,m,(a+b)/2,(d0+d1)/2,(z0+z1)/2,b-a,d1-d0,z1-z0)
def probe(s,f,u,z,name,d=None):
    dg=bpy.context.evaluated_depsgraph_get();ok,q,_,_,o,_=s.ray_cast(dg,f.p(u,.75,z),-f.n,distance=1.3)
    assert ok and o.name.startswith(name),(u,z,name,o.name if ok else None)
    if d is not None:assert abs((q-f.a).dot(f.n)-d)<.012,(u,z,q,d)
def apply(s,data):
    assert COL not in bpy.data.collections;f,old,bounds,idx=frame(s,data)
    for u in AXES:
        for z in(1.9,2.5):probe(s,f,u,z,OLD,.116)
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE
    g=old.vertex_groups.new(name=MASK);g.add(idx,1.,"REPLACE")
    m=old.modifiers.new(MASK,"MASK");m.vertex_group=g.name;m.invert_vertex_group=True
    batch=Batches(c);brick=old.data.materials[0]
    def existing(prefix):
        return next(o.data.materials[0] for o in bpy.data.collections[GROUP].objects if o.name.startswith(prefix))
    opening=existing("新窗 · 阴影口");glass=existing("新窗 · 灰蓝玻璃");silver=existing("新窗 · 银白竖框");sill=existing("新窗 · 石台")
    (a,b),(d0,d1),(lo,hi)=bounds
    for z0,z1 in((lo,LOW),(HIGH,hi)):box(batch,f,"东面保留砖覆板",brick,a,b,d0,d1,z0,z1)
    left=a
    for u in AXES:
        x,y=u-WIDTH/2,u+WIDTH/2
        box(batch,f,"东面保留砖覆板",brick,left,x,d0,d1,LOW,HIGH)
        box(batch,f,"窗口暗背",opening,x,y,.004,.015,LOW,HIGH)
        for t in(x,y):box(batch,f,"凹口侧壁",brick,t-.026,t+.026,.014,.116,LOW,HIGH)
        for z in(LOW,HIGH):box(batch,f,"凹口侧壁",brick,x,y,.014,.116,z-.025,z+.025)
        for l,r in((x+.065,u-.028),(u+.028,y-.065)):
            box(batch,f,"内退灰蓝玻璃",glass,l,r,.025,.057,LOW+.055,HIGH-.055)
        for t in(x+.035,u,y-.035):box(batch,f,"浅银窗竖框",silver,t-.028,t+.028,.032,.106,LOW+.025,HIGH-.025)
        for z in(LOW+.040,HIGH-.040):box(batch,f,"浅银窗横框",silver,x+.025,y-.025,.032,.106,z-.024,z+.024)
        box(batch,f,"浅色窗石槛",sill,x-.045,y+.045,.018,.166,LOW-.002,LOW+.028)
        left=y
    box(batch,f,"东面保留砖覆板",brick,left,b,d0,d1,LOW,HIGH)
    for o in batch.flush():o["依据"]=SOURCE
    bpy.context.view_layer.update();return check(s,data)
def check(s,data):
    f,old,bounds,idx=frame(s,data);c=bpy.data.collections[COL];dg=bpy.context.evaluated_depsgraph_get()
    assert old.modifiers[MASK].type=="MASK" and len(old.evaluated_get(dg).data.vertices)==8
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>0,o.name;bm.free()
    rays=0
    for u in AXES:
        for du in(-.53,-.31,.31,.53):
            for z in(LOW+.23,LOW+.61,HIGH-.20):
                probe(s,f,u+du,z,P+"内退灰蓝玻璃",.057);rays+=1
        for z in(LOW+.27,HIGH-.19):
            probe(s,f,u,z,P+"浅银窗竖框",.106);rays+=1
        probe(s,f,u,LOW+.008,P+"浅色窗石槛",.166);rays+=1
    # The same actual first-floor first window and previous upper rows are still visible.
    probe(s,f,6.2-.23,2.15,"新窗 · 灰蓝玻璃",.128)
    for u in(6.2,9.3,12.9,17.0):
        for z in(5.40,8.57):probe(s,f,u-.23,z,"新窗 · 灰蓝玻璃",.128);rays+=1
    for u in(4.6,7.75,11.05,14.55,17.0,21.0):
        probe(s,f,u,2.26,P+"东面保留砖覆板",.116);rays+=1
    return {"actual_new_lower_windows":2,"editable_closed_meshes":len(c.objects),"new_and_retained_face_rays":rays+1,"masked_old_east_skin_vertices":8,"new_reveal_depth_m":.059,"occluded_fourth_window_not_inferred":True}
