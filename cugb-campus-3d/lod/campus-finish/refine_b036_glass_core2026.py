"""B036 east facade 2025/26 blue-glass centre core.
Nominal fit to independent ground event photos and dated aerial roof outlines.
Preserve actual original mesh data, unchanged arc/roof/north portal, no interiors.
"""
import ast,hashlib,struct
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL='B036 · 2025-26 东面中央蓝玻璃幕墙'
ARCHIVE='B036 · 原东中段误配罩面可恢复档案'
OLD_GROUP='东侧 · 圆弧南段、红色横窗盒、石材衔接'
OWNER='B036 · 餐饮中心 · w627109330'
ROOF='B036 · 灰蓝双片屋面及连续中缝'
FLOOR='夏日广场 · 连续平面石板与炭灰嵌带'
A=Vector((-50.944,182.501,0));U=(Vector((-51.343,221.964,0))-A).normalized();Z=Vector((0,0,1));N=U.cross(Z)
U0,U1=14.0,24.0
D0,D1=-.02,4.39
FRONT=4.56
ZBASE,ZTOP=.235,15.62
BANDS=(.43,1.72,3.08,4.65,6.40,7.92,9.12,11.20,12.51,14.54,15.49)
# Six and three large pane columns in the two distinct visible banks.
BANKS=((14.78,19.62,6),(20.42,23.16,3))
SOURCE='校方2025-09-26、2025-12-18、2026-05-15现场图，2023全景103/104旧貌与2025-04、2026-01两期Wayback航影，尺寸名义估配，非测绘。'
REPLACED=(
'中段 · 红砖横窗盒体','中段 · 薄灰檐帽','中段 · 红窗裙间的落地横窗 · 深凹窗洞',
'中段 · 红窗裙间的落地横窗 · 青灰玻璃','中段 · 红窗裙间的落地横窗 · 竖梃',
'中段 · 红窗裙间的落地横窗 · 横扇框','中段 · 暖红上下窗裙','中段 · 银灰立边百叶',
'主墙高层 · 浅石窗带 · 深凹窗洞','主墙高层 · 浅石窗带 · 青灰玻璃',
'主墙高层 · 浅石窗带 · 竖梃','主墙高层 · 浅石窗带 · 横扇框',
'中部浅暖宽压檐','北侧红砖竖向楼梯体量','北侧核心 · 蓝青色窄竖缝','核心暖红面砖水平缝')

def p(u,d,z):return A+U*u+N*d+Z*z
def local(q):return ((q-A).dot(U),(q-A).dot(N),q.z)
def signature(o):
    h=hashlib.sha256()
    for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
    for f in o.data.polygons:
        h.update(struct.pack('<II',len(f.vertices),f.material_index))
        h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
    for m in o.data.materials:h.update(m.name.encode())
    return h.hexdigest()
def matrix_signature(o):return tuple(round(q,6)for r in o.matrix_world for q in r)
def extent(o):
    vv=[local(o.matrix_world@v.co)for v in o.data.vertices]
    return tuple((min(q[i]for q in vv),max(q[i]for q in vv))for i in range(3))
def bvh(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons],all_triangles=False)
def mat(name,rgb,rough=.60,metal=0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    q=m.node_tree.nodes.get('Principled BSDF')
    q.inputs['Base Color'].default_value=(*rgb,1);q.inputs['Roughness'].default_value=rough;q.inputs['Metallic'].default_value=metal
    return m
def red_panels(name,rgb):
    # Join marks only a shader, no shards, no artificial displaced tiles.
    m=mat(name,rgb,.79);n=m.node_tree.nodes;l=m.node_tree.links;q=n.get('Principled BSDF')
    tc=n.new('ShaderNodeTexCoord');vm=n.new('ShaderNodeVectorMath');vm.operation='SCALE';vm.inputs['Scale'].default_value=1.65
    l.new(tc.outputs['Object'],vm.inputs[0]);tex=n.new('ShaderNodeTexBrick');tex.offset=0;tex.offset_frequency=1
    tex.inputs['Color1'].default_value=(*rgb,1);tex.inputs['Color2'].default_value=(*(x*.85 for x in rgb),1)
    tex.inputs['Mortar'].default_value=(.16,.095,.071,1);tex.inputs['Mortar Size'].default_value=.007
    tex.inputs['Brick Width'].default_value=.84;tex.inputs['Row Height'].default_value=.64;tex.inputs['Scale'].default_value=1.
    # Object coordinates are world; vertical projection via XZ/YZ mix not UV photo.
    geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0]);comb=n.new('ShaderNodeCombineXYZ')
    l.new(sep.outputs['Y'],comb.inputs['X']);l.new(sep.outputs['Z'],comb.inputs['Y']);l.new(comb.outputs[0],tex.inputs['Vector']);l.new(tex.outputs['Color'],q.inputs['Base Color'])
    return m
