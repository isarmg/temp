"""Verify a saved Miaoyuan north approach, optionally against its official baseline."""
import array, hashlib, math, pathlib, sys
import bmesh
import bpy
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import refine_miaoyuan_north_walk as p

def state(scene,omit=()):
    s={}
    meshes={}
    for o in scene.objects:
        if o.name in omit:continue
        f=""
        if o.type=="MESH":
            m=o.data; key=m.as_pointer()
            if key not in meshes:
                h=hashlib.sha256()
                for part,k,t,d in ((m.vertices,'co','f',3),(m.edges,'vertices','i',2),(m.loops,'vertex_index','i',1),
                                    (m.polygons,'loop_total','i',1),(m.polygons,'material_index','i',1)):
                    a=array.array(t,[0])*(d*len(part))
                    part.foreach_get(k,a)
                    h.update(len(part).to_bytes(8,'little'));h.update(a)
                h.update(repr([ma.name if ma else None for ma in m.materials]).encode())
                meshes[key]=h.hexdigest()
            f=meshes[key]
        s[o.name]=(o.type,f,tuple(round(x,6) for row in o.matrix_world for x in row),
                   tuple(sorted(c.name for c in o.users_collection)),o.hide_render,o.hide_viewport,
                   o.parent.name if o.parent else "",tuple((m.name,m.type,m.show_render,m.show_viewport) for m in o.modifiers))
    return s

def verify_miaoyuan_north_walk(scene):
    c=bpy.data.collections.get(p.COL)
    assert c is not None and set(o.name for o in c.objects)=={p.WALK,*p.EDGES}
    a,f,at,gt,pt=p.indexes(scene)
    v,faces,foot=p.mesh_tree(scene.objects[p.WALK])
    bm=bmesh.new()
    try:
        bm.from_mesh(scene.objects[p.WALK].data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>12.
    finally:bm.free()
    deg=bpy.context.evaluated_depsgraph_get()
    count=0; cross=0; gap=0; seam=0; edge_count=0
    for i in range(41):
        j=(i+.5)/41.
        y=p.lerp(p.Y0,p.Y1,j)
        x,_=p.seam_profile(a,f,at,y)
        for dx in (.006,.013):
            o,*_=p.cast(at,x+dx,y)
            q,n,*_=p.cast(foot,x+dx,y)
            assert o and q and -.0003 < q.z-o.z<.005,(x+dx,y,o,q)
            seam+=1
        px,py,pz=p.point(a,f,at,gt,pt,.21,j)
        q,n,*_=p.cast(foot,px,py)
        assert q and abs(q.z-pz)<.003 and n.z>.984,(px,py,q,pz)
        seam+=1
    for i in range(216):
        x=p.X0+(p.XMAX-p.X0)*(i+.5)/216.
        cent,w=p.pavement_at(x)
        for j in (.014,.073,.22,.38,.50,.62,.78,.927,.986):
            y=cent+(j-.5)*w
            base=p.natural_z(gt,pt,x,y)
            pos,n,*_=p.cast(foot,x,y)
            assert pos and (base<=pos.z<=p.ZC+.002) and n.z>.94,(x,y,base,pos,n)
            underside,normal,*_=foot.ray_cast(Vector((x,y,-.5)),Vector((0,0,1)),1)
            assert underside and underside.z<base and normal.z<-.95,(x,y,base,underside,normal)
            count+=1
        for y in (cent-w/2-.065,cent+w/2+.065):
            assert p.cast(foot,x,y)[0] is None,(x,y,'walk beyond expected edge')
            cross+=1
        if i%3==0:
            for j in (.023,.08,.23,.38,.50,.62,.77,.92,.977):
                y=cent+(j-.5)*w
                has,where,_,_,ob,_=scene.ray_cast(deg,(x,y,1.65),(0,0,-1),distance=2.)
                assert has and ob.name in (p.WALK,*p.EDGES),(x,y,str(ob),str(where))
                gap+=1
    # A foliage branch can hang over pavement without landing a vertex inside
    # it. Test the complete projected width on 0.13 m stations wherever the
    # existing live hedge is closest to this walk.
    close_hedge=0
    for i in range(142):
        x=391.1+i*.13
        cy,w=p.pavement_at(x)
        for j in (.017,.052,.084,.116,.15):
            y=cy+(j-.5)*w
            has,where,_,_,ob,_=scene.ray_cast(deg,(x,y,1.65),(0,0,-1),distance=2.)
            assert has and ob.name in (p.WALK,*p.EDGES),(x,y,str(ob),str(where))
            close_hedge+=1
    for k,o in enumerate(p.EDGES):
        tree=p.mesh_tree(scene.objects[o])[2]
        for i in range(64):
            x=p.X0+(408.86-p.X0)*(i+.5)/64
            cy,w=p.pavement_at(x)
            y=cy+(-1. if k==0 else 1.)*(w/2-.075)
            q,n,*_=p.cast(tree,x,y)
            b,_,_,_=p.cast(foot,x,y)
            assert q and b and n.z>.96 and .001<q.z-b.z<.006,(x,y,b,q,n)
            edge_count+=1
    guard=((360,271),(360,280.2),(380,267.5),(377,279.5),(395,269.4),(395,279.6),(414,275.2),(424,276.),
           (354.4,282.4),(400,281.),(408,278.9),(389,246.3))
    for x,y in guard:
        assert p.cast(foot,x,y)[0] is None,(x,y,'unverified region has been edited')
    print("MIAOYUAN NORTH REOPEN",dict(surfaces=count,seam=seam,open_lane=gap,edge_checks=edge_count,
                bounds=cross,hedge_clearance=close_hedge,offsite=len(guard),length=round(p.XMAX-min(vv.x for vv in v),2)),flush=True)
    return tuple(o.name for o in c.objects)

if __name__=="__main__":
    scene=bpy.context.scene
    patch=verify_miaoyuan_north_walk(scene)
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args:
        voted=state(scene,patch)
        bpy.ops.wm.open_mainfile(filepath=str(pathlib.Path(args[0]).resolve()))
        old=state(bpy.context.scene)
        assert old==voted,sorted(k for k in set(old)|set(voted) if old.get(k)!=voted.get(k))[:30]
        print(f"{len(old)} pre-existing Blender objects unchanged, including prior streets, buildings and trees",flush=True)
