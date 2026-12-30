"""B024: verified west-face building number and visible NW-side frame fragments."""
import bpy,bmesh
from mathutils import Vector

GROUP="B024 · 学9西北转角 · 楼牌与灰梁"
PHOTO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820833/imgs/mobile_l.jpg"
WELCOME="https://yingxin.cugb.edu.cn/cugbyx/images/b20.png"
UP=Vector((0,0,1))
NW=Vector((50.608,144.977,0))
SW=Vector((51.050,129.634,0))
NE=Vector((111.239,146.705,0))
WEST=(SW-NW).normalized()
NORTH=(NE-NW).normalized()
WN=WEST.cross(UP)
NN=UP.cross(NORTH)

def root_for(scene):
    r,=[o for o in scene.objects if o.get("档案编号")=="B024" and o.get("地图ID")=="w312370921"]
    v=[r.matrix_world@p.co for p in r.data.vertices]
    assert abs(max(p.z for p in v)-13.12)<.003
    for xy in (NW,SW,NE):
        assert min((Vector((p.x,p.y,0))-xy).length for p in v)<.002
    return r

def mat(name,existing,color):
    m=bpy.data.materials.get(existing)
    if m:return m
    m=bpy.data.materials.new(GROUP+" · "+name);m.diffuse_color=(*color,1)
    m.use_nodes=True;p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=.72
    return m

class Parts:
    def __init__(self,u,n):
        self.u,self.n=u,n;self.v=[];self.f=[]
    def point(self,s,d,z):return NW+self.u*s+self.n*d+UP*z
    def prism(self,ring,d0,d1):
        k=len(self.v)
        self.v.extend(self.point(*p) for d in (d0,d1) for p in ((s,d,z) for s,z in ring))
        self.f.extend(tuple(k+i for i in q) for q in ((0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)))
    def box(self,s0,s1,d0,d1,z0,z1):
        assert s1>s0 and d1>d0 and z1>z0
        self.prism(((s0,z0),(s1,z0),(s1,z1),(s0,z1)),d0,d1)
    def stroke(self,s0,z0,s1,z1,d,width):
        a,b=Vector((s0,z0)),Vector((s1,z1))
        u=(b-a).normalized();q=Vector((-u.y,u.x))*width*.5
        self.prism((a-q,b-q,b+q,a+q),d,d+.015)
    def install(self,c,name,m,root,face):
        mesh=bpy.data.meshes.new(GROUP+" · "+name);mesh.from_pydata(self.v,[],self.f);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
        o=bpy.data.objects.new(mesh.name,mesh);c.objects.link(o);mesh.materials.append(m)
        o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted()
        o["来源"]=PHOTO;o["方向"]=face
        return o

