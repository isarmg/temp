"""A restrained repaving patch in the existing 教2–教3 through-lane."""
import argparse,gzip,json,sys
from pathlib import Path
import bpy
from mathutils import Vector

SCOPE='教2—教3间通道 · 2026灰石板局部'
PAVERS='教2教3夹道 · 浅灰交错长石板'
EDGES='教2教3夹道 · 平接低石边'
NEWS='https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml'
PHOTO='https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314527.jpg'
PANO='https://www.cugb.edu.cn/pano/qjxy/b/'
# Image-estimated inner strip, deliberately short of the adjacent end entry.
X0,X1=436.80,451.40
S0,S1=177.95,178.25
N0,N1=181.85,182.00
XYZ_BASE=-.027
TOP=-.013
JOIN=-.019
JOIN_RUN=.46
RIM=.096


def boundaries(x):
    t=(x-X0)/(X1-X0)
    return S0+(S1-S0)*t,N0+(N1-N0)*t


def contains(x,y,ring):
    return bool(sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]
                    for a,b in zip(ring,ring[1:]+ring[:1]))%2)


def tiling():
    m=bpy.data.materials.new('夹道2026 · 浅灰交错长方石板')
    m.diffuse_color=(.435,.464,.456,1)
    m.use_nodes=True; nt=m.node_tree; n=nt.nodes;l=nt.links
    surf=n['Principled BSDF'];surf.inputs['Roughness'].default_value=.84
    pos=n.new('ShaderNodeNewGeometry')
    local=n.new('ShaderNodeVectorMath');local.operation='SUBTRACT'
    local.inputs[1].default_value=(X0,S0,0);l.new(pos.outputs['Position'],local.inputs[0])
    tex=n.new('ShaderNodeTexBrick');tex.offset=.5;tex.offset_frequency=2;tex.squash=1.
    l.new(local.outputs['Vector'],tex.inputs['Vector'])
    for k,v in {'Scale':1.,'Brick Width':1.06,'Row Height':.54,
                'Mortar Size':.0038,'Mortar Smooth':.0015,
                'Color1':(.290,.316,.309,1),'Color2':(.492,.505,.478,1),
                'Mortar':(.185,.207,.204,1)}.items():tex.inputs[k].default_value=v
    fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=134
    fine.inputs['Detail'].default_value=2.0;l.new(local.outputs['Vector'],fine.inputs['Vector'])
    d=n.new('ShaderNodeMapRange');d.inputs['To Min'].default_value=.80
    d.inputs['To Max'].default_value=1.11;l.new(fine.outputs['Fac'],d.inputs['Value'])
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    l.new(tex.outputs['Color'],mix.inputs[1]);l.new(d.outputs[0],mix.inputs[2])
    l.new(mix.outputs[0],surf.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.invert=True
    bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.0033
    l.new(tex.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],surf.inputs['Normal'])
    return m


def strip(gen,label,m,low,high):
    vs=[];fs=[]; xs=[X0,X0+JOIN_RUN,X1-JOIN_RUN,X1]
    for i,x in enumerate(xs):
        s,n=boundaries(x); z=JOIN if i in (0,3) else TOP
        a,b=s+low,n+high
        vs.extend([(x,a,XYZ_BASE),(x,b,XYZ_BASE),(x,a,z),(x,b,z)])
    for j in range(0,12,4):
        fs.extend([(j+2,j+6,j+7,j+3),(j,j+1,j+5,j+4),
                   (j,j+4,j+6,j+2),(j+1,j+3,j+7,j+5)])
    fs.extend([(0,2,3,1),(12,13,15,14)])
    gen.surf(label,m,vs,fs)

def apply_teaching_lane(scene,parent,layers):
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    assert not bpy.data.collections.get(SCOPE)
    assert {r['key'] for r in layers['buildings'] if r['archive_code'] in {'B008','B009'}}=={'w171762555','w171762556'}
    # Fixed baseline plus unaltered archived polygons. These checks fail before
    # editing if a later map revision pushes any lot or road into this strip.
    blockers=[g for r in layers['buildings']+layers['road_surfaces'] for g in r['polygon']]
    for i in range(21):
        x=X0+(X1-X0)*i/20; s,n=boundaries(x)
        for j in range(9):
            y=s+(n-s)*j/8
            assert any(contains(x,y,p) for p in layers['campus'])
            assert not any(contains(x,y,p) for p in blockers)
    c=collection(SCOPE,parent)
    c['官方新闻']=NEWS;c['原照时相']=PHOTO
    c['方向证据']=PANO+' · 015/6664903 b；016/6664902 b、l'
    c['范围']='教2南、教3北间无映射way的一段，宽度和石板尺度按照片拟合，非实测；不改原地表、入口和东侧原路。'
    g=Batches(c)
    strip(g,PAVERS,tiling(),RIM,-RIM)
    edge=noise_mat('夹道2026 · 旧浅灰平接石边','737f7d','a5ada5',.86,12,135,.002)
    # Split one consolidated object into two disjoint closed rims by each y boundary.
    # The rim uses the same z as the paving, never a new raised kerb.
    vs=[];fs=[]
    for side in (0,1):
        k=len(vs)
        for i,x in enumerate([X0,X0+JOIN_RUN,X1-JOIN_RUN,X1]):
            s,n=boundaries(x);a,b=(s,s+RIM) if side==0 else (n-RIM,n)
            z=JOIN if i in (0,3) else TOP
            vs.extend([(x,a,XYZ_BASE),(x,b,XYZ_BASE),(x,a,z),(x,b,z)])
        for j in range(k,k+12,4):
            fs.extend([(j+2,j+6,j+7,j+3),(j,j+1,j+5,j+4),
                       (j,j+4,j+6,j+2),(j+1,j+3,j+7,j+5)])
        fs.extend([tuple(k+i for i in (0,2,3,1)),tuple(k+i for i in (12,13,15,14))])
    g.surf(EDGES,edge,vs,fs)
    assert len(g.flush())==2
    return c

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--project',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    sys.path[:0]=[str(a.project),str(a.project/'lod'),str(a.project/'lod/campus-finish')]
    with gzip.open(a.project/'lod/conference-east/scope-layers.json.gz','rt') as z: layers=json.load(z)
    scene=bpy.context.scene
    c=apply_teaching_lane(scene,scene.collection,layers)
    print('TEACHING_LANE_APPLIED',len(c.objects))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
