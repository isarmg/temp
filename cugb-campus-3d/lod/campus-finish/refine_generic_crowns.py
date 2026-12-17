"""Campus-wide replacement of remaining placeholder oval tree crowns.

Use in the exterior scene after the named landscape groups. Preserve source
anchors, original certified/specimen vegetation, roads, meadow and building
geometry. This is a visual refinement, not a tree survey.
"""
import math
import random
import re
import sys

import bpy
from mathutils import Vector

COL = "48 · 园景 | 旧粗模乔木原位精修"
LEGACY = "05 · 绿地与示意乔木"
SOURCE = "https://www.cugb.edu.cn/pano/qjxy/b/"
CONTEXT = "https://www.cugb.edu.cn/xynews/43236.jhtml"
PATTERN = re.compile(r"树冠 ([0-9]{3})\Z")
AXIS = Vector((0.,0.,1.))

# Linear RGB, green filmic variants (shade to exposed foliage).
COLORS = ((.028,.071,.019),(.044,.105,.024),(.075,.157,.034),
          (.101,.197,.044),(.140,.232,.064),(.045,.122,.044))

def mat(name, color, blade=False):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1.)
    m.use_nodes=True
    nt=m.node_tree
    p=nt.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1.)
    p.inputs["Roughness"].default_value=.64 if blade else .88
    if blade:
        p.inputs["Specular IOR Level"].default_value=.23
        p.inputs["Coat Weight"].default_value=.06
        node=nt.nodes.new("ShaderNodeBsdfTranslucent")
        node.inputs["Color"].default_value=(*tuple(min(1.,v*1.28) for v in color),1.)
        mix=nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value=.17
        nt.links.new(p.outputs[0],mix.inputs[1])
        nt.links.new(node.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],nt.nodes.get("Material Output").inputs["Surface"])
    return m

def bbox(o):
    pts=[o.matrix_world @ Vector(p) for p in o.bound_box]
    return tuple(min(p[i] for p in pts) for i in range(3)), tuple(max(p[i] for p in pts) for i in range(3))

def candidates(scene):
    # The old factory-made crowns always have 42 vertices (icosphere
    # subdivision 2). Exclude everything already superseded or authored.
    for o in sorted(scene.objects,key=lambda o:o.name):
        m=PATTERN.fullmatch(o.name)
        if not m or o.type!="MESH" or len(o.data.vertices)!=42:
            continue
        # A 42-vertex source mesh can already drive an authored canopy.
        # Senyuan keeps the original object visible and switches its evaluated
        # geometry through a modifier. Do not hide (or duplicate) those trees.
        if o.get("source")!="概念绿化" or len(o.modifiers):
            continue
        if o.hide_render or o.hide_viewport or o.hide_get():
            continue
        if not any(c.name==LEGACY and not c.hide_render and not c.hide_viewport for c in o.users_collection):
            continue
        q=scene.objects.get("树干 "+m.group(1))
        if q is None or q.type!="MESH" or q.hide_render or q.hide_viewport or q.hide_get():
            continue
        a,b=bbox(o); c,d=bbox(q)
        x=(c[0]+d[0])*.5
        y=(c[1]+d[1])*.5
        if not (a[0]+.2<x<b[0]-.2 and a[1]+.2<y<b[1]-.2):
            continue
        if not (a[2]<d[2]<b[2]-.32):
            continue
        yield int(m.group(1)),o,q,a,b,Vector((x,y,d[2]-.08)),(d[0]-c[0]+d[1]-c[1])/4

