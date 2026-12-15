"""Fit visible crown forms on the existing 14 anchors in w648166076.

The source masks are point attributes on the seven existing point clouds.
No other garden's point, transform, object or material is replaced.  Dimensions
are a planted-landscape interpretation, not a measured inventory.
"""
from __future__ import annotations
import math, random, hashlib, struct
import bpy
from mathutils import Vector
from build_east_gate import Batches, noise_mat
from refine_east_tree_crowns import _instances

GROUP="斜路 · 教5楼北园 · 原位树冠"
LIB="斜路园木 · 可编辑枝叶母版"
FLOOR="中国地质大学花园 · 原边界草皮"
MASK="cugb_garden_keep"
OLD=("不规则分层阔叶","亮色树冠顶部")
REF="https://www.cugb.edu.cn/pano/qjxy/b/"
# 021/f and 024/f: a sequence of tapered leaders facing the diagonal;
# 023/b: lower, flatter evergreen boughs. The other trees stay descriptive.
PLAN={131:("阔",4.84,1.88),132:("展",4.91,2.29),133:("锥",8.65,1.52),
      134:("阔",5.54,2.05),135:("展",5.83,2.37),136:("阔",5.28,2.15),
      137:("锥",9.35,1.73),138:("锥",8.18,1.48)}
LOOKS=(("diagonal-grove",(430.26,73.41,2.04),(407.8,82.95,3.9),30),
       ("diagonal-grove-near",(420.4,82.22,1.78),(409.5,85.1,4.35),28))
WHITE="树干白化与旧道路漆"
PALETTES={
 "阔":(("263f21","577535"),("34522c","789840"),("475f25","85a844"),("5c7537","9fb451")),
 "展":(("193921","47632a"),("314d26","638845"),("324420","65824a"),("526529","88a148")),
 "锥":(("172f22","41563b"),("2f4432","627547"),("415537","6e824f"),("495f34","809253"))}
UP=Vector((0,0,1))

def _mid(ps):
    return sum(ps,Vector())/len(ps)

def _in_grove(v):
    return 390<v.x<424 and 60<v.y<104

def pclouds(scene):
    return [o for o in scene.objects if o.name.startswith(OLD)]

def old_signature(scene):
    h=hashlib.sha256()
    for obj in sorted(pclouds(scene),key=lambda o:o.name):
        for v,s in zip(obj.data.vertices,obj.data.attributes['cugb_leaf_scale'].data):
            h.update(struct.pack('<6f',*v.co,*s.vector))
    for name in ("自然分枝树干","多方向的主枝",FLOOR,*[f"树干 {i}" for i in PLAN]):
        obj=scene.objects[name]
        for v in obj.data.vertices:h.update(struct.pack('<3f',*(obj.matrix_world@v.co)))
    return h.hexdigest()

def existing(scene):
    """Find existing eight basic and six more complex trees by geometry + locality."""
    original=[]
    for i in PLAN:
        stem=scene.objects[f"树干 {i}"];cap=scene.objects[f"树冠 {i}"]
        assert len(cap.data.vertices)==42 and cap['source']=="概念绿化"
        a=stem.matrix_world@Vector((0,0,-1));b=stem.matrix_world@UP
        assert (a.xy-cap.matrix_world.translation.xy).length<.0001 and _in_grove(a)
        original.append((i,a,b,cap))
    more=[]
    stems=scene.objects["自然分枝树干"];branches=scene.objects["多方向的主枝"]
    a=[stems.matrix_world@v.co for v in stems.data.vertices]
    b=[branches.matrix_world@v.co for v in branches.data.vertices]
    assert len(a)*6==len(b)
    for i in range(0,len(a),16):
        r=_mid(a[i:i+8])
        if not _in_grove(r):continue
        links=[(_mid(b[j:j+6]),_mid(b[j+6:j+12])) for j in range(i*6,i*6+96,12)]
        assert all((p.xy-r.xy).length<.02 for p,_ in links)
        more.append((r,_mid(a[i+8:i+16]),links,(a[i]-r).length))
    assert len(more)==6
    return original,more

