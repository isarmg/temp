"""B033 photographed west portal; no invented details on the other faces."""
import argparse,gzip,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
SCOPE='B033 · 教10楼 · 西门实景'
KEY='w437731456'
PANO='https://www.cugb.edu.cn/pano/qjxy/b/'
U=11.75

def face(layers):
    from refine_teaching_1 import Front
    q,=[r for r in layers['buildings'] if r['archive_code']=='B033']
    assert q['key']==KEY and len(q['polygon'][0])==6
    p=q['polygon'][0]
    f=Front(p[5],p[4])
    assert f.n.x<-.998 and 20<f.w<21
    return f

def mats(f):
    from build_east_gate import noise_mat
    from refine_east_signs import metal
    d={
      'stone':noise_mat('教10 · 灰青石板','5a6260','838783',.85,6,135,.004),
      'sand':noise_mat('教10 · 米灰水刷石','938a71','bbb6a2',.8,9,145,.003),
      'cream':noise_mat('教10 · 旧米白油漆边','9d9b8e','c6c9bb',.79,7,144,.003),
      'paver':noise_mat('教10 · 门前浅灰砖','8e918a','b5b2a5',.88,8,134,.005),
      'metal':metal('教10 · 深灰铝金属',(.28,.31,.286),.53,.31),
      'glass':metal('教10 · 淡灰绿外围玻璃',(.159,.207,.184),.10,.23),
      'dark':metal('教10 · 墨灰门扇玻璃',(.035,.049,.043),.15,.30),
      'shade':metal('教10 · 勒脚石缝或窗槽',(.104,.119,.112),.03,.79),
      'placard':metal('教10 · 墙挂灰金属素牌',(.306,.294,.198),.52,.60),
      'gold':metal('教10 · 旧金属金字',(.49,.34,.105),.66,.34),
      'blue':metal('教10 · 楼号靛蓝',(.019,.11,.22),.08,.33),
      'white':metal('教10 · 楼号白字',(.84,.86,.82),.03,.38),
    }
    for k,tr in (('glass',.16),('dark',.08)):
        p=d[k].node_tree.nodes['Principled BSDF'];p.inputs['Transmission Weight'].default_value=tr;p.inputs['Coat Weight'].default_value=.31
    m=d['brick']=metal('教10 · 旧暖红细砖和灰缝',(.41,.18,.12),.01,.78)
    n=m.node_tree.nodes;l=m.node_tree.links
    geo=n.new('ShaderNodeNewGeometry')
    t=n.new('ShaderNodeVectorMath');t.operation='DOT_PRODUCT'; t.inputs[1].default_value=f.v;l.new(geo.outputs['Position'],t.inputs[0])
    z=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],z.inputs[0])
    v=n.new('ShaderNodeCombineXYZ');l.new(t.outputs['Value'],v.inputs['X']);l.new(z.outputs['Z'],v.inputs['Y'])
    b=n.new('ShaderNodeTexBrick');b.inputs['Scale'].default_value=1;l.new(v.outputs['Vector'],b.inputs['Vector'])
    for k,val in {'Color1':(.29,.117,.080,1),'Color2':(.48,.226,.155,1),'Mortar':(.21,.17,.145,1),'Brick Width':.24,'Row Height':.068,'Mortar Size':.003,'Mortar Smooth':.0015}.items():b.inputs[k].default_value=val
    p=n['Principled BSDF'];l.new(b.outputs['Color'],p.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.invert=True;bump.inputs['Strength'].default_value=.25;bump.inputs['Distance'].default_value=.004
    l.new(b.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
    return d

def pose(f,u,d,z):
    p=f.p(u,d,z);a=f.v;n=f.n
    return Matrix(((a.x,0,n.x,p.x),(a.y,0,n.y,p.y),(0,1,0,p.z),(0,0,0,1)))

def signage(c,f,m,asset):
    from refine_east_signs import text,box
    def font(name):
        v=bpy.data.fonts.load(str(asset/(name+'.otf')),check_existing=True);v.pack();return v
    sans=font('B033PortalSans'); serif=font('B033PortalSerif')
    p=pose(f,U,.488,3.110)
    box(c,'教10 · 学院门额米灰基板',m['sand'],p,4.96,.59,.100)
    text(c,'教10 · 门额金字（可编辑）','马克思主义学院',serif,m['gold'],p,.438,0,-.015,.111,1.14,maxw=4.42).data.extrude=.009
    q=pose(f,18.36,.183,4.71)
    box(c,'教10 · 楼号蓝牌',m['blue'],q,1.30,.39,.054)
    text(c,'教10 · 蓝牌白字（可编辑）','教10楼',sans,m['white'],q,.229,0,.002,.063,maxw=1.04).data.extrude=.004

def apply_teach10(scene,parent,layers,asset_dir=None):
    from build_blender import collection
    from build_east_gate import Batches
    f=face(layers)
    o,=[o for o in scene.objects if o.get('档案编号')=='B033']
    assert o.get('地图ID')==KEY and not bpy.data.collections.get(SCOPE)
    # Existing placeholder walls are a valid shape; do not retopologize or move roof.
    for v in o.data.vertices:
        w=o.matrix_world@v.co
        if abs(w.z-.04)<1e-5:v.co=o.matrix_world.inverted()@Vector((w.x,w.y,-.027))
    c=collection(SCOPE,parent);c['公开取景']=PANO+' · 035/6664883 b，036/6664882 r'
    c['精度']='西侧局部门窗；真实题名，数字字形替代；深度、线脚和间距视觉拟合，非测绘。'
    g=Batches(c);m=mats(f)
    def b(n,k,u,d,z,w,t,h):f.box(g,'教10西 · '+n,m[k],u,d,z,w,t,h)
    # The west placeholder extends behind this new material skin; non-viewed façades remain unchanged.
    b('红砖立墙','brick',f.w/2,.066,8.97,f.w,.139,12.46)
    b('灰石首层','stone',f.w/2,.139,1.465,f.w,.289,2.984)
    b('暗灰接地勒脚','shade',f.w/2,.225,.035,f.w,.146,.124)
    for z in (.47,1.02,1.57,2.12,2.90):
        b('灰石水平灰缝','shade',f.w/2,.292,z,f.w,.016,.011)
    for z in (5.25,8.37,11.58):
        b('米灰横向混凝土带','cream',f.w/2,.164,z,f.w,.177,.220)
    b('檐口上方米白横肩','cream',f.w/2,.190,14.63,f.w,.26,1.13)
    b('微挑檐边','shade',f.w/2,.235,15.18,f.w,.36,.074)
    # Visible one stacked window axis; other parts remain wall with no guessed openings.
    for u in (U-1.63,U+1.60,f.w-.36):
        b('米灰竖向混凝土肋','cream',u,.202,8.93,.31,.224,12.06)
    for z in (4.27,7.29,10.47):
        b('竖列窗 · 深槽','shade',U,.154,z,1.56,.105,1.62)
        b('竖列窗 · 灰绿玻璃','glass',U,.226,z,1.39,.031,1.46)
        for u in (U-.723,U+.723,U+.03):b('竖列窗 · 铝竖梃','metal',u,.262,z,.069,.090,1.58)
        for h in (-.76,.76):b('竖列窗 · 边框','metal',U,.262,z+h,1.53,.094,.075)
        b('竖列窗 · 旧浅石窗台','cream',U,.307,z-.848,1.68,.284,.135)
    # Silver outer vestibule frame, dark double doors, two transparent sidelights and shallow transom.
    b('入口深灰阴影','shade',U,.296,1.548,4.66,.070,2.736)
    for k in (-1,1):
        for z,h in ((.440,.63),(1.379,1.19),(2.404,.681)):
            b('侧窗 · 可见灰绿玻璃','glass',U+k*1.68,.375,z,1.22,.048,h)
        b('双扇暗灰门 · 玻璃','dark',U+k*.507,.391,1.265,.945,.063,2.276)
        b('双门 · 竖向拉手','metal',U+k*.161,.450,1.128,.070,.073,.366)
        b('双门 · 金属踢面','metal',U+k*.512,.442,.275,.965,.065,.220)
        for x in (U+k*1.047,U+k*2.316):
            b('入口 · 通高银灰立梃','metal',x,.425,1.470,.086,.131,2.857)
    b('双门 · 中缝竖梃','metal',U,.437,1.26,.050,.092,2.32)
    b('门上浅灰玻璃气窗','glass',U,.377,2.668,2.040,.041,.404)
    for z in (.122,.784,2.028,2.429,2.899):
        b('入口 · 外框/横窗梃','metal',U,.428,z,4.70,.119,.067)
    b('门槛灰石','stone',U,.58,.047,4.78,.794,.148)
    b('门前短铺地','paver',U,1.265,.003,5.20,1.65,.068)
    # Native 2500 px cube face shows plaques on the wall, not openings.
    for i in range(4):
        u=15.77+i*1.10
        b('墙挂矩形牌 · 灰金属无刻字','placard',u,.314,2.151,.900,.063,.580)
        for dx in (-.399,.399):
            for dz in (-.233,.233):
                f.tube(g,'教10西 · 牌角金属固定点',m['metal'],(u+dx,.347,2.151+dz),(u+dx,.365,2.151+dz),.020)
    signage(c,f,m,Path(asset_dir or Path(__file__).parent))
    for x in g.flush()+[v for v in c.objects if v.parent is None and (v.type=='FONT' or '基板' in v.name or '蓝牌' in v.name)]:
        w=x.matrix_world.copy();x.parent=o;x.matrix_parent_inverse=o.matrix_world.inverted();x.matrix_world=w
    return c

def preview(scene,out,f):
    eye=f.p(U+4.2,9.9,2.33);target=f.p(U+1.70,.25,4.02)
    d=bpy.data.cameras.new('教10楼西门审阅');d.lens=25
    cam=bpy.data.objects.new(d.name,d);scene.collection.objects.link(cam);cam.location=eye
    cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
    scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=False
    scene.render.resolution_x=950;scene.render.resolution_y=700;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='JPEG';scene.render.filepath=str(out.resolve());bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--view',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);sys.path[:0]=[str(a.project),str(a.project/'lod'),str(a.project/'lod/campus-finish')]
    with gzip.open(a.project/'lod/conference-east/scope-layers.json.gz','rt') as f:layers=json.load(f)
    scene=bpy.context.scene; c=apply_teach10(scene,scene.collection,layers)
    print('B033_EDITABLE',len(c.all_objects))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
    if a.view:preview(scene,a.out.with_name('teach10-west.jpg'),face(layers))
