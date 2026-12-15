"""East Gate plaza to east-end Yaolan via mapped diagonal w437731458."""
from math import hypot
from pathlib import Path
import sys,json,gzip
import bpy,bmesh

COL='43 · 冬旭广场至东操场侧 · 斜路'
CURB='路沿石 · 与地图道路轮廓一致'
OPEN=(391.62,400.27)
# Projected OSM center nodes except final interior plaza transition.
CONTROL=((394.0883,128.2167),(401.6035,116.8509),(422.0127,85.9659),
         (430.3047,73.4178),(439.6,61.45),(450.55,47.12),(460.37,34.0),
         (466.45,26.48),(468.14,25.75),(471.20,25.54))
PROFILE=([4.13,3.10,3.14,3.15,3.11,3.06,2.85,2.45,2.05,1.99],
         [3.74,3.16,3.11,3.08,3.04,3.05,2.90,2.43,2.06,2.02],
         [.0530,.0550,.0556,.0560,.0557,.0552,.0540,.0565,.0802,.1090])


def curve():
    out=[]
    for i,(a,b) in enumerate(zip(CONTROL,CONTROL[1:])):
        m=hypot(b[0]-a[0],b[1]-a[1]);A=CONTROL[max(0,i-1)];B=CONTROL[min(i+2,len(CONTROL)-1)]
        u=(b[0]-A[0],b[1]-A[1]);v=(B[0]-a[0],B[1]-a[1])
        n=max(3,round(m/.56))
        for j in range(n):
            t=j/n;s=t*t*(3-2*t);c=t*t*(t-2)+t;d=t*t*(t-1)
            pos=tuple(o+(p-o)*s+m*(c*q/hypot(*u)+d*r/hypot(*v)) for o,p,q,r in zip(a,b,u,v))
            out.append((*pos,*(vals[i]+(vals[i+1]-vals[i])*s for vals in PROFILE)))
    return out+[(*CONTROL[-1],*(vals[-1] for vals in PROFILE))]


def outline(st):
    result=[]
    for i,(x,y,a,b,z) in enumerate(st):
        k,l,*_=st[max(0,i-1)];u,v,*_=st[min(i+1,len(st)-1)]
        d=hypot(u-k,v-l);n=(-(v-l)/d,(u-k)/d)
        result.append(((x-n[0]*a,y-n[1]*a,z),(x+n[0]*b,y+n[1]*b,z),n))
    return result


def islands(obj):
    verts=obj.data.vertices; pool=set(range(len(verts)))
    adjacency={i:[] for i in pool}
    for e in obj.data.edges:
        a,b=e.vertices;adjacency[a].append(b);adjacency[b].append(a)
    while pool:
        q=[pool.pop()]
        for i in q:
            for j in adjacency[i]:
                if j in pool:pool.remove(j);q.append(j)
        p=[obj.matrix_world @ verts[i].co for i in q]
        yield q,p


def cut_original_yaolan_curb(scene):
    o=scene.objects.get(CURB)
    if o is None:raise ValueError('Original Yaolan curb missing')
    if o.get('东门斜路口切线'):raise ValueError('Diagonal curb opening was already built')
    selected=[]
    for ids,pts in islands(o):
        xx,yy,zz=zip(*pts);cx=sum(xx)/8
        if len(ids)==8 and 388<cx<404 and 124.9<min(yy)<125.61 and max(zz)>.216:
            selected.append((ids,pts))
    if len(selected)!=2:raise ValueError(f'Expected two west/east south curb sections around diagonal mouth, got {len(selected)}')
    inverse=o.matrix_world.inverted()
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[j] for ids,_ in selected for j in ids],context='VERTS')
    def clipped(pts,bound,west):
        # The old part is a single eight-corner prism whose bottom order can be
        # reconstructed by polar position. Clip only the part intersecting the mouth.
        from math import atan2
        q=sorted([tuple(p) for p in pts if p.z<.1],key=lambda a:atan2(a[1]-sum(v.y for v in pts)/8,a[0]-sum(v.x for v in pts)/8))
        clip=[]
        for a,b in zip(q,q[1:]+q[:1]):
            f=a[0]<=bound if west else a[0]>=bound;g=b[0]<=bound if west else b[0]>=bound
            if f:clip.append(a)
            if f!=g:
                t=(bound-a[0])/(b[0]-a[0]);clip.append((bound,a[1]+(b[1]-a[1])*t,a[2]))
        return clip
    from mathutils import Vector
    for ids,pts in selected:
        west=sum(p.x for p in pts)/8<396
        bound=OPEN[0 if west else 1]
        q=clipped(pts,bound,west)
        n=len(q)
        if n<3:raise ValueError('Curb clipping consumed an entire old curb section')
        rings=[bm.verts.new(inverse @ Vector((x,y,z if h==0 else (.076 if abs(x-bound)<.0001 else .218)))) for h in range(2) for x,y,z in q]
        bm.faces.new([rings[i] for i in range(n-1,-1,-1)])
        bm.faces.new([rings[n+i] for i in range(n)])
        for j in range(n):
            k=(j+1)%n;bm.faces.new((rings[j],rings[k],rings[k+n],rings[j+n]))
    bm.normal_update();bm.to_mesh(o.data);bm.free();o.data.update()
    o['东门斜路口切线']='只处理摇篮路南缘两块旧道牙的几何开口 x391.62–400.27，其余旧道牙与道路不动。'
    return o


