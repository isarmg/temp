"""Non-destructive B007 north central recess; two dates + confirmed north-court return.

The original OSM rectangle/mesh, facade additions and roof fittings remain intact.
No claim about the still occluded north window grid, ground doors or exact dimensions.
"""
from pathlib import Path
import sys
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_b007_roof import frame, check_b007_roof
from refine_teaching_1 import Front, deps, glass_panel

COL='B007 · 教1楼 · 北侧实见中段退进与西内返墙'
MOD='B007 北中段退进 · 保留原矩形档案'
MARK='B007 北进深实证'
# Relative roof boundaries in versions 49999, 12718: western shoulder around .15,
# eastern .85; recess approximately fifth of original width. Nominal model fit.
A,B,V=.15,.85,.82
PHOTO='https://www.cugb.edu.cn/u/cms/www/202609/30201226a6pp.jpg'
NEWS='https://www.cugb.edu.cn/xynews/52393.jhtml'
TILE='https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/'

def make_box(scene,c,root,sw,east,north,z,uv):
    a,b,v0,v1=uv
    pts=[sw+u*east+v*north for u,v in ((a,v0),(b,v0),(b,v1),(a,v1))]
    name='B007 · 北中段退进原始可编辑切除体（仅修改器）'
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(p.x,p.y,h) for h in (-.4,z+.4) for p in pts],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    mesh.update()
    cutter=bpy.data.objects.new(name,mesh);c.objects.link(cutter)
    cutter[MARK]=True;cutter.display_type='WIRE';cutter.hide_render=True;cutter.hide_set(True)
    cutter['说明']='可逆差集操作；不是实体建筑、入口或设备。原楼体档案、底图和全部原始顶点保留。'
    mod=root.modifiers.new(MOD,'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    return cutter


def apply_b007_north_recess(scene,parent,layers):
    root,sw,east,north,top=frame(scene,layers)
    assert COL not in bpy.data.collections and MOD not in root.modifiers
    c=bpy.data.collections.new(COL); (parent or scene.collection).children.link(c)
    c['关联楼体']='B007 / w171762553'
    c['依据']='Wayback 49999、12718 同位屋缘；2026年9月30日北后勤小院实景正交折墙及可辨西返墙窗。'
    c['来源']=NEWS+' ; '+PHOTO+' ; '+TILE+'49999/19/198500/431583 ; '+TILE+'12718/19/198500/431583'
    c['边界']='仅调整北中段实际退进；保留南、东西外立面，屋顶主体标高及三处已建凸件。西返墙两道照片中可辨窗格估配，不虚构其他窗序、门、完整内部和平房。'
    cutter=make_box(scene,c,root,sw,east,north,top,(A,B,V,1.10))
    # Camera is looking along the north courtyard with the four-storey building
    # on its left (south) and the low red row to the right (north), i.e. west.
    # Therefore its facing transverse wall is the western wing's east return.
    p=sw+A*east+V*north; q=sw+A*east+north
    e=Front(p.xy,q.xy)
    assert e.n.x>.998 and 4.4<e.w<4.6
    _,Batches,_=deps();g=Batches(c)
    named={'brick':'教1旧暖红砖','cement':'教1浅青灰窗框','cement_light':'教1浅灰嵌板','shadow':'教1压花浅板暗边','glass':'低对比青蓝反射','opening':'窗口旧槽阴影','frame':'铝窗扇与雨管','foot':'教1灰石勒脚'}
    m={k:bpy.data.materials[v] for k,v in named.items()}
    # Window axis lies in the inner half of the short return, bordered by a
    # substantially wider plain brick pier on the north side. Full lower/upper
    # aperture positions remain hidden/cropped; these two complete rows are read.
    u=e.w*.35
    e.box(g,'B007西内返墙 · 暖砖面',m['brick'],e.w/2,.025,(top+.045)/2,e.w-.08,.058,top-.045)
    e.box(g,'B007西内返墙 · 浅灰竖向窗带',m['cement'],u,.096,7.01,1.60,.158,6.3)
    for z in (5.04,8.09):
        glass_panel(e,g,m,'B007西内返墙 · 可辨上部窗',u,z,1.33,1.53,.217)
        # Raised profiles below both complete window rows in the visible band.
        e.capsule(g,'B007西内返墙 · 圆角窗裙暗边',m['shadow'],u,.183,z-1.18,1.36,.59,.024)
        e.capsule(g,'B007西内返墙 · 浅色圆角窗裙芯',m['cement_light'],u,.202,z-1.18,1.26,.48,.029)
    # Visible grey waist strip from the dated yard photograph; extends across
    # the short return only, never across the unresolved main north wall.
    e.box(g,'B007西内返墙 · 浅灰首层腰带',m['cement_light'],e.w/2,.125,3.53,e.w-.08,.230,.33)
    # A single continuous pale rain pipe is visible immediately beside the window band.
    x=u+.87
    e.tube(g,'B007西内返墙 · 浅竖管',m['frame'],(x,.19,3.74),(x,.19,top-.32),.043)
    for part in g.flush():
        part[MARK]=True;part['关联楼体']='B007';part['证据']=PHOTO
        part['尺度说明']='西内返墙轴及尺寸为屋缘和实景照片保守配合，不是测绘。'
    bpy.context.view_layer.update()
    return {'editable_new':len(c.objects)-1,'editable_cutter':1,'recess_depth_m':round(north.length*(1-V),3),'recess_length_m':round(east.length*(B-A),3)}


def _bvh(root,dg):
    ob=root.evaluated_get(dg); me=ob.to_mesh()
    vs=[ob.matrix_world@v.co for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons]
    tree=BVHTree.FromPolygons(vs,fs);bm=bmesh.new();bm.from_mesh(me)
    assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume())>1000
    volume=abs(bm.calc_volume());bm.free();ob.to_mesh_clear()
    return tree,volume


