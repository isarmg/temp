"""B030: photo-observed low warm-brick building with red hip roof."""
import math,hashlib,struct
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_summer_plaza import mat
CODE="B030";KEY="w436059504"
COL="B030 · 北马路西段实景低红瓦屋"
P="B030实景 · "
MARK="B030实景低屋"
MASK="B030 · 原15.2m粗模可恢复"
SRC=("官方101/f、100/r、102/l三站位；Esri Wayback z19 34007、49999。旧校医院标签不据此更名；"
     "南立面及可见短回面，北墙远侧仅体量，不虚构内部。")
SW=(-96.134,240.133);SE=(-75.208,240.233);NE=(-75.375,275.210);NW=(-96.302,275.121)
W=math.dist(SW,SE);L=(math.dist(SW,NW)+math.dist(SE,NE))/2
BASE=-.027;WALL=3.65;EAVE=4.10;PEAK=6.15
D0=2.25 # outer roof/frontage set back from preserved road north edge
def at(x,d,z):
    t=x/W;u=d/L
    a=[SW[i]*(1-u)+NW[i]*u for i in range(2)]
    b=[SE[i]*(1-u)+NE[i]*u for i in range(2)]
    return (a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t,z)

def materials():
    m=dict(
      brick=mat(P+"暖红砖墙",(.41,.17,.095),(.26,.085,.045),18,.002,.88),
      light=mat(P+"淡灰石柱及浅门框",(.64,.62,.56),(.49,.47,.42),11,.001,.83),
      metal=mat(P+"银灰檐板",(.49,.49,.46),(.33,.34,.32),13,.0007,.66),
      louvre=mat(P+"横向灰银百叶",(.42,.43,.41),(.23,.24,.23),13,.0006,.69),
      glass=mat(P+"深灰蓝玻璃",(.071,.115,.131),(.041,.066,.077),8,.0003,.28),
      frame=mat(P+"深灰铝合金框",(.16,.17,.17),(.08,.09,.09),11,.0003,.52),
      stone=mat(P+"暖浅灰石踏步",(.53,.52,.48),(.40,.40,.36),12,.0018,.86),
      ramp=mat(P+"灰色防滑短坡",(.29,.28,.25),(.17,.17,.15),19,.0012,.93),
      roof=mat(P+"红瓦坡面",(.53,.16,.088),(.38,.088,.05),24,.0012,.79))
    n=m["brick"].node_tree.nodes;l=m["brick"].node_tree.links;p=n.get("Principled BSDF")
    geo=n.new("ShaderNodeNewGeometry");sep=n.new("ShaderNodeSeparateXYZ");comb=n.new("ShaderNodeCombineXYZ")
    l.new(geo.outputs["Position"],sep.inputs[0])
    add=n.new("ShaderNodeMath");add.operation="ADD";l.new(sep.outputs["X"],add.inputs[0]);l.new(sep.outputs["Y"],add.inputs[1]);l.new(add.outputs[0],comb.inputs["X"]);l.new(sep.outputs["Z"],comb.inputs["Y"])
    b=n.new("ShaderNodeTexBrick");b.offset=.5;b.offset_frequency=2
    b.inputs["Scale"].default_value=1.;b.inputs["Brick Width"].default_value=.248;b.inputs["Row Height"].default_value=.072;b.inputs["Mortar Size"].default_value=.0028
    b.inputs["Color1"].default_value=(.49,.22,.125,1);b.inputs["Color2"].default_value=(.35,.135,.071,1);b.inputs["Mortar"].default_value=(.48,.36,.28,1)
    l.new(comb.outputs[0],b.inputs["Vector"]);l.new(b.outputs["Color"],p.inputs["Base Color"])
    return m

class Shape:
    def __init__(self,col,root,M):
        self.col=col;self.root=root;self.M=M;self.d={}
    def add(self,name,k,v,f):
        vs,fs=self.d.setdefault((name,k),([],[]));a=len(vs);vs.extend(at(*p)for p in v);fs.extend(tuple(a+i for i in q)for q in f)
    def slab(self,name,k,xy,z0,z1):
        n=len(xy);self.add(name,k,[(x,y,z)for z in (z0,z1)for x,y in xy],[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)])
    def box(self,name,k,x0,x1,d0,d1,z0,z1):
        assert x0<x1 and d0<d1 and z0<z1
        self.slab(name,k,[(x0,d0),(x1,d0),(x1,d1),(x0,d1)],z0,z1)
    def shell(self,name,k,v,f):
        self.add(name,k,v,f)
    def finish(self):
        out=[]
        for (n,k),(v,f)in self.d.items():
            name=P+n
            me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>.00001,(name,bm.calc_volume(signed=True))
            bm.to_mesh(me);bm.free();me.materials.append(self.M[k])
            o=bpy.data.objects.new(name,me);self.col.objects.link(o)
            o.parent=self.root;o.matrix_parent_inverse=self.root.matrix_world.inverted()
            o["依据"]=SRC;o["立面归属"]=CODE;out.append(o)
        return out

