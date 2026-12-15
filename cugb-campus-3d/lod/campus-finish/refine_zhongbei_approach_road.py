"""North Zhongbei approach: existing axis, slow strips, sidewalks, clear joins."""
from pathlib import Path
from math import sin,pi
import bpy,gzip,json,sys

COL='42 · 中北路北段 · 车道慢行带与人行铺面'
ROAD='w136728280'
LO,HI=271.85,324.55
FULL_START,FULL_END=277.15,319.2
CROSS_BEGIN,CROSS_END=277.95,281.45
ASPH=.0559
SIDE_ADD={-1:1.40,1:1.43}
WALK={-1:2.72,1:2.29}


def cuts(poly,y):
    ans=[(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])) for a,b in zip(poly,poly[1:]+poly[:1])
       if min(a[1],b[1])<=y<max(a[1],b[1])]
    if len(ans)<2:raise ValueError(('Road section absent',y))
    return min(ans),max(ans)


def ramp(x):
    p=max(0.,min(1.,x));return p*p*(3-2*p)


def wfrac(y):return min(ramp((y-LO)/(FULL_START-LO)),ramp((HI-y)/(HI-FULL_END)))


def side_base(y):
    approach=min(max(0,CROSS_BEGIN-y,y-CROSS_END)/1.19,1.)
    return ASPH+.008+.058*ramp(approach)


