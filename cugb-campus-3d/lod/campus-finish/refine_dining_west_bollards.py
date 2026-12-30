"""102/101 real warm-stone balls at west end of the north dining road."""
import math, hashlib, struct
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_summer_plaza import mat
import refine_dining_north_access as road
from leiyuan_north_walk import polygon_solid
COL="餐饮西北转口 · 102七个实景浅石隔球"
P="餐饮西口102 · "
SRC=("校方102/6664816 f,l原图；独立101/6664817 l,b反向。"
     "南侧4、北侧3；B036西北角与对侧低屋定位，不改变B030档案；坐标尺度均为照片估配。")
# Physical ground-contact picks; not a full barricade line. First three
# form one bent segment by B036, fourth recessed to the south. Other
# three are separate triangle on the northern paved corner.
LAYOUT=(
 ("南侧01",-101.82,229.71,.282,.675),("南侧02",-102.52,229.52,.279,.665),
 ("南侧03",-103.30,229.51,.298,.686),("南侧04",-103.36,227.73,.268,.627),
 ("北侧01",-103.99,238.02,.291,.700),("北侧02",-103.07,238.51,.285,.700),
 ("北侧03",-103.12,237.81,.286,.673))
BALL_NAMES={P+name for name,*_ in LAYOUT}
PAVING=P+"西端连续灰石铺装"
NAMES=BALL_NAMES|{PAVING}
EAST=-94.0; SOUTH=222.14
SIDE_A=(-102.889,168.921);SIDE_B=(-104.628,237.248)
ROAD_A=(-107.064,234.685);ROAD_B=(-50.151,236.106)
def hit(s,d,x,y,z=1.10):
    ok,p,n,i,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=z+.2)
    assert ok,(x,y,z)
    return p.z,o.name
def west(y):
    return SIDE_A[0]+(y-SIDE_A[1])*(SIDE_B[0]-SIDE_A[0])/(SIDE_B[1]-SIDE_A[1])
def old_south(x):
    return ROAD_A[1]+(x-ROAD_A[0])*(ROAD_B[1]-ROAD_A[1])/(ROAD_B[0]-ROAD_A[0])
def limits(rows,x):
    if x<road.A:return old_south(x),.053
    lo,hi,z=road.at(rows,x)
    return lo,z-.00088
def paving_shape(s):
    rows=road.sections(s.objects[road.OLD])
    # Solve the actual two old mapped road edges. Exact shared boundary,
    # not an overlaid rectangular tile field.
    y=old_south(west(234.7))
    for _ in range(6):y=old_south(west(y))
    ring=[(west(SOUTH),SOUTH),(west(y),y),(road.A,limits(rows,road.A)[0]),
          (-96.10,limits(rows,-96.10)[0]),(EAST,limits(rows,EAST)[0]),(EAST,SOUTH)]
    def top(x,y):
        a,b=limits(rows,x)
        u=max(0,min(1,(x-west(y))/(EAST-west(y))))
        f=max(0,min(1,(y-SOUTH)/(a-SOUTH)))
        lo=.052*(1-u)-.0139*u
        # Western road adjoins the grade at its original top all along.
        return lo+(b-lo)*f
    return ring,top
def pave_material():
    m=mat(P+"原西口浅灰花岗石程序错缝",(.59,.58,.55),(.44,.44,.42),12,.0015,.88)
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get("Principled BSDF")
    geo=n.new("ShaderNodeNewGeometry");brick=n.new("ShaderNodeTexBrick")
    brick.offset=.5;brick.offset_frequency=2
    brick.inputs["Brick Width"].default_value=1.17;brick.inputs["Row Height"].default_value=.643
    brick.inputs["Mortar Size"].default_value=.003;brick.inputs["Mortar Smooth"].default_value=.0015
    brick.inputs["Scale"].default_value=1
    brick.inputs["Color1"].default_value=(.57,.56,.53,1);brick.inputs["Color2"].default_value=(.63,.62,.59,1)
    brick.inputs["Mortar"].default_value=(.39,.39,.37,1)
    l.new(geo.outputs["Position"],brick.inputs["Vector"]);l.new(brick.outputs["Color"],p.inputs["Base Color"])
    return m
def paving(s,c):
    ring,top=paving_shape(s)
    ob=polygon_solid(c,PAVING,ring,top,-.063,pave_material())
    ob["依据"]=SRC;ob["名义照片铺装面积"]=abs(sum(a[0]*b[1]-a[1]*b[0]for a,b in zip(ring,ring[1:]+ring[:1])))/2
    return ob

def materials():
    # Actual grey-warm speckled granite; no photograph/texture.
    return (mat(P+"浅暖灰花岗石",(.59,.56,.50),(.36,.34,.30),22,.002,.86),
            mat(P+"浅灰圆石脚座",(.53,.50,.45),(.32,.30,.26),22,.0018,.88))
def sphere_profile(r,h):
    foot=.062
    z0=foot+.026
    rz=(h-z0)/2
    # Sphere lower cap truncated where a shallow stone collar supports
    # it, all in a single closed revolved profile. No floating components.
    prof=[(0,0),(r*1.035,0),(r*1.035,.022),(r*1.00,.036),
          (r*.86,.045),(r*.83,.060),(r*.60,.068),(r*.40,.075)]
    start=.40
    a=math.asin(start)
    # exact lower contact profile joins the bevel collar continuously
    for i in range(25):
        t=a+(math.pi-a)*(i/25)
        prof.append((r*math.sin(t),z0+rz*(1-math.cos(t))))
    prof.append((0,h))
    return prof
