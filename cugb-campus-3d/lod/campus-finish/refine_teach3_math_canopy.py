"""Teaching 3 southwest mathematics doorway canopy, grounded in two official views."""
from pathlib import Path
import gzip
import json
import sys
import bpy
import bmesh
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from build_east_gate import Batches
from refine_teaching_east import Edge

COL="B008 · 数理学院西南入口玻璃雨罩"
MARK="教3西南门 · 玻璃雨罩实景"
PREFIX="教3西南雨罩 · "
SUPPORT=(-1.183,-.407,.393,1.199)

def reference(scene,layers):
    row,=(r for r in layers["buildings"] if r["archive_code"]=="B008")
    root,=(o for o in scene.objects if o.get("档案编号")=="B008")
    assert row["key"]==root["地图ID"]=="w171762555"
    p=row["polygon"][0]
    e=Edge(p[6],p[5],-1)
    assert 67.84<e.l<67.87 and e.ny<-.99
    return root,e,e.l*.098

def mat(name,color,rough,metal=0,trans=0):
    m=bpy.data.materials.new(PREFIX+name)
    m.use_nodes=True;m.diffuse_color=(*color,1)
    b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1)
    b.inputs["Roughness"].default_value=rough
    b.inputs["Metallic"].default_value=metal
    b.inputs["IOR"].default_value=1.46
    b.inputs["Transmission Weight"].default_value=trans
    return m

def prism(batch,e,k,material,u0,u1,side):
    pts=[e.p(x,d,z) for x in (u0,u1) for d,z in side]
    n=len(side)
    batch.surf(PREFIX+k,material,pts,
        [tuple(reversed(range(n))),tuple(range(n,2*n))]+
        [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)])

def apply_teach3_math_canopy(scene,parent,layers):
    root,e,u=reference(scene,layers)
    assert COL not in bpy.data.collections and not scene.get(MARK)
    g=bpy.data.collections.new(COL)
    parent.children.link(g)
    g["参照"]="校方竣工 07190518lz4w；校方全景 019/6664899 b"
    g["边界"]="只补数理学院标牌旁教3西南门上方雨罩。玻璃及铁托按照片拟合，保留现门、上亮窗、墙面和路。"
    glass=mat("透明浅青玻璃",(.80,.92,.89),.062,trans=.91)
    frame=mat("深青灰钢托",(.064,.075,.071),.38,.58)
    fix=mat("低反银色夹持",(.43,.47,.44),.31,.64)
    b=Batches(g)
    prism(b,e,"连续透明玻璃板",glass,u-1.55,u+1.55,
          ((.115,2.595),(1.063,2.551),(1.063,2.570),(.115,2.614)))
    for j,v in enumerate(SUPPORT,1):
        x=u+v
        e.box(b,PREFIX+f"{j} 墙端锚板",frame,x,.052,2.537,.135,.139,.173)
        prism(b,e,f"{j} 深色前伸钢托",frame,x-.036,x+.036,
              ((.108,2.565),(.929,2.533),(.959,2.507),(.863,2.480),(.109,2.450)))
        for i,d in enumerate((.321,.793),1):
            e.box(b,PREFIX+f"{j}.{i} 点式玻璃夹",fix,x,d,2.593-(d-.115)*.0465,.086,.063,.046)
    b.flush()
    bpy.context.view_layer.update()
    for ob in g.objects:
        bm=bmesh.new()
        try:
            bm.from_mesh(ob.data)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            assert bm.calc_volume(signed=True)>0
            bm.to_mesh(ob.data)
        finally:
            bm.free()
        pose=ob.matrix_world.copy()
        ob.parent=root
        ob.matrix_parent_inverse=root.matrix_world.inverted()
        ob.matrix_world=pose
        ob[MARK]=True
    scene[MARK]=True
    return check_teach3_math_canopy(scene,layers)

def check_teach3_math_canopy(scene,layers):
    root,e,u=reference(scene,layers)
    group=bpy.data.collections[COL]
    parts=list(group.objects)
    assert len(parts)==17 and all(o.type=="MESH" and o.parent==root and o.get(MARK) for o in parts)
    assert len({o.data for o in parts})==17 and all(o.data.polygons and not o.hide_render and not o.hide_viewport for o in parts)
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    rays=0
    for x,d in ((-.87,.21),(-.73,.57),(-.12,.84),(.05,.40),(.65,.54),(.99,.94)):
        hit,z,_,_,ob,_=scene.ray_cast(dg,Vector(e.p(u+x,d,2.75)),Vector((0,0,-1)),distance=.22)
        expected=2.614-(d-.115)*(.044/.948)
        assert hit and ob.name==PREFIX+"连续透明玻璃板" and abs(z.z-expected)<.002,(x,d,ob,z)
        rays+=1
    for j,v in enumerate(SUPPORT,1):
        x=u+v
        hit,_,_,_,ob,_=scene.ray_cast(dg,Vector(e.p(x,.65,2.45)),Vector((0,0,1)),distance=.09)
        assert hit and ob.name==PREFIX+f"{j} 深色前伸钢托",(j,ob)
        anchor=bpy.data.objects[PREFIX+f"{j} 墙端锚板"]
        depth=[(Vector(anchor.matrix_world@q.co)-Vector((e.ax,e.ay,0))).dot(Vector((e.nx,e.ny,0))) for q in anchor.data.vertices]
        assert min(depth)<0 and max(depth)>.105,(j,depth)
        rays+=1
    # The cover cannot substitute adjacent doors/placards or its top-light, nor appear at the eastern portal.
    for k,x in (("1",u),("2",e.l*.902)):
        for y,z,label in ((.365,1.32,"黑色双开门玻璃"),(.276,2.91,"上亮窗")):
            hit,_,_,_,ob,_=scene.ray_cast(dg,Vector(e.p(x+.35,y,z)),Vector((-e.nx,-e.ny,0)),distance=.22)
            assert hit and ob.name.startswith(f"两院南侧入口 {k}（位置为照片和校图估设） · {label[0]}"),(k,label,ob)
            rays+=1
    return {"mesh_parts":17,"supports":4,"glass_panes":1,"geometric_probes":rays}

if __name__=="__main__":
    layer,out=sys.argv[sys.argv.index("--")+1:]
    with gzip.open(layer,"rt") as f: d=json.load(f)
    sc=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    print(check_teach3_math_canopy(sc,d) if sc.get(MARK) else apply_teach3_math_canopy(sc,sc.collection,d),flush=True)
    if out!="-":bpy.ops.wm.save_as_mainfile(filepath=out,compress=True,relative_remap=False)
