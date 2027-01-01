"""Six conspicuous crown anchors in the evidenced east field–Teach5 tree strip.

Only individually separable crown centres estimated from winter imagery,
cross-checked with warm-season scene. No species/complete tree inventory claim.
"""
import math,random,bpy
from mathutils import Vector
from build_east_gate import Batches,noise_mat
from refine_east_tree_crowns import make_leaf_bundle,_instances
from refine_east_field_floodlights import in_ring
from refine_east_football_practice_wall import CENTRE as WALL_C,THICK as WALL_T,LENGTH as WALL_L

COL="东操场东缘 · 教5西侧六处可辨冠团"
LIB="东场东侧冠团 · 折叶母版（仅供实例）"
MARK="东操场东缘冠团实证"
P="东场东缘树冠 · "
SOURCE="https://www.cugb.edu.cn/u/cms/www/202611/01142846oc0j.jpg"
SNOW="https://www.cugb.edu.cn/u/cms/www/202612/071723283eyc.jpg"
AERIAL="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198506/431583"
# Original imagery crown centres, not measured trunk positions:
# pixel x/y on col431583, rows198505/198506 original vertical stitch.
# x,y, approximate maximum height, crown radius, y-radius multiplier.
ROOTS=((383.28,43.67,13.2,4.30,.86),
       (384.52,25.87,15.0,4.58,.94),
       (384.43,12.87,15.6,4.55,1.02),
       (383.40,-1.72,14.1,4.34,.93),
       (382.39,-14.49,13.6,4.85,.91),
       (382.04,-30.91,10.8,4.08,.92))
GROUND=-.02
UP=Vector((0,0,1))

def segdist(q,a,b):
    a,b=Vector(a),Vector(b);q=Vector(q);v=b-a
    t=max(0,min(1,(q-a).dot(v)/v.length_squared)) if v.length_squared else 0
    return (q-a-v*t).length

def site(scene,layers,check_old):
    # Actual mapped paths, pitch, buildings and campus remain unobstructed.
    campus=layers["campus"][0];rings=[r["polygon"][0] for k in ("road_surfaces","buildings","area_surfaces") for r in layers[k]]
    obstacles=[r["polygon"][0] for r in layers["buildings"]]
    terrain=scene.objects["OSM 校园地表"]
    dg=bpy.context.evaluated_depsgraph_get()
    floor=terrain.evaluated_get(dg);inv=floor.matrix_world.inverted()
    count=ground=old=0;minc=100.
    for x,y,h,r,ry in ROOTS:
        for dx,dy in ((0,0),(.42,0),(-.42,0),(0,.42),(0,-.42),(.30,.30),(.30,-.30),(-.30,.30),(-.30,-.30)):
            q=(x+dx,y+dy);assert in_ring(*q,campus) and not any(in_ring(*q,p) for p in rings),q
            c=min(segdist(q,a,b) for p in rings for a,b in zip(p,p[1:]+p[:1]));minc=min(minc,c)
            assert c>.9
            count+=1
            a=Vector((*q,20.))
            hit,b,n,i=floor.ray_cast(inv@a,inv.to_3x3()@(-UP),distance=25.)
            assert hit and abs((floor.matrix_world@b).z-GROUND)<.008
            ground+=1
            if check_old:
                hit,b,n,i,o,m=scene.ray_cast(dg,a,-UP,distance=22.)
                assert hit and o==terrain,(q,o and o.name)
                old+=1
        # The old source pitch/training wall is far enough west and building
        # faces east of each proposed crown; existing road may have high overhang.
        assert x-r>WALL_C.x+WALL_T/2+1.2
        for k in range(24):
            a=2*math.pi*k/24;q=(x+r*math.cos(a),y+r*ry*math.sin(a))
            assert not any(in_ring(*q,p) for p in obstacles),q
    return count,ground,old,minc