def prism_profile(g,n,k,profile,d0,d1):
    count=len(profile)
    g.shell(n,k,[(x,d,z)for d in (d0,d1)for x,z in profile],[tuple(reversed(range(count))),tuple(range(count,2*count))]+[(i,(i+1)%count,(i+1)%count+count,i+count)for i in range(count)])

def wall(g,side,x0,x1,z0,z1):
    # local short return along d; wall side is a fixed x line.
    x=.25 if side=="西" else W-.53
    g.box(side+"回面砖体","brick",x,x+.28,x0,x1,z0,z1)

def window_front(g,name,x0,x1,z0,z1,d=.0):
    # Actual opening surrounded by wall segments; metal frame and glass
    # lie behind the brick line; no opaque wall intersects opening.
    a=D0+.56+d
    g.box(name+"玻璃","glass",x0+.075,x1-.075,a+.035,a+.070,z0+.073,z1-.073)
    for x in (x0,x1-.085):g.box(name+"框","frame",x,x+.085,a-.014,a+.10,z0,z1)
    for z in (z0,z1-.085):g.box(name+"框","frame",x0,x1,a-.014,a+.10,z,z+.085)
    g.box(name+"石窗台","light",x0-.05,x1+.05,a-.13,a+.12,z0-.06,z0)

def sidewindow(g,side,d0,d1,z0,z1):
    x=.25 if side=="西" else W-.53
    a,b=(x+.025,x+.08)if side=="西"else(x+.20,x+.255)
    g.box(side+"侧窗深灰玻璃","glass",a,b,d0+.07,d1-.07,z0+.07,z1-.07)
    for y in (d0,d1-.08):g.box(side+"侧窗铝框","frame",x,x+.28,y,y+.08,z0,z1)
    for z in (z0,z1-.08):g.box(side+"侧窗铝框","frame",x,x+.28,d0,d1,z,z+.08)
    a,b=(x-.095,x+.28)if side=="西"else(x,x+.37)
    g.box(side+"侧窗石台","light",a,b,d0-.05,d1+.05,z0-.06,z0)

def hip_roof(g):
    # Real thick red hipped main roof: both independently visible aerial
    # dates have a long north-south ridge and sloped end faces.
    a,b=.12,W-.12;c,d=D0+1.83,L-.06;m=W/2
    r0=c+4.60;r1=d-4.20
    v=[(a,c,EAVE-.10),(b,c,EAVE-.10),(b,d,EAVE-.10),(a,d,EAVE-.10),(m,r0,PEAK),(m,r1,PEAK)]
    # Roof is a closed volume resting on low wall envelope, not a flat top.
    fs=[(3,2,1,0),(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)]
    g.shell("南北长脊四坡红瓦屋体","roof",v,fs)
    # Front gabled insert visible in all street photos, projecting from
    # main red roof above lower entrance canopy.
    x0,x1=2.9,13.8;mid=(x0+x1)/2;front=D0+.35;rear=D0+6.3
    prism_profile(g,"南门上红瓦双坡山墙实体","roof",[(x0,EAVE-.13),(x1,EAVE-.13),(mid,5.70)],front,rear)
    # Visible dark horizontal gable slats, each actual strip.
    for i in range(19):
        z=EAVE+i*.080;h=5.70-EAVE;w=(x1-x0)*(5.70-z)/h
        if w<.20:continue
        g.box("南山墙实景深木色百叶","frame",mid-w/2,mid+w/2,front-.025,front+.008,z,z+.048)
    # Main fascia is silver-grey, a substantial physical eave band.
    for y in (c-.08,d-.14):g.box("主红瓦屋沿灰封边","metal",a,b,y,y+.13,EAVE-.20,EAVE-.045)
    for x in (a,b-.13):g.box("主红瓦屋沿灰封边","metal",x,x+.13,c,d,EAVE-.20,EAVE-.045)

