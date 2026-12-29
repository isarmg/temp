"""Photo-evidenced outdoor climbing silhouette south-west of the west sports field.
Exterior visual approximation only, not a climbing design, route or safety model.
"""
import math,random
import bpy
from mathutils import Vector
COL="西操场西南 · 室外攀岩壁"
SOURCE="https://www.cugb.edu.cn/u/cms/www/202612/07172330rntb.jpg"
ORIGIN=(213.0,-100.0)
GRADE=-.02
H=15.
OUTLINE=((-9.,0),(9.,0),(9.,15.),(0.,15.),(-1.6,13.45),(-9.,13.45))
FACES_BOX=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def inside(x,y,r):
    hit=False
    for (a,b),(c,d) in zip(r,r[1:]+r[:1]):
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:hit=not hit
    return hit

def site_check(data):
    field,=[a for a in data["area_surfaces"] if a["key"]=="w992619537"]
    assert field["name"]=="西操场"
    # Check the front wall footprint and two canopy footprint shapes against
    # the retained campus boundary, not the adjacent sports field.
    shape=((-11,-8.4),(0,-8.8),(11.7,-7.4),(11.7,4.8),(0,5.0),(-11,3.7))
    obstacles=[a["polygon"][0] for k in ("buildings","road_surfaces","area_surfaces") for a in data[k]]
    n=0
    for i in range(23):
        for j in range(14):
            x=-10.8+i;y=-8.4+j
            if not inside(x,y,shape):continue
            q,p=x+ORIGIN[0],y+ORIGIN[1]
            assert inside(q,p,data["campus"][0]) and not any(inside(q,p,r) for r in obstacles),(q,p)
            n+=1
    return n

def front_y(x,z):
    return .12*z+.025*x

def topz(x):
    return 13.45 if x<=-1.6 else 15. if x>=0 else 13.45+(x+1.6)*1.55/1.6

