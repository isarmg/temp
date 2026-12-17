"""Winter Dawn Square north lawn: replace one visible cluster of oval instances.

The existing high gate trees, lawns, statue, lamps and road meshes are retained.
See DONGXU-UNDERSTORY.md for panorama anchors and the site-sized scope.
"""
from math import cos, pi, sin, sqrt
import random

import bpy
from mathutils import Vector

COL="冬旭广场 · 北灯西侧实景复层树丛"
MASK_PREFIX="冬旭北草岛 · 原光滑椭圆冠遮罩"
SITE="https://www.cugb.edu.cn/pano/qjxy/b/ · 063/6664855/r；060/6664858/f；061/6664857/f"
STOCK=("东门修剪灌木","东门修剪灌木.001","东门修剪灌木.002","东门修剪灌木.003")
COUNTS=(16,10,5,9)
# One cluster only. Bounds cover its point centers, not all shrubs in the four source clouds.
MASK=((472.35,473.81),(19.02,20.38),(.42,1.40))
PLANTS=(
    ("暗绿尖冠",(471.12,18.86),7.87,2.22,1.79,457,"evergreen"),
    ("前丛铜红",(473.73,19.78),4.14,2.06,1.64,397,"copper"),
    ("后丛绛绿",(472.74,21.64),3.80,1.75,1.41,861,"maroon"),
    ("背角金棕",(475.33,22.18),3.29,1.67,1.24,251,"ochre"),
)
PALETTE={
    "evergreen": ("253d2a","344f30","405c37","566d43","67774a"),
    "copper": ("492d28","6d3b33","784137","925341","a1654f","7d654a"),
    "maroon": ("392c2d","4f392e","573b35","724b3d","77603e","635c3a"),
    "ochre": ("554333","6c5235","896548","a97e4d","a18150","757349"),
}
# Holder mesh is native editable geometry, not a billboard or an ellipsoid set.
UP=Vector((0,0,1))

def linear(s):
    ss=int(s,16)/255.
    return ss/12.92 if ss<=.04045 else ((ss+.055)/1.055)**2.4

def rgb(code):
    return tuple(linear(code[i:i+2]) for i in (0,2,4))