def apply(s):
    assert COL not in bpy.data.collections
    root,=[o for o in s.objects if o.get("档案编号")==CODE];assert root["地图ID"]==KEY and MARK not in root
    bpy.context.view_layer.update()
    original=[tuple(root.matrix_world@v.co)for v in root.data.vertices]
    zmin=min(v[2]for v in original);zmax=max(v[2]for v in original)
    assert abs(zmin-BASE)<.001 and zmax>14.9
    root["B030原始体量SHA256"]=hashlib.sha256(b"".join(struct.pack("<3f",*p)for p in original)).hexdigest()
    old=[o for o in root.children if "示意门窗" in o.name]
    assert len(old)<=1
    for ob in old:ob.hide_render=ob.hide_viewport=True
    vg=root.vertex_groups.new(name=MASK);vg.add(list(range(len(root.data.vertices))),1.,"REPLACE")
    mask=root.modifiers.new(MASK,"MASK");mask.vertex_group=vg.name;mask.invert_vertex_group=True
    root[MARK]=SRC;root["B030影像估顶 m"]=PEAK
    col=bpy.data.collections.new(COL);s.collection.children.link(col);col["依据"]=SRC
    g=Shape(col,root,materials())
    # Original ground and foot geometry preserved; low building shell
    # rests in bounded foot extent, physical entrance inset to existing
    # north-road edge rather than covering the photo-calibrated road.
    g.box("原占地内低屋承地实体","stone",.05,W-.05,D0+.1,L-.07,BASE,.18)
    y0=D0+.56;y1=y0+.28
    # Openings in warm brick wall with physical lintels/sills. Door opening 4.1..11.5m.
    bounds=((.25,1.20,None),(1.20,2.32,(.95,2.60)),(2.32,4.10,None),
            (4.10,11.50,(.28,2.86)),(11.50,14.72,None),(14.72,15.92,(.95,2.67)),
            (15.92,16.68,None),(16.68,17.90,(.95,2.67)),(17.90,W-.25,None))
    for a,b,opening in bounds:
        if not opening:g.box("南立面实际砖墙","brick",a,b,y0,y1,.18,WALL);continue
        z0,z1=opening
        if z0>.181:g.box("南立面实际砖墙","brick",a,b,y0,y1,.18,z0)
        g.box("南立面实际砖墙","brick",a,b,y0,y1,z1,WALL)
        if a!=4.10:window_front(g,"南立面",a,b,z0,z1)
    # Six glazed divisions, two central operable leaves, actual mullions.
    a,b=4.10,11.50;d=y0+.09
    for i in range(6):
        x0=a+(b-a)*i/6;x1=a+(b-a)*(i+1)/6
        g.box("南门独立玻璃扇","glass",x0+.053,x1-.053,d,d+.045,.37,2.78)
        for x in (x0,x1-.06):g.box("南门深灰铝框","frame",x,x+.06,d-.045,d+.075,.28,2.86)
        for z in (.28,2.79):g.box("南门深灰铝框","frame",x0,x1,d-.045,d+.075,z,z+.07)
        if i in (2,3):
            x=x1-.15 if i==2 else x0+.11
            g.box("南门金属拉手","metal",x,x+.035,d-.12,d-.045,1.05,1.59)
    # Limited observed side return windows; unobserved upper/long/north wall
    # remains neutral brick without inventing repeated windows or doors.
    for side in ("西","东"):
        low=y1;high=L-.32
        opening=(D0+2.65,D0+4.0,.95,2.65)
        u,v,z0,z1=opening
        wall(g,side,low,u,.18,WALL);wall(g,side,v,high,.18,WALL)
        wall(g,side,u,v,.18,z0);wall(g,side,u,v,z1,WALL);sidewindow(g,side,u,v,z0,z1)
    g.box("北侧未核砖墙体量","brick",.25,W-.25,L-.60,L-.32,.18,WALL)
    # Full upper band seats actual roof. No room furnishing.
    g.box("低屋整体顶梁实体","light",.25,W-.25,y0,L-.32,WALL,EAVE-.10)
    # Broad shallow silver-grey fascia from 100/r and 102/l.
    g.box("南翼连续灰檐板","metal",.10,W-.10,D0,D0+1.08,EAVE-.34,EAVE)
    # Shallow entry portal with actual columns and one wide header.
    for x in (2.85,12.25):
        g.box("南门浅石门框方柱","light",x,x+.52,D0+.10,D0+.68,.29,EAVE-.30)
    g.box("南门浅石门框上横梁","light",2.85,12.77,D0+.09,D0+.69,EAVE-.50,EAVE)
    g.box("门廊实际顶板","light",2.85,12.77,D0+.10,D0+1.03,EAVE-.47,EAVE-.33)
    # Intermediate solid grey column between two visible east wing windows.
    g.box("东翼窗间浅灰柱","light",15.96,16.55,D0+.28,y0+.05,.18,EAVE-.34)
    # 2 step risers and one short black-brown ramp on actual approach strip.
    for z,d0,d1 in ((.14,D0-.05,D0+.36),(.29,D0+.36,y0+.03)):
        g.box("南门两级浅灰实体石阶","stone",2.85,12.77,d0,d1,BASE,z)
    # Ramp with top rising from same first threshold to porch, closed prism.
    xx0,xx1=7.15,8.60;d0,d1=D0-.18,D0+.43
    v=[(xx0,d0,.055),(xx1,d0,.055),(xx1,d1,.29),(xx0,d1,.29),
       (xx0,d0,.00),(xx1,d0,.00),(xx1,d1,.00),(xx0,d1,.00)]
    g.shell("南门实景防滑短坡板","ramp",v,[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)])
    # Two corner column grilles: real 22 separate horizontal slats with
    # open intervals in both perpendicular faces, not flat stripes.
    for side in ("西","东"):
        a,b=(.08,.72)if side=="西"else(W-.72,W-.08)
        ax0,ax1=(.08,.225)if side=="西"else(W-.225,W-.08)
        for i in range(22):
            z=.23+i*.158
            g.box(side+"角银灰横百叶","louvre",a,b,D0+.18,D0+.27,z,z+.071)
            g.box(side+"角侧返横百叶","louvre",ax0,ax1,D0+.27,D0+.87,z,z+.071)
    hip_roof(g);out=g.finish();col["新闭合网格数"]=len(out)
    bpy.context.view_layer.update()
    return col

