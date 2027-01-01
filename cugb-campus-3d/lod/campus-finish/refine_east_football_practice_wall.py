"""One photo-proven football target wall at east edge of main grass pitch.

Not a recreation of the disputed old perimeter fencing. All dimensions are
relative visual estimates, not surveying or sports/construction specifications.
"""
import math
import bpy
from mathutils import Vector
from refine_east_field_floodlights import in_ring,STATIONS
from refine_east_main_football import C,A,W,L,pos

COL="东操场东缘 · 实景足球计分练习白墙"
MARK="东操场足球练习墙实证"
PREFIX="东场足球练习墙 · "
PHOTO_A="https://www.cugb.edu.cn/u/cms/www/202611/01142846oc0j.jpg"
PHOTO_B="https://bm.cugb.edu.cn/kxyjy/upload/resources/image/2026/11/27/320538.png"
PHOTO_C="https://ser.cugb.edu.cn/upload/resources/image/2022/04/08/200224.jpeg?r=1649386857785"
CENTRE=Vector((375.60,-6.30,0.))
U=Vector((math.sin(A),-math.cos(A),0.)) # positive south, viewer's right
N=Vector((math.cos(A), math.sin(A),0.)) # positive east, rear of wall
LENGTH,HEIGHT,THICK=22.50,3.80,.28
GROUND=-.02
FRONT=-THICK/2
BIG_C=6.78;BIG_W=7.10;BIG_H=2.31;BIG_BASE=.09
SMALL_W,SMALL_H,SMALL_BASE=2.90,1.96,.075
FACES=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
# simple vector strokes for the visible painted numerals, not a font or texture
D={
 "1":[[(.25,.80),(.52,.98),(.52,0)],[(.20,0),(.83,0)]],
 "2":[[(.06,.77),(.13,.94),(.43,1),(.75,.9),(.88,.72),(.78,.55),(.08,.03),(.90,.03)]],
 "3":[[(.06,.90),(.35,.99),(.70,.93),(.87,.77),(.77,.57),(.42,.51),(.75,.46),(.90,.27),(.77,.09),(.44,.01),(.08,.10)]],
 "4":[[(.73,0),(.73,1),(.05,.34),(.96,.34)]],
 "5":[[(.91,.98),(.14,.98),(.09,.55),(.52,.56),(.78,.48),(.90,.29),(.78,.10),(.52,.02),(.13,.10)]],
 "6":[[(.78,.92),(.51,1),(.23,.85),(.09,.59),(.08,.24),(.22,.06),(.51,.02),(.81,.15),(.91,.38),(.75,.55),(.47,.60),(.13,.46)]],
 "7":[[(.02,.98),(.93,.98),(.39,.03)]],
 "8":[[(.49,.52),(.14,.64),(.10,.83),(.29,.97),(.67,.99),(.86,.83),(.82,.65),(.49,.52),(.08,.36),(.05,.18),(.26,.04),(.68,.02),(.91,.18),(.87,.36),(.49,.52)]],
 "9":[[(.84,.52),(.51,.39),(.19,.46),(.07,.65),(.13,.86),(.36,.98),(.68,.94),(.86,.77),(.90,.43),(.75,.13),(.47,.02),(.18,.10)]],
}
def p(s,d,z):
    return CENTRE+U*s+N*d+Vector((0,0,z))

def seg_dist(q,a,b):
    q,a,b=Vector(q),Vector(a),Vector(b);v=b-a
    t=max(0.,min(1.,(q-a).dot(v)/v.length_squared)) if v.length_squared else 0.
    return (q-a-v*t).length

def site_samples(layers):
    # Check an explicit 0.25m-sampled real footprint, not its bounding box.
    obs=[r["polygon"][0] for k in ("road_surfaces","buildings","area_surfaces") for r in layers[k]]
    campus=layers["campus"][0]
    q=[p(i*.25,d,0).xy for i in range(-45,46) for d in (-THICK/2,0.,THICK/2)]
    for a in q:
        assert in_ring(*a,campus)
        assert not any(in_ring(*a,r) for r in obs)
    field,=[r["polygon"][0] for r in layers["area_surfaces"] if r.get("key")=="w992619538"]
    gap=min(seg_dist(a,b,c) for a in q for b,c in zip(field,field[1:]+field[:1]))
    assert gap>2.8
    # Existing centre floodlight's rectangular base remains entirely free.
    fx,fy=STATIONS[1]
    basecorners=[Vector((fx+i*.30,fy+j*.30,0)) for i in (-1,1) for j in (-1,1)]
    clear=min(abs((a-CENTRE).dot(N))-THICK/2 for a in basecorners)
    assert clear>.85
    return len(q),gap,clear

def terrain_support(scene):
    ob=scene.objects["OSM 校园地表"]
    dg=bpy.context.evaluated_depsgraph_get();o=ob.evaluated_get(dg);inv=o.matrix_world.inverted()
    for s in (-11.22,-8.,-4.,0.,4.,8.,11.22):
        for d in (-.11,0.,.11):
            hit,q,normal,index=o.ray_cast(inv@p(s,d,3.0),inv.to_3x3()@Vector((0,0,-1)),distance=5.)
            assert hit and abs((o.matrix_world@q).z-GROUND)<.007,(s,d,q)
    return 21