def check_b007_north_recess(scene,layers):
    root,sw,east,north,top=frame(scene,layers)
    c=bpy.data.collections[COL]
    mod=root.modifiers[MOD]; cutter=mod.object
    assert mod.type=='BOOLEAN' and mod.operation=='DIFFERENCE' and mod.solver=='EXACT' and mod.show_viewport and mod.show_render
    assert cutter in list(c.objects) and cutter.hide_render and cutter.hide_get() and len(cutter.data.vertices)==8
    assert len(root.data.vertices)==8 and len(root.data.polygons)==8
    vis=[o for o in c.objects if o!=cutter]
    assert all(o.type=='MESH' and o.get(MARK) and not o.hide_render and not o.hide_viewport and not o.modifiers and not o.parent for o in vis)
    assert len(vis)>=10
    dg=scene.view_layers[0].depsgraph
    tree,vol=_bvh(root,dg)
    # The archive footprint is a nearly, not mathematically exact, parallelogram.
    # Integrate volume using its actual polygon and affine clipping against the cutter
    # rather than assuming that the fourth corner equals se+north.
    det=east.x*north.y-east.y*north.x
    row=next(b for b in layers['buildings'] if b['archive_code']=='B007')
    poly=[]
    for xy in row['polygon'][0]:
        d=Vector((*xy,0))-sw
        poly.append(((d.x*north.y-d.y*north.x)/det,(east.x*d.y-east.y*d.x)/det))
    def clip(points,axis,k,sign):
        out=[]
        for a,b in zip(points,points[1:]+points[:1]):
            aa=sign*(a[axis]-k);bb=sign*(b[axis]-k)
            if aa>=0:out.append(a)
            if (aa>=0)!=(bb>=0):
                t=aa/(aa-bb);out.append(tuple(x+t*(y-x) for x,y in zip(a,b)))
        return out
    def area(points):return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))*det/2)
    notch=clip(clip(clip(poly,0,A,1),0,B,-1),1,V,1)
    expected=(area(poly)-area(notch))*13.25
    assert abs(vol-expected)<.07,(vol,expected)
    def p(u,v,z):return sw+u*east+v*north+Vector((0,0,z))
    up=Vector((0,0,1));removed=kept=0
    for iu in range(1,31):
        u=A+(B-A)*iu/31
        for iv in range(1,8):
            v=V+(1-V)*iv/8
            assert tree.ray_cast(p(u,v,top+2),-up,top+3)[0] is None,(u,v)
            removed+=1
    for i in range(1,50):
        u=i/50
        for v in (.12,.4,.72,.80):
            hit=tree.ray_cast(p(u,v,top+2),-up,3.)[0]
            assert hit is not None and abs(hit.z-top)<.002,(u,v,hit)
            kept+=1
    for u in (.015,.04,.09,.135,.865,.91,.96,.985):
        for v in (.86,.91,.97):
            hit=tree.ray_cast(p(u,v,top+2),-up,3.)[0]
            assert hit is not None and abs(hit.z-top)<.002,(u,v)
            kept+=1
    # All three vertical cut planes must exist, and the central wall is behind
    # the original north edge by the fitted depth. Both wings remain full-height.
    walls=0
    e,n=east.normalized(),north.normalized()
    for v in (.84,.88,.92,.96,.985):
        for z in (2.,5.,8.,11.,12.7):
            for u,du,dir in ((A+.01,A,-e),(B-.01,B,e)):
                hit=tree.ray_cast(p(u,v,z),dir,2.)[0]
                assert hit is not None and (hit-p(du,v,z)).length<.003,(u,v,z,hit)
                walls+=1
    for u in (.18,.22,.35,.50,.65,.77,.82):
        for z in (2.,5.,8.,11.,12.7):
            hit=tree.ray_cast(p(u,V+.04,z),-n,2.)[0]
            assert hit is not None and (hit-p(u,V,z)).length<.003,(u,z,hit)
            walls+=1
    # Check two visible rows in the actual evaluated scene, not merely metadata.
    f=Front((sw+A*east+V*north).xy,(sw+A*east+north).xy)
    u=f.w*.35; window_rays=0
    vv=[];ff=[];names=[]
    for ob in vis:
        ev=ob.evaluated_get(dg);me=ev.to_mesh();k=len(vv)
        vv.extend(ev.matrix_world@v.co for v in me.vertices)
        ff.extend(tuple(k+j for j in face.vertices) for face in me.polygons)
        names.extend([ob.name]*len(me.polygons));ev.to_mesh_clear()
    patches=BVHTree.FromPolygons(vv,ff)
    for z in (5.04,8.09):
        for dx in (-.32,.32):
            for dz in (-.28,.11):
                h,_,i,_=patches.ray_cast(f.p(u+dx,1.1,z+dz),-f.n,1.15)
                assert h is not None and '窗面玻璃' in names[i],(z,dx,dz,names[i] if i is not None else None)
                window_rays+=1
    for o in vis:
        for v in o.data.vertices:
            t=o.matrix_world@v.co; delta=t-sw
            U=delta.dot(e)/east.length; W=delta.dot(n)/north.length
            assert A-.003<U<A+.015 and V-.003<W<1.001 and .035<t.z<top+.01,(o.name,tuple(t))
    return {'visible_meshes':len(vis),'editable_hidden_cutter':1,'removed_roof_probes':removed,'retained_roof_probes':kept,'recess_wall_probes':walls,'visible_window_rays':window_rays,'evaluated_volume_m3':round(vol,3),'previous_roof':check_b007_roof(scene,layers)}