def check(s):
    root,=[o for o in s.objects if o.get("档案编号")==CODE];c=s.collection.children[COL]
    assert root[MARK]==SRC and root["地图ID"]==KEY and root["B030影像估顶 m"]==PEAK
    original=[tuple(root.matrix_world@v.co)for v in root.data.vertices]
    assert hashlib.sha256(b"".join(struct.pack("<3f",*p)for p in original)).hexdigest()==root["B030原始体量SHA256"]
    assert root.modifiers[MASK].type=="MASK" and root.modifiers[MASK].invert_vertex_group
    old=[o for o in root.children if "示意门窗" in o.name];assert all(ob.hide_render and ob.hide_viewport for ob in old)
    db=bpy.context.evaluated_depsgraph_get()
    assert len(root.evaluated_get(db).data.polygons)==0
    extent=[];trees={}
    for o in c.objects:
        assert o.parent==root and o.get("依据")==SRC and len(o.data.polygons)>0
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>.00001,o.name;bm.free()
        extent += [tuple(o.matrix_world@v.co)for v in o.data.vertices]
        trees[o.name]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices)for p in o.data.polygons])
    assert abs(max(p[2]for p in extent)-PEAK)<1e-4 and abs(min(p[2]for p in extent)-BASE)<1e-4
    r=trees[P+"南北长脊四坡红瓦屋体"];roof=0
    for i in range(19):
        x=.35+(W-.70)*i/18
        for j in range(21):
            d=D0+2.05+(L-.35-(D0+2.05))*j/20
            p=Vector(at(x,d,7));q,n,*_=r.ray_cast(p,Vector((0,0,-1)),4)
            assert q is not None and EAVE-.12<q.z<=PEAK+.001 and n.z>.45,(x,d,q)
            roof+=1
    # Check real pane opening: root/template hidden, brick is not a solid
    # slab behind the entrance, top face must hit real glass.
    facade=0
    for x in (4.55,5.8,7.0,8.25,9.45,10.65):
        for z in (.62,1.3,2.3):
            start=Vector(at(x,D0-.28,z));stop=Vector(at(x,D0+1.15,z))
            ok,p,n,i,o,_=s.ray_cast(db,start,(stop-start).normalized(),distance=1.60)
            assert ok and o.name==P+"南门独立玻璃扇",(x,z,p,o)
            facade+=1
    # Louver holes are physically open, sample their own geometry at each
    # centre, not an image texture.
    louvers=0
    for side,x in (("西",.4),("东",W-.4)):
        r=trees[P+side+"角银灰横百叶"]
        for i in range(22):
            for z,exists in ((.23+i*.158+.035,True),(.23+i*.158+.100,False)):
                start=Vector(at(x,D0-.05,z));stop=Vector(at(x,D0+.50,z));q,*_=r.ray_cast(start,(stop-start).normalized(),.55)
                assert (q is not None)==exists,(side,i,z,q)
                louvers+=1
    return dict(old_placeholder_masked=True,original_footprint_unchanged=True,visible_peak_m=PEAK,visible_eave_m=EAVE,closed_meshes=len(c.objects),roof_rays=roof,real_glass_rays=facade,real_open_louver_probes=louvers)
