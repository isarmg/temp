"""The 2022 Miaoyuan inscribed marker, hand traced red strokes and two uplights."""
import math,bpy,bmesh
from mathutils import Vector
from refine_miaoyuan_platform067 import mat
from refine_miaoyuan_platform068 import bvh,_mesh_check
from refine_miaoyuan_west065 import world as west_world

COL='淼园 · 西口红字题石'
STONE='淼园题石 · 浅灰黄天然石'
MIAO='淼园题石 · 淼字红色笔划'
YUAN='淼园题石 · 园字红色笔划'
LAMP_LEFT='淼园题石 · 左地灯'
LAMP_RIGHT='淼园题石 · 右地灯'
# 065/f and r are opposite sides of the cube seam. The marker's broad face
# looks towards the western entrance/camera; the independent 2022 front
# photograph establishes width/height ratio and exact visible lettering.
CENTER=Vector(west_world(4.05,3.78))
R=Vector(west_world(4.05+.7071,3.78-.7071))-CENTER
N=Vector(west_world(4.05-.7071,3.78-.7071))-CENTER
R.normalize();N.normalize()
BASE=.018
TOP=.94
OUTLINE=[(-1.15,0),(-1.19,.12),(-1.10,.35),(-.91,.58),(-.70,.74),(-.43,.86),(-.14,.94),(.17,.93),(.48,.85),(.75,.73),(.99,.56),(1.13,.34),(1.16,.12),(1.12,0)]

def xyz(u,d,z):
    p=CENTER+R*u+N*d
    return (p.x,p.y,BASE+z)

def front(z):return .37-.10*z

def mesh_object(c,name,vs,fs,mats,ids=None):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update()
    o=bpy.data.objects.new(name,mesh);c.objects.link(o)
    for m in mats:mesh.materials.append(m)
    if ids is not None:
        for p,i in zip(mesh.polygons,ids):p.material_index=i
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free()
    return o

