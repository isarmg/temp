"""Four visible notice bays at the north-east corner of the Yaolan junction."""
import argparse
from pathlib import Path
import sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

COL = "摇篮路口 · 宣传栏"
TAG = "校方全景 056/6664862 f,l；085/6664833 r"
# Ground-projected visual registration of the four clearly visible panels,
# tightened against the existing east-side footway and not a survey layout.
AX = ((141.6,138.5),(145.54,135.95),(150.43,133.85),(155.66,133.21),(161.1,133.28))
APRON = ((141.49,134.95),(145.0,132.85),(150.02,130.88),(160.98,130.31),
         (162.1,131.05),(162.1,134.62),(155.8,134.69),(150.6,135.36),
         (146.0,137.48),(141.45,139.86))
Z=-.018
BAYS=4

def material(name,color,rough=.71,metal=0.,nodes=False):
    label=COL+" · "+name
    m=bpy.data.materials.new(label)
    m.diffuse_color=(*color,1)
    m.roughness=rough
    m.metallic=metal
    if nodes:
        m.use_nodes=True
        bs=m.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value=(*color,1)
        bs.inputs["Roughness"].default_value=rough
        bs.inputs["Transmission Weight"].default_value=.40
    return m

def mesh(c,name,pts,faces,mat=None):
    m=bpy.data.meshes.new(COL+" · "+name);m.from_pydata(pts,[],faces)
    m.update()
    if m.validate(verbose=False):
        raise ValueError(("mesh data needed repair",name))
    if mat:m.materials.append(mat)
    o=bpy.data.objects.new(m.name,m);c.objects.link(o);o["实景依据"]=TAG
    return o

def prism(c,name,pts,low,high,mat):
    lo=[(p[0],p[1],low if isinstance(low,float) else low[i]) for i,p in enumerate(pts)]
    hi=[(p[0],p[1],high if isinstance(high,float) else high[i]) for i,p in enumerate(pts)]
    n=len(pts)
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(c,name,lo+hi,faces,mat)

def frame(i):
    a,b=(Vector((x,y,0.)) for x,y in AX[i:i+2])
    u=(b-a).normalized()
    return a,u,Vector((-u.y,u.x,0.)),(b-a).length

def xy(a,u,v,s,t):
    p=a+u*s+v*t
    return p.x,p.y

def rect(a,u,v,l,r,f,b):
    return [xy(a,u,v,i,j) for i,j in ((l,f),(r,f),(r,b),(l,b))]

def apply_yaolan_notice_shelter(scene):
    if COL in bpy.data.collections:
        return
    if scene != bpy.context.scene:
        raise ValueError("notice shelter belongs only to the exterior scene")
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    p=material("灰青铺面",(.288,.33,.31))
    grey=material("蓝灰石板",(.182,.212,.228))
    wood=material("棕红立柱",(.224,.087,.037))
    trim=material("磨砂浅金属边",(.48,.45,.34),.42,.45)
    matred=material("红底不复刻告示",(.27,.044,.037),.64)
    mattwo=material("暗红独立下板",(.24,.038,.033))
    film=material("半透浅色棚片",(.62,.65,.61),.31,nodes=True)
    letter=material("浅金属字",(.76,.73,.60),.51,.15)
    apron=prism(c,"只补栏下与栏前接地",APRON,-.023,Z,p)
    apron["取舍"]="仅表现可见硬地；保留道路、斑马线、树池、既有铺面。"
    font_path=Path(__file__).with_name("YaolanNoticeSans.otf")
    font=bpy.data.fonts.load(str(font_path),check_existing=True)
    if not font.packed_file:font.pack()
    for i in range(BAYS):
        a,u,v,w=frame(i); n=f"{i+1:02d}"
        def box(label,l,r,f,b,low,high,mat):
            return prism(c,n+" "+label,rect(a,u,v,l,r,f,b),Z+low,Z+high,mat)
        box("主体灰板",.12,w-.12,-.02,.23,0.,2.12,grey)
        box("红色展示底面",.42,w-.42,-.048,-.021,.66,1.73,matred)
        box("红色下板",.42,w-.42,-.045,-.021,.16,.59,mattwo)
        for j,(lz,hz) in enumerate(((.125,.167),(.588,.66),(1.724,1.77))):
            box(f"金属横框{j}",.36,w-.36,-.086,-.047,lz,hz,trim)
        for j,(l,r) in enumerate(((.36,.43),(w-.43,w-.36))):
            box(f"金属竖框{j}",l,r,-.086,-.047,.15,1.74,trim)
        # Distinct floor-mounted colored posts with a front canopy beam.
        box("独立方柱",.008,.155,.155,.32,0.,2.45,wood)
        if i==BAYS-1:
            box("东端收口方柱",w-.155,w-.008,.155,.32,0.,2.45,wood)
        box("前檐连梁",.035,w-.035,-.40,-.24,2.27,2.43,wood)
        box("后侧主梁",.03,w-.03,.17,.32,2.32,2.47,wood)
        # Separate cross ribs and beveled-height plate: no unsupported detail.
        for j in range(6):
            mid=.095+(w-.19)*j/5
            prism(c,f"{n} 短檐椽{j}",rect(a,u,v,mid-.043,mid+.043,-.65,.42),
                  [Z+2.285]*2+[Z+2.375]*2,[Z+2.397]*2+[Z+2.487]*2,wood)
        # Individual broad pale plates with a gentle rise toward the back.
        for j in range(5):
            lo=.09+(w-.18)*j/5+.021
            hi=.09+(w-.18)*(j+1)/5-.021
            prism(c,f"{n} 浅棚片{j}",rect(a,u,v,lo,hi,-.67,.50),
                  [Z+2.393]*2+[Z+2.482]*2,[Z+2.427]*2+[Z+2.516]*2,film)
        # Use the legible label only, no finer print or recreated emblem.
        cv=bpy.data.curves.new(COL+" · "+n+" 标题",type='FONT')
        cv.font=font;cv.body="宣传栏";cv.align_x='CENTER';cv.size=.252
        cv.space_character=1.42;cv.extrude=.003;cv.materials.append(letter)
        ob=bpy.data.objects.new(cv.name,cv);c.objects.link(ob)
        x,y=xy(a,u,v,w*.50,-.035)
        ob.location=(x,y,Z+1.87)
        # Each panel's normal points toward the crossing.
        ob.rotation_euler=(Matrix((u,Vector((0.,0.,1.)), -v)).transposed()).to_euler()
        ob["实景依据"]=TAG
    bpy.context.view_layer.update()

