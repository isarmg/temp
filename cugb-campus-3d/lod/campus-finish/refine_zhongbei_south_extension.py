"""Observed four-line guide paint continuation east of B028; no pavement change."""
from bisect import bisect_right
from math import ceil
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_zhongbei_south_markings import STRIPES,mat,COL as OLD,x_at as old_x_at

GROUP="中北路南延 · 四线"
SOURCE="2023 校方 69066646/l、69064699/f；Esri Wayback 12718/34007 z19 x431579 y198504/198505"
# Conservative interval, ends not asserted as exact paint termini. Interpolated
# aerial trace using prior crossing registration; +0.17m near join residual.
AXIS=((54.6,132.025),(62.84,131.86),(71.966,131.58),(81.091,131.42),(89.599,131.14))
Y0,Y1=AXIS[0][0],AXIS[-1][0]
ROAD="中北路"

def x_at(y):
    i=max(0,min(len(AXIS)-2,bisect_right([a for a,b in AXIS],y)-1))
    a,x=AXIS[i];b,z=AXIS[i+1]
    return x+(z-x)*(y-a)/(b-a)

def local_surface(scene):
    bounds=((129.8,133.1),(Y0-.3,90.0),(-.055,.45))
    def overlap(p):
        return all(min(q[i] for q in p)<=hi and max(q[i] for q in p)>=lo for i,(lo,hi) in enumerate(bounds))
    dg=bpy.context.evaluated_depsgraph_get()
    vv=[];ff=[];owners=[]
    for o in scene.objects:
        if o.type!="MESH" or o.hide_render or not o.visible_get():continue
        if not overlap([o.matrix_world@Vector(p) for p in o.bound_box]):continue
        e=o.evaluated_get(dg);v=[e.matrix_world@p.co for p in e.data.vertices];idx={}
        for poly in e.data.polygons:
            ids=tuple(poly.vertices)
            if not overlap([v[k] for k in ids]):continue
            face=[]
            for k in ids:
                if k not in idx:idx[k]=len(vv);vv.append(v[k])
                face.append(idx[k])
            ff.append(face);owners.append(o)
    assert ff
    tree=BVHTree.FromPolygons(vv,ff)
    def ray(x,y):
        q,n,i,t=tree.ray_cast(Vector((x,y,.45)),Vector((0,0,-1)),.50)
        assert q is not None,(x,y)
        return owners[i],q.z
    return ray

def objname(n):return GROUP+" · "+n

def apply(scene):
    assert scene==bpy.context.scene and not bpy.data.collections.get(GROUP)
    assert bpy.data.collections.get(OLD)
    assert abs(x_at(Y1)-old_x_at(89.60))<.000001
    ray=local_surface(scene)
    surfaces=[]
    for name,offset,w,yl in STRIPES:
        v=[];f=[]
        count=ceil((Y1-Y0)/.25)
        for i in range(count+1):
            y=Y0+(Y1-Y0)*i/count
            for sign in (-.5,.5):
                x=x_at(y)+offset+sign*w
                hit,z=ray(x,y)
                assert hit.name==ROAD and .048<z<.066,(hit.name,x,y,z)
                v.append((x,y,z+.0022))
            if i:
                k=len(v)-4;f.append((k,k+1,k+3,k+2))
        surfaces.append((name,v,f,yl))
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c["依据"]=SOURCE
    c["范围"]="实景支持的保守连续35米段；不推测南端界线、车道净宽、停车管理或施工尺寸。"
    for n,v,f,yl in surfaces:
        label=objname(n);mesh=bpy.data.meshes.new(label);mesh.from_pydata(v,[],f);mesh.update()
        assert not mesh.validate(verbose=False)
        mesh.materials.append(mat("南口实景旧黄漆" if yl else "南口实景白漆",(.86,.55,.10) if yl else (.88,.87,.79)))
        o=bpy.data.objects.new(label,mesh);c.objects.link(o);o["实景依据"]=SOURCE
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    assert scene==bpy.context.scene
    c=bpy.data.collections[GROUP];assert len(c.objects)==4
    ray=local_surface(scene);n=gap=old=0
    for label,off,w,yl in STRIPES:
        o=c.objects[objname(label)]
        assert o.visible_get() and o["实景依据"]==SOURCE
        assert bool("黄" in o.data.materials[0].name)==yl
        # independently check actual old road support with a road-only BVH.
        road=scene.objects[ROAD]
        e=road.evaluated_get(bpy.context.evaluated_depsgraph_get())
        t=BVHTree.FromPolygons([e.matrix_world@v.co for v in e.data.vertices],[tuple(p.vertices) for p in e.data.polygons])
        for j in range(140):
            y=Y0+.08+(Y1-Y0-.16)*j/139
            for a in (-.028,.028):
                x=x_at(y)+off+a;p,z=ray(x,y)
                q=t.ray_cast(Vector((x,y,.45)),Vector((0,0,-1)),.50)[0]
                assert p==o and q is not None and abs(z-q.z-.0022)<.00015,(label,x,y,p.name,z,q)
                n+=1
        for y in (Y0-.12,Y1+.15):
            x=x_at(y)+off;p,z=ray(x,y)
            if y<Y0:assert p.name==ROAD,(y,p.name)
            else:assert p.name==OLD+" · "+label,(y,p.name)
            old+=1
    for j in range(70):
        y=Y0+.15+(Y1-Y0-.30)*j/69
        for off in (-.36,-.01,.34,-.75,.75):
            p,z=ray(x_at(y)+off,y)
            assert p.name==ROAD,(off,y,p.name)
            gap+=1
    assert abs(x_at(Y1)-old_x_at(89.60))<1e-6
    return {"new_paint_meshes":4,"nominal_visible_extension_m":round(Y1-Y0,3),"paint_and_support_probes":n,"unpainted_gap_and_side_probes":gap,"old_join_and_south_controls":old}
