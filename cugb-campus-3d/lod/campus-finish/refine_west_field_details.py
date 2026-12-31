"""West football ground: two dated aerials and an identifiable school event photo.
Native editable visual geometry only. Existing oval, field orientation and marking
dimensions retained; added items do not constitute measured competition equipment.
"""
import math
import bpy
from mathutils import Vector
from refine_west_track import axes, oval, trace, RADIUS, STRAIGHT, TOP
from build_east_gate import Batches, noise_mat
from build_blender import collection

COL="西操场 · 双球门、禁区弧及场边地面"
GOAL_WIDTH=7.2
GOAL_HEIGHT=2.40
GOAL_DEPTH=1.75
SIDE_Z=.0575
ISLAND_Z=.059
LINE_Z=.072

def clip(poly,axis,limit,above):
    def inside(q):return q[axis]>=limit if above else q[axis]<=limit
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if inside(a):out.append(a)
        if inside(a)!=inside(b):
            t=(limit-a[axis])/(b[axis]-a[axis])
            out.append(tuple(a[i]+t*(b[i]-a[i]) for i in (0,1)))
    return out

def point(frame,x,y,z):
    c,u,v=frame[:3]
    return c+u*x+v*y+Vector((0,0,z))

def flat(g,key,mat,frame,ring,z):
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(ring,ring[1:]+ring[:1]))<0:ring=ring[::-1]
    g.surf(key,mat,[tuple(point(frame,*q,z)) for q in ring],[tuple(range(len(ring)))])

# Two south-end patch outlines are visually registered against field boundaries,
# not exact ground survey. The gap through the middle is intentionally retained.
ISLANDS=[
    [(-22.0,-59.0),(-17.0,-58.1),(-5.0,-57.8),(-4.2,-59.8),(-4.7,-66.3),(-6.7,-71.5),(-10.2,-70.9),(-15.4,-66.2)],
    [(6.7,-58.2),(13.0,-58.0),(25.5,-57.7),(25.0,-59.5),(20.8,-64.0),(13.9,-70.8),(10.5,-71.0),(8.1,-67.0)]
]

def apply(scene,parent,data):
    assert bpy.data.collections.get(COL) is None
    frame=axes(data)
    _,_,_,width,length=frame
    end=length/2-.88
    border=width/2
    cap_start=length/2+.18
    group=collection(COL,parent)
    group["实证"]="Wayback 41468/49999/12718同地双球门、双禁区弧、红色周边和南侧两处地表斑；校方2026秋季运动会图01143037e43w可见北端白框。"
    group["范围"]="球门外形估配；保留原先跑道模板、原标线区及源网格，不恢复活动物件。"
    g=Batches(group)
    red=noise_mat("西场窄侧带 · 原橙红跑道色","8f5043","a96451",.87,23,200,.003)
    green=noise_mat("西场南端 · 草地色斑","797c50","8a8c60",.89,17,225,.003)
    white=noise_mat("西场球门 · 浅色外框","d2d2c9","efefea",.57,9,100,.001)
    line=noise_mat("西场禁区弧 · 原白线色","d2cfc0","f1ead5",.77,31,235,.001)
    net=noise_mat("西场球门 · 低反浅色估配网","999e93","d0d3c8",.86,20,100,.0003)
    # Keep old green oval as substrate, and cover only two red edge strips,
    # each clipped to the original inner oval. No running-lane geometry touched.
    old=list(oval(RADIUS))
    for sign,label in ((-1,"西"),(1,"东")):
        ring=clip(old,0,sign*border,sign>0)
        ring=clip(clip(ring,1,-cap_start,True),1,cap_start,False)
        flat(g,f"西场 · {label}侧窄红色面层",red,frame,ring,SIDE_Z)
    for i,ring in enumerate(ISLANDS):
        # All polygon vertices strictly within original inner oval.
        assert all(x*x+max(abs(y)-STRAIGHT/2,0)**2<RADIUS**2 for x,y in ring)
        flat(g,f"西场南端 · 地表色斑{i+1}",green,frame,ring,ISLAND_Z)
    for sign,label in ((1,"北"),(-1,"南")):
        front=sign*end;back=sign*(end+GOAL_DEPTH)
        zbase=.058;top=zbase+GOAL_HEIGHT
        fkey=f"西场{label}端 · 白色球门框"
        nkey=f"西场{label}端 · 估配静态网"
        def tube(key,mat,a,b,r,n=8):g.tube(key,mat,point(frame,*a),point(frame,*b),r,r,n)
        for s in (-1,1):
            x=s*GOAL_WIDTH/2
            tube(fkey,white,(x,front,zbase),(x,front,top),.056,12)
            tube(fkey,white,(x,front,top),(x,back,zbase),.035)
            tube(fkey,white,(x,front,zbase),(x,back,zbase),.041)
        tube(fkey,white,(-GOAL_WIDTH/2,front,top),(GOAL_WIDTH/2,front,top),.056,12)
        tube(fkey,white,(-GOAL_WIDTH/2,back,zbase),(GOAL_WIDTH/2,back,zbase),.041)
        for j in range(25):
            x=GOAL_WIDTH*(j/24-.5)
            tube(nkey,net,(x,front,top),(x,back,zbase),.006,5)
        for j in range(1,12):
            t=j/12;z=top+(zbase-top)*t;y=front+(back-front)*t
            tube(nkey,net,(-GOAL_WIDTH/2,y,z),(GOAL_WIDTH/2,y,z),.006,5)
            for s in (-1,1):
                x=s*GOAL_WIDTH/2
                tube(nkey,net,(x,front,z),(x,y,z),.006,5)
        radius=9.15;offset=16.5-11.0;maxx=math.sqrt(radius**2-offset**2)
        points=[]
        for j in range(81):
            x=maxx*(j/40-1)
            points.append((x,sign*(end-11.-math.sqrt(radius**2-x*x))))
        trace(g,f"西场{label}端 · 禁区外弧",line,frame,points,LINE_Z,.095)
    g.flush()
    return group