def glass(name,rgb):
    m=mat(name,rgb,.19,.19);q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Coat Weight'].default_value=.60;q.inputs['Coat Roughness'].default_value=.10
    return m

class Boxes:
    def __init__(self,c):self.c=c;self.groups={}
    def box(self,name,m,a,b,c,d,e,f):
        assert a<b and c<d and e<f,(name,a,b,c,d,e,f)
        vs,fs=self.groups.setdefault((name,m),([],[]));k=len(vs)
        vs.extend([p(u,dd,z)for z in (e,f)for u,dd in ((a,c),(b,c),(b,d),(a,d))])
        fs.extend(tuple(k+i for i in x)for x in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    def flush(self):
        out=[]
        for (name,m),(vs,fs) in self.groups.items():
            me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
            bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
            bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);self.c.objects.link(o);me.materials.append(m);o['实景来源']=SOURCE;o['档案关联']='B036/w627109330';out.append(o)
        return out
def old_critical(scene):
    return [scene.objects[n]for n in (OWNER,ROOF,FLOOR,
        '餐饮楼弧面玻璃 · 上部连续浅石弧面','东南弧廊 · 后退暖石围护','东南弧廊 · 三道连续石阶','东南弧廊 · 三根圆柱',
        '北门 · 四级石板踏步','北门 · 连续的深化基座','东侧衔接 · 窄浅石沿')]

def snapshot(scene,ls):return {o.name:(signature(o),matrix_signature(o),o.hide_render,o.hide_viewport)for o in ls}

