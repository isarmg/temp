"""North basketball apron of the east sports grounds; ten marked green pads in current imagery.
Static visual court/hoop geometry; preserve mapped footprint and do not infer certified court count.
"""
import math
import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from refine_east_courts import source_perimeter, area

BASE="pitch · w171762250"
COL="东操场北侧 · 十块绿红篮球铺面"
PHOTO="https://sgit.cugb.edu.cn/upload/resources/image/2021/04/06/97322_700x700.jpg"
Z=.15
A=.028
W,L=14.55,27.4
X=(287.35,307.15,324.5,342.45,359.8)
CENTRES=tuple((x+(.84 if row else 0), (93.35 if row==0 else 63.65)+A*(x-X[0])) for row in (0,1) for x in X)
FBOX=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def pos(center,x,y,z=Z):
    c,s=math.cos(A),math.sin(A)
    return Vector((center[0]+c*x-s*y,center[1]+s*x+c*y,z))
def ring(center):
    return [tuple(pos(center,x,y)[:2]) for x,y in ((-W/2,-L/2),(W/2,-L/2),(W/2,L/2),(-W/2,L/2))]
def material(name,color,rough=.84,metal=0.,trans=0.):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal
    p.inputs["Transmission Weight"].default_value=trans
    return m
def partition(outline):
    xy=[];edges=[];faces=[]
    for poly in [outline,*map(ring,CENTRES)]:
        start=len(xy);ids=list(range(start,start+len(poly)))
        xy.extend(map(Vector,poly));edges.extend(zip(ids,ids[1:]+ids[:1]));faces.append(ids)
    v,_,tri,_,_,members=delaunay_2d_cdt(xy,edges,faces,1,1e-6)
    selected=[(f,max(reg)) for f,reg in zip(tri,members) if 0 in reg]
    assert {q for _,q in selected}==set(range(11))
    assert abs(sum(abs(area([v[i] for i in f])) for f,_ in selected)-area(outline))<.03
    for j in range(1,11):
        assert abs(sum(abs(area([v[i] for i in f])) for f,q in selected if q==j)-W*L)<.03,j
    return v,selected

