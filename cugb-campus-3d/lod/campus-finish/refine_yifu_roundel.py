"""Restore the photographically documented old round CUGB crest on Yifu's short wing."""
import argparse,gzip,json,math,sys
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import bpy

SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820746/imgs/mobile_u.jpg"
LEGACY="https://cms.cugb.edu.cn/vis/upload/resources/image/2017/05/25/28332.jpg"
HISTORICAL="https://www.cugb.edu.cn/u/cms/www/202008/18090216phzl.png"
NAMES=("逸夫楼旧圆徽 · 浅色承盘","逸夫楼旧圆徽 · 深蓝外圆环","逸夫楼旧圆徽 · 无字内边环",
       "逸夫楼旧圆徽 · 经纬网","逸夫楼旧圆徽 · 直柄地质锤与罗盘")
MARKER="B017 旧圆校徽模型"
RADIUS=2.155

def axes(layers):
    from refine_yifu import frame,TURN,WIDTH,END_D
    c,u,v=frame(layers)
    cx=TURN+1.08+(WIDTH-TURN-2.16)*.80
    return c+cx*u+(END_D+1.39)*v+Vector((0,0,39.61)),u,v

class Relief:
    def __init__(self,origin,u,normal):
        self.o,self.u,self.n=origin,u,normal
        self.v=[];self.f=[]
    def xyz(self,x,y,d):
        return self.o+self.u*(x*RADIUS)+Vector((0,0,y*RADIUS))+self.n*d
    def add(self,points,faces):
        off=len(self.v);self.v.extend(points)
        self.f.extend(tuple(i+off for i in face) for face in faces)
    def solid(self,ring,d0,d1):
        n=len(ring)
        coords=[Vector((x,y,0)) for x,y in ring]
        index={tuple(v):i for i,v in enumerate(coords)}
        tris=[tuple(v if isinstance(v,int) else index[tuple(v)] for v in f) for f in tessellate_polygon([coords])]
        faces=[f[::-1] for f in tris]+[tuple(i+n for i in f) for f in tris]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        self.add([self.xyz(x,y,d) for d in (d0,d1) for x,y in ring],faces)
    def disc(self,r,d0,d1):
        self.solid([(r*math.cos(i*math.tau/144),r*math.sin(i*math.tau/144)) for i in range(144)],d0,d1)
    def ring(self,outer,inner,d0,d1):
        n=144
        verts=[self.xyz(r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n),d)
               for d in (d0,d1) for r in (outer,inner) for i in range(n)]
        faces=[]
        for i in range(n):
            j=(i+1)%n
            faces.extend(((i,i+n,j+n,j),(i+2*n,j+2*n,j+3*n,i+3*n),
                          (i,j,j+2*n,i+2*n),(i+n,i+n*3,j+n*3,j+n)))
        self.add(verts,faces)
    def stroke(self,points,width,d0,d1):
        wings=[]
        for i,q in enumerate(points):
            c=Vector(q)
            tangent=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])).normalized()
            v=Vector((-tangent.y,tangent.x))*width*.5
            wings.append((c+v,c-v))
        # The polygon consists of two nonintersecting edges of a smooth stroke.
        self.solid([tuple(a) for a,_ in wings]+[tuple(b) for _,b in reversed(wings)],d0,d1)

def globe_track(relief,points,width):
    # The old badge has an open central globe cell around the hammer.
    # Clip all grid strokes to that circle instead of drawing over its centre.
    threshold=.476**2
    run=[]
    for a,b in zip(points,points[1:]):
        sa=a[0]**2+a[1]**2>=threshold
        sb=b[0]**2+b[1]**2>=threshold
        if sa and not run:run=[a]
        if sa==sb:
            if sb:run.append(b)
            continue
        lo,hi=0.,1.
        for _ in range(24):
            t=(lo+hi)*.5
            m=(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]))
            if ((m[0]**2+m[1]**2)>=threshold)==sa:lo=t
            else:hi=t
        if sa:
            run.append(m)
            relief.stroke(run,width,.115,.171)
            run=[]
        else:
            run=[m,b]
    if len(run)>1:relief.stroke(run,width,.115,.171)

