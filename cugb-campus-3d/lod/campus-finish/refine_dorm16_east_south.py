"""B028: independent east wall south and central section from 2023 official stadium views."""
from collections import defaultdict
import bpy
from mathutils import Vector
import bmesh

COL = "B028 · 学16楼 | 中北路东墙南段"
PREFIX = "B028 东墙南段 · "
SPAN = (0.18, 44.60)  # metres from OSM SE corner northward
BANDS = ((.18,17.60,22),(17.95,37.50,25),(39.20,44.60,7))
SHAFT=(37.92,38.88)
RETURN_AT=37.50
ROWS = tuple(1.035+3.045*i for i in range(6))
GLASS_TOP = 1.75
MATS = {
    "wall": "学16 · 暖玫红砖墙",
    "skirt": "学16 · 玫红窗裙",
    "base": "学16 · 深棕石脚",
    "frame": "学16 · 浅灰白铝窗框",
    "glass": "学16 · 青灰窗玻璃",
    "glass_light": "学16 · 薄雾青灰窗玻璃",
    "compressor": "学16 · 暖白空调罩",
}
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
BAIDU = "https://map.baidu.com/#panoid=01002200001309201125043575F&panotype=street&heading=325&pitch=10&l=18&tn=B_NORMAL_MAP"
CUBE = ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))

def frame(scene):
    roots=[o for o in scene.objects if o.get("档案编号")=="B028" and o.get("地图ID")=="w361378723"]
    if len(roots)!=1 or abs(roots[0].get("高度 m",0)-18.91)>.15:
        raise ValueError("B028 verified six-storey baseline required")
    root=roots[0]
    vs=[root.matrix_world @ v.co for v in root.data.vertices]
    floor=min(p.z for p in vs)
    face=[Vector((p.x,p.y,0)) for p in vs if abs(p.z-floor)<.005]
    def vertex(x,y):
        a=Vector((x,y,0)); p=min(face,key=lambda v:(v-a).length)
        if (p-a).length>.55: raise ValueError("B028 original footprint changed")
        return p
    se,ne=vertex(115.890,43.376),vertex(114.745,105.754)
    u=(ne-se).normalized(); out=Vector((u.y,-u.x,0))
    if (ne-se).length<60: raise ValueError("B028 east face too short")
    return root,se,u,out,floor-.04

