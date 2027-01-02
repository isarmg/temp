"""B006 east entrance soffit, as seen clearly in 2025-12 and 2026-09 school photos."""
import math,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import Batches,noise_mat
from refine_teaching_5 import frame,VIEWS,STAIRS,DECK,DROP,LEVEL
COL='B006 · 东门廊抛光板底与实体分缝'
MARK='B006东门廊板底2026'
P='B006 · 东门廊 · '
# Approximate visually scaled lining, constrained by actual beam/columns.
X=(-6.64,-5.56,-4.44,-3.33,-2.22,-1.11,0.,1.11,2.22,3.33,4.44,5.56,6.64)
D=(.75,1.83,2.94,4.05,5.16,6.45)
GAP=.008
LOW=4.775
BOX=(-.095,.095,3.12,3.34)
# Keep existing pillar envelopes; conservative .01 m margin. These derive
# from native actual meshes and are checked below.
CUT=tuple((x-.573,x+.573,5.285,6.485) for x in (-6.005,-3.108,3.108,6.005))+tuple((x-.570,x+.570,.545,1.675)for x in(-5.82,5.82))

def inside(x,d,cuts=CUT):return any(a<x<b and p<d<q for a,b,p,q in cuts)
def pieces(a,b,p,q):
    # subdivisions only where they meet a column; skip fully covered cells
    xx=sorted({a,b}|{x for l,u,v,w in CUT for x in(l,u)if a<x<b and p<w and v<q})
    dd=sorted({p,q}|{d for l,u,v,w in CUT for d in(v,w)if p<d<q and a<u and l<b})
    return [(l,u,v,w)for l,u in zip(xx,xx[1:])for v,w in zip(dd,dd[1:])if not inside((l+u)/2,(v+w)/2)]
def local_axes(data):
    c,u,v=frame(data)
    return c,u,v,math.atan2(u.y,u.x)
def local(axes,p):
    c,u,v,_=axes;return((p-c).dot(u),(p-c).dot(v),p.z)
def world(axes,x,d,z):
    c,u,v,_=axes;return c+x*u+d*v+Vector((0,0,z))
def bounds(axes,o,verts=None):
    q=[local(axes,o.matrix_world@v.co)for v in (o.data.vertices if verts is None else verts)]
    return tuple(min(p[i]for p in q)for i in range(3)),tuple(max(p[i]for p in q)for i in range(3))
def simple(n,c,rough):
    m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;return m
def apply_teach5_east_soffit_2027(scene,layers):
    r,=[o for o in scene.objects if o.get('档案编号')=='B006'];assert not bpy.data.collections.get(COL) and r.get('地图ID')=='w171762249'
    axes=local_axes(layers)
    lo,hi=bounds(axes,scene.objects[P+'檐下梁']);assert all(abs(x-y)<.002 for x,y in zip(lo+hi,(-6.6965,.0295,4.804,6.6965,6.6305,5.106))), (lo,hi)
    col=bpy.data.collections.new(COL);r.users_collection[0].children.link(col)
    col['证据']='2026-09-23学院315736原照及2025-12-13实景297156：实体分板、抛光反射、中部小方盒。反射校名不是第二块牌。'
    col['精度']='按原檐下梁、四方柱与内墩拟合。板材物种/厂牌、准确板距和小盒用途均未测；不改旧灯、门柱、台阶与院名。'
    mat=noise_mat('教5东门廊 · 抛光浅暖色板（实景反射）','b1a28c','d5c8b0',.19,5,55,.00018,0)
    p=mat.node_tree.nodes['Principled BSDF'];p.inputs['Coat Weight'].default_value=.50;p.inputs['Coat Roughness'].default_value=.12;p.inputs['IOR'].default_value=1.52
    grout=simple('教5东门廊 · 实体暗分缝背底',(.16,.133,.108),.69)
    housing=simple('教5东门廊 · 小方盒外壳',(.78,.73,.65),.52);lens=simple('教5东门廊 · 小方盒底面',(.87,.84,.76),.47)
    b=Batches(col);cnt=0;area=0.
    def box(n,m,a,c,p,q,z0,z1):
        w=world(axes,(a+c)/2,(p+q)/2,(z0+z1)/2)
        b.box('教5东门廊实景 · '+n,m,*w,c-a,q-p,z1-z0,axes[-1])
    # Backing behind physical 8mm seams. No projected decals, no reflected glyph copies.
    for i,(a,c,p,q)in enumerate(pieces(X[0],X[-1],D[0],D[-1])):
        box('石板分缝实体背底',grout,a,c,p,q,LOW+.006,4.807)
    for i,(a,c)in enumerate(zip(X,X[1:])):
        for j,(p,q)in enumerate(zip(D,D[1:])):
            for k,(l,u,v,w)in enumerate(pieces(a+GAP/2,c-GAP/2,p+GAP/2,q-GAP/2)):
                if u-l<.025 or w-v<.025:continue
                # Multiple split solids inside a panel share its editable object.
                box(f'独立抛光板 {i+1:02d}-{j+1:02d}',mat,l,u,v,w,LOW,4.805);cnt+=1;area+=(u-l)*(w-v)
    # Small central component visible in both years; do not infer function/emit.
    a,c,p,q=BOX;box('中部可见小方盒外壳',housing,a,c,p,q,LOW-.065,LOW+.003)
    box('中部可见小方盒底片',lens,a+.014,c-.014,p+.018,q-.018,LOW-.071,LOW-.062)
    for o in b.flush():
        w=o.matrix_world.copy();o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted();o.matrix_world=w;o[MARK]=True
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
    col['实际板分割数']=cnt;col['实体板面积m2']=area;bpy.context.view_layer.update();return check_teach5_east_soffit_2027(scene,layers)