def check(scene,data):
    frame=axes(data)
    _,_,_,width,length=frame
    end=length/2-.88
    group=bpy.data.collections[COL]
    assert len(group.objects)==10
    assert all(o.type=="MESH" and o.library is None and len(o.data.polygons)>0 and not o.hide_render for o in group.objects)
    # All additions within the source inner oval, with no touches to track lanes.
    for o in group.objects:
        for a in o.data.vertices:
            q=(o.matrix_world@a.co)-frame[0];x=q.dot(frame[1]);y=q.dot(frame[2])
            assert x*x+max(abs(y)-STRAIGHT/2,0)**2<=RADIUS**2+.03,(o.name,x,y)
    dg=scene.view_layers[0].depsgraph;hits=0
    def ray(x,y,z,tag,target=None):
        nonlocal hits
        a=point(frame,x,y,z)
        yes,q,_,_,o,_=scene.ray_cast(dg,a,Vector((0,0,-1)),distance=z+.3)
        assert yes and tag in o.name and (target is None or abs(q.z-target)<.002),(x,y,q,o.name if o else None,tag)
        hits+=1
    for sign,label in ((-1,"球场西侧"),(1,"球场东侧")):
        for y in (-35,-15,0,15,35):
            ray(sign*(width/2+RADIUS)/2,y,1,"窄红色面层",SIDE_Z)
        # Adjacent turf retained; avoid original white midline.
        ray(sign*(width/2-2),10,1,"内草地",.054)
    for i,ring in enumerate(ISLANDS):
        x=sum(p[0] for p in ring)/len(ring);y=sum(p[1] for p in ring)/len(ring)
        ray(x,y,1,f"地表色斑{i+1}",ISLAND_Z)
    ray(0,-63,1,"红色扇区",TOP-.002)
    for sign in (-1,1):
        for x in (-3.5,-2.4,-1.2,0,1.2,2.4,3.5):
            ray(x,sign*end,4,"白色球门框",.058+GOAL_HEIGHT+.056)
        ray(0,sign*(end-20.15),1,"禁区外弧",LINE_Z)
        # Net geometry actually comprises closed tube mesh components, not an opaque plane.
        net=next(o for o in group.objects if ("北端" if sign==1 else "南端") in o.name and "静态网" in o.name)
        assert len(net.data.polygons)>200
    return {"editable_meshes":len(group.objects),"goals":2,"arcs":2,"side_strips":2,"southern_patches":2,"scene_ray_checks":hits}