def _prototype(label,form,shade,lib,mats):
    """A small stem with attached folded leaves; no spherical plant primitive."""
    r=random.Random(8341+shade*293+ord(form))
    vs=[];fs=[];mat=[]
    def patch(v,f,m):
        n=len(vs);vs.extend(v);fs.extend(tuple(n+j for j in face) for face in f);mat.extend([m]*len(f))
    # Slender stem; local X points out along the visible branch.
    reach={"阔":.42,"展":.46,"锥":.43}[form]
    lift=r.uniform(.04,.12)
    tip=Vector((reach,0,lift));forward=tip.normalized()
    side=Vector((0,1,0));normal=forward.cross(side)
    stem=[p+(side*math.cos(k*math.tau/4)+normal*math.sin(k*math.tau/4))*radius
          for p,radius in ((Vector(),.0063),(tip,.0019)) for k in range(4)]
    patch(stem,[(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)],4)
    # Lateral sprays have touching petioles, an asymmetric fold and a pointed end.
    count={"阔":19,"展":33,"锥":28}[form]
    for j in range(count):
        t=(j+.8)/count; o=tip*t
        angle=j*2.39996+r.uniform(-.24,.24)
        radial=side*math.cos(angle)+normal*math.sin(angle)
        if form=="阔":
            radial.z*=.62;radial.normalize()
            length=r.uniform(.16,.27);w=length*r.uniform(.21,.35)
            axis=(forward*(.18+t*.52)+radial+UP*r.uniform(-.24,.37)).normalized()
        else:
            length=r.uniform(.15,.29)*(1.04-.29*t)
            w=length*(.112 if form=="锥" else .069)
            axis=(forward*(.47+1.12*t)+radial+UP*r.uniform(-.10,.23)).normalized()
        transverse=axis.cross(UP)
        if transverse.length<.01:transverse=axis.cross(side)
        transverse.normalize()
        transverse=(transverse+axis.cross(transverse)*r.uniform(-.9,.9)).normalized()
        ridge=axis.cross(transverse)
        end=o+axis*length+ridge*r.uniform(-.028,.014)
        p=o+axis*length*.49
        q=p+ridge*w*.39
        v=[o,p-transverse*w,end,p+transverse*w,q]
        patch(v,[(j,(j+1)%4,4) for j in range(4)],r.choices(range(4),weights=(3,5,5,2))[0])
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(vs,[],fs);mesh.update()
    for m in mats:mesh.materials.append(m)
    for p,i in zip(mesh.polygons,mat):p.material_index=i
    ob=bpy.data.objects.new(label,mesh);lib.objects.link(ob)
    return ob

def _retire(scene,live):
    """Preserve the original per-point data, disable 6x98 blobs only at this site."""
    active=removed=0
    for ob in pclouds(scene):
        ng=ob.modifiers[0].node_group
        assert ng.users==1 and ob.data.users==1 and MASK not in ob.data.attributes
        inst,=[n for n in ng.nodes if n.bl_idname=="GeometryNodeInstanceOnPoints"]
        assert not inst.inputs["Selection"].is_linked
        flags=[not _in_grove(ob.matrix_world@v.co) for v in ob.data.vertices]
        selected=ob.data.attributes.new(MASK,"BOOLEAN","POINT")
        selected.data.foreach_set("value",flags)
        field=ng.nodes.new("GeometryNodeInputNamedAttribute");field.data_type="BOOLEAN"
        field.inputs["Name"].default_value=MASK;field.label="保留斜路园外所有原始点"
        ng.links.new(field.outputs["Attribute"],inst.inputs["Selection"])
        active+=sum(flags);removed+=len(flags)-sum(flags)
    assert removed==588
    live["仅停用本园旧叶球"]=removed;live["其他园保留原实例"]=active

