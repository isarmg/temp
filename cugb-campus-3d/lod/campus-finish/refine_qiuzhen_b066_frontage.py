"""Photographed B066 doorway frontage: sidewalk, doorstep wedge, and raised curb."""
import math
import random
import bpy
from mathutils import Vector

import refine_qiuzhen_west_mouth as road

COL = "求真西口 · B066后勤门前的人行空间"
FILL = "B066后勤门 · 连到墙脚的步道基层"
SKIN = "B066后勤门 · 墙脚灰砖"
RAMP = "B066后勤门 · 门槛小斜块"
TREAD = "B066北门 · 单级踏面"
DOOR = "B066北门 · 门框与灰金属扇"
NEW = {FILL, SKIN, RAMP}
CHANGED = {road.SOUTH, road.CURB_S}
A, B = 142.34, 150.65
GLAZING_END = 143.984
DIP = (144.80, 147.88)
PHOTO = "校方全景 077/6664841 f、l；独立 078/6664840 r 复核西口。"


def limit_from_step(s):
    v = road.world(s.objects[TREAD])
    v = [q for q in v if .2379 < q.y-road.wall_y(q.x) < .2402 and abs(q.z-.088)<.003]
    assert len(v) == 2, len(v)
    u = sorted(v,key=lambda q:q.x)
    assert 145.48<u[0].x<145.53 and 147.01<u[-1].x<147.065
    x0, x1 = u[0].x,u[-1].x
    ys = tuple(q.y-road.wall_y(q.x) for q in u)
    return x0,x1,sum(ys)/2, sum(q.z for q in u)/2


def controls(step):
    left, right = step[:2]
    return (GLAZING_END-.012, GLAZING_END+.012,
            left-.003, left+.003, right-.003, right+.003)


def backing_edge(step,x):
    x0,x1,d,_=step
    src=road.mix(.19006,.19303,road.step((x-GLAZING_END+.012)/.024))
    f=road.step((x-x0+.003)/.006)*road.step((x1+.003-x)/.006)
    return road.wall_y(x)+road.mix(src,d,f)-.0014


def foot_profile(old,z,x):
    edge,outer=road.shoulder(-1,x,old)
    h=road.h(x,z)
    lip=.058  # Confirmed frontage is on the full-height part of SOUTH.
    return outer,h+lip*.71,edge-.180,h+lip


def grade(old,z,step,x,y):
    far,zz,near,h=foot_profile(old,z,x)
    if y <= far:
        bb=backing_edge(step,x)
        return road.mix(.049,zz,(y-bb)/(far-bb))
    return road.mix(zz,h,(y-far)/(near-far))


def mat(label,rgb):
    k=bpy.data.materials.get(label)
    if k is None:
        k=bpy.data.materials.new(label); k.diffuse_color=(*rgb,1.);k.use_nodes=True
        b=k.node_tree.nodes.get("Principled BSDF")
        b.inputs['Base Color'].default_value=(*rgb,1.)
        b.inputs['Roughness'].default_value=.87
    return k


def clip(poly,distance):
    if not poly:return []
    out=[];u=poly[-1];a=distance(*u)
    for v in poly:
        b=distance(*v)
        if (a>=0.) != (b>=0.):
            t=a/(a-b);out.append(tuple(road.mix(k,m,t)for k,m in zip(u,v)))
        if b>=0.:out.append(v)
        u,a=v,b
    return out


def paver_geometry(old,z,step,existing=False):
    # Running bond in the real sidewalk, no tiles in the paved throat.
    dx=.214;dy=.109;gap=.0074
    verts=[];faces=[];slots=[]
    cuts=sorted((A,*controls(step),B)) if not existing else (A,B)
    rng=random.Random(6664841)
    for row in range(1,36):
        ya=row*dy+gap/2
        yb=ya+dy-gap
        for col in range(-1,math.ceil((B-A)/dx)+2):
            xa=A+(col+.5*(row%2))*dx+gap/2;xb=xa+dx-gap
            if xb<=A or xa>=B:continue
            polygon=((xa,road.wall_y(xa)+ya),(xb,road.wall_y(xb)+ya),
                     (xb,road.wall_y(xb)+yb),(xa,road.wall_y(xa)+yb))
            idx=rng.choices(range(4),(.54,.24,.15,.07))[0]
            for xa0,xb0 in zip(cuts,cuts[1:]):
                if xb<=xa0 or xa>=xb0:continue
                def bounds(x):
                    far,_,near,_=foot_profile(old,z,x)
                    if existing:return far+.003,near-.009
                    a=backing_edge(step,xa0);b=backing_edge(step,xb0)
                    return road.mix(a,b,(x-xa0)/(xb0-xa0))+.002,far-.003
                pkt=polygon
                for d in (lambda x,y:x-xa0-.00008,lambda x,y:xb0-x-.00008,
                          lambda x,y:y-bounds(x)[0],lambda x,y:bounds(x)[1]-y):
                    pkt=clip(pkt,d)
                if len(pkt)<3:continue
                u,v=pkt[0]
                vol=abs(sum((x-u)*(e-v)-(d-u)*(y-v)for (x,y),(d,e)in zip(pkt,pkt[1:]+pkt[:1])))
                if vol<.000045:continue
                n=len(verts)
                verts.extend((x,y,grade(old,z,step,x,y)+.00105)for x,y in pkt)
                faces.append(tuple(range(n,n+len(pkt))));slots.append(idx)
    assert len(faces)> (745 if existing else 210),(existing,len(faces))
    return verts,faces,slots


