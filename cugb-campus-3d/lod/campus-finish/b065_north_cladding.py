"""B065 north cladding, dark vertical channel and lower downturned glazing.
Only the photographed exterior skin; no claim of structural opening or interior."""
import bpy,bmesh,math
from mathutils import Vector
from build_east_gate import Batches
from b065_south_ribbon import bx,p,vol,mat
from refine_history_museum_north import START,END,SILL,HEAD
COL="B065 · 北面实见竖槽及分层石板"
P="B065北墙实景 · "
PANEL=P+"浅暖灰板"
BACK=P+"板内暗缝"
BAND=P+"深灰分层条"
SLOT=P+"长竖暗槽"
LINER=P+"暗槽石边"
GLASS=P+"下落窄条玻璃"
FRAME=P+"下落窄条框"
TOP=11.33
BANDS=((HEAD+.052,HEAD+.150),(7.03,7.13))
SOURCE="校方081/r与082/l两独立机位共同确认北面两条分层线、长暗竖槽和近西端向下窄玻璃条。保留原横窗，不推室内、徽章图样及不可测结构深度。"
def face(data):
    lot=next(r for r in data["buildings"] if r.get("archive_code")=="B065")
    a,b=(Vector((*lot["polygon"][0][i],0))for i in(0,3))
    t=(b-a).normalized();n=Vector((t.y,-t.x,0));assert n.y>.99
    return a,t,n,(b-a).length
def ranges(f):
    L=f[3];a=START*L;b=END*L
    return a,b,(a-.72,a-.012),(b+.038,b+.70)
def probe(s,f,u,z,name,d,tol=.014):
    dg=bpy.context.evaluated_depsgraph_get();ok,q,_,_,o,_=s.ray_cast(dg,p(f,u,.60,z),-f[2],distance=1.1)
    assert ok and o.name.startswith(name),(u,z,name,o.name if ok else None)
    assert abs((q-p(f,u,d,z)).dot(f[2]))<tol,(u,z,d,q)
    return q
def apply(s,data):
    assert COL not in bpy.data.collections;f=face(data);L=f[3];a,b,slit,down=ranges(f)
    root=next(o for o in s.objects if o.get("档案编号")=="B065")
    assert root.get("地图ID")=="w980542746" and root.get("北面横窗依据")
    for u,z in ((slit[0]+.3,5.),(slit[0]+.3,8.),(down[1]+1.,1.4)):
        probe(s,f,u,z,root.name,0.)
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SOURCE
    c["界限"]="只新外部石材和暗槽深浅；原北横窗未移动；北面条高为照片估配，邻面既有高度差尚待测绘核对。"
    g=Batches(c)
    stone=[mat("浅暖灰板 "+v)for v in("A","B","C")];dark=mat("压黑胶缝");band=mat("通长深灰金属带");recess=mat("暗竖槽与下口");glass=mat("烟色反射玻璃");frame=mat("墨黑铝框")
    start,end=.070,L-.070
    def tile(a0,b0,lo,hi,seed):
        if b0-a0<.02 or hi-lo<.02:return
        bx(g,f,BACK,dark,a0,b0,.006,.041,lo,hi)
        n=max(1,round((b0-a0)/.80))
        for j in range(n):
            x=a0+(b0-a0)*j/n;y=a0+(b0-a0)*(j+1)/n
            bx(g,f,PANEL,stone[(j+seed)%3],x+.008,y-.008,.038,.130,lo+.008,hi-.008)
    # Keep the archived north window and its under-panel bounds exactly free:
    # first band extends its two sides only, and the glass itself never gets covered.
    levels=(.055,.66,SILL-.026,SILL,HEAD+.040,BANDS[0][0],BANDS[0][1],3.67,4.70,5.75,6.8,BANDS[1][0],BANDS[1][1],8.17,9.21,10.25,TOP)
    for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
        mid=(lo+hi)*.5
        if hi<=SILL:
            regs=((start,a-.036),(down[1]+.028,end))
        elif lo>=HEAD+.04:
            regs=((start,slit[0]-.027),(slit[1]+.027,end))
        else:
            regs=((start,slit[0]-.027),(down[1]+.028,end))
        isband=any(abs(lo-x)<1e-5 and abs(hi-y)<1e-5 for x,y in BANDS)
        for x,y in regs:
            if isband:bx(g,f,BAND,band,x,y,.006,.129,lo,hi)
            else:tile(x,y,lo,hi,i)
    # Modelling a shallow channel in the exterior cladding, not removing
    # structure. It terminates directly at the prior horizontal window.
    x,y=slit
    bx(g,f,SLOT,recess,x,y,.010,.021,SILL,TOP-.012)
    for k in (x,y):bx(g,f,LINER,stone[1],k-.025,k+.025,.015,.128,SILL,TOP-.018)
    bx(g,f,LINER,stone[1],x,y,.016,.128,SILL-.034,SILL+.008)
    # Its western mate continues the existing horizontal glazing downward.
    x,y=down
    bx(g,f,SLOT,recess,x,y,.008,.024,.14,HEAD+.015)
    for k in (x,y):bx(g,f,FRAME,frame,k-.025,k+.025,.027,.107,.14,HEAD+.015)
    for i in range(5):
        lo=.14+(HEAD-.14)*i/5;hi=.14+(HEAD-.14)*(i+1)/5
        bx(g,f,GLASS,glass,x+.035,y-.035,.026,.069,lo+.032,hi-.032)
        bx(g,f,FRAME,frame,x,y,.022,.107,lo-.020,lo+.020)
    bx(g,f,FRAME,frame,x,y,.022,.107,HEAD-.020,HEAD+.020)
    # Join the older ribbon to the new inset without covering its mesh.
    bx(g,f,FRAME,frame,b+.020,x-.016,.027,.105,SILL,HEAD+.01)
    for o in g.flush():o["依据"]=SOURCE
    bpy.context.view_layer.update();return check(s,data)