def apply_east_north_basketball(scene,parent,data):
    item,=[r for r in data["area_surfaces"] if r["key"]=="w171762250"];assert item.get("sport")=="basketball"
    source=scene.objects[BASE]
    outline=source_perimeter(source)
    verts,selected=partition(outline)
    assert not bpy.data.collections.get(COL)
    col=bpy.data.collections.new(COL);parent.children.link(col)
    col["定位"]="Esri World Imagery z19 row198504/198505 col431582/431583；原 w171762250 sport=basketball 外轮廓精确保留。"
    col["地面实景"]=PHOTO+"；另97324_700x700.png，校方2021东操场篮球争霸赛。"
    col["尺度"]="当前影像两排×5可见标线铺面；校方较早概述为9标准篮球场，不将10块视觉划线认定为标准场数。尺寸、篮架数量及白线细节目测估配。"
    red=material("东场北 · 砖红弹性铺面",(.38,.157,.126))
    green=material("东场北 · 暖绿色弹性铺面",(.14,.265,.177))
    white=material("东场北 · 米白场线",(.82,.82,.73),.65)
    blue=material("东场北 · 深钴蓝篮架",(.051,.105,.27),.42,.38)
    plate=material("东场北 · 浅灰透明篮板",(.62,.70,.69),.18,.06,.76)
    trim=material("东场北 · 篮板深灰细框",(.24,.26,.26),.39,.46)
    orange=material("东场北 · 暖橙篮圈",(.68,.215,.083),.45,.34)
    net=material("东场北 · 灰白网",(.65,.66,.63),.8)
    def mesh(group,name,v,f,m):
        o=bpy.data.objects.new(name,bpy.data.meshes.new(name));group.objects.link(o);o.data.from_pydata(v,[],f)
        o.data.update();o.data.materials.append(m);return o
    base=mesh(col,"东场北 · 原范围砖红及十绿面",[(p.x,p.y,Z) for p in verts],[f for f,_ in selected],red)
    base.data.materials.append(green)
    for f,(_,reg) in zip(base.data.polygons,selected):f.material_index=int(reg!=0)
    source.hide_render=source.hide_viewport=True
    old=scene.objects.get(BASE+" · 运动划线示意")
    if old:old.hide_render=old.hide_viewport=True
    def poly_disk(x,y,r,n=64):
        return [(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n)) for i in range(n)]
    def batch_poly(center,polys,z):
        v=[];f=[]
        for poly in polys:
            off=len(v);v.extend(tuple(pos(center,x,y,z)) for x,y in poly);f.append(tuple(range(off,len(v))))
        return v,f
    def tube_mesh(v,f,a,b,r,n=8):
        a,b=Vector(a),Vector(b);axis=(b-a).normalized();u=axis.cross(Vector((0,0,1)))
        if u.length<1e-6:u=axis.cross(Vector((0,1,0)))
        u.normalize();w=axis.cross(u);off=len(v)
        v.extend(tuple(p+r*(math.cos(i*math.tau/n)*u+math.sin(i*math.tau/n)*w)) for p in (a,b) for i in range(n))
        f.extend([tuple(off+i for i in range(n-1,-1,-1)),tuple(off+i for i in range(n,2*n))])
        f.extend((off+i,off+(i+1)%n,off+(i+1)%n+n,off+i+n) for i in range(n))
    def lines(points,width=.05):
        out=[]
        for a,b in zip(points,points[1:]):
            a,b=Vector(a),Vector(b);v=b-a
            n=Vector((-v.y,v.x)).normalized()*width/2
            out.append(tuple(tuple(q) for q in (a-n,b-n,b+n,a+n)))
        return out
    def box(group,name,center,x,y,z,sx,sy,sz,m):
        q=[tuple(pos(center,x+dx*sx/2,y+dy*sy/2,z+dz*sz/2)) for dz in (-1,1) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]
        return mesh(group,name,q,FBOX,m)
    for idx,center in enumerate(CENTRES,1):
        g=bpy.data.collections.new(f"东场北 · 第{idx:02d}块");col.children.link(g)
        # Current image shows painted red key rectangles and circles.
        polygons=[poly_disk(0,0,1.72)]
        linepolys=[]
        x0,y0=W/2-.045,L/2-.045
        linepolys+=lines([(-x0,-y0),(x0,-y0),(x0,y0),(-x0,y0),(-x0,-y0)])
        linepolys+=lines([(-x0,0),(x0,0)])
        cir=poly_disk(0,0,1.72);linepolys+=lines(cir+cir[:1])
        for sign in (-1,1):
            end=sign*y0;free=sign*(y0-5.5);basket=sign*(y0-1.7)
            p=[(-2.26,end),(2.26,end),(2.26,free),(-2.26,free)]
            polygons.append(p if area(p)>0 else p[::-1]);linepolys+=lines(p+[p[0]])
            arc=[(1.72*math.cos(i*math.pi/48),free-sign*1.72*math.sin(i*math.pi/48)) for i in range(49)]
            linepolys+=lines(arc)
            arc=[(6.35*math.cos(i*math.pi/80),basket-sign*6.35*math.sin(i*math.pi/80)) for i in range(81)]
            linepolys+=lines([(6.35,end),arc[0]]+arc[1:]+[(-6.35,end)])
        painted=mesh(g,f"第{idx}块 · 红中圆与罚球区",*batch_poly(center,polygons,Z+.0015),red)
        line=mesh(g,f"第{idx}块 · 可编辑白色边线弧线",*batch_poly(center,linepolys,Z+.0035),white)
        # Twenty separately editable, photo-shaped cantilevers. 2021 pictures
        # confirm blue poles, translucent rectangular board and warmer rim.
        for side in (-1,1):
            label=f"第{idx}块 · {'北' if side==1 else '南'}篮架"
            pole=side*(L/2+.55);bend=side*(L/2-.35);lineboard=side*(L/2-1.24)
            polev=[];polef=[]
            for a,b,r in (((0,pole,Z),(0,pole,3.57),.105),
                          ((0,pole,3.57),(0,side*(L/2+.25),3.80),.096),
                          ((0,side*(L/2+.25),3.80),(0,lineboard,3.80),.086)):
                tube_mesh(polev,polef,pos(center,*a),pos(center,*b),r,12)
            mesh(g,label+" · 深蓝立杆与前伸梁",polev,polef,blue)
            vv=[];ff=[]
            for s in (-1,1):
                tube_mesh(vv,ff,pos(center,s*.52,lineboard,4.13),pos(center,0,bend,3.85),.026)
            mesh(g,label+" · 斜支外形",vv,ff,trim)
            box(g,label+" · 透明篮板",center,0,lineboard,3.76,1.80,.055,1.05,plate)
            for x in (-.90,.90):
                box(g,label+" · 竖框",center,x,lineboard,3.76,.04,.065,1.08,trim)
            for z in (3.23,4.29):
                box(g,label+" · 横框",center,0,lineboard,z,1.83,.065,.04,trim)
            cy=side*(L/2-1.61);z=Z+3.05
            vv=[];ff=[]
            for i in range(36):
                a=i*math.tau/36;b=(i+1)*math.tau/36
                tube_mesh(vv,ff,pos(center,.225*math.cos(a),cy+.225*math.sin(a),z),pos(center,.225*math.cos(b),cy+.225*math.sin(b),z),.012)
            tube_mesh(vv,ff,pos(center,0,cy+side*.225,z),pos(center,0,lineboard,z),.014)
            mesh(g,label+" · 橙色圈",vv,ff,orange)
            vv=[];ff=[]
            for i in range(12):
                a=i*math.tau/12
                tube_mesh(vv,ff,pos(center,.213*math.cos(a),cy+.213*math.sin(a),z-.02),pos(center,.133*math.cos(a+.22),cy+.133*math.sin(a+.22),z-.38),.005,6)
            mesh(g,label+" · 可辨白网线",vv,ff,net)
    return col

def check_east_north_basketball(scene,data):
    c=bpy.data.collections.get(COL);assert c and len(c.children)==10
    src=scene.objects[BASE];assert src.hide_render and src.hide_viewport
    base,=[o for o in c.objects if "原范围" in o.name]
    areas=[sum(f.area for f in base.data.polygons if f.material_index==i) for i in (0,1)]
    assert abs(areas[1]-10*W*L)<.04
    assert abs(sum(areas)-area(source_perimeter(src)))<.035
    tree=BVHTree.FromPolygons([o.co for o in base.data.vertices],[tuple(f.vertices) for f in base.data.polygons])
    probes=0
    for g,center in zip(c.children,CENTRES):
        assert len([o for o in g.objects if "透明篮板" in o.name])==2
        assert len([o for o in g.objects if "橙色圈" in o.name])==2
        assert len([o for o in g.objects if "深蓝立杆" in o.name])==2
        for u,v in ((0,0),(-5,-10),(5,10),(5,-10),(-5,10)):
            q=pos(center,u,v,Z+1.)
            p,_,i,_=tree.ray_cast(q,Vector((0,0,-1)),2.)
            assert p is not None and abs(p.z-Z)<1e-5 and base.data.polygons[i].material_index==1
            probes+=1
    return {"marked_green_pads":10,"red_keys_and_circles":10,"white_line_meshes":10,"static_hoops":20,"pad_area_m2":round(areas[1],2),"ground_samples":probes}
