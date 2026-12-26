"""Evidence-bounded B023 east lawn / B015 west street low edge. No trees or road changes."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import Pieces,obj
from refine_b022_court import prism
from build_east_gate import noise_mat
COL="会议中心东侧 · 107-108学10西路低石缘与草地"
P="学10西路107 · "
SRC="校方107/6664811 b,r与108/6664810 l,b独立实景；三期Esri Wayback 34007/41468/49999配准。仅Y133–151稳定道路西侧绿带；尺寸为图像估配非测绘。"
GRASS=P+"连续草地";CURB=P+"连续低灰石缘";PICKETS=P+"透空木栅竖条";RAILS=P+"栅栏连贯横木"
Y0=133.;Y1=151.;W=4.2;C=.15;RZ=.0524;GZ=.12;CZ=.112
# Read actual top vertices of the existing road, not nominal width from map.
R0=(-100.357,114.422);R1=(-101.955,155.703)
def road(y):return R0[0]+(y-R0[1])*(R1[0]-R0[0])/(R1[1]-R0[1])
def xy(y,offset):return road(y)-offset,y
def plan(y0,y1,inner,outer):return [xy(y0,outer),xy(y0,inner),xy(y1,inner),xy(y1,outer)]
def emit(c,name,g,m):
    o=obj(c,name,g.v,g.f,m);o["依据"]=SRC;return o
def block(g,y0,y1,inner,outer,z0,z1):
    prism(plan(y0,y1,inner,outer),lambda x,y:z1,lambda x,y:z0,g)
def picket(g,y,outer,inner,half=.031,bottom=GZ-.005,shoulder=.397,top=.434):
    sec=[(y-half,bottom),(y+half,bottom),(y+half,shoulder),(y,top),(y-half,shoulder)]
    v=[(road(t)-u,t,z)for u in (outer,inner)for t,z in sec];n=len(sec)
    f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
    g.add(v,f)
N=math.floor((Y1-Y0-.16)/.166)+1
PICK_Y=tuple(Y0+.08+i*(Y1-Y0-.16)/(N-1)for i in range(N))
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SRC
    c["范围"]="仅路西18米稳定绿带；既有道路、建筑、入口、旧植被不动；不扩北端施工或南交口，不加车辆、树木和碎叶实体。"
    g=Pieces();block(g,Y0,Y1,C,W,-.025,GZ)
    m=noise_mat(GRASS,"537b28","769b32",.93,9.4,105,.002);o=emit(c,GRASS,g,m)
    # Fixed actual low edging is continuous; joints are material-only.
    g=Pieces();block(g,Y0,Y1,0,C,-.025,CZ)
    emit(c,CURB,g,noise_mat(CURB,"a8a8a0","c4c2b8",.9,4.3,145,.001))
    a=Pieces();b=Pieces()
    # Visible real low wood pickets, not leaf/paving debris; use two
    # material groups to reflect weathered and warmer actual wood.
    for i,y in enumerate(PICK_Y):
        picket(b if i%7 in (0,1) else a,y,.29,.246)
    wa=noise_mat(PICKETS+" · 浅旧木","b6ad8a","d4caa6",.94,5.5,100,.0015)
    wb=noise_mat(PICKETS+" · 暖旧木","ad8651","c4a06d",.94,5.5,100,.0015)
    o=emit(c,PICKETS,a,wa);o2=emit(c,PICKETS+" · 暖旧木组",b,wb)
    g=Pieces()
    for lo,hi in ((.175,.209),(.285,.319)):
        block(g,Y0+.024,Y1-.024,.294,.333,lo,hi)
    emit(c,RAILS,g,wa)
def check(s):
    c=bpy.data.collections[COL]
    pnames=(PICKETS,PICKETS+" · 暖旧木组")
    names=(GRASS,CURB,*pnames,RAILS)
    assert {o.name for o in c.objects}==set(names)
    bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
    bv={n:BVHTree.FromObject(s.objects[n],d)for n in names}
    for n in names:
        o=s.objects[n];bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,n;bm.free()
        assert o.type=="MESH" and o["依据"]==SRC
        assert all(Y0-1e-5<=v.co.y<=Y1+1e-5 and road(v.co.y)-W-1e-4<=v.co.x<=road(v.co.y)+1e-4 for v in o.data.vertices),n
    assert len(s.objects[GRASS].data.polygons)==6 and len(s.objects[CURB].data.polygons)==6
    assert not next(n for n in s.objects[GRASS].data.materials[0].node_tree.nodes if n.type=="OUTPUT_MATERIAL").inputs["Displacement"].is_linked
    ray=0;old=0;wood=0;gap=0
    def hit(x,y,z=1.1):
        a,p,n,i,o,m=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=1.4)
        assert a,(x,y);return o.name,p.z
    def own(n,x,y):
        p,_,_,_=bv[n].ray_cast(Vector((x,y,1.1)),Vector((0,0,-1)),1.4)
        assert p is not None,(n,x,y);return p.z
    for i in range(61):
        y=Y0+.035+(Y1-Y0-.07)*i/60;r=road(y)
        for u,e,n in ((.075,CZ,CURB),(.45,GZ,GRASS),(1.6,GZ,GRASS),(W-.075,GZ,GRASS)):
            k,z=hit(r-u,y);assert k==n and abs(z-e)<.0002,(y,u,k,z);ray+=1
        # Original asphalt and western untouched margin, old wall/entrance remain.
        for dx in (.018,.3,2.5,4.8):
            k,z=hit(r+dx,y,.18);assert k=="residential · w544569995" and abs(z-RZ)<.0002,(y,dx,k,z);old+=1
        k,z=hit(r-W-.055,y,.18);assert k=="OSM 校园地表" and abs(z+.02)<.0002,(y,k,z);old+=1
    for i,y in enumerate(PICK_Y):
        n=pnames[1]if i%7 in (0,1) else pnames[0]
        q=own(n,road(y)-.268,y);assert abs(q-.434)<.0004,(n,y,q);wood+=1
        # A real gap between neighbouring wooden pickets above the two rails.
        if i+1<len(PICK_Y):
            t=(y+PICK_Y[i+1])*.5
            for n in pnames:
                p,_,_,_=bv[n].ray_cast(Vector((road(t)+.12,t,.39)),Vector((-1,0,0)),.6)
                assert p is None,(t,n,p)
            gap+=1
        for z in (.190,.301):
            p,_,_,_=bv[RAILS].ray_cast(Vector((road(y)+.1,y,z)),Vector((-1,0,0)),.6)
            assert p is not None,(y,z);ray+=1
    # Strictly no expansion at north/south termini, including unknown junction.
    for y in (Y0-.06,Y0-.5,131.,Y1+.06,Y1+.5,152.):
        for u in (.07,.7,2.8,4.1):
            k,z=hit(road(y)-u,y,.18);assert k not in names,(y,u,k);old+=1
    return dict(editable_closed_meshes=len(names),confirmed_stable_lawn_length_m=Y1-Y0,nominal_green_edge_width_m=W,nominal_curb_above_old_road_m=round(CZ-RZ,4),physical_surface_and_rail_probes=ray,real_wood_pickets=wood,actual_open_gap_probes=gap,protected_road_and_margin_and_terminus_probes=old,continuous_grass_no_blade_meshes=True,unknown_north_south_junctions_not_built=True)