def apply_diagonal_grove(scene,parent=None,data=None):
    if GROUP in bpy.data.collections:raise ValueError("斜路树冠已完成")
    view=scene.view_layers[0];view.update()
    orig,more=existing(scene)
    c=bpy.data.collections.new(GROUP);(parent or scene.collection).children.link(c)
    lib=bpy.data.collections.new(LIB);lib.use_fake_user=True
    c["全景"]=REF+" 021/6664897 f、023/6664895 b、024/6664894 f"
    c["校方报道"]="https://www.cugb.edu.cn/xynews/43760.jhtml"
    c["实证边界"]="照片确认斜路一侧有刷白下干、锥形常绿冠、园内平展针叶冠。14株全部沿用模型树位；株数、位置和冠高不作测绘或树种鉴定。"
    c["原锚点和原叶点校验"]=old_signature(scene)
    _retire(scene,c)
    bark=bpy.data.materials["浅沟棕灰树皮"];white=bpy.data.materials[WHITE]
    bases={}
    for form,palette in PALETTES.items():
        mats=[noise_mat(f"斜路{form} · 叶色{i}",a,b,.81,4.7,80,.0007) for i,(a,b) in enumerate(palette)]
        for m in mats:
            nd=m.node_tree.nodes;links=m.node_tree.links
            p=nd["Principled BSDF"];p.inputs['Specular IOR Level'].default_value=.18
            t=nd.new("ShaderNodeBsdfTranslucent");mix=nd.new("ShaderNodeMixShader")
            links.new(p.inputs['Base Color'].links[0].from_socket,t.inputs[0])
            mix.inputs[0].default_value=.17;links.new(p.outputs[0],mix.inputs[1]);links.new(t.outputs[0],mix.inputs[2])
            links.new(mix.outputs[0],nd['Material Output'].inputs['Surface'])
        bases[form]=[_prototype(f"斜路{form} · 连枝折叶 {j+1}",form,j,lib,mats+[bark]) for j in range(2)]
    def build(number,form,root,heading,length,spread,links=None,collar=None):
        tag=f"斜路园木 {number:03d} · {form}"
        g=Batches(c)
        r=random.Random(6664894+number*371)
        packs=[[],[]]
        def twig(a,b,w0,w1,n=6):
            g.tube(tag+"枝",bark,a,b,w0,w1,n)
        def spray(a,d,size):
            # Map local +X onto the live twig and jitter roll for varied frond curvature.
            d=d.normalized()
            rot=(r.uniform(-1.72,1.72),-math.asin(max(-1,min(1,d.z))),math.atan2(d.y,d.x))
            s=size*r.uniform(.78,1.17)
            packs[r.randrange(2)].append((a,(s,s*r.uniform(.81,1.27),s*r.uniform(.86,1.13)),rot))
        def offshoot(a,b,radius,secondary):
            d=(b-a).normalized();lat=Vector((-d.y,d.x,0)).normalized()
            for j in range(secondary):
                t=.18+.81*((j+r.uniform(.1,.9))/secondary)
                p=a.lerp(b,t); side=1 if j%2 else -1
                q=(d*.56+lat*side*r.uniform(.49,1.18)+UP*r.uniform(.13,.77)).normalized()
                p2=p+q*radius*r.uniform(.53,1.11)
                twig(p,p2,.016,.005,5)
                for k in range(6):
                    start=p.lerp(p2,(k+.12)/5.4)
                    aim=q+UP*r.uniform(-.62,.81)+lat*r.uniform(-1.2,1.2)+d*r.uniform(-.32,.65)
                    spray(start,aim,r.uniform(.79,1.29))
            for k in range(3):spray(b,d+lat*r.uniform(-.74,.74)+UP*r.uniform(-.18,.44),1.)
        if links:
            # The previous shafts start at z=.16 above turf z=.024. Extend (not move)
            # the low collar into the turf and keep their main branches in place.
            a=root.copy();a.z=.009;b=root.lerp(heading,.014)
            g.tube(tag+"根颈",bark,a,b,collar*1.25,collar*.997,11)
            for a,b in links:
                offshoot(a,b,.76,7)
            p=heading.copy()
            q=p+(heading-root).normalized()*length*.19
            twig(p,q,.083,.011,8)
            for k in range(7):
                u=k*2.39996;v=p.lerp(q,(k+.14)/7)
                tip=v+Vector((math.cos(u)*.72,math.sin(u)*.72,r.uniform(.26,.57)))
                twig(v,tip,.029,.006);offshoot(v,tip,.50,3)
        else:
            # Preserve and sleeve the old seven-sided trunk below the live crown.
            white_h=r.uniform(.84,1.13)
            a=root.copy();a.z=.008;b=a+UP*white_h
            g.tube(tag+"刷白",white,a,b,.191,.169,13)
            tip=heading-UP*.035
            g.tube(tag+"枝",bark,b,tip,.170,.163,12)
            # The last small overlap avoids a crack at the pre-existing stem cap.
            top=Vector((root.x+r.uniform(-.21,.2),root.y+r.uniform(-.19,.19),length-.31))
            mid=tip.lerp(top,.54)+Vector((.10,-.09,0))
            twig(tip,mid,.158,.083,11);twig(mid,top,.083,.009,9)
            crowns=29 if form=="锥" else 21
            for j in range(crowns):
                raw=(j+r.uniform(.06,.94))/crowns
                t=(.16+.83*raw) if form=="锥" else .02+.96*raw
                a=tip.lerp(mid,t/.54) if t<.54 else mid.lerp(top,(t-.54)/.46)
                angle=j*2.39996+r.uniform(-.18,.17)+number
                axis=Vector((math.cos(angle),math.sin(angle),0))
                across=Vector((-axis.y,axis.x,0))
                if form=="锥":
                    amp=(.80+.14*math.sin(t*math.pi))*(1.-.88*raw**1.96)
                    rise=r.uniform(.29,.55)*(1.-.64*t)
                elif form=="展":
                    amp=.53+.38*math.sin(t**.74*math.pi);rise=r.uniform(.13,.34)
                else:
                    amp=.40+.55*math.sin(t**.87*math.pi);rise=r.uniform(.25,.70)
                b=a+axis*spread*amp*r.uniform(.76,1.01)+UP*rise+across*r.uniform(-.16,.12)
                m=a.lerp(b,.46)-UP*.13
                twig(a,m,.047*(1-.65*t),.019);twig(m,b,.019,.004)
                offshoot(m,b,.49 if form=="锥" else .58,4)
            spray(top,UP+Vector((.05,.02,0)),1.1)
        for i,(base,points) in enumerate(zip(bases[form],packs)):
            ob=_instances(tag+" · 连枝叶簇 "+str(i+1),points,base,c)
            ob['原位树号']=number;ob['冠型']=form
        g.flush()
        return sum(map(len,packs))
    counts=[]
    for i,a,b,cap in orig:
        form,h,width=PLAN[i]
        counts.append(build(i,form,a,b,h,width))
        cap.hide_render=True;cap.hide_set(True,view_layer=view)
    for i,(a,b,links,dia) in enumerate(more):
        counts.append(build(i+201,'阔',a,b,(b.z/.78),None,links,dia))
    c["每株枝簇"]=counts
    view.update()
    return c
