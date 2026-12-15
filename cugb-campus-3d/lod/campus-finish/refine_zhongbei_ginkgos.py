"""Editable B021-side row of Ginkgo biloba, south of the Zhongbei gate."""
from pathlib import Path
from math import cos,sin,pi
import gzip,json,random,sys
import bpy
from mathutils import Vector

TITLE='38 · 中北门内 · 学17路侧银杏'
SOURCE='https://www.cugb.edu.cn/pano/qjxy/b/'
AUTUMN='https://bm.cugb.edu.cn/70xq/upload/resources/image/2022/09/23/207784_700x700.jpg'
STATIONS=(270.8,277.9,285.85,293.05,301.0,308.65)
HEIGHTS=(8.7,9.9,9.25,10.15,9.5,8.6)
OFFSETS=(2.22,2.32,2.21,2.40,2.27,2.46)
SIDES=9
LEAF_PER_SPRAY=40


def west(road,y):
    cuts=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(road,road[1:]+road[:1])
          if min(a[1],b[1])<=y<max(a[1],b[1])]
    if len(cuts)<2:raise ValueError(f'Unexpected middle north road at y={y}')
    return min(cuts)


def material(name,col,roughness=.78,trans=False,noise=False):
    mat=bpy.data.materials.new('中北银杏 · '+name)
    mat.diffuse_color=(*col,1);mat.use_nodes=True;t=mat.node_tree;n=t.nodes;l=t.links
    s=n.get('Principled BSDF');s.inputs['Roughness'].default_value=roughness
    s.inputs['Base Color'].default_value=(*col,1)
    s.inputs['Specular IOR Level'].default_value=.15
    if noise:
        p=n.new('ShaderNodeNewGeometry');a=n.new('ShaderNodeTexNoise');b=n.new('ShaderNodeVectorMath')
        b.operation='MULTIPLY';b.inputs[1].default_value=(22.,22.,3.8)
        l.new(p.outputs['Position'],b.inputs[0]);l.new(b.outputs[0],a.inputs['Vector'])
        a.inputs['Scale'].default_value=1.;a.inputs['Detail'].default_value=4.
        ramp=n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position=.14;ramp.color_ramp.elements[0].color=(*(c*.49 for c in col),1)
        ramp.color_ramp.elements[1].position=.93;ramp.color_ramp.elements[1].color=(*(c*1.43 for c in col),1)
        l.new(a.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],s.inputs['Base Color'])
        bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.018
        l.new(a.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs[0],s.inputs['Normal'])
    if trans:
        tr=n.new('ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(*(c*.96 for c in col),1)
        mx=n.new('ShaderNodeMixShader');mx.inputs[0].default_value=.22
        l.new(s.outputs[0],mx.inputs[1]);l.new(tr.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n.get('Material Output').inputs[0])
    return mat


class Part:
    def __init__(self):
        self.v=[];self.f=[];self.mat=[]
    def append(self,coords,faces,mid):
        k=len(self.v);self.v.extend(coords);self.f.extend(tuple(k+i for i in f) for f in faces)
        self.mat.extend([mid]*len(faces))
    def branch(self,path,rr,rng,mids):
        rings=[]
        for i,p in enumerate(path):
            d=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
            a=d.cross(Vector((0,1,0)))
            if a.length<.03:a=d.cross(Vector((1,0,0)))
            a.normalize();b=d.cross(a)
            rings.extend(p+(a*cos(j*2*pi/SIDES)+b*sin(j*2*pi/SIDES))*rr[i]*rng.uniform(.85,1.15) for j in range(SIDES))
        k=(len(path)-1)*SIDES
        self.append(rings,[tuple(range(SIDES-1,-1,-1)),tuple(range(k,k+SIDES))],mids[0])
        # Append side surfaces using the same vertices so ring transitions are physically welded.
        base=len(self.v)-len(rings)
        for i in range(len(path)-1):
            j0=base+i*SIDES
            self.f.extend((j0+j,j0+(j+1)%SIDES,j0+SIDES+(j+1)%SIDES,j0+SIDES+j) for j in range(SIDES))
            self.mat.extend([mids[min(i,len(mids)-1)]]*SIDES)
    def leaf(self,p,u,v,sz,mat_index,rng):
        # Explicit broad petiole-to-fan mesh, scalloped rim and recessed middle apex.
        # One triangular inner fold fan supports shadow/highlight and editable individual leaves.
        n=u.cross(v)
        w=sz*rng.uniform(.9,1.19);d=sz*rng.uniform(.69,.93)
        profile=[(0.,.08),(-.30,.27),(-.57,.48),(-.62,.73),(-.47,.97),(-.27,1.06),(-.13,1.02),
                 (0.,.85+rng.uniform(0,.09)),(.14,1.02),(.30,1.07),(.55,.94),(.62,.73),(.53,.46),(.26,.25)]
        fold=rng.uniform(.04,.19)*sz
        vs=[p+u*(a*w)+v*(b*d)+n*(fold*(abs(a)**.7+b*.2)) for a,b in profile]
        vs.append(p+v*.52*d+n*(-fold*.31))
        self.append(vs,[tuple([len(profile),i,(i+1)%len(profile)]) for i in range(len(profile))],mat_index)
    def object(self,name,c,root,mats):
        data=bpy.data.meshes.new(name);data.from_pydata(self.v,[],self.f);data.update()
        for m in mats:data.materials.append(m)
        for p,i in zip(data.polygons,self.mat):p.material_index=i
        o=bpy.data.objects.new(name,data);c.objects.link(o);o.parent=root
        return o


def shape_tree(h,seed,shade):
    rng=random.Random(seed);wood=Part();leaf=Part()
    lean=Vector((rng.uniform(-.30,.30),rng.uniform(-.30,.30),0))
    p=[Vector((0,0,-.036)),Vector((.014,.008,.21)),Vector((.022,-.014,.86)),
       lean*.20+Vector((0,0,h*.35)),lean*.63+Vector((.09,.01,h*.59)),
       lean*.91+Vector((.14,-.08,h*.78)),lean+Vector((.11,0,h*.96))]
    dia=rng.uniform(.145,.192)
    wood.branch(p,[dia*1.4,dia*1.06,dia,dia*.80,dia*.55,dia*.39,dia*.075],
                rng,[1,1,0,0,0,0])
    sectors=21
    for j in range(sectors):
        f=.32+.593*(j/(sectors-1)); theta=j*2.39996+rng.uniform(-.27,.27)
        a=Vector((cos(theta),sin(theta),0));cross=Vector((-a.y,a.x,0))
        c=lean*(f*.65)+Vector((.08,.016,h*f))
        width=(.63+(.80*sin((f-.26)*pi/.77)))*rng.uniform(.80,1.28)
        # Lift the lower tiers away from pedestrians; keep each silhoutte loose at the top.
        rise=rng.uniform(.96,1.95)*(1.11-.20*(f-.38))
        tip=c+a*width+cross*rng.uniform(-.34,.36)+Vector((0,0,rise))
        if tip.z>h:tip.z=h+rng.uniform(-.17,.23)
        mid=c.lerp(tip,.51)+a*.24-Vector((0,0,.10))
        rr=dia*rng.uniform(.38,.55)*(1.13-.56*f)
        wood.branch([c,mid,tip],[rr,rr*.56,.009],rng,[0,0])
        for k in range(4):
            q=mid.lerp(tip,(k+.33)/4)
            sgn=(-1 if k%2 else 1)
            q1=q+a*rng.uniform(.12,.44)+cross*sgn*rng.uniform(.35,.70)+Vector((0,0,rng.uniform(.20,.56)))
            wood.branch([q,q.lerp(q1,.60),q1],[.016,.009,.0038],rng,[0,0])
            for n in range(LEAF_PER_SPRAY):
                along=rng.uniform(.08,1.17)
                center=q.lerp(q1,along)+a*rng.uniform(-.41,.41)+cross*rng.uniform(-.46,.46)+Vector((0,0,rng.uniform(-.29,.35)))
                th=rng.uniform(0,2*pi); pitch=rng.uniform(-.66,.92)
                u=Vector((cos(th),sin(th),rng.uniform(-.33,.33))).normalized()
                v=Vector((-sin(th),cos(th),pitch)).normalized();v=(v-u*v.dot(u)).normalized()
                # At close range explicit ginkgo shape; subtly enlarged toward far crown tips for readable density.
                sz=rng.uniform(.105,.214)
                mi=rng.choices([0,1,2,3],(6,9,5,2) if shade else (3,7,9,4))[0]
                leaf.leaf(center,u,v,sz,mi,rng)
    return wood,leaf


def apply_zhongbei_ginkgos(scene,parent,layers):
    road=next(o['polygon'][0] for o in layers['road_surfaces'] if o['key']=='w136728280')
    c=bpy.data.collections.new(TITLE);parent.children.link(c)
    c['位置依据']='088/6664830 f、r、l 三向，路内西侧、学17东面，非东门树列；单株为照片拟合。'
    c['参考全景']=SOURCE;c['校方秋季照片']=AUTUMN
    col=c.name
    bark=material('灰褐纵纹木皮',(.205,.165,.119),noise=True)
    lime=material('淡灰涂白树脚',(.566,.567,.523),noise=True)
    palette=[(.108,.193,.049),(.151,.265,.058),(.189,.331,.078),(.244,.397,.096)]
    greens=[material('夏季扇叶 '+str(i+1),v,roughness=.6,trans=True) for i,v in enumerate(palette)]
    deps=bpy.context.evaluated_depsgraph_get()
    art=[]
    # Ground elevations sampled before adding any foliage or trunks.
    for i,(y,h,off) in enumerate(zip(STATIONS,HEIGHTS,OFFSETS)):
        x=west(road,y)-off
        hit,point,normal,_,o,_=scene.ray_cast(deps,Vector((x,y,1.7)),Vector((0,0,-1)),distance=2.2)
        if not hit or normal.z<.65 or abs(point.z)>.32:raise ValueError(f'No suitable ground for tree {i+1}: {x},{y}')
        art.append((i,x,y,point.z,h,o.name))
    for i,x,y,z,h,ground in art:
        name=f'中北门内 · 银杏 {i+1:02d}'
        root=bpy.data.objects.new(name,None);c.objects.link(root);root.location=(x,y,z)
        root['物种']='银杏 Ginkgo biloba'
        root['站点拟合']='成排列位置、间距、树高来自相对边线视觉拟合；不是逐株测量。'
        root['原有地面']=ground;root['树龄差异随机种子']=6664830+i*71
        wood,leaf=shape_tree(h,6664830+i*71,i%3==1)
        wood.object(name+' · 主干和向上分叉',c,root,[bark,lime])
        lm=leaf.object(name+' · 连体网格中的独立扇叶',c,root,greens)
        lm['扇叶数量']=sectors_number();lm['叶片形状']='十四缘点、扇开缺刻、弧边叶脉折面，原生网格。'
    bpy.context.view_layer.update()
    return c


def sectors_number():return 21*4*LEAF_PER_SPRAY


def main():
    a=sys.argv[sys.argv.index('--')+1:]
    with gzip.open(a[0],'rt') as f: d=json.load(f)
    s=bpy.context.scene;apply_zhongbei_ginkgos(s,s.collection,d)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a[1]).resolve()),compress=True)

if __name__=='__main__':main()
