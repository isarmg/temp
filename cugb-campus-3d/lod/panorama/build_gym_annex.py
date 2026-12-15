"""Build sixteen editable interior studies from the CUGB gymnasium public VR tour.

Run inside Blender 4.3+ (see gym_annex.json and GYM_ANNEX.md).
The scene is generated from geometry only; no photographs or network calls.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
CATALOG = json.loads((HERE / "gym_annex.json").read_text(encoding="utf-8"))
PI = math.pi
MATS = {}
FONT = None
# Hex values are display sRGB, converted to scene-linear at material creation.
PALETTE = {
    "chalk": ("efefeb", .61), "ivory": ("e0ded0", .54),
    "ash": ("bfc5c6", .43), "grout": ("9b9d98", .7),
    "slate": ("596470", .46), "black": ("23282d", .39),
    "ink": ("0e1319", .5), "steel": ("b6c3cb", .23, .78),
    "chrome": ("e3e8e9", .15, .92), "brass": ("c9b26e", .31, .59),
    "mirror": ("f1f5f4", .037, 1), "glass": ("6796ad", .17, .39),
    "day": ("d2ecf8", .28, 0, 1.15), "lamp": ("fafcfb", .21, 0, 4.5),
    "red": ("c82d34", .41), "orange": ("ed7b27", .47), "pink": ("d8909d", .61),
    "gold": ("ecd04a", .46), "blue": ("125b9d", .49), "azure": ("087bc2", .59),
    "navy": ("20395e", .62), "aqua": ("23a8ab", .54), "teal": ("196f79", .48),
    "leaf": ("3e7841", .72), "jade": ("71a355", .68), "cream": ("eee0bf", .44),
    "oak": ("bc854c", .38), "maple": ("d6a568", .4), "beech": ("ebc688", .34),
    "walnut": ("81452b", .38), "darkwood": ("543028", .33),
    "rubber": ("40464b", .77), "turf": ("328161", .67), "grey": ("868d95", .62),
    "violet": ("725798", .6), "cobalt": ("0d56bf", .54), "lime": ("acd249", .57),
    "bronze": ("433e35", .34, .65), "verdigris": ("42655c", .41, .54),
    "honey": ("fff6c2", .31, 0, 4.), "granite": ("cfcec6", .36), "inlay": ("95999e", .39),
    "linen": ("c5b79c", .68), "wine": ("822930", .65), "ceramic": ("e7e9e5", .27),
}
WOOD = {"oak","maple","beech","darkwood","walnut"}


def linear(code):
    def chan(c):
        c = int(c, 16)/255
        return c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
    return (*[chan(code[i:i+2]) for i in (0,2,4)], 1.)


def material(key):
    if key in MATS:
        return MATS[key]
    code, rough, *extra = PALETTE[key]
    rgba = linear(code)
    m = bpy.data.materials.new("TYG · " + key)
    MATS[key] = m
    m.use_nodes = True
    m.diffuse_color = rgba
    nt = m.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = rgba
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = extra[0] if extra else 0
    if len(extra) > 1:
        bs.inputs["Emission Color"].default_value = rgba
        bs.inputs["Emission Strength"].default_value = extra[1]
    if len(extra) <= 1 and key != "mirror":
        # Conservative bounce-light floor in the enclosed volumes.
        bs.inputs["Emission Color"].default_value = rgba
        bs.inputs["Emission Strength"].default_value = .105
    if hasattr(m, "cycles"):
        m.cycles.emission_sampling = "NONE"
    if key in WOOD | {"granite","inlay","rubber","linen","wine"}:
        pos = nt.nodes.new("ShaderNodeTexCoord")
        scale = nt.nodes.new("ShaderNodeVectorMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = (1.25,26,9) if key in WOOD else (92,92,92)
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.0
        noise.inputs["Detail"].default_value = 3.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        for e, v, k in zip(ramp.color_ramp.elements,(.19,.82),(.70,1.18)):
            e.position = v
            e.color = (*[min(1.,c*k) for c in rgba[:3]],1)
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .26
        bump.inputs["Distance"].default_value = .0018
        links = nt.links
        links.new(pos.outputs["Object"], scale.inputs[0])
        links.new(scale.outputs[0], noise.inputs[0])
        links.new(noise.outputs["Fac"], ramp.inputs[0])
        links.new(ramp.outputs[0],bs.inputs["Base Color"])
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs[0], bs.inputs["Normal"])
        for i,n in enumerate([pos,scale,noise,ramp]):
            n.location = (-1030+235*i,360)
        bump.location = (-280,-40)
    return m


def centres(count, span, centre=0.):
    return [centre+((i+.5)/count-.5)*span for i in range(count)]


class Assembly:
    """Combine modelling primitives by logical item, not an entire room or material."""
    def __init__(self):
        self.verts, self.faces, self.slots, self.indices = [], [], [], []

    def add(self, mat, vs, fs):
        start = len(self.verts)
        self.verts.extend(vs)
        if mat not in self.slots:
            self.slots.append(mat)
        mi = self.slots.index(mat)
        for f in fs:
            self.faces.append(tuple(start+i for i in f))
            self.indices.append(mi)

    def box(self, mat, x,y,z, w,d,h, angle=0., tilt=0.):
        assert min(w,d,h) > 0, (mat,w,d,h)
        rot = Matrix.Rotation(angle,3,'Z') @ Matrix.Rotation(tilt,3,'X')
        pt = Vector((x,y,z))
        vs = [tuple(pt + rot @ Vector((i*w/2,j*d/2,k*h/2)))
              for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.add(mat,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

    def rod(self, mat, a, b, r, r2=None, n=12):
        a,b = Vector(a),Vector(b)
        v = b-a
        assert v.length > .0001
        rot = v.to_track_quat('Z','Y').to_matrix()
        ring = [rot @ Vector((math.cos(i*math.tau/n), math.sin(i*math.tau/n), 0)) for i in range(n)]
        vs = [tuple(p+u*rad) for p,rad in ((a,r),(b,r2 if r2 is not None else r)) for u in ring]
        self.add(mat,vs,[tuple(reversed(range(n))),tuple(range(n,2*n))] +
                 [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])

    def oval(self, mat, x,y,z, w,d,h, n=16, layers=9):
        vs = [(x,y,z+h/2)]
        for k in range(1,layers):
            a=PI*k/layers
            for i in range(n):
                t = math.tau*i/n
                vs.append((x+w/2*math.sin(a)*math.cos(t), y+d/2*math.sin(a)*math.sin(t), z+h/2*math.cos(a)))
        end=len(vs)
        vs.append((x,y,z-h/2))
        fs=[]
        for i in range(n):
            j = (i+1)%n
            fs += [(0,1+i,1+j),(end,end-n+j,end-n+i)]
            for k in range(layers-2):
                b = 1+k*n
                fs.append((b+i,b+n+i,b+n+j,b+j))
        self.add(mat,vs,fs)

    def ribbon(self, mat, lo, hi):
        assert len(lo)==len(hi)
        n=len(lo)
        self.add(mat,lo+hi,[(i,i+1,i+1+n,i+n) for i in range(n-1)])


class Room:
    def __init__(self, info):
        self.info = info
        self.name = info["name"]
        self.id = info["id"]
        self.rng = random.Random(self.id)
        self.L, self.W, self.H = info["size_m"]
        self.X, self.Y = self.L/2, self.W/2
        self.scene = bpy.data.scenes.new(self.name)
        bpy.context.window.scene = self.scene
        self.scene.unit_settings.system = "METRIC"
        self.root = bpy.data.collections.new(self.name+" · 可编辑室内")
        self.scene.collection.children.link(self.root)
        self.root["官方全景"] = CATALOG["sources"]["tour"]
        self.root["全景场景 ID"] = self.id
        self.root["全景素材 ID"] = info["pano_id"]
        self.root["楼层"] = info["floor"]
        self.root["视角性质"] = "大厅局部视角 / 不计作独立建筑或新房间" if "大厅" in self.name else "功能空间 / 非测绘平面"
        self.root["全景观察"] = info["observed"]
        self.root["精度说明"] = CATALOG["accuracy"]
        self.root["室内估设尺寸 m"] = info["size_m"]
        self.root["非测绘设定"] = info["estimated"]
        self.root["校方资料"] = " · ".join(CATALOG["sources"][s] for s in info["sources"])
        self.scene["官方场景 ID"] = self.id
        self.groups = {}
        self.cache = {}

    def group(self, label):
        if label not in self.groups:
            c=bpy.data.collections.new(self.name+" / "+label)
            self.root.children.link(c)
            self.groups[label]=c
        return self.groups[label]

    def put(self, label, parts, group="陈设", pos=(0,0,0), angle=0., bevel=.005, linked=None):
        if linked and linked in self.cache:
            me=self.cache[linked]
        else:
            assert parts and parts.verts, label
            me=bpy.data.meshes.new(self.name+"·"+label)
            me.from_pydata(parts.verts,[],parts.faces)
            for mat in parts.slots:
                me.materials.append(material(mat))
            me.polygons.foreach_set("material_index",parts.indices)
            me.update()
            if linked:
                self.cache[linked]=me
        ob=bpy.data.objects.new(label,me)
        ob.location=pos
        ob.rotation_euler.z=angle
        self.group(group).objects.link(ob)
        if bevel:
            mod=ob.modifiers.new("可调倒角","BEVEL")
            mod.width=bevel
            mod.segments=2
            mod.limit_method="ANGLE"
            mod.angle_limit=math.radians(34)
            mod.harden_normals=True
        return ob

    def sign(self, label, latin, pos, height, colour="chalk", angle=0., width=None):
        d=bpy.data.curves.new(label,"FONT")
        d.body=label if FONT else latin
        if FONT:
            d.font=FONT
        d.align_x="CENTER"
        d.align_y="CENTER"
        d.size=height
        d.extrude=.002
        d.resolution_u=3
        ob=bpy.data.objects.new("标识 · "+label,d)
        self.group("标识").objects.link(ob)
        ob.location=pos
        ob.rotation_euler=(PI/2,0,angle)
        d.materials.append(material(colour))
        bpy.context.view_layer.update()
        if width and ob.dimensions.x>width:
            ob.scale *= width/ob.dimensions.x
        bpy.context.view_layer.update()
        # Convert type to outlines so a recipient does not need a font or external files.
        dg=bpy.context.evaluated_depsgraph_get()
        mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        resolved=bpy.data.objects.new("标识 / "+label,mesh)
        resolved["文字"]=label
        resolved.matrix_world=ob.matrix_world
        self.group("标识").objects.link(resolved)
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(d)

    def area(self, pos, size, power, tint=(.916,.964,1.), target=None):
        d=bpy.data.lights.new("室内柔光","AREA")
        d.energy=power
        d.size=size
        d.color=tint
        ob=bpy.data.objects.new("室内柔光",d)
        self.group("光照与视点").objects.link(ob)
        ob.location=pos
        if target:
            ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat("-Z","Y").to_euler()

    def configure(self,args):
        s=self.scene
        d=bpy.data.cameras.new(self.name+" · 定点观察")
        eye,focus,lens=self.info["view"]
        d.lens=lens
        d.clip_start=.025
        ob=bpy.data.objects.new(d.name,d)
        self.group("光照与视点").objects.link(ob)
        ob.location=eye
        ob.rotation_euler=(Vector(focus)-Vector(eye)).to_track_quat("-Z","Y").to_euler()
        s.camera=ob
        s.world=bpy.data.worlds.new(self.name+" · 环境")
        s.world.color=(.12,.14,.17)
        s.render.engine="CYCLES"
        s.cycles.samples=args.samples
        s.cycles.use_denoising=bool(getattr(bpy.app.build_options,"openimagedenoise",False))
        s.cycles.max_bounces=4
        s.cycles.diffuse_bounces=2
        s.cycles.glossy_bounces=3
        s.cycles.sample_clamp_indirect=6.
        s.render.resolution_x=args.width
        s.render.resolution_y=round(args.width*2/3)
        s.render.resolution_percentage=100
        s.render.threads_mode="FIXED"
        s.render.threads=args.threads
        s.render.image_settings.file_format="JPEG"
        s.render.image_settings.quality=93
        s.view_settings.view_transform="AgX"
        s.view_settings.look="AgX - Medium High Contrast"
        s.view_settings.exposure=self.info.get("exposure",-.12)

def finish_shell(r,floor="granite",wall="ceramic",ceiling="panel",skirt="ash"):
    X,Y,H,L,W=r.X,r.Y,r.H,r.L,r.W
    a=Assembly()
    a.box("grout",0,0,-.097,L+.3,W+.3,.16)
    if floor in {"granite","ceramic","wet","stone"}:
        pitch={"granite":.8,"ceramic":.6,"wet":.32,"stone":1.25}[floor]
        nx,ny=round(L/pitch),round(W/pitch)
        dx,dy=L/nx,W/ny
        for i,x in enumerate(centres(nx,L)):
            for j,y in enumerate(centres(ny,W)):
                if floor=="stone":
                    m="inlay" if i%4==2 and j%4==2 else "granite"
                    a.box(m,x,y,-.009,dx-.003,dy-.003,.018)
                elif floor=="granite":
                    a.box("granite",x,y,-.009,dx-.003,dy-.003,.018)
                    if i%2==0:
                        a.box("inlay",x+(.068 if j%2 else -.068),y,-.003,.136,dy-.003,.008)
                else:
                    a.box("ash" if floor=="wet" else "ceramic",x,y,-.009,dx-.004,dy-.004,.018)
    elif floor=="wood":
        ny=round(W/.116)
        for i,y in enumerate(centres(ny,W)):
            x=-X
            while x<X-.0001:
                dx=min(r.rng.uniform(1.45,2.85) if x>-X else r.rng.uniform(.26,1.90),X-x)
                if dx>.004:
                    a.box(r.rng.choice(("maple","maple","maple","beech")),x+dx/2,y,-.009,
                          dx-.0018,W/ny-.002,.018)
                x+=dx
    else:
        a.box(floor,0,0,-.009,L,W,.018)
    r.put("地面 / "+floor,a,"建筑表面",bevel=0)
    for s in (-1,1):
        for axis,span,offset,angle in (("Y",L,(0,s*Y,0),0),("X",W,(s*X,0,0),-PI/2)):
            a=Assembly()
            a.box(wall,0,s*.082,H/2,span+.002,.164,H)
            a.box(skirt,0,-s*.009,.062,span,.02,.124)
            if wall in ("ceramic","granite"):
                nx,ny=round(span/.8),round(H/.55)
                for j in range(1,nx):
                    a.box("ash",-span/2+j*span/nx,0,H/2,.003,.004,H)
                for k in range(1,ny):
                    a.box("ash",0,0,k*H/ny,span,.004,.003)
            r.put("墙 "+axis+str(s),a,"建筑表面",offset,angle,bevel=0)
    a=Assembly()
    dark=ceiling=="open"
    a.box("black" if dark else "chalk",0,0,H+.08,L+.30,W+.30,.16)
    if ceiling in {"panel","metal"}:
        pitch=.6 if ceiling=="panel" else .9
        for j in range(1,round(L/pitch)):
            a.box("ash",-X+j*L/round(L/pitch),0,H-.005,.014,W,.012)
        for j in range(1,round(W/pitch)):
            a.box("ash",0,-Y+j*W/round(W/pitch),H-.005,L,.014,.012)
    if ceiling=="metal":
        for s in (-1,1):
            a.box("chalk",0,s*(Y-.49),H-.075,L,.98,.15)
            a.box("chalk",s*(X-.45),0,H-.075,.90,W-1.96,.15)
            for x in centres(max(3,round(L/1.45)),L-1.5):
                a.rod("lamp",(x,s*(Y-.49),H-.158),(x,s*(Y-.49),H-.148),.077,n=18)
    if dark:
        for x in centres(round(L/4),L):
            a.box("black",x,0,H-.18,.29,W,.36)
            for y in centres(4,W):
                a.box("slate",x,y,H-.18,.31,.065,.38)
        for y in (-Y*.70,.2,Y*.70):
            a.rod("black",(-X,y,H-.36),(X,y,H-.36),.13)
            for x in centres(round(L/1.8),L):
                a.rod("slate",(x-.024,y,H-.36),(x+.024,y,H-.36),.144)
    r.put("吊顶 / "+ceiling,a,"建筑表面",bevel=0)
    b=Assembly()
    nx,ny=max(2,round(L/3.3)),max(2,round(W/3.15))
    length=L-.6 if ceiling!="metal" else L-1.9
    for ix,x in enumerate(centres(nx,length)):
        for iy,y in enumerate(centres(ny,W-1.4)):
            z=H-(.64 if dark else .06)
            if dark:
                b.rod("slate",(x,y,H-.01),(x,y,z+.15),.012)
                b.rod("black",(x,y,z),(x,y,z+.18),.23,.066,n=24)
                b.rod("lamp",(x,y,z-.005),(x,y,z),.211,n=24)
            elif ceiling=="plaster":
                b.rod("steel",(x,y,z+.018),(x,y,z+.06),.12,n=20)
                b.rod("lamp",(x,y,z+.008),(x,y,z+.023),.099,n=20)
            else:
                b.box("steel",x,y,z+.031,1.22,.30,.058)
                for off in (-.08,0,.08):
                    b.box("lamp",x,y+off,z,.999,.045,.03)
                if ceiling=="metal":
                    b.box("black",x,y-.48,z+.031,1.20,.19,.05)
                    for f in (-.05,0,.05):
                        b.box("slate",x,y-.48+f,z+.004,1.2,.013,.014)
            r.area((x,y,z-.046),min(2.35,L/nx*.84,W/ny*.83),
                    (16 if dark else 10.5)*L*W/(nx*ny))
    r.put("顶灯 / 格栅与灯管",b,"装饰与设备",bevel=0)
    a=Assembly()
    for x in centres(max(1,round(L/7)),L,0):
        y=W*.016
        z=H-(.38 if dark else .081)
        a.box("ivory",x,y,z,.82,.82,.10)
        a.box("ash",x,y,z-.055,.53,.53,.02)
        for s in (-1,1):
            a.box("black",x+.336*s,y,z-.056,.056,.68,.016)
            a.box("black",x,y+.336*s,z-.056,.62,.056,.016)
        for d in centres(16,.50):
            a.box("ivory",x+d,y,z-.071,.019,.51,.012)
    r.put("四面送风天井机",a,"装饰与设备",bevel=.002)


def door(r,x,y,angle=0.,style="single",w=None):
    a=Assembly()
    count=1 if style=="single" else 2
    w=w or 1.01*count
    high=2.14 if style=="single" else 2.30
    a.box("black",0,-.014,high/2,w+.094,.028,high+.04)
    for sign in (-1,1):
        a.box("slate",sign*(w/2+.021),-.049,high/2,.055,.10,high+.06)
    a.box("slate",0,-.049,high+.027,w+.103,.10,.061)
    for i,xx in enumerate(centres(count,w)):
        sign=1 if i==0 else -1
        a.box("slate",xx,-.05,high/2,w/count-.011,.068,high-.009)
        if style=="glazed":
            a.box("glass",xx+.16*sign,-.087,high*.7,.204,.011,.72)
            a.box("ash",xx+.16*sign,-.094,high*.7,.178,.01,.69)
        if style=="frost":
            a.box("day",xx,-.086,high/2,w/count-.09,.01,high-.11)
            a.box("steel",xx,-.096,high*.43,w/count,.04,.081)
        u=xx+(w/count/2-.078)*sign
        a.rod("chrome",(u,-.084,.978),(u,-.156,.978),.034)
        a.rod("steel",(u,-.154,.978),(u-.14*sign,-.154,.978),.019)
        a.rod("chrome",(u,-.084,.91),(u,-.099,.91),.025)
    r.put("门扇及拉手 / "+style,a,"建筑表面",(x,y,0),angle,bevel=.004)


def glazing(r,x,y,width,angle=0.,sill=.83,high=2.79,entrance=False,shade=None):
    count=max(2,2*round(width/2))
    a=Assembly()
    a.box("day",0,-.013,(sill+high)/2,width,.022,high-sill)
    a.box("steel",0,-.064,sill+.018,width,.14,.046)
    a.box("steel",0,-.064,high-.018,width,.14,.045)
    for i in range(count+1):
        a.box("steel",-width/2+i*width/count,-.047,(sill+high)/2,.055,.088,high-sill)
    if entrance:
        a.box("steel",0,-.074,high-.352,width,.119,.069)
        a.box("azure",0,-.031,high-.17,width-.09,.014,.283)
        for i,xx in enumerate(centres(count,width)):
            u=xx+(.5*width/count-.136)*(1 if i%2==0 else -1)
            a.rod("chrome",(u,-.171,.73),(u,-.171,1.64),.023)
            for z in (.81,1.56):
                a.rod("chrome",(u,-.17,z),(u,-.044,z),.019)
            a.box("glass",xx,-.038,.469,width/count-.056,.016,.035)
        a.box("slate",0,-.10,.012,width,.18,.024)
    r.put("入口玻璃与通长把手" if entrance else "窗框与采光面",a,"建筑表面",(x,y,0),angle)
    if shade:
        a=Assembly()
        steps=max(60,round(width*42))
        lo,hi=[],[]
        for j in range(steps+1):
            xx=width*(j/steps-.5)
            wav=math.sin(math.tau*j/steps*round(width/.165))
            lo.append((xx,-.216-.055*wav,.066+.015*wav))
            hi.append((xx,-.191-.038*wav,high+.055))
        a.ribbon(shade,lo,hi)
        a.rod("steel",(-width/2,-.19,high+.095),(width/2,-.19,high+.095),.018)
        r.put("落地帘 / 褶皱为可编辑曲面",a,"装饰与设备",(x,y,0),angle,0)
    direction=Vector((-math.sin(angle),math.cos(angle),0))
    point=Vector((x,y,(sill+high)*.5))
    r.area(tuple(point-direction*.30),min(2.6,width),width*(18 if shade else 45),
           (.74,.88,1.),tuple(point-direction*4.))


def mirror(r,x,y,width,angle=0.,sill=.16,high=2.4):
    a=Assembly()
    n=max(2,round(width/1.32))
    a.box("steel",0,-.025,(sill+high)/2,width,.053,high-sill)
    for dx in centres(n,width-.05):
        a.box("mirror",dx,-.055,(sill+high)/2,(width-.05)/n-.006,.012,high-sill-.059)
    r.put("分缝银镜 / 真实反射",a,"装修",(x,y,0),angle,.002)


def plant(r,x,y,flowers=False,z=0.,scale=1.,porcelain=False):
    a=Assembly()
    pot="chalk" if porcelain else "ivory"
    a.rod(pot,(0,0,.025),(0,0,.351),.138,.194,n=24)
    a.rod(pot,(0,0,.32),(0,0,.378),.21,n=24)
    a.rod("darkwood",(0,0,.374),(0,0,.381),.178,n=24)
    if porcelain:
        for zz in (.055,.305,.357):
            rad=.214 if zz>.32 else .148+(zz-.04)*.16
            a.rod("blue",(0,0,zz),(0,0,zz+.02),rad,n=22)
        for k in range(12):
            t=k*PI/6
            a.oval("blue",.164*math.cos(t),.164*math.sin(t),.184,.06,.06,.146,8,5)
    for i in range(33):
        t=i*2.399
        c,s=math.cos(t),math.sin(t)
        out=r.rng.uniform(.19,.47)
        h=(.82-out)*r.rng.uniform(.78,1.17)
        p,q=[],[]
        for j in range(8):
            u=j/7
            rad=.043*(1-u)+out*u**1.42
            rise=.364+h*(math.sin(1.95*u))
            half=.002+.035*math.sin(PI*u)**.78
            p.append((c*rad-half*s,s*rad+half*c,rise))
            q.append((c*rad+half*s,s*rad-half*c,rise+.012))
        a.ribbon("leaf" if i%3 else "jade",p,q)
    if flowers:
        for i in range(8):
            t=i*PI*.75
            dx,dy=.109*math.cos(t),.109*math.sin(t)
            h=r.rng.uniform(.84,1.1)
            a.rod("leaf",(0,0,.36),(dx,dy,h),.006,n=6)
            for k in range(5):
                a.oval("red",dx+.025*math.cos(k*1.26),dy+.025*math.sin(k*1.26),h,.058,.056,.096,7,4)
    ob=r.put("青花盆红花" if porcelain else "绿植",a,"陈设",(x,y,z),bevel=0)
    ob.scale=(scale,)*3

def seat(r,x,y,a,kind):
    p=Assembly()
    if kind=="VIP":
        p.box("cream",0,.1,.31,.86,.68,.49)
        p.box("ivory",0,.32,.712,.88,.24,.68,0,-.12)
        p.box("cream",0,.275,.805,.825,.24,.50,0,-.12)
        p.box("cream",0,-.085,.464,.70,.57,.17)
        for s in (-1,1):
            p.box("darkwood",s*.401,.009,.105,.092,.77,.16)
            p.box("darkwood",s*.40,-.351,.34,.106,.083,.58)
            p.box("darkwood",s*.40,-.007,.63,.131,.757,.064)
            p.box("cream",s*.39,-.007,.586,.145,.66,.206)
            p.box("cream",s*.403,-.36,.44,.112,.102,.266)
    elif kind=="办公":
        p.rod("black",(0,0,.08),(0,0,.434),.053)
        for i in range(5):
            t=i*math.tau/5
            u,v=.285*math.cos(t),.285*math.sin(t)
            p.rod("black",(0,0,.125),(u,v,.067),.019)
            p.oval("ink",u,v,.044,.075,.075,.085,8,6)
        p.box("black",0,0,.481,.526,.497,.121)
        p.box("ink",0,.219,.834,.51,.133,.77,0,-.10)
        for k in range(4):
            p.box("black",0,.14+.016*k,.611+.159*k,.443,.088,.165,0,-.10)
        for s in (-1,1):
            p.rod("slate",(s*.22,.07,.46),(s*.301,.07,.693),.024)
            p.box("black",s*.296,-.03,.705,.081,.365,.065)
    elif kind=="折叠":
        p.box("orange",0,0,.452,.423,.39,.055)
        p.box("red",0,.203,.756,.424,.069,.185,0,-.11)
        for s in (-1,1):
            p.rod("chrome",(s*.204,-.191,.014),(s*.204,.226,.818),.014)
            p.rod("chrome",(s*.201,.19,.014),(s*.201,-.125,.422),.014)
        p.rod("steel",(-.21,.115,.104),(.21,.115,.104),.013)
    elif kind in ("转椅","休闲"):
        light=kind=="转椅"
        if light:
            p.rod("chrome",(0,0,.015),(0,0,.055),.238,.175,n=24)
            p.rod("chrome",(0,0,.045),(0,0,.42),.039)
        else:
            for s in (-1,1):
                for t in (-1,1):
                    p.rod("black",(.204*s,.20*t,.01),(.173*s,.162*t,.446),.018)
        p.rod("black",(0,0,.38),(0,0,.47),.285,n=24)
        lo,hi=[],[]
        for i in range(29):
            t=-.552+4.24*i/28
            lo.append((.27*math.cos(t),.27*math.sin(t),.37))
            hi.append((.307*math.cos(t),.307*math.sin(t),.766+.05*math.sin(t)))
        p.ribbon("ivory" if light else "teal",lo,hi)
        p.ribbon("ink" if light else "teal",
                 [(x*.95,y*.95,z) for x,y,z in lo],[(x*.95,y*.95,z) for x,y,z in hi])
        p.ribbon("ivory" if light else "teal",hi,[(x*.95,y*.95,z) for x,y,z in hi])
    elif kind=="排椅":
        p.box("steel",0,0,.445,.494,.455,.04)
        p.box("steel",0,.23,.632,.497,.037,.39,0,-.24)
        for s in (-1,1):
            p.rod("chrome",(.23*s,.24,.063),(.23*s,.07,.431),.025)
            p.rod("chrome",(.23*s,-.225,.04),(.23*s,.214,.04),.025)
            p.rod("chrome",(.23*s,-.126,.45),(.23*s,-.126,.622),.016)
            p.rod("chrome",(.23*s,-.126,.622),(.23*s,.23,.622),.016)
        for j in range(7):
            p.box("slate",0,.203+(j-3)*.011,.631+(j-3)*.044,.428,.013,.005)
    else:
        raise ValueError(kind)
    r.put(kind+"椅",p,"可移动家具",(x,y,0),a,{"VIP":.037,"办公":.023,"折叠":.014}.get(kind,.004),kind)


def clock(r,x,y,z):
    p=Assembly()
    p.rod("steel",(0,0,0),(0,-.067,0),.201,n=32)
    p.rod("chalk",(0,-.066,0),(0,-.073,0),.18,n=32)
    for i in range(12):
        t=i*PI/6
        p.rod("black",(.139*math.cos(t),-.076,.139*math.sin(t)),
              (.169*math.cos(t),-.076,.169*math.sin(t)),.005)
    p.rod("black",(0,-.079,0),(-.09,-.079,.06),.007)
    p.rod("black",(0,-.079,0),(.104,-.079,.084),.005)
    r.put("挂钟",p,"装饰与设备",(x,y,z),bevel=0)


def screen(r,x,y,z,w,angle=0.,stand=False):
    p=Assembly()
    p.box("black",0,0,0,w,.075,w*.57)
    p.box("ink",0,-.04,0,w-.064,.023,w*.57-.064)
    p.box("red",.45*w,-.046,-.272*w,.019,.01,.005)
    if stand:
        for s in (-1,1):
            p.box("black",.33*s,.065,-z*.5,.051,.065,z-.067)
            p.box("black",.33*s,.02,-z+.061,.089,.67,.067)
    r.put("显示屏",p,"装饰与设备",(x,y,z),angle,bevel=.006)


def mountains(r,x,y,z,width,angle=0.,floor=False):
    # Original vector silhouettes stand in for the framed art, not a texture copy.
    p=Assembly()
    h=width*.38
    p.box("darkwood",0,0,0,width,.077,h)
    p.box("cream",0,-.044,0,width-.09,.018,h-.09)
    for j,mat in enumerate(("ash","slate","walnut","orange","darkwood")):
        low,high=[],[]
        for i in range(85):
            u=i/84
            dx=(u-.5)*(width-.28)
            top=.49-j*.12+.113*math.sin(u*12+j*1.38)+.053*math.sin(u*43+j)+r.rng.uniform(0,.048)
            low.append((dx,-.056-j*.003,-h*.391))
            high.append((dx,-.056-j*.003,h*(top-.22)))
        p.ribbon(mat,low,high)
    if floor:
        p.box("darkwood",0,0,-z+.23,width+.11,.144,.33)
        for s in (-1,1):
            p.box("darkwood",s*(width/2+.032),0,(-z+h*.41)/2,.086,.123,z+h*.41)
            p.box("walnut",s*(width/2+.032),0,-z+.05,.136,.66,.10)
    r.put("独立山景剪影 / 非原画",p,"陈设",(x,y,z),angle,.003)


def conference(r):
    finish_shell(r,"ceramic","cream")
    glazing(r,0,r.Y,5.32,sill=.50,high=2.85,shade="linen")
    door(r,0,-r.Y,PI)
    screen(r,0,r.Y-.65,1.64,1.94,stand=True)
    for s in (-1,1):
        for y in centres(6,5.04):
            seat(r,s*1.09,y,-s*PI/2,"办公")
        for y in centres(11,5.89):
            seat(r,s*2.55,y,-s*PI/2,"折叠")
        for x in centres(3,1.59,s*1.66):
            seat(r,x,-r.Y+.38,PI,"折叠")
    seat(r,0,3.175,0,"办公")
    seat(r,0,-3.175,PI,"办公")
    p=Assembly()
    for s in (-1,1):
        p.box("darkwood",0,1.956*s,.355,1.04,.176,.702)
    # One closed racetrack-shaped tabletop; two intersecting cylinders would z-fight.
    ring=[(.745*math.cos(t),s*2.165+.745*math.sin(t))
          for s in (1,-1) for t in [(PI if s<0 else 0)+i*PI/24 for i in range(25)]]
    n=len(ring)
    p.add("walnut",[(x,y,z) for z in (.693,.793) for x,y in ring],
          [tuple(reversed(range(n))),tuple(range(n,2*n))] +
          [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)])
    p.box("black",0,0,.797,.46,5.52,.01)
    r.put("长圆会议桌与深色桌芯",p,"可移动家具",bevel=.007)
    p=Assembly()
    p.box("ivory",0,0,2.707,.305,.255,.106)
    p.rod("steel",(0,0,2.708),(0,0,r.H),.025)
    p.rod("ink",(.07,.084,2.70),(.07,.141,2.70),.034)
    r.put("吊装投影机",p,"装饰与设备")
    p=Assembly()
    p.box("walnut",0,0,.414,.744,.49,.822)
    p.box("darkwood",0,0,.826,.78,.50,.035)
    for s in (-1,1):
        p.box("walnut",s*.178,-.254,.435,.345,.041,.712)
        p.box("brass",s*.05,-.284,.63,.016,.018,.12)
    r.put("木质边柜",p,"可移动家具",(2.24,3.80,0))
    clock(r,-1.92, r.Y-.27,2.51)


def vip(r):
    finish_shell(r,"linen","cream","plaster","cream")
    door(r,-3.82,r.Y,0)
    door(r,3.82,r.Y,0)
    glazing(r,0,-r.Y,7.85,PI,.32,2.98,shade="ivory")
    mountains(r,0,r.Y-.08,1.99,4.1)
    for side in (-1,1):
        for x in (-2.36,-.491,.491,2.36):
            seat(r,x,side*2.23,0 if side==1 else PI,"VIP")
        for x in (-1.43,1.43):
            a=Assembly()
            a.box("darkwood",0,0,.578,.698,.65,.052)
            a.box("walnut",0,0,.203,.66,.64,.049)
            for s in (-1,1):
                for t in (-1,1):
                    a.box("darkwood",s*.291,t*.278,.282,.063,.063,.56)
            a.box("walnut",0,-.202,.648,.218,.106,.086)
            a.box("chalk",0,-.202,.693,.086,.021,.019)
            r.put("方茶几与纸巾盒",a,"可移动家具",(x,side*2.26,0),bevel=.011,linked="tea")
            plant(r,x,side*2.36,True,.61,.366)
    for s in (-1,1):
        seat(r,s*3.98,.925,-s*PI/2,"VIP")
        seat(r,s*3.98,-.925,-s*PI/2,"VIP")
        plant(r,s*3.96,0,False,scale=1.54)
    p=Assembly()
    for z,w,d in ((r.H-.115,1.82,1.12),(r.H-.245,1.33,.69)):
        p.box("brass",0,0,z,w,d,.111)
        p.box("lamp",0,0,z-.079,w-.083,d-.083,.063)
    r.put("两层金框矩形主灯",p,"装饰与设备")
    r.area((0,0,r.H-.38),1.7,132,(1.,.79,.54))


def locker(r):
    finish_shell(r,"grey","cream","plaster")
    def bank(x,y,n,angle=0.):
        p=Assembly()
        width=.397*n
        p.box("chalk",0,-.223,1.036,width,.44,1.958)
        p.box("slate",0,-.212,.051,width-.11,.372,.102)
        for dx in centres(n,width):
            for z in centres(3,1.936,1.036):
                p.box("cobalt",dx,-.456,z,.378,.029,.627)
                p.box("ivory",dx,-.476,z+.244,.133,.014,.044)
                for k in range(3):
                    p.box("navy",dx+(k-1)*.022,-.485,z+.244,.012,.006,.021)
                p.rod("orange",(dx-.135,-.475,z+.023),(dx-.135,-.505,z+.023),.019)
            p.box("chalk",dx+.195,-.461,1.036,.012,.018,1.956)
        r.put("蓝色三层柜组 / 柜列 "+str(n),p,"储物与座凳",(x,y,0),angle,.003,"locker"+str(n))
    bank(0,r.Y,24)
    for side in (-1,1):
        bank(r.X*side,0,14,-PI/2*side)
        bank(side*2.825,-r.Y,10,PI)
    for k in (-1,1):
        for x in (-1.529,1.529):
            p=Assembly()
            for j in range(4):
                p.box("gold" if j in (1,2) else "cobalt",0,(j-1.5)*.097,.433,3.04,.094,.049)
            for u in (-1.30,0,1.30):
                for s in (-1,1):
                    p.rod("ivory",(u,s*.178,.023),(u,s*.063,.422),.025)
                p.rod("ivory",(u,-.167,.276),(u,.167,.276),.025)
            p.rod("ivory",(-1.325,0,.203),(1.325,0,.203),.023)
            r.put("蓝黄长凳",p,"储物与座凳",(x,k*1.476,0),linked="bench")
    door(r,0,-r.Y,PI,"single",1.25)
    p=Assembly()
    p.box("azure",0,-r.Y+.05,2.46,1.47,.06,.384)
    p.box("azure",0,-r.Y+.723,.004,1.45,1.44,.008)
    r.put("泳前通道标识",p,"标识")
    r.sign("泳前淋浴","SHOWER",(0,-r.Y+.086,2.45),.229,"chalk",PI,1.33)


def shower(r):
    finish_shell(r,"azure","cream","plaster")
    for s in (-1,1):
        door(r,0,s*r.Y,PI if s==-1 else 0,"single",1.30)
        for j in range(6):
            y=(j-2.5)*1.055
            p=Assembly()
            for x in (0.,1.32):
                p.box("chrome",x,0,1.016,.044,.043,2.032)
            for z in (.19,2.0):
                p.box("steel",.66,0,z,1.31,.046,.047)
            p.box("ash",.66,0,1.095,1.292,.019,1.77)
            p.box("day",.66,0,1.987,1.247,.025,.011)
            r.put("磨砂隔板 / 不锈钢框",p,"淋浴区",(-s*r.X,y,0),0 if s==1 else PI,.003,"partition")
        p=Assembly()
        p.rod("steel",(.06,-2.67,2.05),(.06,2.67,2.05),.018)
        p.rod("steel",(1.32,-2.67,2.05),(1.32,2.67,2.05),.019)
        for dy in centres(5,5.275):
            p.rod("steel",(.05,dy,1.05),(.05,dy,2.13),.014)
            p.rod("chrome",(.05,dy,2.13),(.358,dy,2.13),.017)
            p.rod("chrome",(.358,dy,2.135),(.383,dy,2.055),.027,.082)
            p.rod("slate",(.383,dy,2.055),(.384,dy,2.048),.071)
            p.rod("steel",(.05,dy-.106,1.096),(.05,dy+.106,1.096),.033)
            p.box("slate",.514,dy,.003,.18,.18,.006)
            for dx in centres(8,.173,.514):
                p.box("chrome",dx,dy,.007,.012,.179,.006)
        r.put("墙侧花洒组与地漏",p,"淋浴区",(-s*r.X,0,0),0 if s==1 else PI,.002)
    a=Assembly()
    a.box("blue",0,r.Y-.027,2.477,1.45,.047,.431)
    r.put("蓝色标牌",a,"标识")
    r.sign("泳前淋浴","SHOWER",(0,r.Y-.057,2.47),.206,"chalk",0,1.31)

def studio(r):
    kind=r.info["key"]
    open_top=kind in ("wushu","taekwondo")
    finish_shell(r,"wood","chalk","open" if open_top else "panel","beech")
    for sign in (-1,1):
        for axis in ("X","Y"):
            if axis=="Y" and sign==1:
                continue
            span=r.W if axis=="X" else r.L
            p=Assembly()
            p.box("beech",0,-.021,.60,span,.041,1.20)
            for xx in centres(round(span/.22),span):
                p.box("maple",xx,-.042,.60,.003,.005,1.12)
            p.box("cream",0,-.042,1.20,span,.038,.059)
            if axis=="Y" or (axis=="X" and sign==1 and kind not in ("aerobics","taekwondo")):
                p.rod("steel",(-span*.485,-.174,.934),(span*.485,-.174,.934),.029)
                for xx in centres(round(span/1.38),span-.34):
                    p.rod("chrome",(xx,-.043,.865),(xx,-.173,.93),.015)
            p.box("cream",0,-.039,.041,span,.073,.082)
            offset=(sign*r.X,0.,0.) if axis=="X" else (0,sign*r.Y,0.)
            r.put("木护墙与不锈钢把杆",p,"装修",offset,-sign*PI/2 if axis=="X" else PI,0)
    mirror(r,0,r.Y,r.L-.31,high=2.46)
    if kind=="aerobics":
        mirror(r,r.X-.055,0,r.W-.27,-PI/2,high=2.38)
    for s in (-1,1):
        p=Assembly()
        p.box("black",0,0,0,.488,.233,.29)
        for x in (-.117,.121):
            p.rod("ink",(x,-.117,0),(x,-.131,0),.104,n=18)
            p.rod("slate",(x,-.128,0),(x,-.141,0),.047,n=18)
        r.put("壁挂音箱",p,"装饰与设备",(s*.68*r.X,r.Y-.136,r.H-.82),linked="speakers")
    clock(r,0,r.Y,2.81)
    door(r,r.X-.081,r.Y-1.26,-PI/2,"single" if kind!="conditioning" else "glazed")
    if kind=="conditioning":
        p=Assembly()
        for s in (-1,1):
            p.box("lamp",0,s*2.68,r.H-.097,r.L-.52,.139,.042)
        r.put("连续线性灯带",p,"装饰与设备")
    screen(r,-r.X+.115,-.358,2.186,1.37,PI/2)


def piano(r,x,y,angle=0.):
    p=Assembly()
    p.box("ink",0,.157,.609,1.49,.34,1.19)
    p.box("black",0,.156,1.213,1.535,.39,.048)
    p.box("ink",0,-.12,.708,1.505,.329,.102)
    p.box("black",0,-.029,.917,1.198,.047,.279,0,-.14)
    p.box("brass",0,-.056,.848,.197,.017,.025)
    for k,xx in enumerate(centres(52,1.293)):
        p.box("ivory",xx,-.183,.776,.02374,.167,.034)
        if k%7 not in (1,4) and k!=51:
            p.box("black",xx+.0123,-.142,.809,.013,.098,.032)
    for s in (-1,1):
        p.box("ink",s*.692,-.209,.355,.079,.074,.702)
        p.box("black",s*.693,.019,.04,.105,.569,.08)
        p.box("ink",s*.698,-.132,.792,.101,.319,.075)
    for x0 in (-.072,0,.072):
        p.box("brass",x0,-.071,.096,.043,.151,.021)
    r.put("立式钢琴 / 琴键与踏板",p,"教学用具",(x,y,0),angle,.004)
    p=Assembly()
    p.box("black",0,-.762,.465,.637,.314,.116)
    for s in (-1,1):
        for t in (-1,1):
            p.box("ink",s*.267,-.761+t*.092,.216,.042,.047,.434)
    r.put("钢琴凳",p,"教学用具",(x,y,0),angle,.019)


def cubbies(r,x,y,angle=0.):
    p=Assembly()
    for z in (.08,.44,.81):
        p.box("beech",0,0,z,4.83,.387,.047)
    for j in range(9):
        p.box("cream",.60*(j-4),0,.44,.035,.38,.741)
    r.put("开放式矮柜",p,"教学用具",(x,y,0),angle)


def stools(r,x,y,count=4):
    for i in range(count):
        a=Assembly()
        for j in range(i%3+2):
            z=.439+j*.051
            a.rod("black",(0,0,z),(0,0,z+.045),.167,n=16)
            for k in range(4):
                c,s=math.cos(k*PI/2),math.sin(k*PI/2)
                a.rod("ink",(.116*c,.116*s,z),(.17*c,.17*s,z-.433),.013,n=7)
        r.put("叠放圆凳",a,"教学用具",(x+.39*i,y,0),bevel=.002)


def mat_stack(r,x,y,mats,count=7,w=1.63,d=.79,h=.086,angle=0.,step=False):
    p=Assembly()
    for i in range(count):
        u,v=r.rng.uniform(-.032,.032),r.rng.uniform(-.026,.026)
        p.box(mats[i%len(mats)],u,v,h*(i+.50),w,d,h-.004,r.rng.uniform(-.051,.051))
        if step:
            p.box("rubber",u,v,h*(i+.973),w-.106,d-.069,.016)
            for sign in (-1,1):
                p.box("black",u+sign*(w*.5-.124),v-.019,h*(i+.214),.122,d+.028,h*.41)
    r.put("堆叠踏板" if step else "叠放体操垫",p,"教学用具",(x,y,0),angle,.013)


def dance(r):
    studio(r)
    glazing(r,0,-r.Y,r.L-.25,PI,1.26,r.H-.19,shade="linen")
    p=Assembly()
    p.box("chalk",0,0,r.H/2,.621,.412,r.H)
    p.box("beech",0,-.228,.609,.627,.064,1.22)
    r.put("柱身 / 帘间",p,"建筑表面",(0,-r.Y+.292,0),PI)
    piano(r,-1.4,-r.Y+.654,PI)
    stools(r,.58,-r.Y+.67,3)
    cubbies(r,-r.X+.302,-.481,PI/2)


def aerobics(r):
    studio(r)
    for s in (-1,1):
        p=Assembly()
        p.box("gold",0,0,r.H/2,.716,.29,r.H)
        p.box("oak",0,-.209,2.292,.831,.32,.057)
        p.rod("steel",(0,-.13,2.9),(0,-.409,2.9),.036)
        p.rod("slate",(0,-.388,2.9),(0,-.496,2.9),.073)
        for k in range(3):
            t=2*PI*k/3
            p.rod("blue",(0,-.458,2.9),(.196*math.cos(t),-.458,2.9+.196*math.sin(t)),.024,.051,n=6)
        for k in range(22):
            t=k*PI/11
            q=(.245*math.cos(t),-.49,2.9+.245*math.sin(t))
            q1=(.245*math.cos(t+PI/11),-.49,2.9+.245*math.sin(t+PI/11))
            p.rod("steel",q,q1,.009,n=5)
            p.rod("steel",q,(0,-.514,2.9),.003,n=5)
        r.put("黄色立柱与壁扇",p,"装修",(s*4.01,r.Y-.16,0),bevel=0)
        plant(r,s*4.01,r.Y-.407,False,2.33,.403)
    p=Assembly()
    for s in (-1,1):
        for t in (-1,1):
            p.box("black",s*.81,t*.275,1.038,.039,.038,2.07)
    for j in range(3):
        for s in (-1,1):
            p.box("slate",0,.171*s,.10+j*.561,1.632,.049,.034)
        for i in range(3):
            colour=("violet","blue","pink","azure")[(i+j)%4]
            p.oval(colour,(i-1)*.525,0,.357+j*.561,.517,.518,.52,20,13)
    r.put("三层健身球架",p,"教学用具",(-r.X+.442,2.57,0),PI/2,.003)
    for i in range(3):
        mat_stack(r,-r.X+.47,-2.85+i*1.59,("pink","violet","aqua") if i<2 else ("red","orange"),
                  6,w=1.17,d=.52,h=.094,angle=PI/2,step=True)
    mat_stack(r,-r.X+1.03,4.43,("orange",),9)
    plant(r,4.01,r.Y-.84,scale=1.23)


def conditioning(r):
    studio(r)
    piano(r,-r.X+.671,2.69,PI/2)
    cubbies(r,r.X-.297,-1.38,-PI/2)
    stools(r,2.34,-r.Y+.526,5)
    for i in range(2):
        mat_stack(r,-2.01+i*1.20,-r.Y+.583,("aqua",),4,1.03,.52,.122,step=True)
    mat_stack(r,1.065,-r.Y+.68,("violet","pink","violet"),9)
    p=Assembly()
    for s in (-1,1):
        p.box("black",s*.745,0,.831,.04,.047,1.662)
        p.box("black",s*.745,0,.068,.06,.629,.058)
        for t in (-1,1):
            p.oval("ink",s*.745,t*.278,.045,.105,.052,.088,8,5)
    p.box("slate",0,0,1.29,1.447,.05,.83)
    p.box("ivory",0,-.032,1.29,1.381,.027,.766)
    r.put("移动白板",p,"教学用具",(-r.X+.273,3.45,0),PI/2,.003)


def wushu(r):
    studio(r)
    p=Assembly()
    for side in (-1,1):
        p.box("turf",.755*side,.11,1.09,1.466,.129,1.643)
        for s in (-1,1):
            p.box("pink",.755*side+.676*s,.016,1.819,.074,.057,.121)
    for side in (-1,1):
        x0=side*2.01
        p.rod("teal",(x0-1.886,-.279,.263),(x0+1.886,-.279,.263),.252,n=28)
        for s in (-1,1):
            x1=x0+s*1.896
            p.rod("cream",(x1-.017,-.279,.263),(x1+.017,-.279,.263),.223,n=24)
            p.rod("turf",(x1-.019,-.279,.263),(x1+.019,-.279,.263),.187,n=24)
    r.put("卷起的绿色训练垫与立垫",p,"教学用具",(-r.X+.194,-.16,0),PI/2,.004)
    mat_stack(r,-r.X+1.17,r.Y-.602,("gold","gold","gold","gold","gold","gold","gold","gold","red","red"),10,1.86,.88,.195)
    cubbies(r,r.X-.313,-1.40,-PI/2)
    stools(r,4.71,r.Y-.493,4)


def taekwondo(r):
    studio(r)
    p=Assembly()
    p.box("gold",0,0,.022,r.L-.06,r.W-.056,.044)
    for s in (-1,1):
        for t in (-1,1):
            x,y=s*3.73,t*2.95
            p.box("cobalt",x,y,.046,5.92,4.59,.006)
            for j in (-1,1):
                for dx in centres(51,5.92,x):
                    p.box("cobalt",dx,y+j*2.311,.046,.054,.055,.006)
                for dy in centres(39,4.59,y):
                    p.box("cobalt",x+j*2.976,dy,.046,.054,.055,.006)
    corners=[(-4.70,-2.12),(-2.20,-4.64),(2.20,-4.64),(4.70,-2.12),
             (4.70,2.12),(2.20,4.64),(-2.20,4.64),(-4.70,2.12)]
    for (x,y),(x1,y1) in zip(corners,corners[1:]+corners[:1]):
        p.box("red",(x+x1)/2,(y+y1)/2,.051,math.hypot(x1-x,y1-y)+.039,.062,.003,
              math.atan2(y1-y,x1-x))
    r.put("黄蓝拼接训练垫与红色界线",p,"训练设施",bevel=0)
    p=Assembly()
    for y in (-5.86,0,5.86):
        p.box("slate",0,y,1.472,.077,.077,2.91)
        p.box("slate",0,y,.073,.724,.169,.052)
        for s in (-1,1):
            if abs(y+.46*s)<5.89:
                p.rod("steel",(0,y,2.41),(0,y+s*.46,2.92),.028)
    p.box("slate",0,0,2.93,.081,11.83,.088)
    r.put("沙袋通长吊架",p,"训练设施",(-r.X+.885,0,0),bevel=.005)
    for y in centres(10,11.45):
        p=Assembly()
        for s in (-1,1):
            p.rod("steel",(s*.13,0,2.234),(0,0,2.89),.009)
        p.rod("black",(0,0,.80),(0,0,2.23),.204,n=22)
        p.rod("red",(0,0,1.035),(0,0,2.049),.211,n=22)
        p.rod("chalk",(0,0,1.43),(0,0,1.58),.214,n=22)
        r.put("悬吊沙袋",p,"训练设施",(-r.X+.885,y,0),linked="bag")
    p=Assembly()
    p.box("beech",0,0,.856,4.89,.4,.05)
    for k in range(9):
        x=(k-4)*.53
        h=r.rng.uniform(.19,.368)
        p.box("darkwood",x,0,.907,.172,.154,.055)
        p.rod("brass",(x,0,.927),(x,0,.927+h*.46),.044,.022)
        p.rod("brass",(x,0,.927+h*.46),(x,0,.948+h),.027,.106)
        p.box("oak",x,0,.438,.025,.355,.84)
    r.put("木柜与奖杯陈列",p,"陈设",(r.X-.367,-.9,0),-PI/2,.004)

def weight_bench(r,x,y,angle,bar=True):
    p=Assembly()
    for s in (-1,1):
        p.box("slate",0,.574*s,.082,.672,.097,.079)
        p.box("slate",0,.574*s,.245,.081,.07,.315)
    p.box("black",0,0,.377,.134,1.395,.064)
    p.box("rubber",0,.189,.467,.347,.986,.104,0,.065)
    p.box("black",0,-.496,.44,.314,.321,.091)
    p.box("orange",0,-.496,.425,.318,.329,.021)
    if bar:
        for s in (-1,1):
            p.box("slate",s*.565,.572,.656,.073,.078,1.254)
            p.box("black",s*.57,.453,.103,.306,.752,.134)
            p.box("steel",s*.565,.469,1.074,.089,.194,.038)
            for z in centres(9,.72,.803):
                p.rod("ink",(s*.561,.526,z),(s*.561,.541,z),.011)
            for j,(col,rad) in enumerate((("gold",.222),("turf",.186),("cobalt",.158))):
                xx=(.73+j*.069)*s
                p.rod(col,(xx-.03,.424,1.116),(xx+.03,.424,1.116),rad,n=28)
                p.rod("chrome",(xx-.034,.424,1.116),(xx+.034,.424,1.116),.048,n=16)
        p.rod("chrome",(-1.04,.424,1.116),(1.04,.424,1.116),.021,n=16)
    r.put("杠铃卧推架" if bar else "可调训练凳",p,"力量训练",(x,y,0),angle,.008,"press"+str(bar))


def dumbbells(r,x,y):
    p=Assembly()
    for sx in (-1,1):
        p.box("black",sx*1.388,.018,.47,.08,.12,.892,0,-.184)
        p.box("slate",sx*1.39,0,.077,.088,.77,.092)
    for k in range(3):
        z=.25+.312*k
        dy=-.196+.196*k
        p.box("black",0,dy,z,2.82,.286,.062)
        for n,dx in enumerate(centres(10,2.73)):
            rad=.112-.011*k-.002*(n//2)
            p.rod("steel",(dx,dy-.114,z+rad+.035),(dx,dy+.114,z+rad+.035),.017,n=8)
            for s in (-1,1):
                a=(dx,dy+s*.066,z+rad+.035)
                b=(dx,dy+s*.147,z+rad+.035)
                p.rod("ink",a,b,rad)
                p.rod("orange",b,(dx,dy+s*.150,z+rad+.035),rad*.41)
                p.rod("black",(dx,dy+s*.151,z+rad+.035),(dx,dy+s*.155,z+rad+.035),rad*.24)
    r.put("三层哑铃架",p,"力量训练",(x,y,0),linked="dumbbells",bevel=.002)


def cardio(r,x,y):
    p=Assembly()
    p.box("black",0,0,.129,.865,1.921,.13)
    p.box("rubber",0,0,.203,.653,1.749,.023)
    p.box("slate",0,.816,.224,.868,.392,.165)
    for s in (-1,1):
        p.box("slate",s*.374,0,.201,.064,1.73,.029)
        p.rod("slate",(s*.357,.739,.231),(s*.357,.477,1.161),.038)
        p.rod("black",(s*.339,.499,1.091),(s*.339,-.109,1.016),.034)
    p.box("black",0,.477,1.188,.791,.122,.351,0,-.315)
    p.box("glass",0,.397,1.228,.436,.036,.207,0,-.315)
    for s in (-1,1):
        p.box("red" if s==-1 else "turf",.089*s,.319,1.073,.067,.032,.036)
    r.put("有氧跑步机",p,"有氧训练",(x,y,0),PI,.012,"treadmill")


def cables(r,x,y):
    p=Assembly()
    for s in (-1,1):
        p.box("black",s*.553,0,.086,.13,1.32,.1)
        p.box("slate",s*.553,.438,1.153,.091,.098,2.244)
        p.rod("chrome",(s*.156,.393,.076),(s*.156,.393,2.202),.019)
        p.rod("black",(s*.517,-.139,1.991),(s*.674,-.172,1.09),.014)
        p.rod("rubber",(s*.727,-.18,1.02),(s*.635,-.18,1.19),.032)
        p.rod("grey",(s*.553,.438,2.248),(s*.51,-.159,2.071),.048)
        p.rod("gold",(s*.51-.046,-.159,2.069),(s*.51+.046,-.159,2.069),.087)
    p.box("slate",0,.439,2.246,1.192,.125,.092)
    for z in centres(13,.75,.506):
        p.box("black",0,.394,z,.397,.188,.052)
        p.box("gold",0,.292,z,.039,.019,.017)
    p.box("black",0,-.195,.447,.427,.524,.103)
    p.box("black",0,.142,.716,.36,.085,.615)
    p.rod("slate",(0,-.209,.06),(0,-.209,.409),.047)
    p.box("slate",0,0,.055,1.203,.18,.092)
    r.put("绳索式组合训练架",p,"力量训练",(x,y,0),bevel=.005,linked="cable")


def fitness(r):
    finish_shell(r,"wood","chalk","open")
    mirror(r,0,r.Y,r.L-.45,high=2.52)
    mirror(r,-r.X,0,r.W-.43,PI/2,high=2.5)
    glazing(r,0,-r.Y,r.L-.89,PI,3.56,r.H-.21)
    p=Assembly()
    for x in centres(20,17.6,-2.96):
        for y in centres(11,9.68,.04):
            p.box("rubber",x,y,.013,.878,.878,.026)
    r.put("力量区 / 方块橡胶地垫",p,"建筑表面",bevel=0)
    for sx in (-1,1):
        p=Assembly()
        p.box("gold",0,0,r.H-.344,r.L,.20,.233)
        for xx in (-11.83,-5.51,1.81,8.44):
            p.box("gold",xx,0,r.H/2,.51,.341,r.H)
        r.put("明黄色柱与顶带",p,"建筑表面",(0,sx*(r.Y-.202),0),bevel=.006)
    for x in centres(8,10.42,-2.49):
        cardio(r,x,-5.85)
    for x in centres(5,11.30,3.27):
        cables(r,x,5.86)
    for x in (-8.75,-5.69):
        dumbbells(r,x,5.86)
        weight_bench(r,x,3.58,-.21,False)
    for x in (-7.91,-4.24,.36,4.27):
        weight_bench(r,x,.713,.18,True)
    for x in (-8.2,-3.3,1.14):
        weight_bench(r,x,-2.603,.047,False)
    for x in (-8.481,2.682):
        screen(r,x,r.Y-.134,3.29,2.072)
    door(r,r.X,-1.84,-PI/2,"glazed")
    for x in (-11.58,-5.62,9.57):
        plant(r,x,r.Y-.769,scale=1.41)

def bulletin(r,x,y,z,width,height,angle=0.,colour="blue"):
    p=Assembly()
    p.box("steel",0,0,0,width,.069,height)
    p.box(colour,0,-.041,0,width-.06,.022,height-.06)
    n=max(3,round(width/.33))
    for i,dx in enumerate(centres(n,width-.092)):
        p.box("chalk",dx,-.058,-height*.085,(width-.16)/n-.012,.008,height*.629)
        p.box("red" if i%3==0 else "azure",dx,-.064,height*.131,(width-.26)/n-.051,.004,.06)
        for j in range(6):
            w=(width-.37)/n*r.rng.uniform(.47,.9)
            p.box("grey",dx,-.063,(.034-.06*j)*height,w,.004,.012)
    r.put("公告栏 / 非原海报",p,"标识",(x,y,z),angle,bevel=.002)


def waste_pair(r,x,y,angle=0.):
    p=Assembly()
    for s in (-1,1):
        p.box("steel",s*.163,0,.34,.313,.319,.651)
        p.box("slate",s*.163,0,.669,.317,.325,.036)
        p.box("ink",s*.163,-.027,.69,.169,.14,.02)
        p.box("glass" if s==-1 else "turf",s*.163,-.165,.439,.091,.012,.09)
        p.box("black",s*.163,-.181,.05,.174,.083,.028)
    r.put("双联金属桶",p,"陈设",(x,y,0),angle,.011)


def vending(r,x,y,angle=0.,style="aqua"):
    p=Assembly()
    p.box(style,0,0,.927,.942,.728,1.827)
    p.box("slate",-.076,-.374,1.18,.734,.023,1.121)
    p.box("glass",-.076,-.393,1.18,.686,.022,1.081)
    for i,z in enumerate(centres(5,1.043,1.188)):
        p.box("chalk",-.075,-.41,z-.088,.683,.075,.023)
        for j,xx in enumerate(centres(7,.671,-.077)):
            p.rod(("red","gold","cobalt","cream","turf","chalk")[(i+j)%6],
                  (xx,-.422,z-.073),(xx,-.422,z+.061),.031,n=8)
            p.rod("cream",(xx,-.422,z+.064),(xx,-.422,z+.089),.019,n=8)
    p.box("ink",.349,-.383,1.29,.134,.045,.227)
    p.box("day",.349,-.408,1.334,.102,.01,.088)
    p.box("black",0,-.383,.336,.646,.041,.199)
    p.box("slate",0,-.401,.376,.591,.023,.094)
    p.box("lamp",0,-.378,1.784,.819,.03,.065)
    for side in (-1,1):
        p.box("slate",side*.371,-.058,.025,.103,.542,.047)
    r.put("自动售货机",p,"陈设",(x,y,0),angle,.005,"vendor-"+style)


def counter_pc(r,x,y,z=.96,angle=0.,seat_side=True):
    p=Assembly()
    p.box("slate",0,0,.019,.26,.18,.036)
    p.box("black",0,0,.149,.069,.054,.267)
    p.box("black",0,0,.352,.486,.058,.286)
    p.box("glass",0,.032 if seat_side else -.032,.35,.45,.012,.252)
    p.box("ink",0,.197,.017,.37,.119,.027)
    p.oval("slate",.246,.205,.023,.058,.083,.046,9,4)
    r.put("服务台显示器",p,"陈设",(x,y,z),angle,.004)


def centre(r):
    finish_shell(r,"granite","granite","metal")
    glazing(r,0,-r.Y,7.16,PI,.005,2.921,True)
    p=Assembly()
    p.box("ivory",0,0,.452,5.85,.753,.896)
    p.box("brass",0,0,.939,5.99,.86,.058)
    p.box("cream",0,0,.977,6.042,.87,.032)
    for x in (-2.867,-.927,.927,2.867):
        p.box("brass",x,-.388,.452,.114,.091,.89)
    p.box("ash",0,-.39,.052,5.85,.051,.092)
    r.put("米金色三段服务台",p,"可移动家具",(.69,r.Y-1.61,0),bevel=.009)
    for x in (-1.0,.76,2.623):
        counter_pc(r,x,r.Y-1.594,.995)
        seat(r,x,r.Y-.587,0,"办公")
    plant(r,-1.921,r.Y-1.621,True,1,.528)
    bulletin(r,.62,r.Y-.063,2.02,4.826,1.208)
    r.sign("体 育 馆 服 务 台","CUGB SPORTS",( .62,r.Y-.148,2.463),.174,"chalk",0,3.73)
    door(r,-4.021,r.Y,0,"glazed")
    door(r,4.741,r.Y,0,"single")
    bulletin(r,r.X-.054,.447,1.712,4.82,1.066,-PI/2)
    for y in centres(4,2.481,.342):
        seat(r,r.X-.462,y,-PI/2,"排椅")
    vending(r,-r.X+.469,1.45,PI/2,"red")
    p=Assembly()
    p.box("red",0,0,.424,1.586,.768,.809)
    p.box("chalk",0,0,.844,1.647,.813,.09)
    p.box("glass",0,0,.896,1.54,.715,.021)
    p.box("steel",0,0,.915,.044,.72,.025)
    for dx in (-.671,.671):
        for dy in (-.308,.308):
            p.oval("slate",dx,dy,.052,.113,.103,.097,n=9,layers=5)
    r.put("卧式玻璃冷柜",p,"陈设",(-r.X+1.411,.64,0),PI/2,.009)
    p=Assembly()
    p.box("ivory",0,0,.452,2.38,.689,.89)
    p.box("steel",0,0,.916,2.429,.71,.072)
    p.box("ash",0,.31,1.518,2.399,.083,1.19)
    p.rod("chrome",(-1.105,.136,1.852),(1.105,.136,1.852),.023)
    for i,xx in enumerate(centres(10,2.258)):
        p.rod("chrome",(xx,.137,1.862),(xx,.137,1.703),.008)
        p.box(("navy","ink","red","teal")[i%4],xx,.131,1.482,.145,.246,.472,.11)
        p.box(("gold","chalk","azure")[i%3],xx,-.13,1.031,.17,.182,.152)
    r.put("泳具陈列柜",p,"陈设",(-r.X+.411,-1.73,0),PI/2,.005)
    for side in (-1,1):
        p=Assembly()
        for x in centres(3,5.76,.691):
            p.box("gold",x,side*.531,.004,.728,.093,.004)
        r.put("地面黄色等候线",p,"装修",bevel=0)
    waste_pair(r,r.X-.419,-2.624,-PI/2)


def vessel(r,x,y,rectangular=False):
    p=Assembly()
    patina="bronze"
    plinth="wine" if rectangular else "ink"
    p.box(plinth,0,0,.121,1.31,1.083,.24)
    p.box("brass",0,-.544,.137,.653,.026,.086)
    p.box(plinth,0,0,.254,1.376,1.145,.05)
    if rectangular:
        for i in (-1,1):
            for j in (-1,1):
                p.rod(patina,(.405*i,.243*j,.262),(.387*i,.215*j,.8),.062,.085,n=12)
        p.box(patina,0,0,.979,.994,.64,.534)
        for z in (.772,1.099,1.252):
            p.box("verdigris",0,0,z,1.055,.679,.038)
        for i in range(5):
            p.box("verdigris",(i-2)*.193,-.328,.938,.052,.051,.225)
    else:
        for i in range(3):
            t=-PI/2+i*math.tau/3
            c,s=math.cos(t),math.sin(t)
            p.rod(patina,(.457*c,.457*s,.261),(.351*c,.351*s,.886),.064,.103,n=18)
        p.rod(patina,(0,0,.697),(0,0,.913),.286,.52,n=32)
        p.rod("verdigris",(0,0,.909),(0,0,1.264),.522,.485,n=32)
        for z in (.906,1.119,1.248):
            p.rod(patina,(0,0,z-.031),(0,0,z+.026),.538,n=32)
        for i in range(20):
            t=i*math.tau/20
            p.oval(patina,.498*math.cos(t),.498*math.sin(t),1.015,.081,.078,.127,9,4)
    for s in (-1,1):
        for k in (-1,1):
            p.box(patina,s*.391,k*.082,1.357,.069,.059,.273)
        p.box(patina,s*.391,0,1.481,.069,.211,.052)
    r.put("方鼎与红座" if rectangular else "圆鼎与黑座",p,"陈设",(x,y,0),bevel=.007)


def northeast(r):
    finish_shell(r,"granite","granite","metal")
    glazing(r,-r.X,.28,4.079,PI/2,.931,2.56)
    vessel(r,-2.782,r.Y-.89,True)
    vessel(r,1.49,r.Y-.89)
    door(r,-.67,r.Y,0,"frost")
    door(r,3.34,r.Y,0,"single")
    door(r,-r.X,-2.81,PI/2,"single")
    door(r,r.X,.052,-PI/2,"glazed")
    waste_pair(r,-1.688,r.Y-.366)
    plant(r,-r.X+.611,2.844,scale=1.31,porcelain=True)
    plant(r,r.X-.56,-2.39,scale=1.51,porcelain=True)


def east(r):
    finish_shell(r,"granite","granite","metal")
    for side in (-1,1):
        glazing(r,side*2.546,r.Y,4.45,0,.015,3.081,True)
        door(r,r.X*side,-2.97,-side*PI/2,"glazed")
        for y in (-1.27,.35,1.97):
            plant(r,side*(r.X-.55),y,True,scale=1.105,porcelain=True)
    waste_pair(r,0,r.Y-.35)
    mountains(r,0,-r.Y+.415,.922,2.393,PI,True)
    p=Assembly()
    p.box("brass",0,-r.Y+.031,1.921,2.639,.061,.442)
    r.put("木屏上方饰面",p,"陈设")
    glazing(r,r.X,.52,2.07,-PI/2,1.09,2.04)


def globe(r,x,y):
    # The real globe is distinctive at this viewpoint. Symbolic colour patches only;
    # not a political map nor a source of geographic information.
    p=Assembly()
    p.box("darkwood",0,0,.107,1.26,1.133,.188)
    p.box("walnut",0,0,.578,1.38,1.206,.085)
    p.box("brass",0,-.55,.331,.72,.019,.163)
    for i in (-1,1):
        for j in (-1,1):
            p.rod("walnut",(.481*i,.451*j,.131),(.529*i,.477*j,.552),.047,.067)
    r.put("地球仪木座",p,"陈设",(x,y,0),bevel=.008)
    p=Assembly()
    p.oval("brass",0,0,0,1.41,1.41,1.41,48,26)
    for i in range(72):
        t=i*math.tau/72
        u=t+math.tau/72
        for angle in (0.,.71,1.82):
            p.rod("oak",(.708*math.cos(t)*math.cos(angle),.708*math.cos(t)*math.sin(angle),.708*math.sin(t)),
                  (.708*math.cos(u)*math.cos(angle),.708*math.cos(u)*math.sin(angle),.708*math.sin(u)),.0024,n=5)
        p.rod("gold",(.752*math.cos(t),0,.752*math.sin(t)),(.752*math.cos(u),0,.752*math.sin(u)),.014,n=7)
        p.rod("darkwood",(.79*math.cos(t),.79*math.sin(t),-.348),(.79*math.cos(u),.79*math.sin(u),-.348),.027,n=7)
    for i in range(29):
        u=r.rng.uniform(-PI,PI)
        v=r.rng.uniform(-1.11,1.15)
        w=r.rng.uniform(.10,.28)
        def point(a,b):
            return (.716*math.cos(a)*math.cos(b),.716*math.sin(a)*math.cos(b),.716*math.sin(b))
        vs=[point(u,v)]
        for j in range(13):
            t=j*math.tau/13
            q=w*r.rng.uniform(.58,1.24)
            vs.append(point(u+q*math.cos(t),v+q*.69*math.sin(t)))
        p.add(("red","turf","gold","orange","leaf")[i%5],vs,
              [(0,j+1,1+(j+1)%13) for j in range(13)])
    p.rod("brass",(0,0,-.81),(0,0,.806),.027)
    r.put("地球仪 / 示意色斑非地图",p,"陈设",(x,y,1.439),bevel=0)


def north(r):
    finish_shell(r,"ceramic","chalk","open")
    glazing(r,0,-r.Y,r.L-2.11,PI,.743,3.115)
    globe(r,-4.18,-1.55)
    for x in (-7.55,1.113,6.47):
        for dx in centres(4,2.13):
            seat(r,x+dx,-r.Y+.582,PI,"排椅")
    p=Assembly()
    p.box("ash",0,0,.415,16.37,.884,.828)
    p.box("slate",0,0,.866,16.519,1.011,.082)
    p.box("ivory",0,.25,2.908,16.649,1.54,.693)
    for x in centres(10,16.35):
        p.box("glass",x,-.087,1.713,1.616,.045,1.578)
        p.box("blue",x,-.127,2.379,1.616,.06,.256)
        p.box("steel",x-.802,-.117,1.727,.04,.089,1.71)
        p.box("grout",x-.808,-.449,.417,.012,.016,.806)
    r.put("学生服务窗口 / 连排蓝牌",p,"服务大厅",(0,r.Y-1.15,0),bevel=.003)
    for i,x in enumerate(centres(10,16.35)):
        counter_pc(r,x,r.Y-1.446,.915)
        seat(r,x,r.Y-2.043,PI,"折叠")
        r.sign(f"{10-i:02d}   学生服务",f"{10-i:02d}   SERVICE",(x,r.Y-1.316,2.38),.127,"chalk",0,1.44)
    screen(r,r.X-.098,.0,1.725,3.63,-PI/2)
    door(r,-r.X,.322,PI/2,"frost")
    plant(r,r.X-.656,2.812,scale=1.52,porcelain=True)
    plant(r,r.X-.646,-2.568,scale=1.46,porcelain=True)

def bistro(r,x,y,light=False):
    p=Assembly()
    p.rod("chrome" if light else "black",(0,0,.047),(0,0,.728),.045,n=16)
    p.rod("steel" if light else "black",(0,0,.009),(0,0,.056),.292,.217,n=24)
    p.rod("black" if light else "beech",(0,0,.723),(0,0,.763),.457,n=36)
    r.put("圆桌 / "+("黑色" if light else "浅木"),p,"可移动家具",(x,y,0),linked="table")
    for i in range(3 if light else 4):
        t=i*math.tau/(3 if light else 4)+.26
        seat(r,x+.721*math.cos(t),y+.721*math.sin(t),t-PI/2,"转椅" if light else "休闲")


def campus_mural(r):
    # A geometric suggestion of the campus backdrop, without using the photo.
    p=Assembly()
    p.box("darkwood",0,0,1.781,5.79,.104,3.49)
    p.box("day",0,-.065,1.80,5.667,.037,3.313)
    p.box("leaf",0,-.095,.557,5.641,.063,.839)
    p.box("cream",0,-.123,1.617,4.133,.061,1.799)
    for s in (-1,1):
        p.box("wine",1.61*s,-.164,1.61,.471,.039,1.746)
        p.box("wine",2.333*s,-.167,1.366,.591,.038,1.288)
    for x in centres(13,3.92):
        for z in centres(4,1.346,1.73):
            p.box("glass",x,-.199,z,.148,.039,.197)
    p.box("ceramic",0,-.225,1.362,1.68,.041,.636)
    for x in centres(6,1.49):
        p.box("ivory",x,-.29,1.092,.068,.056,.718)
    for x in centres(24,5.58):
        p.oval("jade" if x>.0 else "leaf",x,-.311,.75+r.rng.uniform(-.04,.12),.242,.076,.221,8,5)
    r.put("校园建筑背景墙 / 程序化浅浮雕",p,"陈设",(0,r.Y-.147,0),bevel=0)
    r.sign("中 国 地 质 大 学","C U G B",(0,r.Y-.366,2.731),.189,"red",0,2.83)


def second(r):
    finish_shell(r,"stone","cream","plaster","linen")
    for x in centres(4,21.82):
        glazing(r,x,-r.Y,5.15,PI,.617,5.96)
    for x in (-10.671,-5.405,.02,5.42,10.67):
        p=Assembly()
        p.box("cream",0,0,r.H/2,.42,.612,r.H)
        p.box("granite",0,0,.457,.52,.702,.912)
        r.put("窗间高柱",p,"建筑表面",(x,-r.Y+.39,0),bevel=.007)
    for x in centres(6,17.32):
        bistro(r,x,-r.Y+2.013,True)
    for x in centres(6,21.64):
        p=Assembly()
        p.rod("brass",(0,0,r.H-.015),(0,0,r.H-.76),.018)
        p.rod("honey",(0,0,r.H-2.21),(0,0,r.H-.742),.207,n=27)
        for z in (r.H-2.207,r.H-1.71,r.H-1.228,r.H-.746):
            p.rod("brass",(0,0,z-.012),(0,0,z+.013),.212,n=27)
        r.put("暖白长筒吊灯",p,"装饰与设备",(x,.28,0),linked="pendant",bevel=.003)
        r.area((x,.28,r.H-2.255),1.25,183,(1.,.744,.386))
    for s in (-1,1):
        plant(r,s*3.37,r.Y-.691,scale=1.46,porcelain=True)
        plant(r,s*9.25,-r.Y+2.52,scale=1.76,porcelain=True)
        door(r,s*5.619,r.Y-.124,0,"single")
        screen(r,s*7.512,r.Y-.168,1.942,1.504)
        p=Assembly()
        p.box("beech",s*8.152,r.Y-.054,1.482,6.452,.097,2.89)
        for x in centres(41,6.33,s*8.154):
            p.box("oak",x,r.Y-.106,1.481,.009,.011,2.87)
        r.put("竖向木饰面",p,"建筑表面",bevel=0)
    for x in centres(9,21.27):
        p=Assembly()
        p.box("brass",0,0,0,.114,.139,.295)
        p.box("honey",0,0,.159,.107,.135,.031)
        p.box("honey",0,0,-.159,.107,.135,.031)
        r.put("上下洗墙灯",p,"装饰与设备",(x,r.Y-.145,4.31),bevel=.003,linked="sconce")
        r.area((x,r.Y-.38,4.04),.38,35,(1.,.753,.42),(x,r.Y,3.44))
        r.area((x,r.Y-.38,4.54),.38,35,(1.,.753,.42),(x,r.Y,5.14))
    campus_mural(r)


def basement(r):
    finish_shell(r,"granite","granite","metal")
    for i,yy in enumerate(centres(5,4.96,.74)):
        vending(r,-r.X+.454,yy,PI/2,("aqua","aqua","blue","chalk","ivory")[i])
    for x,y in ((-3.471,-.66),(-.87,.29),(1.528,-.791)):
        bistro(r,x,y)
    for x in (-2.94,1.29):
        p=Assembly()
        p.box("beech",0,0,.961,3.71,.529,.065)
        for side in (-1,1):
            p.box("oak",side*1.769,0,.485,.045,.515,.909)
        r.put("长吧台",p,"可移动家具",(x,r.Y-.337,0),linked="bar")
        for xx in centres(5,3.513,x):
            a=Assembly()
            a.rod("beech",(0,0,.669),(0,0,.722),.181,n=15)
            for s in (-1,1):
                a.rod("oak",(s*.149,-.163,.014),(s*.096,-.11,.678),.019)
                a.rod("oak",(s*.149,.163,.014),(s*.096,.11,.678),.019)
                a.rod("beech",(-.133,s*.144,.22),(.133,s*.144,.22),.019)
            r.put("木高凳",a,"可移动家具",(xx,r.Y-1.055,0),linked="barstool")
        bulletin(r,x,r.Y-.049,1.885,3.566,.895,colour="azure" if x>0 else "linen")
    plant(r,r.X-.795,-1.063,scale=1.636,porcelain=True)
    plant(r,.70,-r.Y+.583,scale=1.401,porcelain=True)
    door(r,4.891,r.Y,0,"glazed")
    door(r,r.X,.99,-PI/2,"single")
    door(r,-2.6,-r.Y,PI,"glazed")
    p=Assembly()
    p.box("blue",4.891,r.Y-.048,2.638,2.371,.074,.411)
    r.put("活动区标识",p,"标识")
    r.sign("B1   活动区","B1   SPORTS",(4.891,r.Y-.094,2.647),.185,"chalk",0,1.88)

BUILDERS={"meeting":conference,"vip":vip,"locker":locker,"shower":shower,
          "wushu":wushu,"taekwondo":taekwondo,"dance":dance,"conditioning":conditioning,
          "aerobics":aerobics,"fitness":fitness,
          "north-center":centre, "northeast":northeast, "east":east,
          "north":north, "second":second, "basement":basement}


def main():
    global FONT
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=HERE/"gym")
    parser.add_argument("--views",nargs="*",choices=BUILDERS,help="Render these stills; use --views alone for all.")
    parser.add_argument("--width",type=int,default=1008)
    parser.add_argument("--samples",type=int,default=72)
    parser.add_argument("--threads",type=int,default=4)
    parser.add_argument("--font",type=Path,help="Optional local CJK font to convert label outlines.")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    options=[args.font,Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
             Path("C:/Windows/Fonts/msyh.ttc"),Path("/System/Library/Fonts/PingFang.ttc")]
    for path in options:
        if path and path.is_file():
            FONT=bpy.data.fonts.load(str(path))
            break
    initial=bpy.context.scene
    rooms={}
    for entry in CATALOG["views"]:
        key=entry["key"]
        r=Room(entry)
        BUILDERS[key](r)
        r.configure(args)
        rooms[key]=r
        print(f"{key}: {r.id} / {len(r.scene.objects)} objects",flush=True)
    assert set(rooms)==set(BUILDERS)
    bpy.context.window.scene=next(iter(rooms.values())).scene
    bpy.data.scenes.remove(initial)
    if FONT and not FONT.users:
        bpy.data.fonts.remove(FONT)
    for screen_data in bpy.data.screens:
        for area in screen_data.areas:
            if area.type=="VIEW_3D":
                view=area.spaces.active
                view.region_3d.view_perspective='CAMERA'
                view.overlay.show_overlays=False
                view.shading.color_type='MATERIAL'
                view.shading.show_cavity=True
    args.out.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out.resolve()/"gym-annex.blend"),compress=True)
    if args.views is not None:
        for key in args.views or rooms:
            s=rooms[key].scene
            s.render.filepath=str(args.out.resolve()/(key+".jpg"))
            bpy.ops.render.render(write_still=True,scene=s.name)


if __name__=="__main__":
    main()