class Batch:
    def __init__(self):
        self.p=[]
        self.f=[]
        self.color=[]
    def add(self,points,faces,color):
        i=len(self.p)
        self.p.extend(tuple(p) for p in points)
        self.f.extend(tuple(i+j for j in q) for q in faces)
        self.color.extend([color]*len(faces))
    def tube(self,a,b,r,t,color=0):
        d=b-a
        if d.length<.02: return
        d.normalize()
        u=d.cross(AXIS)
        if u.length<.08: u=d.cross(Vector((1.,0.,0.)))
        u.normalize()
        v=d.cross(u)
        n=6
        dirs=[math.cos(math.tau*j/n)*u+math.sin(math.tau*j/n)*v for j in range(n)]
        pts=[a+r*q for q in dirs]+[b+t*q for q in dirs]
        faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        faces+= [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
        self.add(pts,faces,color)
    def attr_mesh(self,name,mats):
        m=bpy.data.meshes.new(name)
        m.from_pydata(self.p,[],self.f)
        m.validate(verbose=False);m.update()
        if len(m.polygons)!=len(self.color):
            raise RuntimeError(f"Topology mismatch for {name}")
        for slot in mats:m.materials.append(slot)
        m.polygons.foreach_set("material_index",self.color)
        return m

def grow(seed,a,b,root,tr):
    rnd=random.Random(216533+571*seed)
    wood=Batch(); leaf=Batch()
    cx=(a[0]+b[0])*.5; cy=(a[1]+b[1])*.5
    rx=(b[0]-a[0])*.5; ry=(b[1]-a[1])*.5
    h=b[2]-root.z
    room=(rx+ry)*.5
    inset=.03
    def bounded(p):
        return Vector(tuple(min(b[i]-inset,max(a[i]+inset,p[i])) for i in range(3)))
    def polar(theta,r,z):
        return bounded(Vector((cx+rx*r*math.cos(theta),cy+ry*r*math.sin(theta),root.z+h*z)))
    def lerp(x,y,t):
        return (1.-t)*x+t*y
    trunk_a=bounded(root)
    trunk_b=polar(rnd.random()*math.tau,rnd.uniform(.06,.21),.60)
    trunk_c=polar(rnd.random()*math.tau,rnd.uniform(.06,.29),.87)
    wood.tube(trunk_a,trunk_b,tr*.75,tr*.27)
    wood.tube(trunk_b,trunk_c,tr*.27,tr*.068)
    terminals=[]
    start=rnd.random()*math.tau
    primary=7+int(seed%3==0)
    for i in range(primary):
        theta=start+math.tau*(i+rnd.uniform(-.22,.22))/primary
        root_branch=lerp(trunk_a,trunk_b,rnd.uniform(.12,.73))
        profile=1 if i%3==0 else 0  # fewer, some upright sunward boughs
        joint=polar(theta,rnd.uniform(.28,.53),rnd.uniform(.43,.66)+.05*profile)
        tip=polar(theta+rnd.uniform(-.18,.18),rnd.uniform(.60,.83),rnd.uniform(.56,.85)+.04*profile)
        m=tr*rnd.uniform(.26,.41)
        wood.tube(root_branch,joint,m,m*.56)
        wood.tube(joint,tip,m*.56,m*.19)
        for j in range(4+int(i%3==0)):
            sign=1 if j%2 else -1
            q=theta+sign*rnd.uniform(.23,.61)
            fork=lerp(joint,tip,rnd.uniform(.08,.92))
            radius=rnd.uniform(.38,.88)
            z=rnd.uniform(.45,.87)+.06*profile
            if j==3: z=rnd.uniform(.28,.59) # a few open lower branches
            point=polar(q,radius,z)
            wood.tube(fork,point,m*.30,m*.07)
            terminals.append((point,(point-fork).normalized()))
        terminals.append((tip,(tip-joint).normalized()))
    # Irregular top around an open branch axis rather than a solid ellipsoid.
    for j in range(7):
        q=start+math.tau*j/7
        p=polar(q,rnd.uniform(.05,.44),rnd.uniform(.77,.96))
        f=lerp(trunk_b,trunk_c,rnd.uniform(.24,.72))
        wood.tube(f,p,tr*.105,tr*.021)
        terminals.append((p,(p-f).normalized()))
    for tip,d in terminals:
        theta=rnd.uniform(0.,math.tau)
        for _ in range(10+int(min(10,room*3.5))):
            jitter=Vector((rnd.gauss(0.,rx*.14),rnd.gauss(0.,ry*.14),rnd.gauss(0.,min(.43,h*.12))))
            v=bounded(tip+jitter)
            tt=rnd.uniform(-math.pi,math.pi)+theta
            u=Vector((math.cos(tt),math.sin(tt),rnd.uniform(-.65,.80))).normalized()
            u=(u*.77+d*.23).normalized()
            across=u.cross(AXIS)
            if across.length<.10:across=Vector((0.,1.,0.))
            across.normalize()
            across=(across+u.cross(across)*rnd.uniform(-1.0,1.0)).normalized()
            normal=u.cross(across)
            L=rnd.uniform(.17,.29)*max(.88,min(1.58,room))
            W=L*rnd.uniform(.44,.79)
            A=bounded(v-u*.40*L)
            B=bounded(v+u*.57*L)
            S=bounded(v+across*.51*W)
            T=bounded(v-across*.51*W)
            R=bounded(v+normal*W*.19)
            if (B-A).cross(S-T).length<.0001:
                continue
            ix=rnd.choices(range(len(COLORS)),weights=(1,3,5,4,2,2))[0]
            leaf.add([A,S,B,T,R],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],ix)
    return wood,leaf