def old_clearance(scene):
    # Near-plane sampled independent rays, including trunk level. Any
    # pre-existing wall, tree trunk or structure within this volume blocks append.
    scene.view_layers[0].update();dg=bpy.context.evaluated_depsgraph_get()
    count=0
    for i in range(-45,46):
        for z in (.10,.40,.85,1.4,2.3,3.4):
            h,q,n,idx,o,m=scene.ray_cast(dg,p(i*.25,FRONT-.12,GROUND+z),N,distance=.53)
            assert not h,(i,z,o and o.name)
            count+=1
    return count

def material(name,rgb,rough):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    shader=m.node_tree.nodes.get("Principled BSDF");shader.inputs["Base Color"].default_value=(*rgb,1);shader.inputs["Roughness"].default_value=rough
    return m

def concrete_material():
    m=material("东场练习墙 · 暖灰白风化水泥",(.70,.70,.64),.86)
    n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get("Principled BSDF")
    geo=n.new("ShaderNodeTexCoord");no=n.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value=1.25;no.inputs["Detail"].default_value=2.;no.inputs["Roughness"].default_value=.62
    l.new(geo.outputs["Object"],no.inputs["Vector"])
    ramp=n.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].position=.19;ramp.color_ramp.elements[0].color=(.56,.56,.50,1)
    ramp.color_ramp.elements[1].position=.80;ramp.color_ramp.elements[1].color=(.77,.76,.70,1)
    l.new(no.outputs["Fac"],ramp.inputs[0]);l.new(ramp.outputs[0],bs.inputs["Base Color"])
    fine=n.new("ShaderNodeTexNoise");fine.inputs["Scale"].default_value=32;fine.inputs["Detail"].default_value=2;l.new(geo.outputs["Object"],fine.inputs["Vector"])
    bump=n.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.13;bump.inputs["Distance"].default_value=.018
    l.new(fine.outputs["Fac"],bump.inputs["Height"]);l.new(bump.outputs["Normal"],bs.inputs["Normal"])
    return m

class Painted:
    def __init__(self):self.v=[];self.faces=[];self.probes=[]
    def segment(self,a,b,w):
        a,b=Vector(a),Vector(b);u=(b-a).normalized();n=Vector((-u.y,u.x))*w/2
        if (b-a).length<1e-6:return
        q=[a-n,b-n,b+n,a+n] # CCW in local s,z, front normal points west.
        idx=len(self.v)
        self.v.extend(p(v.x,d,GROUND+v.y) for d in (FRONT-.004,FRONT+.0005) for v in q)
        fs=((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))
        self.faces.extend(tuple(idx+i for i in face) for face in fs)
        self.probes.append(tuple((a+b)/2))
    def poly(self,points,w=.048):
        for a,b in zip(points,points[1:]):self.segment(a,b,w)
    def digit(self,k,x,z,w=.20,h=.35,stroke=.042):
        for kpath in D[str(k)]:
            self.poly([(x+w*(s-.5),z+h*(t-.5)) for s,t in kpath],stroke)
    def mesh(self,name,col,m,kind):
        return mesh(name,col,self.v,self.faces,m,kind)

def mesh(name,col,verts,faces,m,kind):
    n=PREFIX+name;data=bpy.data.meshes.new(n);data.from_pydata(verts,[],faces);data.update()
    ob=bpy.data.objects.new(n,data);col.objects.link(ob);data.materials.append(m);ob[MARK]=True;ob["构件类别"]=kind
    return ob

def big_controls(c):
    left=c-BIG_W/2;right=c+BIG_W/2;b=BIG_BASE;t=b+BIG_H;mid=(b+t)/2;q1=left+BIG_W*.25;q3=left+BIG_W*.75
    boxes=[
        ((left,b),(right,b),(right,t),(left,t),(left,b)),
        ((q1,b),(q1,t)),((q3,b),(q3,t)),((left,mid),(q1,mid)),((q3,mid),(right,mid)),
        ((left,mid),(q1,t)),((left,mid),(q1,b)),((right,mid),(q3,t)),((right,mid),(q3,b)),
        ((q1,mid),(c,t),(q3,mid),(c,b),(q1,mid))]
    # Score 5 at outer corners, 4 inner outer cells, 3 near central diamond.
    digits=[]
    for sign in (-1,1):
        for k,f,h in ((5,.44,.76),(4,.30,.66),(3,.18,.76)):
            x=c+sign*f*BIG_W
            for z in (b+BIG_H*h,b+BIG_H*(1-h)):digits.append((k,x,z))
    return boxes,digits

