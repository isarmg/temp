"""Editable observed slice of B047 / w658100015, no name inferred."""
from collections import defaultdict
import bpy
from mathutils import Vector

CODE="B047"
KEY="w658100015"
SCOPE="B047 · 学16南侧匿名楼 · 可见北段"
MARK="B047北面局部"
WEST=(49.104,30.350)
EAST=(122.288,32.296)
# Native 118 f/r axes (degrees turned through a two-corner fit).
# Entries: world east coordinate; aperture width; glass style; visible window rows (0–4).
AXES=((71.14,1.08,"plain",(0,1,2,3)),(73.83,.70,"well",(0,1)),
      (76.28,1.16,"plain",(0,1,2,3)),(78.44,.62,"well",(0,1,2)),
      (81.07,1.19,"plain",(0,1,2)),(83.42,1.12,"plain",(0,1,2,3,4)),
      (85.91,1.22,"plain",(0,1,2,3,4)),(87.67,.77,"red",(0,1,2,3,4)),
      (89.20,1.36,"plain",(0,1,2,3,4)),(91.64,.99,"red",(0,1,2,3,4)),
      (94.16,1.30,"plain",(0,1,2,3,4)),(96.15,1.12,"well",(0,1,2,3,4)),
      (98.93,1.13,"plain",(0,1,2,3,4)))
X0,X1=69.72,100.22
ROWS=(3.47,5.88,8.27,10.64,13.02)
UP=Vector((0,0,1))


def geometry():
    # As viewed from the north, local right points west.
    a=Vector((*EAST,0)); b=Vector((*WEST,0))
    t=(b-a).normalized()
    n=Vector((t.y,-t.x,0))
    return a,t,n


def current_point(x,z=0,d=0):
    a,t,n=geometry(); return a+t*((x-a.x)/t.x)+z*UP+d*n


def palette(name,rgb,r=.67,m=0):
    mtl=bpy.data.materials.new("B047 · "+name)
    mtl.diffuse_color=(*rgb,1)
    mtl.use_nodes=True
    p=mtl.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value=(*rgb,1)
    p["Metallic"].default_value=m
    p["Roughness"].default_value=r
    return mtl