def apply_east_gate_diagonal_road(scene,parent,layers):
    old=next(x for x in layers['road_surfaces'] if x['key']=='w437731458')
    if old['kind']!='residential':raise ValueError('Unexpected diagonal mapped asset')
    cut_original_yaolan_curb(scene)
    c=bpy.data.collections.new(COL);parent.children.link(c)
    r=bpy.data.objects.new('东门广场西缘至摇篮路 · 斜路轴',None);c.objects.link(r)
    r['资料']='校方全景024/6664894、029/6664889、060/061和公开航影，OSM w437731458。'
    r['范围']='摇篮路斜口至冬旭广场西侧灰坪，不铺到东门柱、树或围墙；非新建市政车道。'
    r['断面']='内部斜段约6.0–6.3m为保守拟合，接广场末端净宽约4m；照片不能作交通施工实测。'
    def material(n,rgb,rough=.85):
        m=bpy.data.materials.new('东门斜路 · '+n);m.use_nodes=True;m.diffuse_color=(*rgb,1)
        t=m.node_tree;s=t.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=(*rgb,1);s.inputs['Roughness'].default_value=rough
        g=t.nodes.new('ShaderNodeNewGeometry');a=t.nodes.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=104.;a.inputs['Detail'].default_value=2.4
        t.links.new(g.outputs['Position'],a.inputs[0]);b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.27;b.inputs['Distance'].default_value=.015
        t.links.new(a.outputs['Fac'],b.inputs['Height']);t.links.new(b.outputs[0],s.inputs['Normal'])
        return m
    asphalt=material('中性灰沥青',(.124,.135,.132))
    edge=material('贴边浅灰压带',(.253,.261,.244))
    yellow=material('局部路缘旧黄',(.66,.49,.157))
    def mesh(n,p,f,m):
        n='东门斜路 · '+n;d=bpy.data.meshes.new(n);d.from_pydata(p,[],f);d.update();d.materials.append(m)
        o=bpy.data.objects.new(n,d);c.objects.link(o);o.parent=r;return o
    rows=curve();p=outline(rows)
    coords=[v for a,b,n in p for v in (a,b)]
    f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(len(p)-1)]
    o=mesh('连续车步共享灰面',coords,f,asphalt);q=o.modifiers.new('铺面下沉接地','SOLIDIFY');q.thickness=.145;q.offset=-1.
    r['不设方向箭头']='公示地图和公开全景不能给出单向管制证据；不画交通箭头或斜路中央分界。'
    # Derived from visible gray curb/short yellow edge near the plaza, not an all-length raised rail.
    # At nearby branches and existing plaza greenery no added edge hardware whatsoever.
    def trim(label,side,beg,end,offset,width,z,m):
        ps=[];fs=[]
        for i,(a,b,n) in enumerate(p):
            x,y,*_=rows[i]
            if not (beg<x<end):continue
            base=(a,b)[side>0];u,v,h=base
            k=len(ps);ps.extend([(u+side*(offset+w)*n[0],v+side*(offset+w)*n[1],h+z) for w in (0,width)])
            if k>=2:fs.append((k-2,k,k+1,k-1) if side>0 else (k-2,k-1,k+1,k))
        if fs:mesh(label,ps,fs,m)
    trim('东门转折临坡短灰压边',1,452,466,-.09,.10,.0022,edge)
    trim('东门转折可见一段旧黄',1,455,465.3,-.145,.078,.0025,yellow)
    bpy.context.view_layer.update()
    return c


def main():
    a=sys.argv[sys.argv.index('--')+1:]
    with gzip.open(a[0],'rt') as j:l=json.load(j)
    s=bpy.context.scene;apply_east_gate_diagonal_road(s,s.collection,l)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a[1]).resolve()),compress=True)
if __name__=='__main__':main()