def check_yaolan_notice_shelter(scene):
    c=bpy.data.collections.get(COL)
    if c is None or c not in scene.collection.children[:]:
        raise ValueError("missing editable notice shelter collection")
    coll=list(c.objects)
    if len(coll)!=94 or sum(o.type=="FONT" for o in coll)!=BAYS:
        raise ValueError(("wrong parts count",len(coll)))
    if not all(o["实景依据"]==TAG for o in coll):
        raise ValueError("part lost provenance")
    vert=[];faces=[];objs=[]
    for o in coll:
        if o.type!="MESH":continue
        n=len(vert)
        vert.extend(o.matrix_world@v.co for v in o.data.vertices)
        for p in o.data.polygons:
            faces.append(tuple(n+i for i in p.vertices));objs.append(o.name)
    bvh=BVHTree.FromPolygons(vert,faces)
    def shot(p,d,must):
        hit,no,j,_=bvh.ray_cast(Vector(p),Vector(d),4.)
        if hit is None or must not in objs[j]:
            raise ValueError((p,d,must,objs[j] if j is not None else None))
        return hit
    paving=bpy.data.objects[COL+" · 只补栏下与栏前接地"]
    deck_bvh=BVHTree.FromPolygons([paving.matrix_world@v.co for v in paving.data.vertices],
                                [tuple(p.vertices) for p in paving.data.polygons])
    if not all(o.data.font.packed_file and o.data.body=="宣传栏" for o in coll if o.type=="FONT"):
        raise ValueError("editable labels are not portable")
    nchecks=0
    dg=bpy.context.evaluated_depsgraph_get()
    def below(p):
        yes,hit,_,_,ob,_=scene.ray_cast(dg,Vector((p[0],p[1],Z-.0005)),Vector((0,0,-1)),distance=.3)
        if not yes or ob.name.startswith(COL) or not -.0231 < hit.z < Z-.0002:
            raise ValueError("structure deck not in contact with original grade")
    for i in range(BAYS):
        a,u,v,w=frame(i); n=f"{i+1:02d}"
        for alpha in (.24,.54,.76):
            x,y=xy(a,u,v,w*alpha,-.75)
            for target,h in (("红色展示底面",1.26),("红色下板",.30),("主体灰板",1.98)):
                shot((x,y,Z+h),v,n+" "+target);nchecks+=1
            hit=shot((x,y,1.),(0,0,-1),"只补栏下与栏前接地")
            if abs(hit.z-Z)>.0002:
                raise ValueError(("incorrect ground alignment",hit))
            below((x,y));nchecks+=1
            x,y=xy(a,u,v,w*alpha,-.1)
            shot((x,y,3.6),(0,0,-1),n+" 浅棚片");nchecks+=1
        x,y=xy(a,u,v,.075,.234)
        sub=bpy.data.objects[COL+" · "+n+" 独立方柱"]
        low=min((sub.matrix_world@p.co).z for p in sub.data.vertices)
        deck,_,_,_=deck_bvh.ray_cast(Vector((x,y,1.)),Vector((0,0,-1)),2.)
        if deck is None or abs(low-Z)>.0002 or abs(deck.z-Z)>.0002:
            raise ValueError("unsupported post")
        nchecks+=2
    return {"visible_bays":BAYS,"parts":len(coll),"geometric_checks":nchecks}

if __name__=="__main__":
    s=bpy.context.scene;p=argparse.ArgumentParser()
    p.add_argument("output",nargs="?")
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if args.output:
        apply_yaolan_notice_shelter(s)
    print(check_yaolan_notice_shelter(s))
    if args.output:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args.output).resolve()))
