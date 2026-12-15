"""East Yaolan: mapped w244249229 axis and evidence-bounded inside-campus width."""
from pathlib import Path
from math import ceil
import gzip,json,sys
import bpy,bmesh

COL='44 · 摇篮路东段 · 原轴铺面路缘与支路留口'
CURB='路沿石 · 与地图道路轮廓一致'
ROAD='w244249229'
LO,HI=144.18,512.78
CARRIAGE=7.18
OPENINGS={
   -1:((391.52,400.46,'操场侧斜口'),),
   1:((163.2,169.4,'馆东车道'),(204.4,212.2,'行政与书院侧支巷'),
      (293.6,301.1,'北行支路'),(400.55,408.40,'逸夫与体育场之间支路'))}


def sides(poly,x):
    ps=[a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in zip(poly,poly[1:]+poly[:1])
          if min(a[0],b[0])<=x<max(a[0],b[0])]
    if len(ps)<2:raise ValueError(f'Ambiguous Yaolan polygons at {x}')
    return min(ps),max(ps)


def smooth(x):
    t=max(0.,min(1.,x));return t*t*(3-2*t)


def frac(x):return min(smooth((x-LO)/10.2),smooth((HI-x)/8.40))


def old_east(group):
    xs=[p.x for p in group];ys=[p.y for p in group]
    return min(xs)>143.9 and 111<min(ys)<138.0 and max(ys)<140.


def curb_islands(o):
    pool=set(range(len(o.data.vertices)));adj={i:[] for i in pool}
    for e in o.data.edges:
        a,b=e.vertices;adj[a].append(b);adj[b].append(a)
    while pool:
        q=[pool.pop()]
        for i in q:
            for j in adj[i]:
                if j in pool:pool.remove(j);q.append(j)
        yield q,[o.matrix_world @ o.data.vertices[i].co for i in q]


def trim_east(scene):
    o=scene.objects[CURB]
    if o.get('摇篮路东段道牙重设'):raise ValueError('Already applied eastern curb replacement')
    if not o.get('东门斜路口切线'):
        raise ValueError('Apply and validate East Gate diagonal and its physical junction first.')
    east=[i for ids,ps in curb_islands(o) if old_east(ps) for i in ids]
    if len(east)!=640:raise ValueError(f'Expected only 80 old eastern curb sections, found {len(east)} vertices.')
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[i] for i in east],context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update()
    o['摇篮路东段道牙重设']='仅80个东段组合旧道牙从原对象替换，西段46个位置及网格未改。'
    return o


def edge(road,j,x):
    a,b=sides(road,x);o=frac(x)*(CARRIAGE-(b-a))/2
    return (a-o if j<0 else b+o)


def drop(side,x):
    d=min(max(a-x,x-b,0.) for a,b,_ in OPENINGS[side])
    return smooth(d/1.30)


