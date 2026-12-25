"""Summer plaza: continuous level surface in lieu of unsupported physical tile fragments.
Only approved V3 scope: main Summer Plaza and existing 098 stair approach.
Original meshes are hidden, unchanged, recoverable. No image/UV texture assets.
"""
import bpy, math
from mathutils import Vector
from collections import Counter
import bmesh
import refine_northstairs098 as st
import refine_summer_plaza as sp
from summer_plaza_steps import envelope,check as check_old_steps
COL="夏日广场 · 连续平面铺装校正"
FLOOR="夏日广场 · 连续平面石板与炭灰嵌带"
LANDING="夏广北阶098 · 连续接步灰石"
TARGETS=tuple("错缝花岗岩板 · "+str(i) for i in range(1,5))+(sp.STRIPE_OBJECT,st.BASE,*st.TILES)
SOURCE="校方全景098/l、103/b、099/r：连续平整石板、正常错缝与同面炭灰带；用户确认实景无碎砖。尺寸为模型估配，不是测绘。"

def material(name,colors,dx,dy,ox,oy,stagger=True,band=False):
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes; l=m.node_tree.links
    p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.82
    def link(a,b): l.new(a,b)
    def put(v,i):
        if isinstance(v,(int,float)):i.default_value=v
        else:link(v,i)
    def mathn(op,a,b=None):
        q=n.new('ShaderNodeMath');q.operation=op;put(a,q.inputs[0])
        if b is not None:put(b,q.inputs[1])
        return q.outputs[0]
    def mix(f,a,b):
        q=n.new('ShaderNodeMixRGB');q.blend_type='MIX';put(f,q.inputs[0])
        for v,i in ((a,1),(b,2)):
            if isinstance(v,tuple):q.inputs[i].default_value=v
            else:link(v,q.inputs[i])
        return q.outputs[0]
    tc=n.new('ShaderNodeTexCoord');split=n.new('ShaderNodeSeparateXYZ');link(tc.outputs['Object'],split.inputs[0]);x,y,z=split.outputs
    yy=mathn('DIVIDE',mathn('SUBTRACT',y,oy),dy)
    row=mathn('FLOOR',yy);phase=mathn('MULTIPLY',mathn('MODULO',row,2.),dx*.5)
    xx=mathn('DIVIDE',mathn('SUBTRACT',mathn('SUBTRACT',x,ox),phase),dx)
    col=mathn('FLOOR',xx)
    def edge(v,size):
        f=mathn('FRACT',v)
        dist=mathn('MULTIPLY',mathn('MINIMUM',f,mathn('SUBTRACT',1.,f)),size)
        return mathn('LESS_THAN',dist,.0035)
    e_x,e_y=edge(xx,dx),edge(yy,dy)
    if band:
        # V3: eliminate artificial sub-120mm parallel seam strips beside the
        # genuine inlay. Cross-seams are left intact.
        def allow(v,origin,w,num_bands):
            q=mathn('SUBTRACT',v,origin);i=mathn('ROUND',mathn('DIVIDE',q,6.9))
            dist=mathn('ABSOLUTE',mathn('SUBTRACT',q,mathn('MULTIPLY',i,6.9)))
            mask=mathn('MULTIPLY',mathn('LESS_THAN',dist,w/2+.12),mathn('MULTIPLY',mathn('GREATER_THAN',i,-.5),mathn('LESS_THAN',i,num_bands-.5)))
            return mathn('SUBTRACT',1.,mask)
        e_x=mathn('MULTIPLY',e_x,allow(x,ox+1.6,.42,6))
        e_y=mathn('MULTIPLY',e_y,allow(y,oy+1.75,.286,9))
    grout=mathn('MAXIMUM',e_x,e_y)
    grout.node.label="完整错缝 · 7mm观感非测绘"
    pair=n.new('ShaderNodeCombineXYZ');link(col,pair.inputs[0]);link(row,pair.inputs[1])
    rand=n.new('ShaderNodeTexWhiteNoise');link(pair.outputs[0],rand.inputs[0])
    ramp=n.new('ShaderNodeValToRGB');rr=ramp.color_ramp;rr.interpolation='CONSTANT'
    rr.elements[0].position=0;rr.elements[0].color=(*colors[0],1)
    rr.elements[1].position=.48;rr.elements[1].color=(*colors[1%len(colors)],1)
    for k,pos in enumerate((.70,.92),2):
        if k<len(colors):rr.elements.new(pos).color=(*colors[k],1)
    link(rand.outputs['Value'],ramp.inputs[0])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=6.2;noise.inputs['Detail'].default_value=3.;link(tc.outputs['Object'],noise.inputs['Vector'])
    toned=n.new('ShaderNodeMixRGB');toned.blend_type='MULTIPLY';toned.inputs[0].default_value=.24;link(ramp.outputs[0],toned.inputs[1]);link(noise.outputs['Fac'],toned.inputs[2])
    final=mix(grout,toned.outputs[0],(.16,.16,.15,1)if band else(.24,.25,.24,1))
    if band:
        def band_mask(v,origin,width,num):
            q=mathn('SUBTRACT',v,origin)
            near=mathn('ROUND',mathn('DIVIDE',q,sp.STRIPE_PITCH))
            w=mathn('ABSOLUTE',mathn('SUBTRACT',q,mathn('MULTIPLY',near,sp.STRIPE_PITCH)))
            hit=mathn('LESS_THAN',w,width/2)
            return mathn('MULTIPLY',hit,mathn('MULTIPLY',mathn('GREATER_THAN',near,-.5),mathn('LESS_THAN',near,num-.5)))
        mask=mathn('MAXIMUM',band_mask(x,ox+1.6,sp.NORTH_SOUTH_BAND,6),band_mask(y,oy+1.75,sp.EAST_WEST_BAND,9));mask.node.label='原炭灰嵌带 · 同面无高差'
        dark=mix(noise.outputs['Fac'],(.081,.077,.074,1),(.111,.105,.102,1))
        final=mix(mask,final,dark)
    link(final,p.inputs['Base Color'])
    fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=130.;link(tc.outputs['Object'],fine.inputs['Vector'])
    bump=n.new('ShaderNodeBump');bump.label='仅法线石面微纹，无位移';bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.0015
    link(fine.outputs['Fac'],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
    m.diffuse_color=(*colors[0],1)
    return m

def create(c,name,v,f,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(mat);return o
def slab(c,poly,hi,lo,mat,name):
    g=sp.Geometry();g.pad(name,mat,poly,hi,hi-lo);v,f=g.items[name,mat]
    return create(c,name,v,f,mat)

def apply(s):
    assert COL not in bpy.data.collections
    root=bpy.data.collections['夏日广场精化 · 铺装、廊架、植物']
    ring=envelope(root)
    xmin,xmax=min(x for x,y in ring),max(x for x,y in ring)
    ymin,ymax=min(y for x,y in ring),max(y for x,y in ring)
    assert (xmax-xmin)>35 and (ymax-ymin)>55
    c=bpy.data.collections.new(COL);s.collection.children.link(c)
    c["依据"]=SOURCE
    c["恢复旧展示"]="隐藏本集合；取消原九个铺装对象的渲染与视口隐藏。原物体与网格未改。"
    p1=material('夏广 · 原石色错缝与同面炭灰嵌带',[(.49,.464,.420),(.52,.469,.414),(.557,.522,.469),(.464,.449,.432)],1.18,.66,xmin,ymin,band=True)
    p2=material('夏广 · 接步灰色错缝与连续基层',[(.61,.62,.60),(.55,.57,.56),(.58,.58,.55),(.58,.58,.55)],.62,.31,0.,0.)
    floor=slab(c,ring,.46,.426,p1,FLOOR)
    # Continuous triangulated landing surface on .31m x/y grid. Unlike individual
    # pavers all shared edges weld; only external sides plus bottom remain.
    poly=st.approach()
    from refine_b022_court import rectclip
    from refine_northroad_link import clean
    vs=[];fs=[];key={}
    def vertex(x,y):
        k=(round(x,6),round(y,6))
        if k not in key:
            key[k]=len(vs);vs.append((x,y,st.height(s,x,y)))
        return key[k]
    for j in range(math.floor(min(y for x,y in poly)/.31),math.ceil(max(y for x,y in poly)/.31)):
        for i in range(math.floor(min(x for x,y in poly)/.31),math.ceil(max(x for x,y in poly)/.31)):
            x,y=i*.31,j*.31
            q=clean(rectclip(poly,x,x+.31,y,y+.31))
            if not q:continue
            ids=[vertex(*v)for v in q]
            if len(set(ids))==len(ids) and len(ids)>=3:fs.append(tuple(ids))
    # top edges each paired internally, boundary only is closed with skirt and triangulated
    ec=Counter(tuple(sorted((a,b)))for f in fs for a,b in zip(f,f[1:]+f[:1]))
    assert max(ec.values())<=2
    top=list(vs);N=len(vs)
    vs.extend((x,y,-.025)for x,y,z in top);faces=list(fs)+[tuple(i+N for i in reversed(f))for f in fs]
    for (a,b),num in ec.items():
        if num==1:faces.append((a,b,b+N,a+N))
    landing=create(c,LANDING,vs,faces,p2)
    targets=[s.objects[n] for n in TARGETS]
    assert len(targets)==9
    assert all(not o.hide_render and not o.hide_viewport for o in targets)
    for o in targets:o.hide_render=True;o.hide_viewport=True
    for o in (floor,landing):o["依据"]=SOURCE
    bpy.context.view_layer.update()
    return c

def check(s):
    c=bpy.data.collections[COL]
    assert {o.name for o in c.objects}=={FLOOR,LANDING}
    floor,landing=s.objects[FLOOR],s.objects[LANDING]
    targets=[s.objects[n] for n in TARGETS]
    assert len(targets)==9 and all(o.hide_render and o.hide_viewport for o in targets)
    assert all(not o.hide_render and not o.hide_viewport and o.type=="MESH" for o in (floor,landing))
    assert sum(len(o.data.polygons)for o in targets)==20766
    for o,verts,faces in ((floor,14,9),(landing,618,615)):
        assert len(o.data.vertices)==verts and len(o.data.polygons)==faces
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
        assert len(o.data.materials)==1
        m=o.data.materials[0];n=m.node_tree.nodes
        out=next(q for q in n if q.type=='OUTPUT_MATERIAL')
        p=next(q for q in n if q.type=='BSDF_PRINCIPLED')
        assert not out.inputs['Displacement'].is_linked
        assert out.inputs['Surface'].links[0].from_node==p
        assert p.inputs['Base Color'].is_linked and p.inputs['Normal'].links[0].from_node.type=='BUMP'
        assert len([q for q in n if q.type=='MATH' and q.operation=='LESS_THAN' and abs(q.inputs[1].default_value-.0035)<1e-7])==2
        assert len([q for q in n if q.label=='完整错缝 · 7mm观感非测绘'])==1
        assert not any(q.type=='TEX_IMAGE' for q in n)
    n=floor.data.materials[0].node_tree.nodes
    stripe=next(q for q in n if q.label=='原炭灰嵌带 · 同面无高差')
    assert stripe.type=='MATH' and stripe.operation=='MAXIMUM' and all(i.is_linked for i in stripe.inputs[:2])
    # Original physical band geometry remains recoverable and still passes its
    # original pitch/width/intersection/coverage check, but is not rendered.
    root=bpy.data.collections['夏日广场精化 · 铺装、廊架、植物']
    archived=sp.check_bands(root)
    ring=envelope(root)
    xmin,xmax=min(x for x,y in ring),max(x for x,y in ring)
    ymin,ymax=min(y for x,y in ring),max(y for x,y in ring)
    assert set((round(v.co.x,5),round(v.co.y,5))for v in floor.data.vertices)==set((round(x,5),round(y,5))for x,y in ring)
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    d=bpy.context.evaluated_depsgraph_get()
    def hit(x,y,z=1.4):
        ok,p,n,i,o,m=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)));assert ok,(x,y)
        return o.name,p.z
    from mathutils.geometry import tessellate_polygon
    # Rays across actual continuous near stair path, with original road and footway boundaries.
    nr=0;maxe=0.
    for i in range(13):
        x=st.A+.10+(st.B-st.A-.20)*i/12
        for off,z in ((.048,st.UP),(.30,st.UP-st.H),(.60,st.UP-st.H),(.80,st.UP-2*st.H),(1.15,st.UP-2*st.H)):
            n,v=hit(x,st.edge(x)+off);assert n==st.STAIR and abs(v-z)<.00015;nr+=1
        n,v=hit(x,st.edge(x)-.12);assert n==floor.name and abs(v-.46)<.00015,(x,n,v);nr+=1
        for y in (st.edge(x)+st.D3+.045,(st.edge(x)+st.D3+st.road(x))*.5,st.road(x)-.035):
            n,v=hit(x,y);e=abs(v-st.height(s,x,y));assert n==landing.name and e<.0041,(x,y,n,v,e);nr+=1;maxe=max(maxe,e)
        n,v=hit(x,st.road(x)+.035);assert n.startswith('北马路098 · ');nr+=1
    for i in range(17):
        y=228.0+i*.2;x=st.foot_w(y)
        for dx in (-.25,-.10,-.020):
            n,v=hit(x+dx,y);e=abs(v-st.height(s,x+dx,y));assert n==landing.name and e<.0045,(x+dx,y,n,v,e);nr+=1;maxe=max(maxe,e)
        for dx in (.020,.10):
            n,v=hit(x+dx,y);assert n=='footway · w1046074500' and abs(v-.045)<.003;nr+=1
    # Test level on dark bands and both sides. No unmodeled raised fragments.
    flatrays=0
    for i in range(6):
        x=xmin+1.6+sp.STRIPE_PITCH*i
        for j in range(7):
            y=ymin+8+6.9*j
            for dx in (-.235,-.211,-.209,-.001,0,.209,.211,.235):
                n,v=hit(x+dx,y)
                if n==floor.name:assert abs(v-.46)<.00015;flatrays+=1
    assert flatrays>130
    # Verify all nine archived geometries are still present and no false
    # sliver remains active. No step or flower-bed geometry is replaced.
    return {"hidden_original_meshes":9,"original_archived_faces":20766,"active_new_meshes":2,"active_new_faces":624,
            "north_approach_and_stair_ray_count":nr,"max_north_surface_interpolation_error_m":maxe,
            "flat_plaza_ray_count":flatrays,"archived_stone_band_geometry":archived,"old_east_south_steps":check_old_steps(root),
            "procedural_grout_width_m":.007,"omit_parallel_strips_under_m":.12,"no_true_displacement":True}
