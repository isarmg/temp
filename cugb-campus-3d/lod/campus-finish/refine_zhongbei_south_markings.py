"""Add the separately observed guide paint south of the Yaolan crossing."""
from bisect import bisect_right
from math import ceil
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL = "中北路南口 · 黄白导向标线"
BASIS = "校方 085/6664833/l，086/6664832/b；Google/Esri 34007 原生 z19 row198504 col431579"
# Transferred from the image using the same origin as the south zebra stripes.
# Southern cutoff is the end of this evidence patch, not the actual paint's end.
AXIS = ((89.60, 131.14), (93.61, 130.99), (97.61, 130.88),
        (101.61, 130.73), (105.61, 130.60), (107.55, 130.58))
STEPS = ((89.60, 105.75), (105.75, 107.55))
TARGETS = ("中北路", "摇篮路口 · 过街落坡 · 南")
STRIPES = (("西外白线", -.50, .16, False), ("西内黄线", -.22, .16, True),
           ("东内黄线", .20, .16, True), ("东外白线", .48, .16, False))
CAP = "白线横向封端"


def x_at(y):
    i = max(0, min(len(AXIS)-2, bisect_right([v[0] for v in AXIS], y)-1))
    a,x = AXIS[i]
    b,z = AXIS[i+1]
    return x+(z-x)*(y-a)/(b-a)


def local_surface(scene):
    # One evaluated, world-coordinate BVH for the full 20 m clipping window.
    # The rays see all local geometry, not just the expected pavement names.
    bounds=((129.,132.2),(89.4,109.15),(-.055,.45))
    def overlaps(p):
        return all(min(q[i] for q in p)<=hi and max(q[i] for q in p)>=lo
                   for i,(lo,hi) in enumerate(bounds))
    dg=bpy.context.evaluated_depsgraph_get()
    verts=[];faces=[];owners=[]
    for o in scene.objects:
        if o.type!="MESH" or o.hide_render or not o.visible_get():continue
        if not overlaps([o.matrix_world@Vector(p) for p in o.bound_box]):continue
        ev=o.evaluated_get(dg)
        data=ev.data
        mv=[ev.matrix_world@p.co for p in data.vertices]
        idx={}
        for poly in data.polygons:
            ids=tuple(poly.vertices)
            if not overlaps([mv[k] for k in ids]):continue
            pv=[]
            for k in ids:
                if k not in idx:
                    idx[k]=len(verts);verts.append(mv[k])
                pv.append(idx[k])
            faces.append(pv);owners.append(o)
    assert faces
    tree=BVHTree.FromPolygons(verts,faces)
    def ray(x,y):
        p,n,i,t=tree.ray_cast(Vector((x,y,.45)),Vector((0,0,-1)),.5)
        assert p is not None,(x,y,"no pavement")
        return owners[i],p.z
    return ray


def mat(name,color):
    m=bpy.data.materials.get(name)
    if m is None:
        m=bpy.data.materials.new(name);m.diffuse_color=(*color,1)
        m.roughness=.78
    return m


def apply_zhongbei_south_markings(scene):
    if COL in bpy.data.collections:
        assert len(bpy.data.collections[COL].objects)==5
        return
    assert scene == bpy.context.scene
    ray=local_surface(scene)
    def surface(x,y,segment):
        # Sample just inside each separate supporting slab at the small joint.
        yy=y+(-.0001 if segment==0 else .0001) if abs(y-105.75)<1e-6 else y
        o,z=ray(x,yy)
        assert o.name in TARGETS and .048<z<.066,(o.name,x,yy,z)
        return z+.0022
    plan={}
    for name,offset,w,yl in STRIPES:
        vv=[];ff=[]
        for seg,(a,end) in enumerate(STEPS):
            b=end-.079 if seg==1 and not yl else end-.115 if seg==1 else end
            count=ceil((b-a)/.30)
            for i in range(count+1):
                y=a+(b-a)*i/count
                for t in (-.5,.5):
                    x=x_at(y)+offset+t*w
                    vv.append((x,y,surface(x,y,seg)))
                if i:
                    k=len(vv)-4;ff.append((k,k+1,k+3,k+2))
        plan[name]=vv,ff,yl
    yy=AXIS[-1][0];vv=[]
    for off,y in ((-.58,yy-.079),(.56,yy-.079),(.56,yy+.083),(-.58,yy+.083)):
        x=x_at(y)+off
        vv.append((x,y,surface(x,y,1)))
    plan[CAP]=vv,[(0,1,2,3)],False
    coll=bpy.data.collections.new(COL);scene.collection.children.link(coll)
    for label,(v,f,yl) in plan.items():
        name=COL+" · "+label
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f)
        mesh.update()
        assert not mesh.validate(verbose=False)
        mesh.materials.append(mat("南口实景旧黄漆" if yl else "南口实景白漆",
                                  (.86,.55,.10) if yl else (.88,.87,.79)))
        o=bpy.data.objects.new(name,mesh);coll.objects.link(o)
        o["实景依据"]=BASIS
        o["摇篮路口 · 航影标线"]=BASIS


def check_zhongbei_south_markings(scene):
    assert scene==bpy.context.scene
    coll=bpy.data.collections[COL]
    assert len(coll.objects)==5
    ray=local_surface(scene)
    checked=0
    for n,off,w,yl in STRIPES:
        o=coll.objects[COL+" · "+n]
        assert o.type=="MESH" and o.visible_get() and o["实景依据"]==BASIS
        assert bool("黄" in o.data.materials[0].name)==yl
        for j in range(66):
            y=89.67+j*.268
            for a in (-.026,.026):
                hit,z=ray(x_at(y)+off+a,y)
                assert hit==o and .055<z<.067,(n,x_at(y)+off,y,hit.name,z)
                checked+=1
    for j in range(13):
        x=x_at(107.58)-.52+j*.085
        o,z=ray(x,107.58)
        assert o.name==COL+" · "+CAP,(x,o.name,z)
        checked+=1
    # No paint in the median gaps, beyond the selected patch or over a zebra.
    for y in (89.67,93,96,101,104,106.5):
        for dx in (-.36,-.01,.34):
            o,_=ray(x_at(y)+dx,y)
            assert o.name in TARGETS,(o.name,dx,y)
            checked+=1
    for y in (89.45,107.72,108.50,109.):
        o,_=ray(x_at(y),y)
        assert not o.name.startswith(COL)
        checked+=1
    assert len(bpy.data.scenes)==22
    return {"paint_meshes":5,"probes":checked,"local_painted_length_m":17.95}


if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args and args[0]!="verify":
        out=Path(args[0]).resolve()
        assert out!=Path(bpy.data.filepath).resolve()
        apply_zhongbei_south_markings(bpy.context.scene)
        print(check_zhongbei_south_markings(bpy.context.scene),flush=True)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    else:
        print("SOUTH MARKING REOPEN",check_zhongbei_south_markings(bpy.context.scene),flush=True)