def material(name,color,rough=.76,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal
    return m

def apply_outdoor_climbing_wall(scene,parent,data):
    assert site_check(data)>0 and not bpy.data.collections.get(COL)
    c=bpy.data.collections.new(COL);parent.children.link(c)
    c["最新外观实照"]=SOURCE
    c["位置依据"]="人民网2014体育场西南角；Esri World Imagery z19拼片 row198507 col431580–431581、row198508 col431581 独特浅色折角形屋面约x200–225,y−93..−111。"
    c["尺度边界"]="校方2013改造高15m；照片形状、屋面伸出及其他尺寸估配。2026维修报道不等于施工图。静态非功能几何，不提供可用攀爬路线、安全或锚固设计。"
    ivory=material("室外岩壁 · 浅米墙板",(.68,.69,.60))
    blue=material("室外岩壁 · 深蓝斜向色域",(.027,.065,.15))
    green=material("室外岩壁 · 黄绿斜向色域",(.37,.53,.18))
    grey=material("室外岩壁 · 右侧灰色域",(.30,.32,.29))
    roof=material("室外岩壁 · 银白折面雨檐",(.54,.57,.57),.60,.27)
    dark=material("室外岩壁 · 暗侧返边",(.21,.23,.22),.78)
    colors=[material("室外岩壁 · 装饰岩点色"+str(i),m) for i,m in enumerate(((.26,.12,.09),(.13,.13,.12),(.52,.20,.14),(.69,.66,.49),(.31,.38,.28)))]
    def mesh(name,v,f,m,bevel=0):
        o=bpy.data.objects.new("室外岩壁 · "+name,bpy.data.meshes.new(name));c.objects.link(o)
        o.data.from_pydata([(x+ORIGIN[0],y+ORIGIN[1],z+GRADE) for x,y,z in v],[],f);o.data.update()
        o.data.materials.append(m)
        if bevel:
            mod=o.modifiers.new("外轮廓小倒角","BEVEL");mod.width=bevel;mod.segments=2
        return o
    def front_panel(name,ring,material,depth=.055,offset=.035):
        n=len(ring)
        # Photo color panels are native shallow meshes separate from main wall.
        verts=[(x,front_y(x,z)+delta,z) for delta in (-depth+offset,offset) for x,z in ring]
        faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        return mesh(name,verts,faces,material)
    # Base wall shell; deliberately omit unobserved back training wall/structure.
    front_panel("浅米主墙完整折阶轮廓",OUTLINE,ivory,.46,0.)
    # Distinctive exterior pattern, not copied decals or real climbing routes.
    front_panel("左下深蓝斜带",((-9.,.3),(-5.6,.3),(-2.0,3.5),(3.4,6.9),(5.7,11.1),(3.05,9.3),(-1.2,7.3),(-5.7,4.5),(-9.,4.2)),blue)
    front_panel("中部黄绿接续",((-5.6,.3),(-2.9,.3),(1.5,3.8),(4.1,5.6),(7.2,11.8),(5.7,11.1),(3.4,6.9),(-2.0,3.5)),green,.035,.046)
    front_panel("右端大片灰面",((1.5,.1),(9.,.1),(9.,13.7),(7.5,12.7),(6.3,9.2),(4.6,5.4)),grey,.035,.043)
    front_panel("右下黄绿带",((1.5,.11),(4.6,5.4),(5.8,8.0),(6.8,7.3),(5.05,3.2),(3.5,.1)),green,.033,.052)
    # Broad asymmetric shallow roofs: photo-visible thin canopies, not
    # construction details. Satellite pale footprint bounds these two plates.
    def canopy(name,ring,zf):
        n=len(ring)
        v=[(x,y,zf(x,y)+dz) for dz in (-.075,.075) for x,y in ring]
        f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        return mesh(name,v,f,roof,.025)
    canopy("北面左段低薄折檐",((-11,-7.9),(-2.1,-8.8),(-1.6,3.9),(-10.6,4.2)),lambda x,y:13.60-.030*(y-1.2))
    canopy("中央至右段高薄折檐",((-2.1,-8.8),(4.5,-8.9),(11.7,-7.4),(11.5,4.5),(0.,5.),(-1.6,3.9)),lambda x,y:15.05-.025*(y-1.2))
    # Only decorative irregular dots approximate the photographed visual
    # texture. Neither the anchors nor route sequence are modelled.
    rng=random.Random(20261207); holds={i:([],[]) for i in range(len(colors))}
    for z in (.65,1.45,2.3,3.2,4.3,5.4,6.65,7.75,8.9,10.0,11.2,12.3,13.5):
        for ix in range(13):
            if rng.random()<.30:continue
            x=-8.3+ix*1.36+rng.uniform(-.32,.32);zz=z+rng.uniform(-.23,.23)
            if zz>topz(x)-.40 or abs(x)>8.6:continue
            r=rng.uniform(.075,.145);ry=r*rng.uniform(.38,.76);h=r*rng.uniform(.55,1.13)
            k=rng.randrange(len(colors));v,f=holds[k];off=len(v);y=front_y(x,zz)+.05
            v.extend([(x-r,y,zz-.05),(x+.1*r,y,zz-h),(x+r,y,zz+.05),(x+.05*r,y,zz+h),(x+rng.uniform(-.2,.2)*r,y+ry,zz)])
            f.extend(tuple(off+i for i in q) for q in ((0,3,2,1),(0,1,4),(1,2,4),(2,3,4),(3,0,4)))
    for k,(v,f) in holds.items():
        if v:mesh("非功能性粗略岩点色组"+str(k+1),v,f,colors[k])
    return c

def check_outdoor_climbing_wall(scene,data):
    c=bpy.data.collections.get(COL);assert c and site_check(data)>0
    assert len(c.objects)==12
    main,=[o for o in c.objects if "浅米主墙完整" in o.name]
    assert abs(max(v.co.z for v in main.data.vertices)-(H+GRADE))<.001
    assert len([o for o in c.objects if "折檐" in o.name])==2
    assert len([o for o in c.objects if "岩点色组" in o.name])==5
    assert all(o.type=="MESH" and o.data.polygons for o in c.objects)
    holds=sum(len(o.data.vertices)//5 for o in c.objects if "岩点色组" in o.name)
    return {"native_meshes":len(c.objects),"wall_height_m":15.,"folded_canopies":2,"visual_rock_dots":holds,"site_samples":site_check(data)}
