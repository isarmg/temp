"""106/f western retaining edge; evidence-bounded, no unverified stairs."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from leiyuan_north_walk import Pieces,obj,mat,paving
from refine_b022_court import prism
from refine_frontage105 import northtop, P as SOUTH
from refine_southbeds105 import FRONT as OLD_FRONT, CAP as OLD_CAP, PANEL as OLD_PANEL
COL="夏日广场西南 · 106西缘暖石挡墙及连续步带"
P="夏广西缘106 · "
SRC="校方106/6664812 f 可见西南石墙转角及北向实走带、独立105/6664813 l 南缘同一石墙和道路；103/6664815 f,r 广场内景；三期Esri Wayback 34007/41468/49999。局部估配非现场测绘。远阶遮挡不建。"
WALL=P+"连续暖石挡墙";CAP=P+"石压顶";WALK=P+"连续暖灰错缝砖步带";CURB=P+"低石缘与圆转";SHOULDER=P+"原西路外连续灰石接带"
Y0=163.9832763671875;Y1=189.;X0=-42.96464157104492
ROAD0=(-46.005001068115234,156.81700134277344);ROAD1=(-46.768001556396484,193.38600158691406)
WEST1=(-43.52922439575195,193.60504150390625)
RZ=.050519999116659164;WZ=.094;WTOP=.648;TOP=.675
def west(y):return X0+(y-Y0)*(WEST1[0]-X0)/(WEST1[1]-Y0)
def road(y):return ROAD0[0]+(y-ROAD0[1])*(ROAD1[0]-ROAD0[0])/(ROAD1[1]-ROAD0[1])
def edge(y):
    # At south join follow original road edge, then resolve the observed
    # curved low kerb into straight bounded walk. Nominal width 2.4 m.
    t=max(0,min(1,(y-Y0)/3.40));t=t*t*(3-2*t)
    return road(y)+.018+(west(y)-2.4-road(y)-.018)*t
def wtop(x,y):
    t=max(0,min(1,(y-Y0)/.85));return northtop(x,Y0)*(1-t)+WZ*t
def ctop(x,y):return wtop(x,y)
def sh_top(x,y):
    # Existing road physical top remains exact; across the narrow new band
    # there is no extra roadway bump. Endpoint north is deliberately cut.
    return RZ
def span(lo,hi,ys):
    return [(lo(y),y)for y in ys]+[(hi(y),y)for y in reversed(ys)]
def solid(c,name,poly,z0,z1,m):
    g=Pieces();prism(poly,z1,z0,g)
    o=obj(c,name,g.v,g.f,m);o["依据"]=SRC;return o
def strip(c,name,lo,hi,ys,z0,z1,m,across=1):
    # Shared indexed rectangular surface grid and closed skirt. Adjacent
    # facets share vertices, no detached fragments or independent tiles.
    n=len(ys);m0=across+1;T=n*m0
    vs=[]
    for z in (z0,z1):
        for y in ys:
            for j in range(m0):
                x=lo(y)+(hi(y)-lo(y))*j/across;vs.append((x,y,z(x,y)))
    fs=[]
    for i in range(n-1):
        for j in range(across):
            a=i*m0+j;b=a+m0
            fs.extend([(a,b,b+1,a+1),(a+T,a+T+1,b+T+1,b+T)])
        a=i*m0;b=a+m0
        fs.extend([(a,a+T,b+T,b),(a+across,b+across,b+across+T,a+across+T)])
    for j in range(across):
        fs.extend([(j,j+1,j+1+T,j+T),(T-m0+j,2*T-m0+j,2*T-m0+j+1,T-m0+j+1)])
    o=obj(c,name,vs,fs,m);o["依据"]=SRC;return o
def warm():
    m=paving();m.name=WALK
    b=next(q for q in m.node_tree.nodes if q.type=="TEX_BRICK")
    b.inputs["Brick Width"].default_value=.21;b.inputs["Row Height"].default_value=.105
    b.inputs["Mortar Size"].default_value=.0018;b.inputs["Mortar Smooth"].default_value=.001
    b.inputs["Color1"].default_value=(.55,.52,.44,1);b.inputs["Color2"].default_value=(.64,.61,.52,1)
    return m
def wallmat(s):
    # Same stone family, new material graph only; retain old south stone
    # material exactly. Real large vertical panel joints are shader-only.
    m=s.objects[OLD_PANEL].data.materials[0].copy();m.name=WALL
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get("Principled BSDF")
    tex=n.new("ShaderNodeNewGeometry");sep=n.new("ShaderNodeSeparateXYZ");co=n.new("ShaderNodeCombineXYZ")
    l.new(tex.outputs["Position"],sep.inputs[0]);l.new(sep.outputs["Y"],co.inputs["X"]);l.new(sep.outputs["Z"],co.inputs["Y"])
    brick=n.new("ShaderNodeTexBrick");brick.offset=0.;brick.offset_frequency=2
    brick.inputs["Scale"].default_value=1.;brick.inputs["Brick Width"].default_value=.85;brick.inputs["Row Height"].default_value=.70
    brick.inputs["Mortar Size"].default_value=.0015;brick.inputs["Mortar Smooth"].default_value=.001
    brick.inputs["Color1"].default_value=(.55,.48,.38,1);brick.inputs["Color2"].default_value=(.64,.57,.46,1);brick.inputs["Mortar"].default_value=(.32,.29,.23,1)
    l.new(co.outputs[0],brick.inputs["Vector"])
    mix=n.new("ShaderNodeMixRGB");mix.blend_type="MULTIPLY";mix.inputs[0].default_value=.27
    old=p.inputs["Base Color"].links[0].from_socket;l.new(old,mix.inputs[1]);l.new(brick.outputs["Color"],mix.inputs[2]);l.new(mix.outputs[0],p.inputs["Base Color"])
    return m
def apply(s):
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SRC
    c["范围"]="仅西南既有平台Y163.983–189，北端未证梯口保留，不建任何临时展板。主体、老路、植物、原台阶、南缘均不动。"
    # Use exact old platform boundary (external face), and no volume
    # overlap with its upper paving: the inner top wall sits above it.
    yA=Y0+.154
    # Continuous exterior face and raised upper band joined as a single
    # extruded manifold profile. Warm stone facing touches existing platform.
    sec=[(-.031,-.025),(0.,-.025),(0.,.461),(.13,.461),(.13,WTOP),(-.031,WTOP)]
    v=[(west(y)+dx,y,z)for y in (yA,Y1)for dx,z in sec];n=len(sec)
    fs=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
    # Small corner return is within the previous uncovered SW 85mm gap,
    # not overlapping old southern crown. No step/new planter guessed.
    g=Pieces();g.add(v,fs)
    corner=[(west(Y0)-.031,Y0),(X0+.0846,Y0),(X0+.0846,yA),(west(yA)-.031,yA)]
    # Face has no overlap with old platform: below floor only external slice.
    prism([(west(Y0)-.031,Y0),(west(Y0),Y0),(west(yA),yA),(west(yA)-.031,yA)],lambda x,y:WTOP,lambda x,y:-.025,g)
    # upper corner extension on actual old platform, but y at seam
    prism([(west(Y0),Y0),(X0+.0846,Y0),(X0+.0846,yA),(west(yA),yA)],lambda x,y:WTOP,lambda x,y:.461,g)
    o=obj(c,WALL,g.v,g.f,wallmat(s));o["依据"]=SRC
    g=Pieces();prism([(west(yA)-.037,yA),(west(yA)+.145,yA),(west(Y1)+.145,Y1),(west(Y1)-.037,Y1)],lambda x,y:TOP,lambda x,y:WTOP,g)
    prism([(west(Y0)-.037,Y0),(X0+.0846,Y0),(X0+.0846,yA),(west(yA)-.037,yA)],lambda x,y:TOP,lambda x,y:WTOP,g)
    o=obj(c,CAP,g.v,g.f,s.objects[OLD_CAP].data.materials[0]);o["依据"]=SRC
    ys=sorted({Y0,Y1,Y0+.85,*[Y0+.85*i/24 for i in range(1,24)],*[Y0+3.4*i/20 for i in range(1,21)]})
    strip(c,WALK,lambda y:edge(y)+.11,lambda y:west(y)-.031,ys,lambda x,y:-.025,wtop,warm(),across=48)
    strip(c,CURB,edge,lambda y:edge(y)+.11,ys,lambda x,y:-.025,ctop,s.objects[SOUTH+"两侧独立低石缘"].data.materials[0],across=8)
    # Fill only the previously bare separating margin. Exact source road
    # edge; no existing road data or geometry is moved or covered.
    strip(c,SHOULDER,road,edge,ys,lambda x,y:-.025,sh_top,s.objects[SOUTH+"错缝灰石 中灰"].data.materials[0])
def check(s):
    c=bpy.data.collections[COL];assert {o.name for o in c.objects}=={WALL,CAP,WALK,CURB,SHOULDER}
    bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
    b={o.name:BVHTree.FromObject(o,d)for o in c.objects}
    for o in c.objects:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name;bm.free()
        assert o["依据"]==SRC and o.type=="MESH"
        assert max(v.co.y for v in o.data.vertices)<=Y1+2e-5
    m=s.objects[WALK].data.materials[0];assert len([n for n in m.node_tree.nodes if n.type=="TEX_BRICK"])==1
    assert not next(n for n in m.node_tree.nodes if n.type=="OUTPUT_MATERIAL").inputs["Displacement"].is_linked
    def hit(x,y,z=1.4):
        ok,p,n,i,o,m=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)));assert ok,(x,y);return o.name,p.z
    def z(name,x,y,h=1.4):
        p,_,_,_=b[name].ray_cast(Vector((x,y,h)),Vector((0,0,-1)));assert p is not None,(name,x,y);return p.z
    n=0;old=0;maxerr=0
    for i in range(49):
        y=Y0+.22+(Y1-Y0-.44)*i/48
        for name,x,e in ((WALL,west(y)-.015,WTOP),(CAP,west(y)+.05,TOP),(WALK,(edge(y)+.11+west(y)-.031)*.5,wtop((edge(y)+.11+west(y)-.031)*.5,y)),(CURB,edge(y)+.055,ctop(edge(y)+.055,y)),(SHOULDER,(road(y)+edge(y))*.5,RZ)):
            q=z(name,x,y);err=abs(q-e);assert err<.002,(name,x,y,q,e);maxerr=max(maxerr,err);n+=1
        # Actual side-wall ray at human-visible stone face, not a bbox.
        p,_,_,_=b[WALL].ray_cast(Vector((west(y)-.4,y,.40)),Vector((1,0,0)),.5)
        assert p is not None and abs(p.x-(west(y)-.031))<.0001,(y,p);n+=1
        # New shoulder shares old road exactly, no overlap or void at seam.
        for dx,expected in ((-.018,"residential · w1478721513"),(.009,SHOULDER)):
            k,v=hit(road(y)+dx,y,.19);assert k==expected and abs(v-RZ)<.0002,(y,dx,k,v);old+=1
        k,v=hit(west(y)+.26,y,.51)
        assert k=="夏日广场 · 连续平面石板与炭灰嵌带" and abs(v-.46)<.0002 or y<165.71,(y,k,v);old+=1
    # Both sides of the exact southern join at warm path midspan, away
    # from curb and old platform. No speculative extension north.
    for x in (-45.65,-45.42,-45.18,-44.90,-44.55,-44.25,-43.95,-43.65,-43.35):
        k,v=hit(x,Y0-.015,.20);k2,v2=hit(x,Y0+.015,.20)
        assert k.startswith(SOUTH) and k2 in (WALK,CURB,SHOULDER) and abs(v-v2)<.012,(x,k,v,k2,v2);old+=1
    for y in (189.06,189.5,191,194,202):
        for x in (west(y)-.1,west(y)-1.2,west(y)-2.5):
            k,v=hit(x,y,.19);assert k not in b,(x,y,k);old+=1
    return dict(editable_closed_meshes=len(b),confirmed_west_retaining_run_m=round(Y1-Y0,3),nominal_walk_width_m=2.4,nominal_plaza_and_cap_z_m=[.46,TOP],physical_side_and_top_probes=n,preserved_platform_road_and_seam_probes=old,max_measured_probe_error_m=round(maxerr,6),unknown_northern_stair_not_built=True,continuous_material_brick_not_fragment_mesh=True)