def append_in_scope(o,geometry,mats):
    va,fa,slots=geometry
    assert o.type=="MESH" and o.data.users==1
    src=o.data;inv=o.matrix_world.inverted()
    v=[tuple(q.co)for q in src.vertices]
    f=[tuple(q.vertices)for q in src.polygons]
    old_materials=tuple(src.materials)
    old_indices=tuple(q.material_index for q in src.polygons)
    old_smooth=tuple(q.use_smooth for q in src.polygons)
    # Preserve every underlying face, only adding the photographed brick skin.
    nn=len(v);fc=len(f);m=bpy.data.meshes.new(o.name+" · 门前砖面")
    m.from_pydata((*v,*(tuple(inv@Vector(q))for q in va)),[],
                  (*f,*(tuple(nn+i for i in q)for q in fa)))
    if m.validate(verbose=False):raise ValueError("Invalid walkway paver skin")
    for a in (*old_materials,*mats):m.materials.append(a)
    for j,q in enumerate(m.polygons):
        q.material_index=old_indices[j]if j<fc else len(old_materials)+slots[j-fc]
        if j<fc:q.use_smooth=old_smooth[j]
    m.update()
    o.data=m
    o["B066原步道面"]=fc
    o["B066原步道点"]=nn
    bpy.data.meshes.remove(src)


def mend_curb(s,old,z):
    o=s.objects[road.CURB_S]
    vv=road.world(o)
    assert len(vv)%3==0 and o.data.users==1
    inv=o.matrix_world.inverted()
    changed=0
    for i in range(0,len(vv),3):
        x=vv[i].x
        if not(DIP[0]<x<DIP[1]):continue
        ae=road.bounds(x,old)[0];h=road.h(x,z)
        u=road.step((x-137.15)/.85)*road.step((153.42-x)/.95)
        dip=road.step((x-DIP[0])/.53)*road.step((DIP[1]-x)/.49)
        was=h+.074*u*(1.-dip);top=h+.074*u
        for j,(y,t,g) in enumerate(((ae-.176,was-.007,top-.007),(ae-.025,was,top),
                                   (ae+.012,h-.003,h-.003))):
            v=vv[i+j]
            assert abs(v.y-y)<.00008 and abs(v.z-t)<.00008,(x,j,v,y,t)
            if j<2:
                o.data.vertices[i+j].co=inv@Vector((v.x,v.y,g))
                changed+=1
    assert 36<=changed<=42,changed
    o.data.update()
    return changed


def ramp_spec(s,step):
    q=road.world(s.objects[DOOR]);x0=min(v.x for v in q)+.059;x1=max(v.x for v in q)-.059
    assert 1.14<x1-x0<1.22
    return x0,x1,step[2]-.018,step[2]+.358


def apply_qiuzhen_b066_frontage(s):
    assert s.collection.children.get(road.COL) and not s.collection.children.get(COL)
    old,z=road.old_profile(s);step=limit_from_step(s)
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    c["现场依据"]=PHOTO
    c["范围"]="原西口南侧门前 x142.34–150.65；补人行面、门槛斜块和真实临路缘石高程。"
    brick=[mat(f"B066门前灰砖 · 色{i+1}",rgb)for i,rgb in enumerate(
        ((.306,.325,.306),(.331,.348,.327),(.354,.367,.339),(.292,.306,.292)))]
    grout=mat("B066门前灰砖 · 砖缝",(.248,.261,.248))
    def section(x):
        y,zz,*_=foot_profile(old,z,x)
        return ((backing_edge(step,x),.049),(y+.021,zz-.00034))
    o=road.strip(c,FILL,road.stations(A,B,.132,controls(step)),section,grout,True)
    o["来源"]=PHOTO
    v,f,j=paver_geometry(old,z,step)
    o=road.mesh(c,SKIN,v,f,brick,j);o["来源"]=PHOTO
    append_in_scope(s.objects[road.SOUTH],paver_geometry(old,z,step,existing=True),brick)
    o=s.objects[road.SOUTH];o["补作依据"]=PHOTO
    changed=mend_curb(s,old,z)
    x0,x1,db,dt=ramp_spec(s,step)
    quad=[(x0,db),(x1,db),(x1,dt),(x0,dt)]
    top=[(x,road.wall_y(x)+d,step[3]+.0004 if i<2 else
          grade(old,z,step,x,road.wall_y(x)+d)+.0024)for i,(x,d)in enumerate(quad)]
    base=[(x,y,min(.052,grade(old,z,step,x,y)-.006))for x,y,_ in top]
    f=((0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3))
    o=road.mesh(c,RAMP,top+base,f,(mat("B066门槛 · 炭灰防滑斜块",(.104,.112,.119)),))
    o["来源"]=PHOTO
    c["恢复的缘石顶点数"]=changed
    bpy.context.view_layer.update()
    return c