def build_geometry(c):
    b=Boxes(c)
    red=red_panels('2026东幕墙 · 暖红瓷板',(.35,.16,.125))
    redside=mat('2026东幕墙 · 暖红侧返面',(.29,.115,.087),.80)
    dark=mat('2026东幕墙 · 深灰幕墙边框',(.045,.062,.07),.43,.25)
    stone=mat('2026东幕墙 · 灰褐基脚',(.28,.27,.25),.88)
    back=mat('2026东幕墙 · 不透明围护内芯',(.075,.105,.12),.86)
    green=glass('2026东幕墙 · 原上部绿色窄片',(.055,.31,.24))
    glasses=[glass('2026东幕墙 · 蓝青反光玻璃 '+str(i+1),rgb)for i,rgb in enumerate(((.11,.24,.33),(.135,.275,.39),(.16,.31,.42)))]
    # Real closed backing envelope. It touches old building skin at d=0;
    # no fabricated interior or additional storey.
    b.box('B036玻璃核心 · 连续不透明支承壳',back,U0,U1,D0,D1,ZBASE,ZTOP)
    b.box('B036玻璃核心 · 前部低灰石基脚',stone,U0,U1,1.47,D1+.015,-.06,ZBASE+.001)
    # Three red vertical fields with sealed outer panel; panes are separate
    # editable solids and not photographic UV textures.
    for a,bb in ((U0,14.78),(19.62,20.42),(23.16,U1)):
        b.box('B036玻璃核心 · 正面三处暖红板带',red,a,bb,D1,D1+.09,ZBASE,ZTOP)
    for bank,(a,bb,ncols) in enumerate(BANKS):
        cols=[a+(bb-a)*i/ncols for i in range(ncols+1)]
        # Continuous warm red base below the actually visible glass.
        b.box('B036玻璃核心 · 玻璃下收边',red,a,bb,D1,D1+.09,ZBASE,BANDS[0])
        for i in range(ncols):
            for j,(lo,hi) in enumerate(zip(BANDS,BANDS[1:])):
                b.box('B036玻璃核心 · 两列蓝青玻璃 '+str((i+2*j+bank)%3+1),glasses[(i+2*j+bank)%3],cols[i]+.033,cols[i+1]-.033,D1+.015,D1+.060,lo+.032,hi-.032)
        for u in cols:
            b.box('B036玻璃核心 · 正面竖向铝梃',dark,u-.032,u+.032,D1+.015,FRONT,BANDS[0]-.025,BANDS[-1]+.025)
        for z in BANDS:
            b.box('B036玻璃核心 · 正面横向铝梃',dark,a,bb,D1+.015,FRONT-.014,z-.028,z+.028)
    b.box('B036玻璃核心 · 正面深色滴水檐口',dark,U0-.055,U1+.055,D1-.07,FRONT+.06,ZTOP-.10,ZTOP+.035)
    # North side return: real photo shows narrow two-column glazing next
    # to the projecting front, followed by a much larger warm red plane.
    b.box('B036玻璃核心 · 北侧暖红回墙',redside,U1,U1+.085,.025,3.05,ZBASE,ZTOP)
    b.box('B036玻璃核心 · 北回墙前缘暖红窄带',redside,U1,U1+.085,4.20,D1,ZBASE,ZTOP)
    for i,(a,bb) in enumerate(((3.05,3.625),(3.625,4.20))):
        for j,(lo,hi) in enumerate(zip(BANDS,BANDS[1:])):
            m=glasses[(i+j)%3]
            b.box('B036玻璃核心 · 北回面蓝玻璃 '+str((i+j)%3+1),m,U1+.015,U1+.062,a+.033,bb-.033,lo+.032,hi-.032)
    for dd in (3.05,3.625,4.20):
        b.box('B036玻璃核心 · 北回面竖梃',dark,U1+.015,U1+.145,dd-.032,dd+.032,BANDS[0]-.025,BANDS[-1]+.025)
    for z in BANDS:
        b.box('B036玻璃核心 · 北回面横梃',dark,U1+.015,U1+.128,3.05,4.20,z-.028,z+.028)
    b.box('B036玻璃核心 · 北回面深色檐口',dark,U1-.04,U1+.165,.025,FRONT+.06,ZTOP-.10,ZTOP+.035)
    # South return is obscured by lower glass wing. A closed unlabelled
    # warm-red wall, no unverified windows, connector or lower wing.
    b.box('B036玻璃核心 · 南侧有限闭合回墙',redside,U0-.035,U0,.025,D1,ZBASE,ZTOP)
    # Distinct pre-existing split red crown above the new curtain wall.
    # Lower green strip between two top profiles clearly visible across dates.
    b.box('B036玻璃核心 · 上部宽暖红错肩',red,15.85,20.88,.28,2.05,ZTOP,18.40)
    b.box('B036玻璃核心 · 上部较窄暖红错肩',red,21.56,23.04,.28,2.05,ZTOP,18.68)
    b.box('B036玻璃核心 · 上部绿色内退竖片',green,20.88,21.56,.36,1.86,ZTOP,17.63)
    b.box('B036玻璃核心 · 红冠后侧收尾',redside,23.04,23.46,.28,1.48,ZTOP,17.91)
    # One clearly readable high horizontal pane bank just north of the
    # reconstructed core, replacing the falsely placed old tall red strip.
    for i in range(3):
        a=25.82+i*1.39;bb=a+1.39
        b.box('B036玻璃核心 · 北侧高位可见横窗',glasses[1],a+.03,bb-.03,.018,.078,10.96,12.72)
    for u in (25.82,27.21,28.60,29.99):
        b.box('B036玻璃核心 · 北侧高窗竖框',dark,u-.029,u+.029,.028,.125,10.90,12.78)
    for z in (10.93,12.06,12.75):
        b.box('B036玻璃核心 · 北侧高窗横框',dark,25.79,30.02,.028,.125,z-.026,z+.026)
    return b.flush()

