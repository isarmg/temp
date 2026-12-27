"""Fifteen separate grass-jointed stones visible in the 086 cube panorama.
Additive only. Dimensions estimated from existing stone and source photo.
"""
import bpy,bmesh,math,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path

COL="摇篮石前 · 草缝汀步"
OBJ="摇篮石前 · 3排5列石板（照片估设）"
P=Vector((117.40,129.38,0.0))
D=Vector((.81,-.586,0)).normalized()
U=Vector((-D.y,D.x,0))
WIDTH=.49;DEPTH=.43;UPITCH=.61;DPITCH=.58;BACK=.86
MAT=("花岗岩板暖灰","花岗岩板中性","花岗岩板浅灰")
SOURCE="校方学院路全景086/f+l近景，085/f、087/r对角确认摇篮石及草缘"

def ground(scene,pt):
    o=scene.objects["西侧 · 树下疏草"]
    inv=o.matrix_world.inverted()
    h,v,_,_=o.ray_cast(inv@Vector((pt.x,pt.y,.35)),inv.to_3x3()@Vector((0,0,-1)),distance=.8)
    assert h,pt
    return (o.matrix_world@v).z

def center(row,col):
    return P+(col-2)*UPITCH*U+(BACK+row*DPITCH)*D

def footprint(p,w,d,r):
    return [p+u*U+v*D for u,v in [(-w/2+r,-d/2),(w/2-r,-d/2),(w/2,-d/2+r),(w/2,d/2-r),(w/2-r,d/2),(-w/2+r,d/2),(-w/2,d/2-r),(-w/2,-d/2+r)]]

def apply(scene):
    if COL in scene.collection.children:return check(scene)
    assert "摇篮石 · 灰色题刻原石" in scene.objects
    dg=bpy.context.evaluated_depsgraph_get()
    verts=[];faces=[];mids=[]
    for row in range(3):
        for col in range(5):
            p=center(row,col)
            for h in footprint(p,WIDTH,DEPTH,.025)+[p]:
                hit,pt,n,i,o,m=scene.ray_cast(dg,Vector((h.x,h.y,3)),Vector((0,0,-1)))
                assert hit and o.name=="西侧 · 树下疏草",(row,col,h,getattr(o,"name",None))
            start=len(verts)
            # Slabs have true thickness, gently chamfered edges and contour follows ground.
            for w,d,rad,z in ((WIDTH,DEPTH,.025,-.026),(WIDTH,DEPTH,.025,.023),(WIDTH-.026,DEPTH-.026,.028,.039)):
                for v in footprint(p,w,d,rad):verts.append((v.x,v.y,ground(scene,v)+z))
            fl=[tuple(start+i for i in reversed(range(8)))]
            for j in range(2):
                fl.extend((start+j*8+i,start+j*8+(i+1)%8,start+(j+1)*8+(i+1)%8,start+(j+1)*8+i) for i in range(8))
            fl.append(tuple(start+16+i for i in range(8)))
            faces+=fl;mids += [(row+col*2)%len(MAT)]*len(fl)
    me=bpy.data.meshes.new(OBJ);me.from_pydata(verts,[],[tuple(reversed(f)) for f in faces]);me.update()
    for name in MAT:me.materials.append(bpy.data.materials[name])
    for f,mid in zip(me.polygons,mids):f.material_index=mid
    ob=bpy.data.objects.new(OBJ,me);col=bpy.data.collections.new(COL);scene.collection.children.link(col);col.objects.link(ob)
    ob["证据"]=SOURCE
    ob["尺寸状态"]="照片估配；3×5原图可辨；与原题刻石相对定位，尚未量测原草缘/路缘，不移旧模型"
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    col=scene.collection.children[COL]
    ob,=col.objects
    assert ob.name==OBJ and ob.type=="MESH" and len(ob.data.vertices)==360 and len(ob.data.polygons)==270
    bm=bmesh.new();bm.from_mesh(ob.data)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    seen=set();sizes=[]
    for v in bm.verts:
        if v in seen:continue
        q=[v];seen.add(v);n=0
        while q:
            x=q.pop();n+=1
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in seen:seen.add(y);q.append(y)
        sizes.append(n)
    assert sizes==[24]*15,sizes;bm.free()
    dg=bpy.context.evaluated_depsgraph_get()
    def ray(v):
        h,p,_,_,o,_=scene.ray_cast(dg,Vector((v.x,v.y,3.0)),Vector((0,0,-1)))
        assert h, v
        return p,o
    tops=0
    for row in range(3):
        for c in range(5):
            a=center(row,c)
            for u,d in [(0,0),(-.18,-.14),(-.18,.14),(.18,-.14),(.18,.14)]:
                pt,o=ray(a+u*U+d*D);assert o==ob and abs(pt.z-ground(scene,pt)-.039)<.002,(pt,o.name);tops+=1
    gaps=0
    for row in range(3):
        for c in range(4):
            p=center(row,c)+UPITCH/2*U;_,o=ray(p);assert o.name=="西侧 · 树下疏草",o.name;gaps+=1
    for row in range(2):
        for c in range(5):
            p=center(row,c)+DPITCH/2*D;_,o=ray(p);assert o.name=="西侧 · 树下疏草",o.name;gaps+=1
    # Test all nearby actual visible mesh BVHs; only underlying grass/ground
    # is intended contact. No other object's geometry is edited.
    bounds=[(min(v.co[k] for v in ob.data.vertices),max(v.co[k] for v in ob.data.vertices)) for k in range(3)]
    tree=BVHTree.FromObject(ob,dg);tested=0
    evaluated={x.original.name for x in dg.objects}
    for old in scene.objects:
        if old==ob or old.type!="MESH" or old.hide_render or old.name not in evaluated or old.name in ("西侧 · 树下疏草","OSM 校园地表"):continue
        b=[old.matrix_world@Vector(p) for p in old.bound_box]
        if any(max(p[k] for p in b)<a or min(p[k] for p in b)>z for k,(a,z) in enumerate(bounds)):continue
        eo=old.evaluated_get(dg)
        if not eo.data.polygons:continue
        oth=BVHTree.FromPolygons([eo.matrix_world@v.co for v in eo.data.vertices],[tuple(f.vertices) for f in eo.data.polygons])
        assert not tree.overlap(oth),old.name
        tested+=1
    return {"objects":1,"closed_components":len(sizes),"top_probes":tops,"open_grass_gap_probes":gaps,"nearby_meshes_compared":tested,"row_count":3,"column_count":5}

if __name__=="__main__":
    sc=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args and args[0]!="verify":
        print("PAVER_CANDIDATE",apply(sc),flush=True);bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()))
    else:print("PAVER_VERIFIED",check(sc),flush=True)