def make_mat(name, code, rough=.78, wood=False):
    color=rgb(code)
    m=bpy.data.materials.new("冬旭北草岛 | "+name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    n=m.node_tree.nodes; ls=m.node_tree.links
    p=n.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough
    p.inputs["Specular IOR Level"].default_value=.28
    if wood:
        obj=n.new("ShaderNodeTexCoord")
        scale=n.new("ShaderNodeVectorMath"); scale.operation="MULTIPLY"
        scale.inputs[1].default_value=(15,15,2.7)
        noise=n.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=1.4
        noise.inputs["Detail"].default_value=2.8
        ramp=n.new("ShaderNodeValToRGB")
        for k,r in enumerate((.64,1.44)):
            ramp.color_ramp.elements[k].position=(.21,.81)[k]
            ramp.color_ramp.elements[k].color=(*(v*r for v in color),1)
        bump=n.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value=.020
        bump.inputs["Strength"].default_value=.34
        ls.new(obj.outputs["Object"],scale.inputs[0]); ls.new(scale.outputs["Vector"],noise.inputs["Vector"])
        ls.new(noise.outputs["Fac"],ramp.inputs[0]); ls.new(ramp.outputs["Color"],p.inputs["Base Color"])
        ls.new(noise.outputs["Fac"],bump.inputs["Height"]); ls.new(bump.outputs["Normal"],p.inputs["Normal"])
    else:
        p.inputs["Subsurface Weight"].default_value=.045
        p.inputs["Subsurface Radius"].default_value=(.42,.89,.30)
        p.inputs["Subsurface Scale"].default_value=.012
    return m

class Geometry:
    def __init__(self):
        self.verts=[]
        self.faces=[]
        self.mats=[]
        self.blade_number=0

    def tube(self,points,radii,n,mat,rng):
        j=len(self.verts)
        frame=None
        phase=rng.random()*6.283
        bark=[rng.uniform(.9,1.12) for _ in range(n)]
        for i,(p,r) in enumerate(zip(points,radii)):
            d=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
            if frame is not None:
                u=frame-d*frame.dot(d)
            else:
                ref=Vector((1,0,0)) if abs(d.z)>.76 else UP
                u=d.cross(ref)
            if u.length<.05: u=d.cross(Vector((0,1,0)))
            frame=u.normalized()
            v=d.cross(frame).normalized()
            for k in range(n):
                a=k*2*pi/n+phase
                self.verts.append(tuple(p+r*bark[k]*(frame*cos(a)+v*sin(a))))
        for i in range(len(points)-1):
            t=j+i*n
            for k in range(n):
                b=(k+1)%n
                self.faces.append((t+k,t+b,t+n+b,t+n+k))
                self.mats.append(mat)
        self.faces.extend((tuple(j+i for i in reversed(range(n))),
                           tuple(j+(len(points)-1)*n+i for i in range(n))))
        self.mats.extend((mat,mat))

    def leaf(self,p,d,l,w,bend,mat,rng,needle=False):
        # Preserve the branch rng stream when reducing native leaf complexity.
        # Dense reference used three leaf-shape draws for each broad blade.
        self.blade_number+=1
        if not needle:
            camber_frac=rng.uniform(.13,.24)
            torsion=rng.uniform(-.32,.32)
            tip=rng.uniform(-.19,.22)
        retain=793 if needle else 854  # ~68% needle and ~73% broad blades
        if (self.blade_number*619)%1163>=retain: return
        magnify=1.16 if needle else 1.13
        l*=magnify;w*=magnify
        d=d.normalized()
        ref=UP if abs(d.z)<.9 else Vector((1,0,0))
        side=d.cross(ref).normalized()
        side=(side*cos(bend)+d.cross(side)*sin(bend)).normalized()
        nn=side.cross(d).normalized()
        n=len(self.verts)
        if needle:
            self.verts.extend(tuple(t) for t in (p,p+d*l*.58+side*w*.47,
                               p+d*l*.51+nn*w*.18,p+d*l*.58-side*w*.47,p+d*l))
            self.faces.extend(((n,n+1,n+4,n+2),(n,n+2,n+4,n+3)))
            self.mats.extend((mat,)*2)
            return
        # Four faces keep the midrib and different surface normals on both
        # halves, without using eight tiny triangles per close-view leaf.
        self.verts.extend(tuple(t) for t in
            (p,p+d*l*.49+side*w*.50,p+d*l*.74+side*w*.33+nn*w*torsion,
             p+d*l+nn*tip*w,p+d*l*.74-side*w*.30-nn*w*torsion,
             p+d*l*.49-side*w*.46,p+d*l*.56+nn*w*camber_frac))
        self.faces.extend(tuple(n+i for i in f) for f in ((0,1,2,6),(2,3,6),(3,4,6),(4,5,0,6)))
        self.mats.extend((mat,)*4)

    def create(self,mats,name,col,parent,sm=False):
        data=bpy.data.meshes.new(name)
        data.from_pydata(self.verts,[],self.faces)
        data.update()
        for mat in mats: data.materials.append(mat)
        data.polygons.foreach_set("material_index",self.mats)
        if sm: data.polygons.foreach_set("use_smooth",[True]*len(data.polygons))
        o=bpy.data.objects.new(name,data)
        col.objects.link(o)
        o.parent=parent
        return o

def unit(a,z=0):
    return Vector((cos(a),sin(a),z)).normalized()

def weight(rng,n):
    if n==5:
        return rng.choices(range(5),(13,22,30,25,10))[0]
    return rng.choices(range(n),(9,18,22,23,10,18))[0]

def tree_twig(p,d,length,palette,rng,wood,leaf,envelope,needle=False):
    d=d.normalized()
    e=p+d*length
    side=d.cross(UP).normalized()
    if side.length<.2: side=d.cross(Vector((1,0,0))).normalized()
    mid=p.lerp(e,.56)+UP*length*.055
    wood.tube((p,mid,e),(.008,.005,.0014) if not needle else (.006,.0033,.0011),5,1,rng)
    count=rng.randint(9,15) if not needle else rng.randint(9,15)
    for i in range(count):
        f=(i+.7)/count
        sign=1 if i%2 else -1
        q=p.lerp(e,f)+UP*length*.035*sin(pi*f)
        if not envelope(q): continue
        ld=(d*rng.uniform(.31,.8)+side*sign*rng.uniform(.51,1.0)+UP*rng.uniform(-.36,.42)).normalized()
        if needle:
            l=rng.uniform(.057,.123); w=l*rng.uniform(.25,.46)
        else:
            l=rng.uniform(.085,.176); w=l*rng.uniform(.53,.76)
        color=weight(rng,palette)
        theta=rng.uniform(-1.15,1.15)
        leaf.leaf(q,ld,l,w,theta,color,rng,needle)
        if needle and i%3!=0:
            # paired scale-leaved subshoot behind the top surface, not a disk billboard
            q+=d*.012
            leaf.leaf(q,(ld+UP*.44-side*.2).normalized(),l*.79,w*.84,-theta,color,rng,True)

def gate(p,xy):
    """Keep the low limbs within the existing grass edge; do not clip high branches."""
    x=xy[0]+p.x; y=xy[1]+p.y
    return p.z>2.52 or (469.18<x<477.16 and 16.96<y<23.78)

def broadleaf(wood,leaf,h,rx,ry,xy,n,kind,rng):
    # Individual stature and stem geometry rather than copied masks.
    sets={
        "copper":((-2.8,.86,.57),(-1.83,1.0,.34),(-.48,.91,.73),(.48,.77,.71),(1.86,.82,.62)),
        "maroon":((-2.7,.71,.79),(-1.21,.94,.55),(-.16,.76,.43),(1.08,1.,.89),(2.09,.87,.57),(2.78,.80,.61)),
        "ochre":((-2.52,.77,.54),(-1.13,.87,.49),(.35,1.0,.68),(1.96,.79,.53)),
    }
    bx,by=xy
    # Different individual stem inclination and crown lobes, photo side retained.
    for stem,(ang,ht,sway) in enumerate(sets[kind]):
        typ=unit(ang); side=unit(ang+pi*.5)
        root=typ*rng.uniform(.03,.16)+side*rng.uniform(-.08,.08)-UP*.028
        trunk_h=h*ht
        origin=root
        levels=(.0,.20,.43,.61,.79,1.)
        path=[]
        for i,t in enumerate(levels):
            shift=sway*t**1.33
            p=origin+Vector((typ.x*rx*shift,typ.y*ry*shift,trunk_h*t))
            if i: p+=side*rng.uniform(-.102,.102)
            path.append(p)
        base=rng.uniform(.069,.128)*(h/4.0)**.42
        wood.tube(path,[base*j for j in (1.,.84,.61,.41,.2,.031)],8,0,rng)
        # Branches grow off the varying trunk segments, with longer lower/middle lobes.
        count=(10,9,11)[stem%3]
        for j in range(count):
            t=.31+.62*j/(count-1)+rng.uniform(-.028,.024)
            i=min(4,max(0,next((k for k in range(5) if t<=levels[k+1]),4)))
            p=path[i].lerp(path[i+1],(t-levels[i])/(levels[i+1]-levels[i]))
            a=ang+2.39996*j+rng.uniform(-.39,.4)
            d=unit(a); direction=unit(a+2.0*rng.uniform(-1,1))
            k=(.91-.33*max(t-.55,0.0))*rng.uniform(.34,.63)
            e=p+Vector((d.x*rx*k,d.y*ry*k,h*rng.uniform(.08,.168)*(1.12-t)))
            e.z=min(e.z,h*1.025)
            elbow=p.lerp(e,.46)+direction*.11-UP*.07
            twigm=p.lerp(e,.76)+UP*.07
            wood.tube([p,elbow,twigm,e],[base*.53,base*.29,base*.17,.004],7,0,rng)
            for q in range(4):
                w=(q+1)/5
                z=p.lerp(e,w)+direction*.077*sin(w*pi)+UP*.066*w
                for sig in (-1,1):
                    a2=a+sig*rng.uniform(.50,1.15)
                    side=unit(a2,rng.uniform(-.08,.66))
                    L=rng.uniform(.24,.49)*(1.47-w)
                    ptr=z+side*L
                    if not gate(ptr,xy):
                        ptr=z+side*L*.38
                        if not gate(ptr,xy): continue
                    wood.tube([z,z.lerp(ptr,.52)+UP*.026,ptr],[.015,.009,.0034],5,1,rng)
                    az=a2+rng.uniform(-.45,.45)
                    sl=unit(az,rng.uniform(-.11,.67))
                    tree_twig(ptr,sl,rng.uniform(.15,.34),n,rng,wood,leaf,lambda p:gate(p,xy))
                    twigaway=z.lerp(ptr,.69)
                    twigdir=unit(a2-sig*rng.uniform(.47,1.01),rng.uniform(.19,.73))
                    tree_twig(twigaway,twigdir,rng.uniform(.16,.31),n,rng,wood,leaf,lambda p:gate(p,xy))
            for loop in range(3):
                tree_twig(e,unit(a+loop*.78-.71,rng.uniform(.21,.79)),rng.uniform(.13,.28),
                          n,rng,wood,leaf,lambda a:gate(a,xy))

def evergreen(wood,leaf,h,rx,ry,xy,n,rng):
    levels=(0,.17,.37,.59,.80,1.0)
    profile=(.48,1.0,.93,.69,.39,.06)
    path=[Vector((.37*t*t,-.26*t+.16*t*t,h*t-(.025 if i==0 else 0)))
          for i,t in enumerate(levels)]
    wood.tube(path,[.155,.142,.107,.070,.040,.006],10,0,rng)
    for i in range(44):
        t=.155+i*.826/44+rng.uniform(-.023,.023)
        s=next((j for j in range(5) if t<=levels[j+1]),4)
        r=(t-levels[s])/(levels[s+1]-levels[s])
        p=path[s].lerp(path[s+1],r)
        u=profile[s]*(1-r)+profile[s+1]*r
        a=i*2.399963+rng.uniform(-.39,.39)
        off=rng.uniform(.71,1.10)*u
        d=Vector((rx*cos(a)*off,ry*sin(a)*off,rng.uniform(.095,.53)*(1.29-t)))
        e=p+d
        mid=p.lerp(e,.53)-UP*rng.uniform(.05,.26)*off
        stem=p.lerp(e,.21)-UP*.108*off
        rad=.063*(1-t)**1.36+.009
        wood.tube((p,stem,mid,e),(rad,rad*.72,rad*.43,.006),7,0,rng)
        for k in range(6):
            t2=(k+.65)/6.7
            z=mid.lerp(e,(t2-.53)/.47) if t2>.53 else p.lerp(mid,t2/.53)
            for sig in (-1,1):
                az=a+sig*rng.uniform(.40,1.27)
                di=unit(az,rng.uniform(.18,1.12))
                L=rng.uniform(.24,.61)*(.92-.44*t+.21*off)*(1.38-.56*t2)
                x=z+di*L
                if not gate(x,xy):
                    x=z+di*L*.33
                    if not gate(x,xy): continue
                wood.tube((z,x),(.017,.0029),5,1,rng)
                for j,f in enumerate((.44,.73,1.)):
                    td=unit(az+sig*((-1)**j)*rng.uniform(.26,.65),rng.uniform(.36,1.28))
                    tree_twig(z.lerp(x,f),td,rng.uniform(.13,.29),n,rng,wood,leaf,lambda p:gate(p,xy),True)
        for k in range(4):
            td=unit(a+(k-1.5)*.53,rng.uniform(.32,1.15))
            tree_twig(e,td,rng.uniform(.18,.26),n,rng,wood,leaf,lambda p:gate(p,xy),True)
    for k in range(10):
        a=k*2.399
        p=path[-1].lerp(path[-2],.015*k)
        tree_twig(p,unit(a,1.1),.17+n*.009,n,rng,wood,leaf,lambda p:gate(p,xy),True)

def original_oval_mask():
    """Use a copied GN group and a pre-instance mask. No original vertices are deleted."""
    plans=[]
    for name,want in zip(STOCK,COUNTS):
        ob=bpy.data.objects[name]
        w=[ob.matrix_world@v.co for v in ob.data.vertices]
        indices=[i for i,p in enumerate(w) if all(lo<=v<=hi for v,(lo,hi) in zip(p,MASK))]
        m=ob.modifiers.get("可编辑叶簇实例")
        assert m and m.type=="NODES" and len(indices)==want,(name,len(indices))
        g=m.node_group
        assert all(s in g.nodes for s in ("Group Input","Instance on Points","Ico Sphere"))
        assert not g.name.startswith(MASK_PREFIX)
        plans.append((ob,m,g,indices))
    for ob,m,g,indices in plans:
        g.use_fake_user=True  # keep the reversible original after a save/reopen
        masked=g.copy()
        masked.use_fake_user=False
        masked.name=MASK_PREFIX+" | "+ob.name
        m.node_group=masked
        ob["冬旭北草岛 · 隐去旧椭圆中心"]=len(indices)
        # Membership by native point index so every out-of-site instance keeps
        # its exact transform/attributes from a534. Preserve the source name for reversal.
        ob["冬旭北草岛 · 原节点组"]=g.name
        n=masked.nodes; L=masked.links
        node=n.new("GeometryNodeDeleteGeometry"); node.domain="POINT"
        node.label="只移除此草岛的旧椭圆冠点"
        idx=n.new("GeometryNodeInputIndex")
        for i,j in enumerate(indices):
            compare=n.new("FunctionNodeCompare"); compare.data_type="INT"; compare.operation="EQUAL"
            a,b=[s for s in compare.inputs if s.enabled and s.type=="INT" and s.name in ("A","B")]
            L.new(idx.outputs["Index"],a); b.default_value=j
            if i:
                join=n.new("FunctionNodeBooleanMath"); join.operation="OR"
                L.new(sel,join.inputs[0]); L.new(compare.outputs[0],join.inputs[1])
                sel=join.outputs[0]
            else:
                sel=compare.outputs[0]
        L.new(n["Group Input"].outputs["Geometry"],node.inputs["Geometry"])
        L.new(sel,node.inputs["Selection"])
        L.new(node.outputs["Geometry"],n["Instance on Points"].inputs["Points"])

def apply_dongxu_understory(scene,parent):
    assert bpy.data.collections.get(COL) is None,"winter lawn patch already applied"
    lawn=bpy.data.objects["校门内绿岛 · 3"]
    local=lawn.matrix_world.inverted()
    ground=[]
    for label,(x,y),_,_,_,_,_ in PLANTS:
        hit,p,_,_=lawn.ray_cast(local @ Vector((x,y,.52)),local.to_3x3() @ Vector((0,0,-1)),distance=1)
        assert hit,(label,x,y)
        world_z=(lawn.matrix_world @ p).z
        assert .15<world_z<.18,(label,world_z)
        ground.append((x,y,world_z))
    original_oval_mask()
    col=bpy.data.collections.new(COL); parent.children.link(col)
    col["照片依据"]=SITE
    col["范围"]="雕像北侧灯西面一小段旧草岛。冠型与颜色按可分辨轮廓，位置尺寸为相对现有灯与像座估测。"
    col["替换的原椭圆冠实例"]=sum(COUNTS)
    bark=[make_mat("粗皮主枝","665043",wood=True),make_mat("冠内细枝","59473b",wood=True)]
    for (name,xy,h,rx,ry,seed,kind),p in zip(PLANTS,ground):
        r=bpy.data.objects.new("冬旭北草岛 · "+name,None)
        col.objects.link(r); r.location=p
        r.empty_display_type="PLAIN_AXES"; r.empty_display_size=.3
        r["参考轮廓"]=kind
        r["资料"]=SITE
        colors=[make_mat(name+"叶阶 "+str(i),c) for i,c in enumerate(PALETTE[kind])]
        wood=Geometry(); leaf=Geometry(); rng=random.Random(seed)
        if kind=="evergreen": evergreen(wood,leaf,h,rx,ry,xy,len(colors),rng)
        else: broadleaf(wood,leaf,h,rx,ry,xy,len(colors),kind,rng)
        woody=wood.create(bark,r.name+" · 木质主细枝",col,r,True)
        blades=leaf.create(colors,r.name+" · 实体折叶",col,r)
        blades["折叶面数"]=len(blades.data.polygons)
        woody["木枝面数"]=len(woody.data.polygons)
    return col