def apply(scene):
    root,a,u,n,base=frame(scene)
    existing=bpy.data.collections.get(COL)
    if existing:
        check(scene)
        return existing
    mats={k:bpy.data.materials.get(v) for k,v in MATS.items()}
    if not all(mats.values()): raise ValueError("existing B028 facade materials not loaded")
    collection=bpy.data.collections.new(COL)
    root.users_collection[0].children.link(collection)
    collection["主证据"]="；".join(PANO+f"{i}/imgs/mobile_{d}.jpg" for i,d in ((69064699,"f"),(69064699,"l"),(69066646,"f"),(69066646,"l"),(69066375,"f")))
    collection["历史对照"]=BAIDU+"；2013开敞阳台与2023封窗不同，采用2023现状相近的封窗，非旧阳台复刻。"
    collection["精度"]="南角起约44.42模型米；六排封窗、首层连续格栅、中段小窗和凸窗回边；窗跨、层带及设备位置按可见关系估设；北端原实证17.6m及南短墙不改。"
    groups=defaultdict(lambda:([],[]))
    def point(s,d,z): return a+s*u+d*n+Vector((0,0,base+z))
    def box(label,mat,s0,s1,d0,d1,z0,z1):
        assert s0<s1 and d0<d1 and z0<z1,(label,s0,s1)
        v,f=groups[(label,mat)];off=len(v)
        v.extend(point(s,d,z) for z in (z0,z1) for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1)))
        f.extend(tuple(off+i for i in reversed(face)) for face in CUBE) # u cross n points downward
    lo,hi=SPAN
    box("红砖饰面","wall",lo,hi,-.025,.130,.035,18.897)
    box("深色石基","base",lo,hi,.125,.185,.036,.62)
    for row,z in enumerate(ROWS):
        top=z+GLASS_TOP; transom=z+1.21
        for start,end,cnt in BANDS:
            box("连续玫红窗裙","skirt",start,end,.115,.352,z-.695,z-.025)
            box("窄窗底沿","wall",start,end,.145,.390,z-.038,z+.035)
            box("窗后暗底","base",start,end,.13,.282,z,top)
            for i in range(cnt):
                s0=start+(end-start)*i/cnt; s1=start+(end-start)*(i+1)/cnt
                glass="glass_light" if (i+row*3)%8 in (0,3) else "glass"
                box("封窗玻璃",glass,s0+.032,s1-.032,.283,.313,z+.037,transom-.018)
                box("封窗亮窗",glass,s0+.032,s1-.032,.283,.313,transom+.019,top-.035)
                box("铝合金竖框","frame",s0-.021,s0+.025,.277,.363,z,top)
                if row==0:
                    for j in range(1,7):
                        s=s0+(s1-s0)*j/7.
                        box("首层竖护栏","frame",s-.010,s+.010,.40,.435,z+.022,top-.021)
            box("铝合金竖框","frame",end-.023,end+.023,.277,.363,z,top)
            for h in (z+.019,transom,top-.019):
                box("铝合金横框","frame",start,end,.275,.363,h-.017,h+.017)
            if row==0:
                for h in (z+.025,z+.70,transom,top-.025):
                    box("首层横护栏","frame",start,end,.396,.445,h-.014,h+.014)
        # The oblique stadium view reveals a narrow red shaft and visible glazing return.
        # Only the four lower shaft openings can be distinguished behind branches.
        if row < 4:
            s0,s1=SHAFT
            mid=z+.55
            box("中段红墙小窗","glass",s0,s1,.133,.151,mid,mid+.91)
            for p in (s0,s1):
                box("中段小窗边框","frame",p-.021,p+.021,.13,.17,mid-.021,mid+.931)
            for h in (mid,mid+.91):
                box("中段小窗边框","frame",s0,s1,.13,.17,h-.020,h+.020)
        box("中段凸窗侧回玻璃","glass",RETURN_AT-.022,RETURN_AT+.010,.155,.284,z,top)
        box("中段凸窗侧回外框","frame",RETURN_AT-.025,RETURN_AT+.018,.282,.362,z,top)
        for h in (z+.018,transom,top-.018):
            box("中段凸窗侧回外框","frame",RETURN_AT-.025,RETURN_AT+.018,.151,.360,h-.018,h+.018)
        # Clearly seen pairs below lower rows; not inferred for the tree-obscured upper levels.
        for s in ((.65,5.70,6.38,11.8,12.48,16.55,17.00,22.20,22.88,29.40,30.08,36.65,39.5,42.4,43.08) if row in (0,1) else (5.70,6.38,11.8,12.48,29.40,30.08,36.65,42.4,43.08) if row==2 else ()):
            box("低层外机体","compressor",s-.28,s+.28,.325,.615,z-.45,z-.065)
            box("外机深灰端面","base",s-.195,s+.195,.615,.631,z-.394,z-.120)
            for dz in (0,.052,.104,.156,.208):
                box("外机端面水平格","compressor",s-.18,s+.18,.631,.640,z-.380+dz,z-.365+dz)
    box("上檐收边","skirt",lo,hi,.125,.400,18.713,18.895)
    for (label,mat),(v,f) in sorted(groups.items()):
        origin=sum(v,Vector())/len(v)
        name=PREFIX+label+" · "+mat
        geom=bpy.data.meshes.new(name);geom.from_pydata([tuple(p-origin) for p in v],[],f);geom.update()
        ob=bpy.data.objects.new(name,geom);collection.objects.link(ob)
        ob.parent=root;ob.matrix_parent_inverse=root.matrix_world.inverted();ob.location=origin
        geom.materials.append(mats[mat]);ob["证据"]="2023校方体育场周边机位"
    check(scene)
    return collection

def check(scene):
    root,a,u,n,base=frame(scene)
    c=bpy.data.collections.get(COL)
    assert c and len(c.objects)>=13
    # 54 panes per row, two vertical glazing levels. Closed cuboids with bounded outward projection.
    expected=6*sum(b[2] for b in BANDS)
    found=defaultdict(int)
    bpy.context.view_layer.update()
    for o in c.objects:
        assert o.parent==root and o.type=="MESH"
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges),o.name
        assert bm.calc_volume(signed=True)>0,o.name
        found[o.name.split(" · ")[1]]+=len(bm.verts)//8
        bm.free()
        for v in o.data.vertices:
            p=o.matrix_world@v.co-a
            s=p.dot(u);d=p.dot(n);z=p.z-base
            assert .13<=s<=44.65 and -.035<=d<=.651 and .02<=z<=18.90,(o.name,s,d,z)
    assert found["封窗玻璃"]==expected and found["封窗亮窗"]==expected, found
    assert found["首层竖护栏"]==sum(b[2]*6 for b in BANDS)
    assert found["连续玫红窗裙"]==len(ROWS)*len(BANDS)
    assert found["中段红墙小窗"]==4 and found["中段凸窗侧回玻璃"]==6
    return c