def solid(c,name,x,y,z,r,h,mats):
    ring=sphere_profile(r,h)
    n=48;v=[];ids=[]
    for rr,zz in ring:
        if rr==0:
            ids.append([len(v)]);v.append((x,y,z+zz))
        else:
            ids.append(list(range(len(v),len(v)+n)))
            v.extend((x+rr*math.cos(math.tau*k/n),y+rr*math.sin(math.tau*k/n),z+zz)for k in range(n))
    fs=[];mi=[]
    for p,(a,b) in enumerate(zip(ids,ids[1:])):
        for k in range(n):
            j=(k+1)%n
            if len(a)==1:f=(a[0],b[j],b[k])
            elif len(b)==1:f=(a[k],a[j],b[0])
            else:f=(a[k],a[j],b[j],b[k])
            fs.append(f);mi.append(1 if p<7 else 0)
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],fs);me.update()
    for m in mats:me.materials.append(m)
    for f,i in zip(me.polygons,mi):f.material_index=i;f.use_smooth=i==0
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.07
    bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(name,me);c.objects.link(o);o["依据"]=SRC
    o["估配位置/尺度"]=[x,y,z,r,h]
    return o
def apply(s):
    assert COL not in bpy.data.collections
    bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
    c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SRC
    c["范围"]="七枚分两组独立实物及西端照片可辨灰石缺口；保留既有道路原体，不封闭整个路口，不代表新的通行制度。"
    paving(s,c);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
    m=materials()
    for name,x,y,r,h in LAYOUT:
        # Each ball seats on actual prior scene at its footprint.
        samples=[hit(s,d,x,y)]+[hit(s,d,x+.29*math.cos(j*math.tau/8),y+.29*math.sin(j*math.tau/8))for j in range(8)]
        zz=[q[0] for q in samples]
        assert max(zz)-min(zz)<.022 and -.03<=min(zz)<=.15,(name,samples)
        z=min(zz)-.001
        o=solid(c,P+name,x,y,z,r,h,m);o["原接触面"]=samples[0][1];o["旧落地标高"]=samples[0][0];o["脚座原地面差"]=max(zz)-min(zz)
    bpy.context.view_layer.update();return c
def check(s):
    c=bpy.data.collections[COL];assert {o.name for o in c.objects}==NAMES
    bpy.context.window.scene=s;bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
    hits=0;bases=[]
    paving_obj=s.objects[PAVING];ring,top=paving_shape(s)
    bm=bmesh.new();bm.from_mesh(paving_obj.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>1.;bm.free()
    # Actual existing road surface meshes untouched; new shared seam matches
    # coordinates and close elevations, without claiming survey precision.
    bp=BVHTree.FromObject(paving_obj,d);surface_probes=0
    for x in (-104.,-102.,-100.,-98.,-96.,-94.2):
        ymax=limits(road.sections(s.objects[road.OLD]),x)[0]
        for y in (223.,225.,227.,229.,ymax-.08):
            if y>=ymax:continue
            q,*_=bp.ray_cast(Vector((x,y,1.0)),Vector((0,0,-1)),1.2)
            assert q is not None and -.025<q.z<.065,(x,y,q);surface_probes+=1
    for name,x,y,r,h in LAYOUT:
        o=s.objects[P+name];z=o["估配位置/尺度"][2]
        assert o.get("依据")==SRC and o["脚座原地面差"]<.022
        assert min(v.co.z for v in o.data.vertices)>z-.0001
        assert abs(max(v.co.z for v in o.data.vertices)-z-h)<.0001
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>.07;bm.free()
        b=BVHTree.FromObject(o,d)
        for j in range(12):
            t=j*math.tau/12+.137;v=Vector((math.cos(t),math.sin(t),0))
            for hh,expect in ((.012,r*1.035),(.088+(h-.088)/2,r)):
                q,*_=b.ray_cast(Vector((x,y,z+hh))+.40*v,-v,.50)
                assert q is not None and abs((q-Vector((x,y,z+hh))).length-expect)<.007,(name,j,hh,q)
                hits+=1
        q,*_=b.ray_cast(Vector((x,y,z+h+.15)),Vector((0,0,-1)),.20);assert q is not None and abs(q.z-z-h)<.0001;hits+=1
        # Read the unchanged original ground, below the new granite base.
        ground=s.objects[o["原接触面"]]
        inv=ground.matrix_world.inverted();start=inv@Vector((x,y,1.1));vec=inv.to_3x3()@Vector((0,0,-1))
        ok,q,_,_=ground.ray_cast(start,vec,distance=1.4)
        assert ok and abs((ground.matrix_world@q).z-o["旧落地标高"])<.003,(name,q,ground.name,z)
        bases.append(round(z,4))
    gaps=[]
    for i,(_,x,y,r,h)in enumerate(LAYOUT):
        for _,a,b,q,k in LAYOUT[i+1:]:
            gap=math.hypot(x-a,y-b)-1.035*(r+q);assert gap>.075
            gaps.append(gap)
    return dict(real_stone_balls=7,south_group=4,north_group=3,closed_meshes=len(c.objects),paved_gap_area_m2=round(paving_obj["名义照片铺装面积"],2),paving_surface_probes=surface_probes,
                physical_profile_rays=hits,lowest_gap_m=round(min(gaps),3),seat_z_m=bases,
                original_ground_contacts_preserved=True)