def stone_material():
    m=mat('淼园题石 · 浅灰黄纹石',(.59,.55,.43));n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
    g=n.new('ShaderNodeNewGeometry');w=n.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction='DIAGONAL'
    w.inputs['Scale'].default_value=3.2;w.inputs['Distortion'].default_value=5.0;w.inputs['Detail'].default_value=3.5
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.19;ramp.color_ramp.elements[0].color=(.32,.30,.235,1)
    ramp.color_ramp.elements[1].position=.69;ramp.color_ramp.elements[1].color=(.71,.67,.54,1)
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.26;bump.inputs['Distance'].default_value=.015
    l.new(g.outputs['Position'],w.inputs['Vector']);l.new(w.outputs['Color'],ramp.inputs['Fac']);l.new(ramp.outputs['Color'],p.inputs['Base Color']);l.new(w.outputs['Color'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m

def stone(c):
    n=len(OUTLINE)
    vs=[xyz(u,front(z),z) for u,z in OUTLINE]
    # Rear shoulders taper and top recedes; zero duplicate front panels.
    vs.extend(xyz(.94*u,-.30+.05*z,.93*z) for u,z in OUTLINE)
    fs=[tuple(range(n)),tuple(range(n,2*n))]
    fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh_object(c,STONE,vs,fs,[stone_material()])

# Centerlines manually traced from the source close-up after rescaling the
# photographed stone face; widths taper in the source calligraphic direction.
# Pixel coordinate system: a 1000x520 close-up of the 1080x720 original.
GLYPHS={
 MIAO:[
  ([(381,146),(380,173),(381,198),(380,224),(374,232),(361,225)],11),
  ([(323,185),(337,185),(332,200),(325,218)],9),
  ([(429,150),(417,168),(406,183),(410,193),(428,210),(440,218)],10),
  ([(329,249),(331,273),(330,300),(330,325),(323,339),(318,326)],11),
  ([(305,284),(299,301),(301,315)],8),
  ([(343,273),(355,282),(367,292)],8),
  ([(375,288),(382,303),(379,312)],9),
  ([(429,229),(431,254),(429,280),(426,302),(421,328),(413,336)],12),
  ([(406,246),(407,268),(397,286),(394,309),(396,320)],10),
  ([(445,255),(454,282),(458,302),(468,315),(473,319),(451,326)],11),
 ],
 YUAN:[
  ([(638,219),(633,241),(630,267),(630,301),(631,331)],12),
  ([(655,183),(684,179),(715,174),(738,170),(748,181),(755,202),(761,235),(765,272),(765,303),(762,328),(745,315),(725,307),(707,306)],11),
  ([(663,218),(676,219),(683,214)],9),
  ([(651,247),(664,248),(687,240),(706,235)],10),
  ([(682,252),(672,274),(663,286),(652,295)],10),
  ([(709,247),(700,263),(697,279),(700,291),(719,287),(729,282),(726,274)],10),
  ([(674,315),(689,315),(705,315),(718,313)],10),
 ]
}

def traced_glyph(c,name):
    vs=[];fs=[]
    def map_uv(px,py):return ((px/1000-.5)*2.30,TOP*(1-(py-30)/435))
    for line,w in GLYPHS[name]:
        xy=[Vector(map_uv(*q)) for q in line]
        half=w*.00216*.5
        dirs=[]
        for a,b in zip(xy,xy[1:]):
            d=(b-a).normalized();dirs.append(Vector((-d.y,d.x)))
        left=[];right=[]
        for i,q in enumerate(xy):
            if i==0:n=dirs[0];fac=.66
            elif i==len(xy)-1:n=dirs[-1];fac=.52
            else:n=(dirs[i-1]+dirs[i]).normalized();fac=min(1.45,1/max(.45,n.dot(dirs[i])))
            left.append(q+n*half*fac);right.append(q-n*half*fac)
        # Short individual connected closed segments avoids self-crossing
        # n-gon shapes where brush strokes hook sharply.
        for i in range(len(xy)-1):
            corners=[left[i],left[i+1],right[i+1],right[i]]
            k=len(vs)
            for extra in (.001,.008):
                vs.extend(xyz(q.x,front(q.y)+extra,q.y) for q in corners)
            fs.extend(((k,k+1,k+2,k+3),(k+4,k+7,k+6,k+5),(k,k+4,k+5,k+1),(k+1,k+5,k+6,k+2),(k+2,k+6,k+7,k+3),(k+3,k+7,k+4,k)))
    return mesh_object(c,name,vs,fs,[mat('淼园题石 · 红色阴刻漆笔',(.55,.028,.018))])

def lamp(c,name,u):
    vs=[];fs=[];ids=[]
    dark=mat('淼园题石 · 黑灰地灯壳',(.035,.042,.043));lens=mat('淼园题石 · 地灯灰玻璃',(.26,.27,.24))
    def cyl(a,b,r0,r1,side=0,head=0):
        a,b=Vector(a),Vector(b);axis=(b-a).normalized()
        ref=Vector((0,0,1)) if abs(axis.z)<.95 else Vector((1,0,0))
        x=axis.cross(ref).normalized();y=axis.cross(x).normalized();k=len(vs);n=18
        for p,r in ((a,r0),(b,r1)):
            vs.extend(tuple(p+r*(x*math.cos(math.tau*i/n)+y*math.sin(math.tau*i/n))) for i in range(n))
        fs.extend((tuple(k+i for i in range(n)),tuple(k+n+i for i in range(n))));ids.extend((side,head))
        for i in range(n):j=(i+1)%n;fs.append((k+i,k+j,k+j+n,k+i+n));ids.append(side)
    anchor=Vector(xyz(u,.82,.0));neck=Vector(xyz(u,.82,.12))
    cyl(anchor,neck,.075,.06)
    target=Vector(xyz(u*.46,.32,.48));axis=(target-neck).normalized()
    back=neck-axis*.10;tip=neck+axis*.15
    cyl(back,tip,.08,.095,0,1)
    cyl(tip-axis*.015,tip+axis*.012,.099,.099,0,1)
    return mesh_object(c,name,vs,fs,[dark,lens],ids)

def apply_miaoyuan_sign065(scene,layers=None):
    assert not bpy.data.collections.get(COL)
    assert scene.objects.get('花园 · 原边界草皮')
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c['定位']='065/f+r校方全景图标、2022校建处212400揭牌正照；原5b模型无名称或目标坐标实体。'
    c['字形']='照片确认淼、园二字，手描可编辑涂红笔划网格，非原字库，不引入字体。'
    c['范围']='独立低题石及两地灯；不新增线管、控制器、其他设备，不改变路/树/相邻水槽。'
    stone(c);traced_glyph(c,MIAO);traced_glyph(c,YUAN);lamp(c,LAMP_LEFT,-.91);lamp(c,LAMP_RIGHT,.94)
    return c

def check_miaoyuan_sign065(scene,layers=None):
    c=bpy.data.collections[COL];assert len(c.objects)==5
    bpy.context.view_layer.update()
    for o in c.objects:_mesh_check(o)
    rock=bvh(c.objects[STONE]);garden=bvh(scene.objects['花园 · 原边界草皮'])
    near=[c.objects[n] for n in (STONE,LAMP_LEFT,LAMP_RIGHT)]
    probes=0
    for name,lines in GLYPHS.items():
        glyph=bvh(c.objects[name])
        for line,w in lines:
            for (px,py),(qx,qy) in zip(line,line[1:]):
                u=((px+qx)/2000-.5)*2.30;z=TOP*(1-((py+qy)/2-30)/435)
                start=Vector(xyz(u,front(z)+.12,z));direction=Vector((-N.x,-N.y,0))
                h=glyph.ray_cast(start,direction,.16)[0];base=rock.ray_cast(start,direction,.20)[0]
                assert h is not None and base is not None,(name,u,z,h,base)
                assert .001<(base-h).length<.011,(name,u,z,(base-h).length)
                probes+=1
    for u in (-.91,0,.94):
        p=xyz(u,.82 if u else .00,.80)
        assert garden.ray_cast(Vector(p),Vector((0,0,-1)),1)[0] is not None
    tree_count=0
    for o in scene.objects:
        if o.type!='MESH' or not o.name.startswith('树干 ') or o.hide_render:continue
        bb=[o.matrix_world@Vector(v) for v in o.bound_box];x,y,z=zip(*bb)
        if max(x)<360 or min(x)>382 or max(y)<230 or min(y)>254:continue
        t=bvh(o);tree_count+=1
        for n in near:assert not bvh(n).overlap(t),('old tree collision',n.name,o.name)
    for other in ('淼园065 · 无题字黄褐劈片景石','淼园065 · 可见弯段深色渠底','淼园065 · 水渠两侧石压边','淼园065 · 2024实景水面示意'):
        o=scene.objects.get(other)
        if o:
            t=bvh(o)
            for n in near:assert not bvh(n).overlap(t),('nearby model conflict',n.name,other)
    return {'editable_meshes':5,'visible_glyphs':2,'stroke_surface_probes':probes,'uplights':2,'old_trunks_checked':tree_count}