def apply_east_field_tree_row(scene,parent,layers):
    if bpy.data.collections.get(COL):return check_east_field_tree_row(scene,layers)
    scene.view_layers[0].update()
    pts,sup,old,clear=site(scene,layers,True)
    col=bpy.data.collections.new(COL);parent.children.link(col)
    lib=bpy.data.collections.new(LIB);lib.use_fake_user=True
    col["来源"]=SOURCE+" | "+SNOW+" | "+AERIAL
    col["说明"]="2026-01-11树冠中心六处可辨；其它连续交叠冠团未知不推数量。晚春阔叶外观为视觉估计，非树种、树龄、枝位或精确高度普查。保留原树、足球墙、道路、球场与所有原围界。"
    col["应用前原地表独立射线"]=old
    bark=noise_mat("东场东缘树林 · 暖灰棕树皮","403a32","746658",.89,9,120,.011)
    mats=[noise_mat("东场东缘树林 · 折叶"+str(i),a,b,.85,4.8,100,.0008) for i,(a,b) in enumerate(
        (("263d27","506f3a"),("34512d","698c49"),("475d32","7d9951"),("526538","8da45c")))]
    # Leaf geometry uses existing project-native oval folded-leaf prototype.
    proto=make_leaf_bundle(P+"原生折叶母版",mats,lib,seed=20261101,form="oval")
    cnt=[]
    for index,(x,y,h,R,ry) in enumerate(ROOTS):
        tag=P+f"{index+1:02} · "
        r=random.Random(20261101+index*137)
        g=Batches(col);root=Vector((x,y,GROUND));phase=r.uniform(0,math.tau)
        sway=Vector((r.uniform(-.24,.24),r.uniform(-.22,.22),0))
        tr=[root,root+sway*.25+UP*(h*.25),root+sway*.65+UP*(h*.56),root+sway+UP*(h*.83),root+sway*1.24+UP*(h*.95)]
        radii=(.29+.006*h,.23+.002*h,.14,.075,.028)
        for j in range(4):g.tube(tag+"连续枝干",bark,tr[j],tr[j+1],radii[j],radii[j+1],12)
        packs=[]
        def limit(q,margin):
            v=q-root;d=math.hypot(v.x/R,v.y/(R*ry))
            limit=1.-margin/R
            if d>limit:
                v.x*=limit/d;v.y*=limit/d
            v.z=min(h-margin,max(4.3+margin,v.z))
            return root+v
        def leaf(q,scale,roll):
            scale*=r.uniform(.88,1.18)
            q=limit(q,scale*.67)
            packs.append((q,(scale*r.uniform(.85,1.12),scale*r.uniform(.82,1.10),scale*r.uniform(.68,.94)),(r.uniform(-.65,.65),r.uniform(-.6,.6),roll+r.uniform(-.7,.7))))
        for k in range(16):
            t=k/15.;ang=phase+k*2.399963+r.uniform(-.16,.16)
            d=Vector((math.cos(ang),math.sin(ang),0))
            height=h*(.34+.43*t)
            a=root+sway*(.28+.7*t)+UP*height
            ext=R*(.56+.39*math.sin(math.pi*t))*(.90+r.random()*.15)
            tip=limit(a+d*ext+UP*(h*r.uniform(.105,.19)),.22)
            m=a.lerp(tip,.51)+UP*r.uniform(-.19,.20)
            start_radius=.12*(1-.61*t)
            g.tube(tag+"连续枝干",bark,a,m,start_radius,start_radius*.59,8)
            g.tube(tag+"连续枝干",bark,m,tip,start_radius*.59,.018,7)
            lat=Vector((-d.y,d.x,0))
            for j in range(7):
                frac=.24+.73*(j+.16)/7.;j0=a.lerp(m,frac*2) if frac<.5 else m.lerp(tip,(frac-.5)*2)
                sign=(-1 if (k+j)%2 else 1)
                dd=(d*.61+lat*sign*r.uniform(.62,1.10)+UP*r.uniform(.16,.85)).normalized()
                length=R*r.uniform(.16,.34)*(1-.23*t)
                end=limit(j0+dd*length,.22);mid=j0.lerp(end,.51)
                g.tube(tag+"连续枝干",bark,j0,mid,.035*(1-.3*t),.021,7)
                g.tube(tag+"连续枝干",bark,mid,end,.021,.0078,6)
                for j1 in range(6):
                    f=.28+.72*(j1+.3)/6
                    v=j0.lerp(end,f)+Vector((r.gauss(0,.22),r.gauss(0,.21),r.gauss(.11,.18)))
                    leaf(v,r.uniform(.65,1.07),ang)
        # Clustered, slightly irregular upper leader; no solid opaque sphere.
        for k in range(30):
            t=k/29.;angle=phase+k*2.39996
            a=root+sway+UP*(h*(.72+.20*t))
            tip=limit(a+Vector((math.cos(angle)*R*.52*(1-.55*t),math.sin(angle)*R*.50*(1-.55*t),h*.08)),.30)
            g.tube(tag+"连续枝干",bark,a,tip,.035,.009,6)
            leaf(tip,r.uniform(.67,.94),angle)
            leaf(a.lerp(tip,.74)+UP*.19,r.uniform(.63,.87),angle)
        obs=g.flush()
        assert len(obs)==1
        stem=obs[0];stem[MARK]=True;stem["冠团锚点"]=index+1;stem["类型"]="枝干"
        obj=_instances(tag+"原生折叶实例",packs,proto,col);obj[MARK]=True;obj["冠团锚点"]=index+1;obj["类型"]="折叶点"
        cnt.append(len(packs))
    col["独立可辨冠团"]=len(ROOTS);col["折叶点量"]=cnt
    scene.view_layers[0].update()
    return check_east_field_tree_row(scene,layers)