def check(s,data):
    f=face(data);L=f[3];a,b,slit,down=ranges(f);c=bpy.data.collections[COL]
    assert all(vol(o)>0 for o in c.objects)
    # All new skin remains inside the original north side's 0.20m clear verge.
    for o in c.objects:
        for v in o.data.vertices:
            q=o.matrix_world@v.co-f[0];assert -.001<q.dot(f[2])<.140 and .035<q.dot(f[1])<L-.035
    n=0;panels=0;bands=0
    for u in(slit[0]+.13,sum(slit)/2,slit[1]-.13):
        for z in(2.0,3.40,4.6,5.6,6.6,7.7,8.7,9.7,10.8):
            probe(s,f,u,z,SLOT,.021);n+=1
    for u in(down[0]+.15,sum(down)/2,down[1]-.15):
        for i in range(5):
            z=.14+(HEAD-.14)*(i+.50)/5
            probe(s,f,u,z,GLASS,.069);n+=1
        for i in range(1,5):
            z=.14+(HEAD-.14)*i/5
            probe(s,f,u,z,FRAME,.107);n+=1
    for x,y in((.8,slit[0]-.3),(slit[1]+.35,L-.6)):
        for i in range(10):
            u=x+(y-x)*(i+.40)/10
            for z in(3.2,4.2,5.18,6.15,7.7,8.7,9.6,10.73):
                # Joints are real empty reveal over dark backing.
                dg=bpy.context.evaluated_depsgraph_get();ok,q,_,_,o,_=s.ray_cast(dg,p(f,u,.6,z),-f[2],distance=1.1)
                assert ok and o.name.startswith((PANEL,BACK)),(u,z,o.name if ok else None)
                assert .039<(q-f[0]).dot(f[2])<.14
                panels+=1
            for lo,hi in BANDS:probe(s,f,u,(lo+hi)/2,BAND,.129);bands+=1
    return {"new_closed_meshes":len(c.objects),"long_dark_cladding_channel":1,"lower_glazed_turn":1,"slot_and_frame_rays":n,"stone_skin_rays":panels,"continuous_band_rays":bands,"original_ribbon_retained":True,"nominal_width_m":round(L,4)}