def small_controls():
    a,b=-SMALL_W/2,SMALL_W/2;z0,z1=SMALL_BASE,SMALL_BASE+SMALL_H
    paths=[((a,z0),(b,z0),(b,z1),(a,z1),(a,z0))]
    for j in (1,2):
        x=a+j*SMALL_W/3;z=z0+j*SMALL_H/3
        paths.extend([((x,z0),(x,z1)),((a,z),(b,z))])
    digits=[(k,a+(col+.5)*SMALL_W/3,z1-(row+.5)*SMALL_H/3) for row,ns in enumerate(((8,1,9),(4,2,5),(6,3,7))) for col,k in enumerate(ns)]
    return paths,digits

def apply_east_football_practice_wall(scene,parent,layers):
    if bpy.data.collections.get(COL):return check_east_football_practice_wall(scene,layers)
    site_samples(layers);terrain_support(scene);pre=old_clearance(scene)
    col=bpy.data.collections.new(COL);parent.children.link(col)
    col["实景"]=PHOTO_A+" | "+PHOTO_B+" | "+PHOTO_C
    col["范围"]="2026年10月及11月两独立校方照片明确仍存一座白墙：两大菱形计分框、居中小九格，非围栏。原12-30-E消失判断由新实际公开底图纠正。仅此墙，不恢复任何旧网或其它周边设施。"
    col["尺寸"]="相对已有高杆、场边及2026-01-11正射可见片段估配22.5×3.8×0.28m；厚度未实测，非体育赛事/施工标准。"
    col["应用前无旧物冲突射线"]=pre
    wallmat=concrete_material();paint=material("东场练习墙 · 褪色灰黑计分漆",(.18,.20,.18),.88)
    a,b=-LENGTH/2,LENGTH/2
    verts=[p(s,d,z) for z in (GROUND,GROUND+HEIGHT) for s,d in ((a,FRONT),(b,FRONT),(b,THICK/2),(a,THICK/2))]
    wall=mesh("连续浅白实体墙",col,verts,FACES,wallmat,"墙体")
    # A quiet material appearance; no fabricated foundation or anchoring.
    for name,ctl,small in (("北侧大菱形",big_controls(-BIG_C),False),("南侧大菱形",big_controls(BIG_C),False),("中央九格",small_controls(),True)):
        paths,digits=ctl
        x=Painted()
        for path in paths:x.poly(path,.042 if small else .052)
        x.mesh(name+"计分线",col,paint,"平面计分线")
        x=Painted()
        for k,s,z in digits:x.digit(k,s,z,.25 if small else .23,.43 if small else .40,.044 if small else .043)
        x.mesh(name+"数字",col,paint,"可辨数字")
    scene.view_layers[0].update()
    return check_east_football_practice_wall(scene,layers)

def check_east_football_practice_wall(scene,layers):
    site,gap,clear=site_samples(layers);support=terrain_support(scene)
    col=bpy.data.collections[COL];obs=list(col.objects)
    assert len(obs)==7 and all(o.type=="MESH" and o.get(MARK) for o in obs)
    assert col["应用前无旧物冲突射线"]==546
    wall,=[o for o in obs if o.get("构件类别")=="墙体"]
    coords=[((v.co-CENTRE).dot(U),(v.co-CENTRE).dot(N),v.co.z) for v in wall.data.vertices]
    b=[(min(c),max(c)) for c in zip(*coords)]
    assert all(abs(x-y)<.00015 for pair,ref in zip(b,((-LENGTH/2,LENGTH/2),(FRONT,THICK/2),(GROUND,GROUND+HEIGHT))) for x,y in zip(pair,ref))
    dg=bpy.context.evaluated_depsgraph_get()
    # Ray from close west side: only actual colored surface is recognized.
    def cast(s,z,kind):
        h,q,n,i,o,m=scene.ray_cast(dg,p(s,FRONT-.10,GROUND+z),N,distance=.15)
        assert h and o.get(MARK) and o.get("构件类别")==kind,(s,z,o and o.name,kind)
        return 1
    lines=digits=solid=0
    for ctl in (big_controls(-BIG_C),big_controls(BIG_C),small_controls()):
        paths,ns=ctl
        for path in paths:
            for a,b in zip(path,path[1:]):
                q=(Vector(a)+Vector(b))/2
                lines+=cast(*q,"平面计分线")
        for k,s,z in ns:
            # Probe a representative exact midpoint on a stroke.
            a,b=D[str(k)][0][:2];q=(Vector(a)+Vector(b))/2;small=abs(s)<SMALL_W/2
            q=Vector((s+(.25 if small else .23)*(q.x-.5),z+(.43 if small else .40)*(q.y-.5)))
            digits+=cast(*q,"可辨数字")
    for s in (-10.9,-6.8,-2.2,0.,2.2,6.8,10.9):
        for z in (2.9,3.35):solid+=cast(s,z,"墙体")
    return {"new_meshes":len(obs),"one_wall":1,"target_panels":3,"site_samples":site,
            "prior_collision_free_samples":col["应用前无旧物冲突射线"],"ground_support":support,
            "existing_field_clearance_m":round(gap,3),"existing_pole_base_clearance_m":round(clear,3),
            "native_paint_line_probes":lines,"native_digit_probes":digits,"native_wall_probes":solid,
            "fences_restored":0}