def apply(scene):
    assert COL not in bpy.data.collections and ARCHIVE not in bpy.data.collections
    bpy.context.window.scene=scene;bpy.context.view_layer.update()
    owner=scene.objects[OWNER];old=old_critical(scene)
    original=bpy.data.collections[OLD_GROUP]
    moved=[scene.objects[n]for n in REPLACED]
    assert all(o.parent==owner and original in o.users_collection[:] and not o.hide_render and not o.hide_viewport for o in moved)
    critical=snapshot(scene,old);prior=snapshot(scene,moved)

    # The exact pre-existing meshes, material assignments and world matrices
    # are unchanged. Keep a reversible archive outside old visible B036
    # detail collection/parent, so legacy invariants still test true geometry.
    ar=bpy.data.collections.new(ARCHIVE);scene.collection.children.link(ar)
    ar['原归属']=OLD_GROUP;ar['原父级']=owner.name
    ar['旧签名与矩阵']=repr(prior)
    for o in moved:
        world=o.matrix_world.copy()
        ar.objects.link(o);original.objects.unlink(o);o.parent=None;o.matrix_world=world
        o.hide_render=True;o.hide_viewport=True
    ar.hide_render=True;ar.hide_viewport=True
    bpy.context.view_layer.update()
    # Actual ground below the future new projection, with only the obsolete
    # cladding archived; test that the new low base can touch existing ground.
    support=[]
    for u in (14.35,17.0,20.8,23.65):
        for d in (1.7,2.8,4.15):
            hit,obj=scene_ray(scene,p(u,d,.17),-Z,.35)
            assert -.065<=hit.z<=.16,(u,d,hit.z,obj.name)
            support.append((u,d,obj.name,round(hit.z,5)))
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['依据']=SOURCE;c['旧关键构件签名与矩阵']=repr(critical);c['新增基脚下原地面']=repr(support)
    c['估配范围 m']=[U0,U1,D0,D1,ZBASE,ZTOP]
    c['范围']='仅东侧中央主蓝玻璃幕墙、北返及红色高位错肩，未复原其南邻较低幕墙、未知内部、遮挡后的低门、北门或坡道。'
    build_geometry(c)
    bpy.context.view_layer.update()
    return c

def scene_ray(scene,origin,d,distance):
    ok,hit,normal,index,o,_=scene.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,d,distance=distance)
    assert ok,(tuple(origin),tuple(d),distance)
    return hit,o

