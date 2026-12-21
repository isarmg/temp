"""Editable Summer Plaza landscape, no photo assets or animation.
Integration: from refine_summer_plaza import build; build(scope_layers)
Optional root links it below an existing landscape collection with build(data, parent).
"""
import argparse
import gzip
from itertools import combinations
import json
import math
import random
import sys
from pathlib import Path

import bpy


def collection(name, parent):
    result = bpy.data.collections.new(name)
    parent.children.link(result)
    return result


def mat(name, light, dark, scale, bump, rough=.8):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*light,1)
    m.use_nodes=True
    n=m.node_tree.nodes
    l=m.node_tree.links
    p=n.get('Principled BSDF')
    p.inputs['Roughness'].default_value=rough
    coords=n.new('ShaderNodeTexCoord')
    noise=n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=3.0
    l.new(coords.outputs['Object'],noise.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(*dark,1)
    ramp.color_ramp.elements[1].color=(*light,1)
    l.new(noise.outputs['Fac'],ramp.inputs[0])
    l.new(ramp.outputs[0],p.inputs['Base Color'])
    fine=n.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value=130.
    l.new(coords.outputs['Object'],fine.inputs['Vector'])
    b=n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value=.24
    b.inputs['Distance'].default_value=bump
    l.new(fine.outputs['Fac'],b.inputs['Height'])
    l.new(b.outputs['Normal'],p.inputs['Normal'])
    return m


class Geometry:
    def __init__(self):
        self.items={}

    def add(self, key, m, vs, fs):
        out,faces=self.items.setdefault((key,m),([], []))
        i=len(out)
        out.extend(vs)
        faces.extend(tuple(i+k for k in f) for f in fs)

    def box(self,key,m,x,y,z,a,b,c):
        self.add(key,m,[(x+dx*a/2,y+dy*b/2,z+dz*c/2) for dz in (-1,1)
                        for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))],
                 [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

    def stem(self,key,m,a,b,r0,r1,steps=7):
        from mathutils import Vector
        A,B=Vector(a),Vector(b)
        if (A-B).length < .0001:
            return
        w=(B-A).normalized()
        u=w.cross(Vector((0,0,1)))
        if u.length < .1:
            u=w.cross(Vector((0,1,0)))
        u.normalize()
        v=w.cross(u)
        vs=[P+(r*math.cos(t))*u+(r*math.sin(t))*v for P,r in ((A,r0),(B,r1))
            for t in [j*math.tau/steps for j in range(steps)]]
        self.add(key,m,vs,[tuple(range(steps-1,-1,-1)),tuple(range(steps,steps*2))]+[
            (i,(i+1)%steps,(i+1)%steps+steps,i+steps) for i in range(steps)])

    def leaflet(self,key,m,x,y,z,size,theta,drop):
        u=(math.cos(theta),math.sin(theta))
        v=(-u[1],u[0])
        verts=[(x+a*size*u[0]+b*size*v[0],y+a*size*u[1]+b*size*v[1],z-drop*a+c*size)
               for a,b,c in [(0,0,0),(.28,.18,0),(.61,.15,0),(1,0,0),
                            (.61,-.15,.012),(.28,-.18,.012),(.48,0,.12)]]
        self.add(key,m,verts,[(i,(i+1)%6,6) for i in range(6)])

    def pad(self,key,m,points,z,h):
        n=len(points)
        if n<3:
            return
        vs=[(x,y,z-dz) for dz in (h,0) for x,y in points]
        self.add(key,m,vs,[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[
            (i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])

    def flush(self,col):
        out=[]
        for (key,m),(vs,fs) in self.items.items():
            mesh=bpy.data.meshes.new(key)
            mesh.from_pydata(vs,[],fs)
            mesh.update()
            ob=bpy.data.objects.new(key,mesh)
            col.objects.link(ob)
            mesh.materials.append(m)
            out.append(ob)
        return out


def clip(poly, convex):
    # Input points normalized CCW. This polygon is a mildly skewed quadrilateral.
    for a,b in zip(convex,convex[1:]+convex[:1]):
        out=[]
        if not poly:
            return out
        def cross(p):
            return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
        for c,d in zip(poly,poly[1:]+poly[:1]):
            u,v=cross(c),cross(d)
            if (u>=0)!=(v>=0):
                t=u/(u-v)
                out.append((c[0]+t*(d[0]-c[0]),c[1]+t*(d[1]-c[1])))
            if v>=0:
                out.append(d)
        poly=out
    return poly


# Cross-plaza pitch and phase still follow the layout model. Two north/south
# views independently constrain the longitudinal band/centre-spacing ratio.
STRIPE_PITCH = 6.9
NORTH_SOUTH_BAND = .42
EAST_WEST_BAND = .286
STRIPE_OBJECT = '炭灰石带 · 粗方格'


def add_bands(geometry, material, ring):
    xmin, xmax = min(v[0] for v in ring), max(v[0] for v in ring)
    ymin, ymax = min(v[1] for v in ring), max(v[1] for v in ring)
    half_x, half_y = NORTH_SOUTH_BAND / 2, EAST_WEST_BAND / 2

    def stripe(x0,y0,x1,y1):
        polygon=clip([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],ring)
        geometry.pad(STRIPE_OBJECT,material,polygon,.246,.016)

    centres=[xmin+1.6+STRIPE_PITCH*i for i in range(6)]
    for x in centres:
        stripe(x-half_x,ymin,x+half_x,ymax)
    bays=list(zip([xmin]+[x+half_x for x in centres],
                  [x-half_x for x in centres]+[xmax]))
    for i in range(9):
        y=ymin+1.75+STRIPE_PITCH*i
        # Ends of the transverse pieces abut, not overlap, the longitudinal
        # stone, while the whole pattern remains clipped to the mapped outline.
        for a,b in bays:
            if b>a:
                stripe(a,y-half_y,b,y+half_y)


def check_bands(root):
    bands=[o for o in root.all_objects if o.name==STRIPE_OBJECT]
    assert len(bands)==1 and bands[0].type=='MESH'
    ob=bands[0]
    assert len(ob.data.materials)==1 and '炭灰' in ob.data.materials[0].name
    longs=[]
    cross=[]
    top=[]
    for p in ob.data.polygons:
        if p.normal.z<.99 or abs(p.center.z-.246)>.001:
            continue
        vs=[ob.data.vertices[i].co for i in p.vertices]
        xmin,xmax=min(v.x for v in vs),max(v.x for v in vs)
        ymin,ymax=min(v.y for v in vs),max(v.y for v in vs)
        top.append((xmin,xmax,ymin,ymax))
        dx,dy=xmax-xmin,ymax-ymin
        if dy>5:
            assert abs(dx-NORTH_SOUTH_BAND)<.00007,dx
            longs.append((xmin+xmax)/2)
        elif abs(dy-EAST_WEST_BAND)<.00007:
            cross.append(dy)
    centres=sorted(longs)
    assert len(centres)>=4 and all(abs(b-a-STRIPE_PITCH)<.00007
                                    for a,b in zip(centres,centres[1:])),centres
    assert len(cross)>=12 and len(top)>=len(cross)+len(longs)
    contacts=0
    for (a,b,c,d),(e,f,g,h) in combinations(top,2):
        dx,dy=min(b,f)-max(a,e),min(d,h)-max(c,g)
        assert min(dx,dy)<.00006, 'stone bands overlap'
        if abs(dx)<.00006 and dy>.25:
            contacts+=1
    assert contacts>=2*(len(centres)-1), 'stone crossing contacts missing'
    return {'longitudinal_bands':len(longs),'transverse_full_width_pieces':len(cross),
            'top_faces':len(top),'edge_contacts':contacts,'width_ratio':NORTH_SOUTH_BAND/STRIPE_PITCH}


def build(data,parent=None):
    scene=bpy.context.scene
    parent=parent or scene.collection
    root=collection('夏日广场精化 · 铺装、廊架、植物',parent)
    root['参考照片']='https://www.cugb.edu.cn/xyfg2/39115.jhtml ; https://www.cugb.edu.cn/u/cms/www/202210/311305316h1n.jpg'
    root['场地记述']='https://www.cugb.edu.cn/xynews/43236.jhtml'
    root['石带比例复核']='https://www.cugb.edu.cn/xynews/49479.jhtml ; https://bm.cugb.edu.cn/70xq/c/2022-10-31/765528.shtml'
    root['范围与精度']='仅夏日广场与南侧廊架。铺装边界用OSM；构件尺寸、铺纹、石色和植物个体为估设，非测绘。'
    pcol=collection('01 · 石板与边带',root)
    scol=collection('02 · 廊架与长椅',root)
    vcol=collection('03 · 紫藤枝条、叶片和花序',root)
    tcol=collection('04 · 树池及周边绿化',root)
    for col in list(scene.collection.children_recursive):
        if col==root:
            continue
        if col.name=='夏日广场 · 花岗岩板、树池和紫藤廊架':
            col.hide_render=True
            col.hide_viewport=True
    for o in scene.objects:
        if o.name=='夏日广场 · 米制花岗岩板铺纹':
            o.hide_render=True
            o.hide_viewport=True

    item=next(i for i in data['area_surfaces'] if i['key']=='w244249224')
    raw=item['polygon'][0]
    # Drop collinear intermediate points by a monotone hull; 5 cm inset
    # to keep actual editable tile geometry clear of mapped boundary.
    pts=sorted(set(map(tuple,raw)))
    def step(h,p):
        while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1]) <= (h[-1][1]-h[-2][1])*(p[0]-h[-2][0]):
            h.pop()
        h.append(p)
    lo,hi=[],[]
    for p in pts:step(lo,p)
    for p in reversed(pts):step(hi,p)
    ring=lo[:-1]+hi[:-1]
    cx=sum(p[0] for p in ring)/len(ring)
    cy=sum(p[1] for p in ring)/len(ring)
    ring=[(x+(cx-x)*.0025,y+(cy-y)*.0025) for x,y in ring]
    rnd=random.Random(224)
    paving=[mat('广场石板 · '+s,c,tuple(x*.73 for x in c),6.2,.007) for s,c in
            [('主灰',(.49,.464,.420)),('暖灰',(.52,.469,.414)),('浅灰',(.557,.522,.469)),
             ('冷灰',(.464,.449,.432)),('炭灰网格带',(.111,.105,.102))]]
    joint=mat('石板细灰缝',(.236,.232,.207),(.17,.172,.155),11,.008)
    g=Geometry()
    g.pad('抬起的广场基体',joint,ring,.206,.17)
    xmin,xmax=min(v[0] for v in ring),max(v[0] for v in ring)
    ymin,ymax=min(v[1] for v in ring),max(v[1] for v in ring)
    ax,ay=1.18,.66
    for j in range(math.ceil((ymax-ymin)/ay)+1):
        y=ymin+j*ay
        for i in range(math.ceil((xmax-xmin)/ax)+2):
            x=xmin+(i-1+j%2*.5)*ax
            w=.007
            clipped=clip([(x+w,y+w),(x+ax-w,y+w),(x+ax-w,y+ay-w),(x+w,y+ay-w)],ring)
            if len(clipped)<3:
                continue
            k=rnd.choices([0,1,2,3],[48,22,22,8])[0]
            g.pad('错缝花岗岩板 · '+str(k+1),paving[k],clipped,.240+rnd.uniform(-.0010,.0010),.036)
    add_bands(g,paving[4],ring)
    out=g.flush(pcol)
    for o in out:o['尺寸']='非实测。程序生成原生几何，可按材质编辑或按松散块分离。'

    wood=mat('廊架棕黄横梁',(.386,.240,.088),(.206,.106,.031),11,.006)
    paint=mat('廊架红棕色主构件',(.207,.105,.068),(.123,.063,.048),14,.004)
    post=mat('廊架淡暖石柱',(.55,.479,.383),(.397,.336,.265),10,.004)
    metal=mat('非高光角码',(.12,.127,.125),(.059,.06,.057),6,.002,.55)
    g=Geometry()
    xa,xb=-41.3,-12.6
    ya,yb=165.25,170.2
    for x in (-40.5,-34.1,-27.7,-21.3,-14.9):
        for y in (ya,yb):
            g.box('方柱足部 · 深石基座',paving[4],x,y,.34,.52,.53,.20)
            for off in (-.095,.095):
                g.box('细双柱 · 暖红褐色',paint,x+off,y,1.85,.072,.10,2.94)
            g.box('承梁处深色连接帽',metal,x,y,3.315,.28,.16,.046)
    for y in (ya,yb):
        for off in (-.17,.17):
            g.box('廊架两根连续纵梁',wood,(xa+xb)/2,y+off,3.48,xb-xa,.156,.29)
    for i in range(50):
        x=xa+i*(xb-xa)/49
        g.box('可编辑排栅横料',wood,x,(ya+yb)/2,3.665,.076,yb-ya+.73,.126)
    for y in (166.65,168.81):
        g.box('廊架局部拉条',wood,(xa+xb)/2,y,3.731,xb-xa+.10,.086,.090)
    for x,y in ((-38.4,171),(-32.1,171),(-25.7,171),(-19.3,171),(-9.7,202.2)):
        for i in range(5):
            g.box('檐下座椅 · 木板',wood,x,y-.217+i*.101,.695,1.99,.090,.052)
        for i in range(2):
            g.box('檐下座椅 · 靠背',wood,x,y-.259,.868+i*.134,1.96,.052,.101)
        for u in (-.73,.73):
            g.box('檐下座椅 · 石支座',post,x+u,y,.447,.25,.42,.41)
            g.stem('檐下座椅 · 靠背支架',metal,(x+u,y-.22,.55),(x+u,y-.251,1.05),.034,.025)
    g.flush(scol)

    greens=[mat('紫藤叶片 · 色阶'+str(i+1),c,tuple(v*.55 for v in c),22,.001,.76) for i,c in
            enumerate([(.09,.14,.037),(.15,.22,.051),(.23,.277,.064),(.30,.342,.091)])]
    for m in greens:
        m.node_tree.nodes.get('Principled BSDF').inputs['Subsurface Weight'].default_value=.065
    flowers=[mat('下垂紫藤花 · 色阶'+str(i+1),c,tuple(v*.68 for v in c),17,.001,.79) for i,c in
             enumerate([(.25,.129,.308),(.406,.233,.484),(.536,.364,.62)])]
    stem=mat('多年生木质化紫藤茎',(.21,.129,.083),(.101,.049,.026),19,.006)
    g=Geometry()
    for n,xx in enumerate((-40.5,-34.1,-27.7,-21.3,-14.9)):
        for side,y0 in enumerate((ya,yb)):
            if (n+side)%4==1:
                continue
            prev=(xx+.35,y0-.26,.26)
            for i in range(1,19):
                z=.29+i*.19
                cur=(xx+.26*math.sin(.87*i+n),y0+.23*math.cos(.66*i+n),z)
                g.stem('沿廊柱攀援的老藤',stem,prev,cur,.091-i*.003,.091-(i+1)*.003)
                prev=cur
            for sign in (-1,1):
                for k in range(8):
                    cur=(min(xb,max(xa,xx+sign*(k+1)*.52)),y0+(.26*math.sin(k*.85+xx)),
                         3.75+(.07*math.sin(k+xx)))
                    g.stem('梁上木质长藤',stem,prev,cur,.048-k*.004,.044-k*.004)
                    prev=cur
    for i in range(47):
        x=xa+(xb-xa)*(i+.4)/47
        for j in range(10):
            y=ya+.37+(yb-ya-.65)*j/9+rnd.uniform(-.16,.16)
            if rnd.random()> .69+.15*math.sin(x*.76+y*.8):
                continue
            x1=x+rnd.uniform(-.29,.29)
            z=rnd.uniform(3.65,3.94)
            start=(x1,y-.20,z-.03)
            end=(x1+.15,y+.25,z+.12)
            g.stem('叶轴与季生枝',stem,start,end,.007,.003,5)
            for k in range(9):
                theta=rnd.uniform(-.25,.25)+(1 if k%2 else -1)*1.28
                g.leaflet('紫藤复叶 · 独立折面',rnd.choice(greens),x1+.021*k,y-.11+.037*k,z,
                          rnd.uniform(.15,.33),theta,.035)
            if rnd.random()>.28:
                continue
            axis=rnd.uniform(.24,.49)
            z-=.18
            g.stem('花穗下垂轴',stem,(x1,y,z+.05),(x1+.026,y-.017,z-axis),.004,.002,5)
            for k in range(11):
                t=k/11
                theta=k*2.4
                off=(1-.65*t)*.122
                g.leaflet('紫藤花穗 · 分段瓣片',flowers[min(2,max(0,int(t*3+rnd.uniform(-.38,.38))))],
                          x1+off*.17*math.cos(theta),y+off*.17*math.sin(theta),z-axis*t,
                          off,theta,.042)
    g.flush(vcol)

    g=Geometry()
    soil=mat('树池土层',(.137,.100,.064),(.07,.052,.032),12,.013)
    bark=mat('树干龟纹',(.24,.185,.122),(.107,.078,.044),16,.025)
    for ti,(x,y,h) in enumerate(((-39,178.4,6.8),(-39.9,216.1,7.2),(-9.8,177.7,6.2),
                                 (-10.1,215.7,7.1),(-31.7,223.1,6.8),(-21.0,223.2,7.7))):
        g.box('方形树池土面',soil,x,y,.252,1.80,1.80,.025)
        for a in (-.93,.93):
            g.box('方树池石边',paving[4],x+a,y,.306,.10,1.97,.124)
            g.box('方树池石边',paving[4],x,y+a,.306,1.77,.10,.124)
        g.stem('乔木的树干与主枝',bark,(x,y,.25),(x+.10,y-.11,h*.80),.095,.025)
        for j in range(9):
            a=j*2.39996+ti
            rad=(1.17 if j<5 else .77)*rnd.uniform(.7,1.25)
            z=h*(.40+.052*j)
            xx=x+math.cos(a)*rad
            yy=y+math.sin(a)*rad
            zz=z+rnd.uniform(.55,1.14)
            g.stem('乔木的树干与主枝',bark,(x,y,z),(xx,yy,zz),.042,.011)
            for jj in range(7):
                b=jj*2.39996+ti
                rr=rnd.uniform(.28,.76)
                XXX=xx+rr*math.cos(b)
                YYY=yy+rr*math.sin(b)
                ZZZ=zz+rnd.uniform(-.18,.74)
                g.stem('幼树末端细枝',bark,(xx,yy,zz),(XXX,YYY,ZZZ),.012,.002,5)
                for k in range(18):
                    g.leaflet('树冠折面叶簇',rnd.choice(greens),XXX+rnd.uniform(-.37,.37),
                              YYY+rnd.uniform(-.37,.37),ZZZ+rnd.uniform(-.25,.33),
                              rnd.uniform(.115,.235),rnd.uniform(0,6.28),rnd.uniform(-.07,.10))
    g.flush(tcol)
    from summer_plaza_steps import apply as apply_steps, check as check_steps
    step_face=mat('石级立面 · 中灰花岗岩',(.34,.326,.30),(.27,.254,.23),9,.005)
    step_walk=mat('石级外侧 · 浅暖色接步带',(.56,.52,.43),(.42,.389,.322),11,.0035)
    apply_steps(root,paving[1],step_face,step_walk)
    check_steps(root)
    return root


def stand_alone():
    parser=argparse.ArgumentParser()
    parser.add_argument('--layers',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--preview',type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    data=json.load(gzip.open(args.layers,'rt') if args.layers.suffix=='.gz' else args.layers.open())
    build(data)
    scene=bpy.context.scene
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out.resolve()),compress=True)
    if args.preview:
        # Use existing static view, only make a still, no keyframes.
        scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and '夏日广场' in o.name)
        scene.render.resolution_x=900
        scene.render.resolution_y=600
        scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='JPEG'
        scene.render.engine='CYCLES'
        scene.cycles.samples=26
        scene.cycles.use_denoising=False
        scene.render.filepath=str(args.preview.resolve())
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    stand_alone()