def apply_generic_crowns(scene,parent=None):
    rows=list(candidates(scene))
    if not rows:
        raise ValueError("No visible legacy 42-vert crowns found; check scene and application order")
    if bpy.data.collections.get(COL):
        raise ValueError("Legacy crown pass already applied")
    c=bpy.data.collections.new(COL)
    (parent or scene.collection).children.link(c)
    c["来源"] = SOURCE + "\n" + CONTEXT
    c["范围"] = "仅原地图示意层中仍可见的 42 顶点椭球冠；不移原树干，不覆盖已按实景精修树木。"
    c["说明"] = "冠幅及树位沿用底模；枝叶疏密按校内阔叶景观理想化，并非逐株测绘，不指定物种。"
    bark=[mat("原位乔木 · 枝皮",(.116,.082,.056))]
    greens=[mat(f"原位乔木 · 折叶层 {i+1}",p,True) for i,p in enumerate(COLORS)]
    count=0
    for seed,o,q,a,b,root,t in rows:
        prefix=f"原位乔木 {seed:03d} · "
        branches,canopy=grow(seed,a,b,root,t)
        if min(len(branches.f),len(canopy.f))<100:
            raise ValueError(o.name)
        anchor=bpy.data.objects.new(prefix+"索引",None)
        c.objects.link(anchor)
        anchor.location=root
        anchor.empty_display_type="PLAIN_AXES"
        anchor.empty_display_size=.3
        anchor["原树冠"]=o.name
        anchor["原树干"]=q.name
        for label,batch,mats in [("自然分叉",branches,bark),("中脊折叶",canopy,greens)]:
            # Anchor local coordinates, so the tree can later be edited as one group.
            batch.p=[tuple(Vector(p)-root) for p in batch.p]
            n=prefix+label
            new=bpy.data.objects.new(n,batch.attr_mesh(n,mats))
            c.objects.link(new)
            new.parent=anchor
            new.location=(0.,0.,0.)
        o.hide_render=True
        o.hide_set(True)
        count+=len(canopy.f)
    c["原位替换数"]=len(rows)
    c["折叶面数"]=count
    bpy.context.view_layer.update()
    return c

def check_generic_crowns(scene):
    c=bpy.data.collections[COL]
    anchors=[a for a in c.objects if a.type=="EMPTY"]
    assert len(anchors)==c["原位替换数"]
    leaves=0
    for new in anchors:
        ref=scene.objects[new["原树冠"]]
        stem=scene.objects[new["原树干"]]
        assert ref.get("source")=="概念绿化" and not len(ref.modifiers)
        assert ref.hide_render and ref.hide_get()
        assert not stem.hide_render and not stem.hide_get()
        assert len(new.children)==2
        a,b=bbox(ref)
        for ob in new.children:
            if ob.name.endswith("中脊折叶"):
                leaves+=len(ob.data.polygons)
            lo,hi=bbox(ob)
            # Keep the editable boughs and foliage inside the old proxy envelope.
            assert all(a[i]-.03<=lo[i] and hi[i]<=b[i]+.03 for i in range(3)), (ob.name,lo,hi,a,b)
        wood=next(o for o in new.children if o.name.endswith("自然分叉"))
        assert bbox(wood)[0][2]<bbox(stem)[1][2], new.name
    assert leaves==c["折叶面数"]
    return dict(trees=len(anchors),editable_meshes=len(c.objects)-len(anchors),folded_leaf_faces=leaves)

if __name__=="__main__":
    target=sys.argv[sys.argv.index("--")+1]
    s=bpy.context.scene
    if target!="verify":
        apply_generic_crowns(s)
    print("CUGB crowns",check_generic_crowns(s),flush=True)
    if target!="verify":
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=target,compress=True)