def check(scene):
    bpy.context.window.scene=scene;bpy.context.view_layer.update()
    c=bpy.data.collections[COL];ar=bpy.data.collections[ARCHIVE]
    assert len(ar.objects)==len(REPLACED)==16 and ar.hide_render and ar.hide_viewport
    prior=ast.literal_eval(ar['旧签名与矩阵'])
    for o in ar.objects:
        before=prior[o.name];assert signature(o)==before[0] and matrix_signature(o)==before[1]
        assert o.parent is None and o.hide_render and o.hide_viewport and not o.animation_data
    expected=ast.literal_eval(c['旧关键构件签名与矩阵'])
    actual=snapshot(scene,old_critical(scene))
    from refine_b036_southeast_arc import COL as corrected, OLD as relocated_old, PREFIX
    if corrected in bpy.data.collections:
        for n in set(relocated_old)&set(expected):
            assert actual[n][:2]==expected[n][:2] and actual[n][2:]==(True,True),n
        for n in set(expected)-set(relocated_old):assert actual[n]==expected[n],n
    else:assert actual==expected

    for o in c.objects:
        assert o.type=='MESH' and not o.hide_render and not o.modifiers and not o.get('档案编号')
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
    # Direct physical sightlines through every large pane centre, including
    # the side return; separate checks detect missing frames and red piers.
    rays=0
    def face(u,z,fragment,d0):
        nonlocal rays
        h,o=scene_ray(scene,p(u,FRONT+.22,z),-N,.6)
        assert o.name.startswith('B036玻璃核心 · ') and fragment in o.name,(u,z,o.name,local(h))
        assert abs(local(h)[1]-d0)<.0004,(u,z,o.name,local(h),d0)
        rays+=1
    for a,bb,n in BANKS:
        for i in range(n):
            u=a+(i+.5)*(bb-a)/n
            for lo,hi in zip(BANDS,BANDS[1:]):face(u,(lo+hi)/2,'两列蓝青玻璃',D1+.06)
        for i in range(n+1):
            for z in (2.4,5.5,10.4,14.9):face(a+(bb-a)*i/n,z,'正面竖向铝梃',FRONT)
        for z in BANDS[1:-1]:
            face((a+bb)/2+.13,z,'正面横向铝梃',FRONT-.014)
    for a,bb in ((U0,14.78),(19.62,20.42),(23.16,U1)):
        for z in (1.0,4.0,8.,12.,15.):face((a+bb)/2,z,'正面三处暖红板带',D1+.09)
    for dd in (3.337,3.913):
        for lo,hi in zip(BANDS,BANDS[1:]):
            h,o=scene_ray(scene,p(U1+.35,dd,(lo+hi)/2),-U,.40)
            assert '北回面蓝玻璃' in o.name and abs(local(h)[0]-(U1+.062))<.0004,(o.name,local(h))
            rays+=1
    for dd in (3.05,3.625,4.20):
        for z in (2.4,6.,10.4,14.9):
            h,o=scene_ray(scene,p(U1+.35,dd,z),-U,.4)
            assert '北回面竖梃' in o.name and abs(local(h)[0]-(U1+.145))<.0004,(o.name,local(h))
            rays+=1
    for dd in (.3,1.5,2.8):
        for z in (2.,6.8,11.4):
            h,o=scene_ray(scene,p(U1+.35,dd,z),-U,.40)
            assert '北侧暖红回墙' in o.name,(o.name,local(h))
            rays+=1
    for u,z in ((17.1,18.40),(20.,18.40),(21.2,17.63),(22.3,18.68),(23.2,17.91)):
        h,o=scene_ray(scene,p(u,1.,19.2),-Z,4.)
        assert '上部' in o.name or '红冠' in o.name,(o.name,local(h))
        assert abs(h.z-z)<.0003,(o.name,h.z,z)
        rays+=1
    # Actual retained arc, roof-cover and northern entrance collision
    # tests. Contact with original building skin/low old stone ledge is
    # intentionally not considered a conflict.
    blockers=[scene.objects[n]for n in ('餐饮楼弧面玻璃 · 上部连续浅石弧面','东南弧廊 · 后退暖石围护','东南弧廊 · 三道连续石阶','东南弧廊 · 三根圆柱',ROOF,'北门 · 四级石板踏步','北门 · 连续的深化基座',FLOOR)]
    if corrected in bpy.data.collections:
        blockers[:4]=[scene.objects[PREFIX+x] for x in ('曲面上部连续浅石罩面','后退暖石围护','三阶整体石踏步','三根圆柱')]
    # Envelope clearance from each retained mesh independent of BVH
    # triangle contact; separate actual BVH overlaps as additional guard.
    for o in c.objects:
        for q in blockers:
            assert not bvh(o).overlap(bvh(q)),(o.name,q.name,'unexpected intersection')
    arc_max=max(extent(q)[0][1]for q in blockers[:4])
    new_min=min(extent(o)[0][0]for o in c.objects)
    roof_max=extent(scene.objects[ROOF])[1][1]
    new_dmin=min(extent(o)[1][0]for o in c.objects)
    assert new_min-arc_max>.7 and new_dmin-roof_max>2.0,(new_min,arc_max,new_dmin,roof_max)
    # Near outdoor walkway: projected exterior never reaches original floor.
    maxx=max((o.matrix_world@v.co).x for o in c.objects for v in o.data.vertices)
    floor=scene.objects[FLOOR]
    minx=min((floor.matrix_world@v.co).x for v in floor.data.vertices)
    assert minx-maxx>2.,(minx,maxx)
    for u in (14.3,17.5,20.5,23.5):
        h,o=scene_ray(scene,p(u,FRONT+.70,3.0),-Z,4.)
        assert o.name not in c.objects,(u,o.name)
        rays+=1
    for u,d,name,z in ast.literal_eval(c['新增基脚下原地面']):
        q=scene.objects[name]
        h,*_=bvh(q).ray_cast(p(u,d,.17),-Z,.35)
        assert h is not None and abs(h.z-z)<.00012,(name,u,d,h,z)
        rays+=1
    return {'new_mesh_groups':len(c.objects),'old_archived_meshes':len(ar.objects),'physical_rays':rays,'pane_columns':[6,3,2],'unchanged_critical_meshes':len(old_critical(scene)),'arc_clearance_m':round(new_min-arc_max,3),'roof_clearance_m':round(new_dmin-roof_max,3),'min_floor_clearance_m':round(minx-maxx,3)}