def apply_zhongbei_approach_road(scene,parent,layers):
    line=next(t['polygon'][0] for t in layers['road_surfaces'] if t['key']==ROAD)
    c=bpy.data.collections.new(COL);parent.children.link(c)
    root=bpy.data.objects.new('中北门内北段 · 原中北路轴及双侧慢行空间',None);c.objects.link(root)
    root['几何范围']='北接门前原路前的渐收段，南在学17/学19前横向路口后渐开。摇篮路、东北门及成府路未改。'
    root['参考']='https://www.cugb.edu.cn/pano/qjxy/b/ 全景 087–089 与公开航影；宽度为估设。'
    root['通行宽度']='原5.5m是此底模主线宽；场景把实景可见两侧约1.4m慢行带单独表示，约8.33m合计，不称现场实测。'
    root['通行方向']='车辆保持两向，南北路中轴不移；不推断不可见的方向导箭。'
    def m(name,col,rough=.84,noise=False):
        a=bpy.data.materials.new('中北北段 · '+name);a.diffuse_color=(*col,1);a.use_nodes=True
        t=a.node_tree;n=t.nodes;l=t.links;q=n.get('Principled BSDF');q.inputs['Base Color'].default_value=(*col,1)
        q.inputs['Roughness'].default_value=rough
        if noise:
            g=n.new('ShaderNodeNewGeometry');h=n.new('ShaderNodeTexNoise');h.inputs['Scale'].default_value=104.;h.inputs['Detail'].default_value=2.9
            l.new(g.outputs['Position'],h.inputs[0])
            b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.019;b.inputs['Strength'].default_value=.3
            l.new(h.outputs['Fac'],b.inputs['Height']);l.new(b.outputs[0],q.inputs['Normal'])
        return a
    black=m('灰黑色细骨料沥青',(.129,.139,.135),noise=True)
    slow=m('缓行带退色灰沥青',(.154,.163,.155),noise=True)
    walk=m('熟灰米色人行铺装',(.375,.377,.350),noise=True)
    white=m('磨旧白漆',(.672,.691,.662)); yellow=m('磨旧黄漆',(.684,.504,.160))
    curb=m('浅灰条石道牙',(.434,.425,.392),noise=True)
    frost=m('栏杆灰白烤漆',(.62,.65,.65),rough=.45)
    shoes=m('移动式栏杆深底座',(.079,.084,.081))
    P={}
    def add(name,vs,fs,mat):
        d=P.setdefault(name,[[],[],mat])
        k=len(d[0]);d[0].extend(vs);d[1].extend(tuple(k+i for i in f) for f in fs)
    def axis(y):
        a,b=cuts(line,y);return (a+b)/2
    def xedge(side,y):return cuts(line,y)[side>0]+side*wfrac(y)*SIDE_ADD[side]
    def seg(name,a,b,c_,d_,yt,yb,z0,z1,mat):
        x=[(a,yt,z0),(b,yt,z0),(d_,yb,z1),(c_,yb,z1)]
        add(name,x,[(0,1,2,3)],mat)
    def block(name,x0,x1,y0,y1,z0,z1,mat):
        q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        add(name,[(x,y,z0) for x,y in q]+[(x,y,z1) for x,y in q],
            [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    def lane_strip(name,ya,yb,delta,w,z,mat):
        seg(name,axis(ya)+delta-w/2,axis(ya)+delta+w/2,axis(yb)+delta-w/2,axis(yb)+delta+w/2,ya,yb,z,z,mat)
    # The new wearing layer joins the measured old surface z≈0.0534 underneath itself.
    stations=sorted(set([LO,HI,FULL_START,FULL_END,CROSS_BEGIN,CROSS_END]+[LO+i*.40 for i in range(1,int((HI-LO)/.40)+1)]))
    for ya,yb in zip(stations,stations[1:]):
        a,b=cuts(line,ya);aa,bb=cuts(line,yb)
        z=lambda y: .0521+(ASPH-.0521)*min(ramp((y-LO)/1.64),ramp((HI-y)/1.64))
        seg('车行带 · 原5.5m轴线',a,b,aa,bb,ya,yb,z(ya),z(yb),black)
        for j in (-1,1):
            u=(a,b)[j>0];v=(aa,bb)[j>0]
            wa=xedge(j,ya);wb=xedge(j,yb)
            seg('自行车带 · 纵向渐宽',min(wa,u),max(wa,u),min(wb,v),max(wb,v),ya,yb,z(ya),z(yb),slow)
    # Heel-only perimeter; don't project a curb through crosswalk or merge with adjoining destinations.
    tree_roots=[o.matrix_world.translation.copy() for o in scene.objects
                if o.type=='EMPTY' and o.name.startswith('中北门内 · 银杏') and o.location.y>LO]
    for j in (-1,1):
        ys=sorted(set(stations+[y for p in tree_roots[:6] for y in (p.y-.475,p.y+.475) if LO<y<HI]))
        for ya,yb in zip(ys,ys[1:]):
            widths=[wfrac(y)*WALK[j] for y in (ya,yb)]
            if max(widths)<.013:continue
            ea,eb=[xedge(j,y) for y in (ya,yb)];x0,x1=sorted((ea,ea+j*widths[0]));xx0,xx1=sorted((eb,eb+j*widths[1]))
            mid=(ya+yb)/2
            maybe=next((p for p in tree_roots if j<0 and abs(p.y-mid)<.475),None)
            za,zb=[.0525+(side_base(y)-.0525)*wfrac(y) for y in (ya,yb)]
            if maybe:
                # Preserve each existing tree and its ground through a square unpaved opening.
                left=maybe.x-.45;right=maybe.x+.45
                for lo,hi,lo2,hi2 in ((x0,min(x1,left),xx0,min(xx1,left)),(max(x0,right),x1,max(xx0,right),xx1)):
                    if min(hi-lo,hi2-lo2)>.004:seg('人行步道 · 保留银杏树穴',lo,hi,lo2,hi2,ya,yb,za,zb,walk)
            else:seg('两侧灰砖人行空间',x0,x1,xx0,xx1,ya,yb,za,zb,walk)
            if min(wfrac(ya),wfrac(yb))>.63:
                # Width/radius controlled by .4m stations and cubic blend, not a guessed circular intersection.
                fe=.129*j
                seg('外缘低道牙 · 斑马线降口',min(ea,ea+fe),max(ea,ea+fe),min(eb,eb+fe),max(eb,eb+fe),
                    ya,yb,za+.001,zb+.001,curb)
    for side in (-1,1):
        for offset,width,mat in [(side*.122,.105,yellow),(side*.322,.077,white)]:
            for i in range(24):
                ya=282.47+i*1.58;yb=min(320.01,ya+1.585)
                if yb>ya:lane_strip('中轴双黄线' if mat==yellow else '黄线外浅灰白收边',ya,yb,offset,width,ASPH+.003,mat)
        for i in range(15):
            ya=283.21+i*2.39;yb=ya+.91
            if yb<319.0:lane_strip('慢行带之间的点划识别',ya,yb,side*2.72,.083,ASPH+.0028,white)
    for i in range(13):
        lane_strip('门内街段南端 · 航影可见斑马线',CROSS_BEGIN,CROSS_END,(i-6)*.604,.342,ASPH+.0034,white)
    # Two short lengths with gaps for pedestrian and vehicular entry; all bases outside old carriageway.
    for j in (-1,1):
        for ya,yb in ((283.23,296.0),(299.24,315.33)):
            N=int((yb-ya)/1.2);step=(yb-ya)/N
            for i in range(N):
                y=ya+i*step;a=axis(y)+j*2.88;b=axis(y+step)+j*2.88
                for z in (.176,.517):
                    xy=((a-.022,y),(a+.022,y),(b+.022,y+step),(b-.022,y+step))
                    add('双侧浅色低护栏 · 连杆',[(x,y0,z+q) for q in (-.018,.018) for x,y0 in xy],
                        [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],frost)
                block('双侧浅色低护栏 · 立柱',a-.031,a+.031,y-.025,y+.026,.085,.56,frost)
                block('双侧浅色低护栏 · 深脚',a-.106,a+.106,y-.092,y+.094,.051,.105,shoes)
                for k in range(1,5):
                    yj=y+step*k/5;xx=axis(yj)+j*2.88
                    block('双侧浅色低护栏 · 栏条',xx-.012,xx+.012,yj-.009,yj+.009,.183,.50,frost)
    def mesh(name,pts,faces,material):
        name='中北路北段 · '+name;d=bpy.data.meshes.new(name)
        d.from_pydata(pts,[],faces);d.update();d.materials.append(material)
        o=bpy.data.objects.new(name,d);c.objects.link(o);o.parent=root;return o
    for n,(pts,faces,mat) in P.items():
        o=mesh(n,pts,faces,mat)
        if '老5.5m' in n or '车行带' in n or '自行车带' in n or '人行' in n or '道牙' in n:
            q=o.modifiers.new('实接地面：薄铺层', 'SOLIDIFY')
            q.thickness=.170 if '人行' in n or '道牙' in n else .094;q.offset=-1
    bpy.context.view_layer.update()
    return c


def main():
    args=sys.argv[sys.argv.index('--')+1:]
    with gzip.open(args[0],'rt') as f: data=json.load(f)
    scene=bpy.context.scene;apply_zhongbei_approach_road(scene,scene.collection,data)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()),compress=True)
if __name__=='__main__': main()