def apply_yaolan_east_road(scene,parent,layers):
    line=next(o['polygon'][0] for o in layers['road_surfaces'] if o['key']==ROAD and o['name']=='摇篮路')
    trim_east(scene)
    c=bpy.data.collections.new(COL);parent.children.link(c)
    root=bpy.data.objects.new('摇篮路东段 · 原地图路轴及五处入路开口',None);c.objects.link(root)
    root['设计范围']='x≈144.2–512.8校园原有路权；不动x132中北路口、不铺到学院路、不把未确认的人行间隙变成车道。'
    root['估设']='原图明确两车道，未标物理宽；独立正射与校内全景辨地边，常段车面拟合约7.18m。两端渐缩，与原路面高程相接。'
    root['实景']='校方056、055、051、049、040沿场侧全景；灰沥青，黄边局部，路缘断开支路。'
    def mat(name,col,rough=.82):
        m=bpy.data.materials.new('摇篮东段 · '+name);m.diffuse_color=(*col,1);m.use_nodes=True
        t=m.node_tree;sh=t.nodes.get('Principled BSDF');sh.inputs['Base Color'].default_value=(*col,1);sh.inputs['Roughness'].default_value=rough
        g=t.nodes.new('ShaderNodeNewGeometry');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=101.;n.inputs['Detail'].default_value=2.2
        t.links.new(g.outputs['Position'],n.inputs[0]);b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.21;b.inputs['Distance'].default_value=.012
        t.links.new(n.outputs['Fac'],b.inputs['Height']);t.links.new(b.outputs[0],sh.inputs['Normal'])
        return m
    asphalt=mat('粗细灰沥青',(.133,.143,.139))
    lip=mat('路边灰青石收口',(.32,.329,.301))
    walk=mat('较浅灰压边平坡',(.264,.272,.248))
    yellow=mat('旧黄断续边涂',(.617,.452,.139))
    P={}
    def quad(name,coords,mat):
        v,f,m=P.setdefault(name,[[],[],mat])
        k=len(v);v.extend(coords);f.append((k,k+1,k+2,k+3))
    def band(name,xa,xb,ya,yb,zn,zm,mat):
        quad(name,[(xa,min(ya),zn),(xb,min(yb),zm),(xb,max(yb),zm),(xa,max(ya),zn)],mat)
    n=ceil((HI-LO)/.72)
    ys=sorted(set([LO+i*(HI-LO)/n for i in range(n+1)]+[k for j in OPENINGS for x in OPENINGS[j] for k in x[:2]]))
    surf=lambda x:.0529+(.0559-.0529)*min(smooth((x-LO)/1.88),smooth((HI-x)/1.83))
    for a,b in zip(ys,ys[1:]):
        la,ra=(edge(line,j,a) for j in (-1,1));lb,rb=(edge(line,j,b) for j in (-1,1))
        band('东段连续沥青双向轴',a,b,(la,ra),(lb,rb),surf(a),surf(b),asphalt)
        for j in (-1,1):
            ay=la if j<0 else ra;by=lb if j<0 else rb
            gate=drop(j,(a+b)/2)
            # At every branch no raised kerb. Small shoulder fan keeps a visible paved mouth.
            if gate<.005:
                aw=(.46+.17*frac(a))*j;bw=(.46+.17*frac(b))*j
                band('五处支路近地接驳',a,b,(ay-.03*j,ay+aw),(by-.03*j,by+bw),
                     surf(a)-.007,surf(b)-.007,walk)
            if gate>.008 and min(frac(a),frac(b))>.40:
                h=lambda x:.057+.071*drop(j,x)
                band('分段低缘石，入口平降',a,b,(ay,ay+.15*j),(by,by+.15*j),h(a),h(b),lip)
            # Narrow yellow edging in confirmed east/central street sections; no invented central arrows.
            if gate>.98 and any(u<(a+b)/2<v for u,v in ((225,287),(314,385),(425,485))):
                if j==1 or (j==-1 and (a+b)/2>314):
                    band('路缘局部黄漆',a,b,(ay-.12*j,ay-.049*j),(by-.12*j,by-.049*j),surf(a)+.0029,surf(b)+.0029,yellow)
    for label,(v,f,m) in P.items():
        name='摇篮路东段 · '+label;d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();d.materials.append(m)
        o=bpy.data.objects.new(name,d);c.objects.link(o);o.parent=root
        if '黄漆' not in label:
            q=o.modifiers.new('向下接原地表','SOLIDIFY');q.thickness=.169 if '缘石' in label else .094;q.offset=-1.
    bpy.context.view_layer.update();return c


def main():
    a=sys.argv[sys.argv.index('--')+1:]
    with gzip.open(a[0],'rt') as f:l=json.load(f)
    s=bpy.context.scene;apply_yaolan_east_road(s,s.collection,l);bpy.ops.wm.save_as_mainfile(filepath=str(Path(a[1]).resolve()),compress=True)
if __name__=='__main__':main()
