"""Evidence-bounded two low rows east of the NE gate and the open lane between."""
from pathlib import Path
import sys
import bpy

COL='40 · 东北门东侧 · 两排平房和中间通道'
LEGACY='w1046074499'
GATE='n5920349970'
# North/south across the middle lane, not a parcel-station footprint.
NORTH=(((351.5,328.8),(368.3,329.03),(368.3,341.2),(351.5,341.0),3.85,'蓝灰'),
       ((368.3,329.03),(435.45,330.08),(435.45,342.0),(368.3,341.2),4.13,'浅灰'))
SOUTH=(((353.55,314.12),(400.39,314.68),(400.39,323.58),(353.55,323.00),3.36,'深灰'),
       ((405.16,314.95),(418.13,315.13),(418.13,323.65),(405.16,323.48),3.14,'浅灰'),
       ((421.1,316.25),(428.38,316.38),(428.38,324.05),(421.1,323.91),3.22,'蓝灰'))
# Retain the separate southern gap below the rows. Do not infer where the parcel operation occupies it.
LANE=((343.15,325.18),(345.12,325.219),(348.20,325.300),(353.0,325.360),(371.9,325.56),(401.2,325.84),(428.85,326.10))
WIDTH=3.18


def setup_material(name,base,noise=False):
    m=bpy.data.materials.new('东北门内平房 · '+name);m.use_nodes=True;m.diffuse_color=(*base,1)
    t=m.node_tree;n=t.nodes;l=t.links
    p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*base,1);p.inputs['Roughness'].default_value=.84
    if noise:
        g=n.new('ShaderNodeNewGeometry');a=n.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=16.
        a.inputs['Detail'].default_value=3.2;l.new(g.outputs['Position'],a.inputs[0])
        c=n.new('ShaderNodeValToRGB')
        for e,q,h in zip(c.color_ramp.elements,(.24,.78),(.53,1.28)):e.position=q;e.color=(*(x*h for x in base),1)
        l.new(a.outputs['Fac'],c.inputs[0]);l.new(c.outputs[0],p.inputs['Base Color'])
        b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=.012
        l.new(a.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    return m


def apply_ne_gate_low_rows(scene,parent,layers):
    t=next(x for x in layers['buildings'] if x['key']==LEGACY and x['archive_code']=='B103')
    gate=next(p for p in layers['points'] if p['key']==GATE)
    if not 339<gate['x']<343 or abs(t['scope_cut_fraction']-1)>.001:raise ValueError('Unexpected scope or gate geometry.')
    previous=next(o for o in scene.objects if o.get('地图ID')==LEGACY and o.get('档案编号')=='B103')
    c=bpy.data.collections.new(COL);parent.children.link(c)
    root=bpy.data.objects.new('东北门东侧小院 · 两排平房',None);c.objects.link(root)
    root['原底图档案']='B103/w1046074499 原合并模型隐藏保留，北排及南排分段为航影估设。'
    root['地大快递驿站']='校方确认在东北门东侧小院；北排北面小路的驿站模型由独立组件添加，平房和排间道不充当驿站。'
    root['地址来源']='https://hqjt.cugb.edu.cn/c/2024-08-23/807923.shtml'
    root['几何来源']='Esri World Imagery / Google Satellite；与北门点、海业西北角、教1北缘对齐。'
    root['注意']='不封闭中间道以及南侧空隙，不改变成府路、东北门、海业商务发展中心、教1楼。'
    for old in tuple(scene.objects):
        if old==previous or old.name.startswith(previous.name+' · ') or old.name=='B103 · 屋顶编号':
            old.hide_viewport=True;old.hide_render=True
    wall=setup_material('未核面浅灰抹灰',(.355,.335,.297),True)
    foot=setup_material('近地灰暗带',(.214,.217,.207),True)
    asphalt=setup_material('中道中性沥青',(.101,.109,.113),True)
    roofs={k:setup_material('低脊或浅坡色块 '+k,r,True) for k,r in
         {'蓝灰':(.203,.232,.251),'深灰':(.206,.215,.220),'浅灰':(.361,.349,.301)}.items()}
    def build(name,xyz,fs,m):
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(xyz,[],fs);mesh.update();mesh.materials.append(m)
        o=bpy.data.objects.new(name,mesh);c.objects.link(o);o.parent=root;return o
    def prism(name,plan,z0,z1,m):
        if isinstance(z1,(int,float)):z1=[z1]*4
        xyz=[(x,y,z0) for x,y in plan]+[(x,y,z) for (x,y),z in zip(plan,z1)]
        return build(name,xyz,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    for tag,seq in [('北排',NORTH),('南排',SOUTH)]:
        for i,seg in enumerate(seq,1):
            corners=seg[:4];height,style=seg[4:]
            label=f'东北门内 · {tag} {i}'
            prism(label+' · 基部',corners,-.029,.35,foot)
            prism(label+' · 低墙',corners,.345,height-.055,wall)
            # Extremely subtle roof fall; no unverified roof fixtures, window rhythm or doors.
            prism(label+' · 屋面',corners,height-.060,[height+.03,height+.03,height+.012,height+.012],roofs[style])
    pairs=[(x,y-WIDTH/2,z) for (x,y),z in zip(LANE,(.0524,.0511,.026,.013,.012,.012,.011))]
    coords=[(x,y,z) for x,y,z in pairs]+[(x,y+WIDTH,z) for x,y,z in pairs]
    k=len(LANE);f=[(j,j+1,j+1+k,j+k) for j in range(k-1)]
    o=build('东北门内 · 两排之间保留东西通道',coords,f,asphalt)
    o['性质']='静态保留通行带；宽度与位置为航影及OSM接驳拟合。不是快递棚脚印。'
    mod=o.modifiers.new('通道实体薄层并接现地面','SOLIDIFY');mod.thickness=.061;mod.offset=-1.
    bpy.context.view_layer.update()
    return c


def main():
    import gzip,json
    a=sys.argv[sys.argv.index('--')+1:]
    with gzip.open(a[0],'rt') as f: layers=json.load(f)
    s=bpy.context.scene;apply_ne_gate_low_rows(s,s.collection,layers)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a[1]).resolve()),compress=True)
if __name__=='__main__':main()