def check_east_field_tree_row(scene,layers):
    n,ground,_,clear=site(scene,layers,False)
    col=bpy.data.collections[COL];obs=list(col.objects);assert len(obs)==12
    assert col["应用前原地表独立射线"]==54
    leaf=[o for o in obs if o.get("类型")=="折叶点"];stems=[o for o in obs if o.get("类型")=="枝干"]
    assert len(leaf)==len(stems)==6 and all(o.get(MARK) and o.type=="MESH" for o in obs)
    counts=[];probes=0;minz=1000.
    for i,(x,y,h,R,ry) in enumerate(ROOTS,1):
        o,=[a for a in stems if a.get("冠团锚点")==i]
        f,=[a for a in leaf if a.get("冠团锚点")==i]
        assert len(o.data.vertices)>2000 and len(f.data.vertices)>500 and f.modifiers[0].type=="NODES"
        assert min(v.co.z for v in o.data.vertices)>GROUND-.065
        assert max(v.co.z for v in o.data.vertices)>GROUND+h*.86
        for v,attr in zip(f.data.vertices,f.data.attributes["cugb_scale"].data):
            q=v.co;scale=max(attr.vector);low=q.z-scale*.67
            minz=min(minz,low);assert low>4.0
            assert math.hypot((q.x-x)/R,(q.y-y)/(R*ry))<1.001
            assert q.z+scale*.73<GROUND+h+.3
            probes+=1
        counts.append(len(f.data.vertices))
    expected=sum(counts);assert counts==list(col["折叶点量"])
    dg=bpy.context.evaluated_depsgraph_get();names={o.name for o in leaf}
    actual=sum(1 for i in dg.object_instances if i.is_instance and i.parent and i.parent.original.name in names)
    assert actual==expected,(actual,expected)
    return {"tree_crown_anchors":len(ROOTS),"editable_objects":len(obs),"branch_meshes":len(stems),
            "editable_leaf_point_objects":len(leaf),"actual_folded_leaf_instances":actual,
            "crown_envelope_points":probes,"site_samples":n,"prior_ground_visible_probes":col["应用前原地表独立射线"],
            "actual_ground_support":ground,"min_footprint_clearance_m":round(clear,3),
            "min_leaf_clearance_m":round(minz,3),"old_trees_removed":0}