def apply(scene):
    root=root_for(scene)
    if bpy.data.collections.get(GROUP):raise ValueError(GROUP)
    c=bpy.data.collections.new(GROUP);scene.collection.children.link(c)
    c["来源"]=PHOTO+" ; "+WELCOME
    c["限制"]="照片明确显示西短墙靠北角蓝白9号牌，以及相邻北长墙仅局部灰柱及横带。楼名按官网明确名称用简化可编辑字，未辨小字及其余墙段不推定。"
    grey=mat("浅灰混凝土","学9 · 浅灰框架梁柱",(.56,.57,.55))
    white=mat("牌面米白","学9 · 楼牌灰白",(.78,.84,.80))
    blue=mat("校牌深蓝","学9 · 楼牌蓝",(.055,.15,.32))
    dark=mat("号牌数字蓝黑","学9 · 楼牌数字",(.033,.067,.094))
    # Only the ~6m of north wall immediately adjacent to the named building's
    # NW corner seen in the 114/l photo. The branch-obscured upper wall, lower
    # windows and all remaining north wall are intentionally not extrapolated.
    n=Parts(NORTH,NN)
    n.box(.035,.56,.012,.265,.60,12.98)
    n.box(.10,6.50,.014,.236,6.185,6.595)
    n.box(6.20,6.58,.015,.225,3.45,8.25)
    n.install(c,"北长墙西端可见灰框",grey,root,"north")

    # The large numeral is legible in two sources. The school confirms this
    # is 学9楼; that short name is estimated on the blue field, not claimed
    # as an exact reading of every tiny photographic glyph.
    plate=Parts(WEST,WN);center,z=2.12,5.71
    plate.box(center-.57,center+.57,.025,.083,z-.24,z+.24)
    plate.install(c,"西墙蓝白9号牌底板",white,root,"west")
    field=Parts(WEST,WN);field.box(center-.57,center+.14,.083,.109,z-.15,z+.225)
    field.install(c,"楼牌深蓝文字面",blue,root,"west")
    glyphs={
        "学":[[(.18,.92),(.29,.80)],[(.44,.99),(.52,.84)],[(.79,1),(.68,.82)],
              [(.12,.58),(.12,.75),(.90,.75),(.90,.59)],[(.23,.58),(.77,.58),(.52,.40)],
              [(.52,.43),(.52,.10),(.45,.06),(.35,.10)],[(.08,.36),(.94,.36)]],
        "9":[[(.19,.67),(.19,.93),(.72,.93),(.81,.82),(.81,.23),(.65,.09),(.35,.04)],
              [(.81,.55),(.30,.55),(.19,.67)]],
        "楼":[[(.13,.71),(.39,.71)],[(.26,.93),(.26,.11)],[(.26,.66),(.08,.37)],
              [(.29,.60),(.43,.46)],[(.50,.89),(.58,.77)],[(.82,.9),(.76,.78)],
              [(.47,.73),(.91,.73)],[(.68,.98),(.68,.49)],[(.64,.71),(.46,.52)],
              [(.71,.71),(.94,.54)],[(.47,.43),(.94,.43)],[(.70,.51),(.58,.27),(.88,.12)],
              [(.82,.42),(.73,.25),(.57,.11),(.45,.09)]],
    }
    bands=Parts(WEST,WN)
    for i,ch in enumerate("学9楼"):
        for stroke in glyphs[ch]:
            for (a,b),(x,y) in zip(stroke,stroke[1:]):
                bands.stroke(center-.52+.19*(i+a),z+.015+.17*b,
                             center-.52+.19*(i+x),z+.015+.17*y,.110,.012)
    bands.box(center-.50,center+.02,.110,.117,z-.055,z-.043)
    bands.install(c,"楼牌官网楼名简化字形",white,root,"west")
    num=Parts(WEST,WN)
    # Readable numeral represented by editable closed rectangular strokes.
    contour=((.19,.67),(.19,.93),(.72,.93),(.81,.82),(.81,.23),(.65,.09),(.35,.04))
    loop=((.81,.55),(.30,.55),(.19,.67))
    x0=center+.20;zz=z-.18
    for path in (contour,loop):
        for (x,y),(a,b) in zip(path,path[1:]):
            num.stroke(x0+.31*x,zz+.36*y,x0+.31*a,zz+.36*b,.085,.037)
    num.install(c,"西墙可辨9字深色笔画",dark,root,"west")
    bpy.context.view_layer.update()
    return c

def check(scene):
    root=root_for(scene);c=scene.collection.children[GROUP]
    assert len(c.objects)==5
    for o in c.objects:
        assert o.parent==root and o.get("来源")==PHOTO
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
        u,n=(NORTH,NN) if o.get("方向")=="north" else (WEST,WN)
        for v in o.data.vertices:
            p=o.matrix_world@v.co-NW;s,d=p.dot(u),p.dot(n)
            assert 0<s<6.60 and 0<d<.28 and .59<p.z<12.99
    return {"new_meshes":5,"confirmed_west_number":9,"visible_north_frame_length_m":6.58,"remaining_north_wall_untouched":True}