def check_teach5_east_soffit_2027(scene,layers):
    r,=[o for o in scene.objects if o.get('档案编号')=='B006'];axes=local_axes(layers);s=bpy.data.collections[COL]
    obs=list(s.objects);assert len(obs)>=60 and all(o.type=='MESH'and o.parent==r and o.get(MARK)and not o.get('立面归属')for o in obs)
    mat=bpy.data.materials['教5东门廊 · 抛光浅暖色板（实景反射）'];p=mat.node_tree.nodes['Principled BSDF'];assert .17<p.inputs['Roughness'].default_value<.21 and p.inputs['Coat Weight'].default_value>.4
    area=0;solid=0
    for o in obs:
        bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0,o.name;bm.free()
        if '独立抛光板'not in o.name:continue
        for i in range(0,len(o.data.vertices),8):
            lo,hi=bounds(axes,o,o.data.vertices[i:i+8]);assert abs(lo[2]-LOW)<.00015 and abs(hi[2]-4.805)<.00015
            assert all(min(hi[0],b)-max(lo[0],a)<.00015 or min(hi[1],q)-max(lo[1],p)<.00015 for a,b,p,q in CUT),o.name
            area+=(hi[0]-lo[0])*(hi[1]-lo[1]);solid+=1
    assert abs(area-s['实体板面积m2'])<.01
    dg=bpy.context.evaluated_depsgraph_get();up=Vector((0,0,1));tiles=seams=old=central=0
    def hit(x,d):
        ok,p,normal,j,o,_=scene.ray_cast(dg,world(axes,x,d,LOW-.31),up,distance=.37);assert ok,(x,d);return p,o
    for i,(a,b)in enumerate(zip(X,X[1:])):
        for j,(l,u)in enumerate(zip(D,D[1:])):
            x,d=(a+b)/2,(l+u)/2
            if inside(x,d) or d<1.68 and abs(x)>5.25 or d>5.28 and inside(x,d)or abs(d-2.502)<.33 and any(abs(x-t)<.32 for t in(-4.4,-1.75,1.75,4.4)):continue
            if BOX[0]<x<BOX[1] and BOX[2]<d<BOX[3]:continue
            p,o=hit(x,d);assert o.get(MARK)and '独立抛光板'in o.name and abs(p.z-LOW)<.00012,(x,d,o.name);tiles+=1
    for x in X[1:-1]:
        for d in(2.22,4.53):
            if inside(x,d)or abs(d-2.502)<.33 and any(abs(x-t)<.32 for t in(-4.4,-1.75,1.75,4.4)):continue
            p,o=hit(x,d);assert o.get(MARK)and '分缝实体背底'in o.name and abs(p.z-(LOW+.006))<.00012,(x,d,o.name);seams+=1
    for x in(-4.4,-1.75,1.75,4.4):
        p,o=hit(x,2.502);assert o.name==P+'檐下方灯'and abs(p.z-4.7665)<.00015,(x,o.name,p.z);old+=1
    for x,d in((0.,3.23),(.043,3.25),(-.043,3.20)):
        p,o=hit(x,d);assert o.get(MARK)and '底片'in o.name and abs(p.z-(LOW-.071))<.00015;central+=1
    letters=[o for o in r.children if o.type=='CURVE'and o.get('字序')]
    seen=0
    for o in letters:
        eye=Vector(VIEWS['teaching5-name'][1])
        def sight(q):
            ray=q-eye;return scene.ray_cast(dg,eye,ray.normalized(),distance=ray.length+.055)[4]
        assert any(sight(o.matrix_world@p.co.xyz)==o for line in o.data.splines for p in line.points),o.name;seen+=1
    assert seen==11
    # Old template attachments can be viewport-visible while hidden in render.
    # Use the actual native tread mesh as the original check_teaching_5 does;
    # separately prove every new lining mesh is far clear of tread volume.
    for ob in obs:
        lo,hi=bounds(axes,ob);assert hi[1]<DECK-.10 and lo[2]>4.69
    tread=scene.objects[P+'浅石踏步']
    tree=BVHTree.FromPolygons([tread.matrix_world@q.co for q in tread.data.vertices],[tuple(f.vertices)for f in tread.data.polygons])
    stair=0;hidden_view_hits=0
    known_hidden={r.name+' · trim',r.name+' · brick'}
    for x in(-5.,0.,5.):
        for j in range(STAIRS):
            d=DECK+(j+.5)*.373;p,n,k,dist=tree.ray_cast(world(axes,x,d,2.),-up,2.1)
            assert p is not None and n.z>.99 and abs(p.z-(LEVEL-j*DROP))<.0002;stair+=1
            # Scene must also reach the native tread after skipping only the
            # exact two old archive attachments hidden in rendering.
            start=world(axes,x,d,2.)
            for _ in range(12):
                yes,q,nn,k,o,_m=scene.ray_cast(dg,start,-up,distance=max(.001,start.z+.10));assert yes
                if o==tread:
                    assert abs(q.z-p.z)<.0002;break
                assert j==STAIRS-1 and o.name in known_hidden and o.parent==r and o.hide_render and not o.get(MARK),(x,j,o.name)
                hidden_view_hits+=1;start=q-up*.00035
            else:raise AssertionError('tread occluded')
    return {'closed_editable_meshes':len(obs),'closed_panel_segments':solid,'area_m2':round(area,2),'panel_probes':tiles,'seam_probes':seams,'old_lights':old,'central_box_probes':central,'old_visible_letters':seen,'old_step_rays':stair,'old_render_hidden_view_hits':hidden_view_hits}