class Patch:
    def __init__(self,col,root):
        self.col,self.root=col,root
        self.storage=defaultdict(lambda:([],[],[],[]))
        self.inv=root.matrix_world.inverted()

    def box(self,group,m,x0,x1,z0,z1,inner,outer):
        assert x0<x1 and z0<z1 and inner<outer
        verts,faces,materials,indices=self.storage[group]
        k=len(verts)
        for d in (inner,outer):
            verts.extend(self.inv@current_point(x,z,d)
                         for x,z in ((x1,z0),(x0,z0),(x0,z1),(x1,z1)))
        faces.extend(tuple(k+j for j in f)
                     for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
        if m not in materials: materials.append(m)
        indices.extend([materials.index(m)]*6)

    def install(self):
        for k,(v,p,m,idx) in self.storage.items():
            g=bpy.data.meshes.new("B047 · "+k)
            g.from_pydata(v,[],p);g.update()
            for mat in m:g.materials.append(mat)
            for j,poly in zip(idx,g.polygons):poly.material_index=j
            o=bpy.data.objects.new(g.name,g)
            self.col.objects.link(o)
            o.parent=self.root
            o[MARK]=k
            o["立面归属"]=CODE
        return len(self.storage)


def remove_template(root):
    old,=[o for o in root.children if "示意门窗" in o.name]
    a,t,n=geometry();g=old.data
    kept=[]
    for p in g.polygons:
        v=[old.matrix_world@g.vertices[i].co for i in p.vertices]
        center=sum(v,Vector())/len(v)
        # Only quads touching the reworked north interval. Do not catch other faces.
        if -.08<(center-a).dot(n)<.08 and max(q.x for q in v)>X0 and min(q.x for q in v)<X1:
            continue
        kept.append(p)
    assert 0<len(kept)<len(g.polygons)
    used=sorted({i for p in kept for i in p.vertices}); ind={i:j for j,i in enumerate(used)}
    new=bpy.data.meshes.new(g.name+" · 保留原示意区")
    new.from_pydata([g.vertices[i].co[:] for i in used],[],[tuple(ind[i] for i in p.vertices) for p in kept]);new.update()
    for m in g.materials:new.materials.append(m)
    for p,q in zip(new.polygons,kept):p.material_index=q.material_index
    old.data=new
    return len(g.polygons),len(g.polygons)-len(kept)


def apply_b047_north(scene,parent,layers):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE]
    assert root["地图ID"]==KEY and not root["地图名称"]
    bpy.context.view_layer.update()
    total,removed=remove_template(root)
    col=bpy.data.collections.new(SCOPE)
    parent.children.link(col)
    col["核对范围"]="只修改北侧 x69.72–100.22m 局部，其他三面和未看清余段保留示意。"
    col["原窗总面数"]=total
    col["替换示意窗面数"]=removed
    col["常规窗层"]=len(ROWS)
    col["可辨窗轴"]=len(AXES)
    col["身份"]="稳定档案B047，实际楼名尚未证实。"
    root["局部外观证据"]="2023校方全景118/f+r 与119/r双机位核对，只覆盖部分北长面。"
    p=Patch(col,root)
    cream=palette("米黄色涂层墙",(.59,.485,.355))
    shade=palette("内退浅咖墙",(.44,.347,.236))
    linen=palette("偏灰米色突出窗框",(.67,.60,.49))
    belt=palette("墙分缝及勒脚",(.31,.245,.180))
    clay=palette("暖赭红窗下框板",(.35,.086,.056))
    sock=palette("下部深色",(.27,.199,.145))
    frame=palette("银灰窗梃",(.57,.598,.59),.49,.25)
    dark=palette("开窗背后阴影",(.056,.071,.080))
    tint=[palette("窗玻璃"+str(i),c,.25,.10) for i,c in enumerate(
        ((.092,.137,.174),(.145,.184,.208),(.077,.104,.138),(.19,.223,.226)))]
    WALL="米墙与横分带"
    FIXED="突出窗包边"
    OPEN="实证窗槽"
    FRAME="可编辑窗框及护栏"
    p.box(WALL,cream,X0,X1,-.027,15.24,-.018,.025)
    p.box(WALL,sock,X0,X1,-.026,1.03,.024,.082)
    p.box(WALL,belt,X0,X1,1.01,1.10,.027,.095)
    # 118 shows each floor demarcated by narrow tooling lines, not wide painted stripes.
    for z in (2.96,5.43,7.83,10.21,12.60,14.87):
        p.box(WALL,belt,X0,X1,z,z+.021,.026,.045)
    p.box(WALL,linen,X0,X1,14.90,15.13,.025,.092)
    for i,(x,width,mode,rows) in enumerate(AXES):
        u=x-width*.5;v=x+width*.5
        if mode=="well":
            p.box(WALL,shade,u-.37,v+.37,1.26,14.89,.024,.053)
        if i in (2,4,6,8,10,12):
            for xj in (u-.27,v+.27):
                p.box(FIXED,linen,xj-.044,xj+.044,1.02,14.91,.03,.19)
        for j in rows:
            z=ROWS[j];t=z+(1.04 if mode!="well" else .96)
            if mode=="red":
                # The red brick-like panel is just below individual narrow window axes.
                p.box("红色窗下板",clay,u-.10,v+.10,z-.91,z-.035,.033,.193)
            depth=.095 if mode=="well" else (.181 if mode=="red" else .147)
            p.box(FIXED,linen,u-.08,v+.08,z-.09,t+.081,.030,depth)
            p.box(OPEN,dark,u-.014,v+.014,z-.01,t+.013,depth,depth+.015)
            for k,(a,b) in enumerate(((u+.06,x-.033),(x+.032,v-.06))):
                p.box(OPEN,tint[(i*3+j+k)%len(tint)],a,b,z+.07,t-.065,depth+.014,depth+.021)
            for a,b in ((u,u+.054),(x-.030,x+.030),(v-.054,v)):
                p.box(FRAME,frame,a,b,z,t,depth+.016,depth+.054)
            for zz in (z,t-.045):
                p.box(FRAME,frame,u,v,zz,zz+.045,depth+.018,depth+.052)
            if j==0 and i in (6,8,10,12):
                for b in range(1,6):
                    q=u+width*b/6
                    p.box(FRAME,frame,q,q+.017,z+.10,t-.062,depth+.065,depth+.081)
            if j in (1,3) and i in (4,6,8,10,12):
                p.box("外机形态 · 位置近似",linen,u+.125,u+.70,z-.53,z-.16,.107,.39)
                for k in range(4):
                    y=z-.47+.067*k
                    p.box("外机形态 · 位置近似",sock,u+.196,u+.645,y,y+.020,.389,.401)
    # Two unambiguous low apertures behind the fence; no continuous basement row inferred.
    for x in (83.42,89.20):
        p.box(OPEN,dark,x-.49,x+.49,1.44,2.22,.029,.070)
        for i in range(5):
            t=x-.40+i*.2
            p.box(FRAME,frame,t,t+.023,1.49,2.18,.063,.090)
    return p.install()
