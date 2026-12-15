"""Former north access strip adapted as parcel pickup: kept separate from B103."""
from pathlib import Path
import json,gzip,sys
import bpy,bmesh
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
COL='41 · 地大快递驿站 · 北排外侧沿旧路'
OLD_WALK='w1562475409'
START,END=349.1,418.6
COVER=(385.8,409.9)
WIDTH=3.05
NEWS='https://hqjt.cugb.edu.cn/c/2024-08-23/807923.shtml'
PIC_A='https://www.cugb.edu.cn/u/cms/www/202109/30201104vtpw.jpg'
PIC_B='https://www.cugb.edu.cn/u/cms/www/202303/08111555zaxh.jpg'


def cut(poly,x):
    yp=[u[1]+(v[1]-u[1])*(x-u[0])/(v[0]-u[0]) for u,v in zip(poly,poly[1:]+poly[:1])
        if min(u[0],v[0])<=x<max(u[0],v[0])]
    if len(yp)<2: raise ValueError(f'Unexpected former lane near x={x}')
    return min(yp),max(yp)


def apply_ne_gate_parcel_strip(scene,parent,layers):
    from refine_ne_gate_low_rows import COL as ROWS
    oldlow=bpy.data.collections.get(ROWS)
    if oldlow is None:raise ValueError('Apply the two separate low rows first.')
    lane=next(t['polygon'][0] for t in layers['road_surfaces'] if t['key']==OLD_WALK)
    def y(x):lo,hi=cut(lane,x);return (lo+hi)/2
    c=bpy.data.collections.new(COL);parent.children.link(c)
    r=bpy.data.objects.new('地大快递驿站 · 东北门东侧北排临成府路小路',None);c.objects.link(r)
    r['现场核对']='北侧平房与成府路之间原小路是快递站（用户明确）；两排之间另一条道不属于这段。'
    r['官方地址']=NEWS
    r['东端其他空间']='用户确认走到底三间大房亦属驿站；现有影像与 OSM 未能独立锁定这三间的足迹，未新增三栋或更改海业楼。'
    r['照片 2021']=PIC_A;r['照片 2023']=PIC_B
    r['重建范围']='原路形态、北侧窄檐、可见的货架及红灰墙带；档位、长度、冠棚分布为限定视觉拟合。未加店招、品牌、卷闸及整院屋顶。'
    def mat(n,col,metal=0,rough=.63):
        m=bpy.data.materials.new('北侧驿站 · '+n);m.diffuse_color=(*col,1);m.use_nodes=True
        q=m.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(*col,1)
        q.inputs['Roughness'].default_value=rough;q.inputs['Metallic'].default_value=metal
        return m
    surface=mat('灰深沥青',(.11,.118,.121),rough=.90)
    nt=surface.node_tree;a=nt.nodes.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=102.
    pos=nt.nodes.new('ShaderNodeNewGeometry');nt.links.new(pos.outputs['Position'],a.inputs[0])
    bu=nt.nodes.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.32;bu.inputs['Distance'].default_value=.008
    nt.links.new(a.outputs['Fac'],bu.inputs['Height']);nt.links.new(bu.outputs[0],nt.nodes.get('Principled BSDF').inputs['Normal'])
    red=mat('报告中暗砖红抹灰',(.365,.128,.100),rough=.88); plinth=mat('暗蓝灰墙脚',(.106,.134,.151),rough=.87)
    gray=mat('浅灰搁板',(.488,.505,.499),.32); frame=mat('货架银灰框',(.457,.483,.493),.55)
    roof=mat('窄棚灰色折板',(.321,.347,.350),.52); galvanized=mat('浅色水管',(.55,.55,.50),.42)
    def mesh(name,v,f,m):
        name='北侧驿站 · '+name
        d=bpy.data.meshes.new(name);d.from_pydata(v,[],f);d.update();d.materials.append(m)
        o=bpy.data.objects.new(name,d);c.objects.link(o);o.parent=r;return o
    def solid(name,plan,z0,z1,m):
        p=[(x,y,z0) for x,y in plan]+[(x,y,z1) for x,y in plan]
        return mesh(name,p,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def rect(name,a,b,da,db,z0,z1,m):
        return solid(name,[(a,y(a)+da),(b,y(b)+da),(b,y(b)+db),(a,y(a)+db)],z0,z1,m)
    def box(name,point,size,m):
        x,y_,z=point;w,h,d=(k/2 for k in size)
        return solid(name,[(x-w,y_-h),(x+w,y_-h),(x+w,y_+h),(x-w,y_+h)],z-d,z+d,m)
    ds=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for x in (START,353.2,363.0,373.1,383.1,393.3,403.0,413.7,END):
        ok,p,n,_,_,_=scene.ray_cast(dg,Vector((x,y(x),1)),Vector((0,0,-1)),distance=2)
        if not ok or n.z<.80 or abs(p.z)>.1:raise ValueError(('Parcel threshold does not match real lane',x))
        ds.append((x,p.z + (.0055 if START<x<END else -.002)))
    coords=[(x,y(x)+k*WIDTH/2,z) for k in (-1,1) for x,z in ds]
    a=len(ds)
    o=mesh('原北侧小路沥青保留', coords,[(i,i+1,i+1+a,i+a) for i in range(a-1)],surface)
    mod=o.modifiers.new('薄铺层向下接地','SOLIDIFY');mod.thickness=.087;mod.offset=-1
    # Short wall view only, inside its real alignment; no doors or windows invented.
    A,B=373.6,405.6
    low=lambda x: 341.2+(342.0-341.2)*(x-368.3)/(435.45-368.3)
    for z0,z1,m,title in [(-.027,.71,plinth,'局部蓝灰墙脚'),(.71,3.62,red,'局部暗红抹灰')]:
        solid(title,[(A,low(A)-.019),(B,low(B)-.019),(B,low(B)+.016),(A,low(A)+.016)],z0,z1,m)
    for x in (376.4,386.6,397.4,404.5):
        b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,cap_tris=False,segments=10,radius1=.054,radius2=.054,depth=3.08)
        md=bpy.data.meshes.new('北侧驿站 · 浅竖管');b.to_mesh(md);b.free();md.materials.append(galvanized)
        o=bpy.data.objects.new('北侧驿站 · 浅竖落水管',md);c.objects.link(o);o.parent=r;o.location=(x,low(x)+.069,1.59)
    # Shelves line the former road edge. Avoid a continuous obstacle across its axis.
    for i,x in enumerate((354.9,361.2,369.6,378.1,387.5,394.1,399.5,405.6,412.0)):
        L=(2.10,2.51,2.18)[i%3]
        for z in (.24,.69,1.235):
            rect('沿边开放层板',x-L/2,x+L/2,.86,1.37,z-.026,z+.026,gray)
        for xx in (x-L/2+.03,x+L/2-.03):
            for t in (.87,1.34):
                box('货架窄边框',(xx,y(xx)+t,.772),(.042,.051,1.450),frame)
    xs=(COVER[0],390.7,395.5,400.3,405.1,COVER[1]+.01)
    for x in xs:
        box('局部檐下薄钢立柱',(x,y(x)+1.38,1.256),(.072,.072,2.527),frame)
        rect('棚下横檩',x-.065,x+.07,.46,1.58,2.394,2.48,frame)
    z0=2.515; vs=[]
    N=round((COVER[1]-COVER[0])/.185)
    for i in range(N+1):
        x=COVER[0]+(COVER[1]-COVER[0])*i/N
        for side,dz in ((.47,.026),(1.54,-.049)):
            vs.append((x,y(x)+side,z0+dz+(.018 if i%2 else -.011)))
    o=mesh('仅有依据区段的灰波纹窄檐',vs,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N)],roof)
    thick=o.modifiers.new('折板厚度','SOLIDIFY');thick.thickness=.012
    bpy.context.view_layer.update()
    return c


def main():
    a=sys.argv[sys.argv.index('--')+1:]
    with gzip.open(a[0],'rt') as f:layers=json.load(f)
    s=bpy.context.scene;apply_ne_gate_parcel_strip(s,s.collection,layers)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a[1]).resolve()),compress=True)
if __name__=='__main__':main()