def make_layers(layers):
    center,u,n=axes(layers)
    p=[Relief(center,u,n) for _ in NAMES]
    # Radius and original wall contact retained. Use a subtly warm pale field,
    # with mineral blue rim and historically appropriate blue axial strokes.
    p[0].disc(1.0,-.005,.124)
    p[1].ring(.989,.941,.109,.166)
    p[2].ring(.744,.719,.114,.177)
    p[2].ring(.484,.470,.115,.183)
    # Pole-to-pole meridians and latitudes stay inside the old circular edge.
    # Positions are normalized manual tracing of the reference; no raster texture.
    for amp in (-.623,-.488,-.293,.293,.488,.623):
        curve=[(amp*math.sin(t),.722*math.cos(t))
               for t in (math.pi*i/30 for i in range(31))]
        globe_track(p[3],curve,.015)
    for y in (-.491,-.268,.0,.274,.485):
        half=math.sqrt(.723**2-y*y)
        # The higher and lower parallels bow toward the equator in the old seal.
        curve=[(x,y*(.89+.11*(x/half)**2)) for x in (-half+2*half*i/30 for i in range(31))]
        globe_track(p[3],curve,.014)
    # The original hammer is upright, distinct from the diagonal 2021 shield's
    # motif. Trace its broad curved pick head and rounded vertical shank.
    hammer=[(-.281,.350),(-.228,.373),(-.170,.383),(-.098,.386),(-.009,.381),(.081,.367),
            (.170,.343),(.249,.315),(.317,.285),(.363,.256),(.315,.262),(.237,.273),
            (.160,.280),(.093,.281),(.051,.268),(.037,.249),(.037,-.414),(.026,-.439),
            (.004,-.449),(-.021,-.443),(-.037,-.424),(-.043,-.397),(-.043,.250),
            (-.063,.269),(-.100,.280),(-.150,.280),(-.217,.269),(-.249,.268),(-.268,.277)]
    p[4].solid(hammer,.124,.200)
    # Left upper fill and right lower fill, with opposite outline strokes:
    # compass flanks remain horizontal. Letter annulus and founding year are blank.
    p[4].solid([(-.478,0),(-.036,.071),(-.036,0)],.124,.190)
    p[4].solid([(.478,0),(.038,0),(.038,-.071)],.124,.190)
    for points in (((-.478,0),(-.036,-.071)),((.038,.071),(.478,0))):
        p[4].stroke(points,.017,.124,.190)
    return p

def apply_yifu_roundel(scene,parent,layers):
    from refine_east_signs import metal
    root,=[o for o in scene.objects if o.get("档案编号")=="B017" and o.get("地图ID")=="w244249228"]
    assert not any(o.get(MARKER) for o in root.children)
    old=sorted((o for o in root.children if "仅示意环形" in o.name or "圆徽折线简化" in o.name),key=lambda o:o.name)
    assert len(old)==5 and all(o.type=="MESH" and o.get("立面归属")=="B017" for o in old),[o.name for o in old]
    board,=[o for o in root.children if "圆徽背板" in o.name]
    assert board.data.polygons
    bpy.context.view_layer.update()
    pale=metal("逸夫旧徽 · 暖灰白矿物浅衬",(.690,.741,.752),.29,.46)
    blue=metal("逸夫旧徽 · 旧式地质蓝",(.026,.114,.248),.37,.43)
    for i,(part,source,label) in enumerate(zip(make_layers(layers),old,NAMES)):
        copied=bpy.data.meshes.new(label)
        inv=source.matrix_world.inverted()
        copied.from_pydata([inv@v for v in part.v],[],part.f);copied.update()
        copied.materials.append(pale if i==0 else blue)
        prior=source.data;source.data=copied
        if not prior.users:bpy.data.meshes.remove(prior)
        source.name=label
        source[MARKER]=i+1
        source["校方全景"]=SOURCE
        source["旧校徽形体参考"]=LEGACY
        source["核对界限"]="实景确认旧圆徽、直锤柄与水平罗盘；环字和小字不重绘。"
    return {"roundel_meshes":len(old),"original_wall_moved":False,"legend_blank":True}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--project",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    sys.path[:0]=[str(a.project),str(a.project/"lod"),str(a.project/"lod/campus-finish")]
    with gzip.open(a.project/"lod/conference-east/scope-layers.json.gz","rt") as f:d=json.load(f)
    scene=bpy.context.scene
    print("YIFU_ROUNDEL",apply_yifu_roundel(scene,scene.collection,d))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
