"""Zhongbei Road street section, calibrated to the retained OSM axis.
Import refine_zhongbei_walk(scene, parent, data) after refine_zhongbei.
Can also derive a separate preview from a previously integrated .blend.
Only static geometry/cameras. No internet, panorama textures, or building edits.
"""
import argparse
import gzip
import json
import math
from pathlib import Path
import random
import sys
import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent
LOD = HERE.parent if (HERE.parent / "build_east_gate.py").is_file() else HERE.parent / "cugb-campus-3d/lod"
sys.path[:0] = [str(LOD), str(LOD.parent)]
from build_blender import collection, mesh
from build_east_gate import Batches, noise_mat, rgb

TOUR = "https://www.cugb.edu.cn/pano/qjxy/b/"
TITLE = "12 · 中北路 | 摇篮路口至校史馆北 · 步行界面"
SEED = 6664835
ROAD = .057
DECK = .162
PI = math.pi
COS, SIN = math.cos, math.sin


def level(y, side):
    # Enlarge the dropped portion to meet the crossing, not the other way round.
    low = [(115, 124.75), (191.23, 195.29), (207.05, 211.62)]
    low.append((193.35, 199.09) if side < 0 else (198.18, 202.98))
    d = min(max(0., lo-y, y-hi) for lo,hi in low)
    t = min(1., d/1.52)
    return .060 + (DECK-.060)*t*t*(3-2*t)


def cross_section(polygon, ordinate, axis=1):
    hits = []
    for p,q in zip(polygon, polygon[1:]+polygon[:1]):
        a,b = p[axis],q[axis]
        if min(a,b) <= ordinate < max(a,b):
            hits.append(p[1-axis] + (q[1-axis]-p[1-axis]) * ((ordinate-a)/(b-a)))
    if len(hits)<2:
        raise ValueError(("No cross section",ordinate))
    return min(hits),max(hits)


class Street:
    def __init__(self,data):
        road = data['road_surfaces']
        self.axis = next(x['polygon'][0] for x in road if x['key']=='w136728280')
        self.cross = next(x['polygon'][0] for x in road if x['key']=='w244249229')
        self.front = next(b["polygon"][0] for b in data["buildings"] if b['archive_code']=='B065')
        self.west = next(x['polygon'][0] for x in road if x['key']=='w544569991')
        self.east = next(x['polygon'][0] for x in road if x['key']=='w980542748')
        assert abs(self.x(160,1)-133.475)<.04
        assert abs(self.x(160,-1)-127.975)<.04

    def x(self,y,side):
        return cross_section(self.axis,y)[side>0]

    def outside(self,y,side):
        if side<0:
            return self.x(y,side)-6.76
        if 159.427<=y<195.684:
            return cross_section(self.front,y)[0]
        return max(140.322, min(141.053,141.053-.0201616*(y-159.427)))

    def corner(self,side,dy,theta,radius=2.04):
        # Intersect the two measured skew edges rather than a rectangular proxy.
        x,y=130.72,119.6
        for _ in range(4):
            x=self.x(y,side)+side*radius*(1-SIN(theta))
            y=cross_section(self.cross,x,0)[dy>0]+dy*radius*(1-COS(theta))
        return x,y

    def span(self,side):
        cross = self.west if side<0 else self.east
        lo,hi = cross_section(cross,130.72+side*2.75,0)
        return [(self.corner(side,1,PI/2)[1],lo-.065),(hi+.065,211.48)]


def pavers(name,c0,c1,width,depth,seam,off):
    mat = noise_mat("中北 · "+name,c0,c1,.82,3.8,92,.0029)
    tree=mat.node_tree
    position=next(n for n in tree.nodes if n.type=='NEW_GEOMETRY')
    bsdf=tree.nodes.get("Principled BSDF")
    base=bsdf.inputs["Base Color"].links[0].from_socket
    tile=tree.nodes.new("ShaderNodeTexBrick")
    tile.offset=off
    tile.offset_frequency=2
    tile.inputs["Scale"].default_value=1
    tile.inputs["Brick Width"].default_value=width
    tile.inputs["Row Height"].default_value=depth
    tile.inputs["Mortar Size"].default_value=seam
    tile.inputs["Mortar Smooth"].default_value=.0033
    tile.inputs["Color1"].default_value=rgb("f7f7f5")
    tile.inputs["Color2"].default_value=rgb("dedfdc")
    tile.inputs["Mortar"].default_value=rgb("858887")
    tree.links.new(position.outputs["Position"],tile.inputs["Vector"])
    tint=tree.nodes.new("ShaderNodeMixRGB")
    tint.blend_type="MULTIPLY"
    tint.inputs[0].default_value=.87
    tree.links.new(base,tint.inputs[1])
    tree.links.new(tile.outputs["Color"],tint.inputs[2])
    tree.links.new(tint.outputs[0],bsdf.inputs["Base Color"])
    old=bsdf.inputs["Normal"].links[0].from_socket
    joint=tree.nodes.new("ShaderNodeBump")
    joint.inputs['Strength'].default_value=.55
    joint.inputs['Distance'].default_value=.006
    tree.links.new(tile.outputs["Fac"],joint.inputs["Height"])
    joint.invert=True
    tree.links.new(old,joint.inputs["Normal"])
    tree.links.new(joint.outputs["Normal"],bsdf.inputs["Normal"])
    return mat


def palette():
    rows=[
        ("asphalt","中性沥青 · 粗细骨料","515452","939389",.89,4.,207,.0038),
        ("edge","压边旧沥青","3b403e","707372",.91,14,160,.004),
        ("grout","背衬与落灰灰缝","555851","858479",.89,26,112,.002),
        ("stone","斩面花岗石","949385","cecabf",.80,14,104,.004),
        ("stone2","浅暖色道牙","a19e93","d3cec1",.81,9,95,.004),
        ("stone3","深色端石","82857e","bab9ad",.83,7,86,.005),
        ("bark","灰褐色粗树皮","35322b","80745c",.91,9,120,.019),
        ("lime","树干石灰水","9d9b88","e4e1cb",.91,10,107,.015),
        ("dirt","树穴内沉土","332d24","67583e",.96,5.3,124,.011),
        ("lawn","疏林下的草坪","506034","899050",.93,3.5,120,.009),
        ("rail","阳极白护栏","a0a5a7","dbded8",.51,13,120,.001),
        ("blue","蓝色反光带","194580","487bb3",.49,18,94,.001),
        ("yellow","褪色路沿黄线","b08522","edcd72",.72,11,180,.002),
        ("red","短柱反光贴","961f16","e3623a",.47,9,120,.001),
        ("dark","底座黑橡胶","242730","414341",.84,14,110,.0015),
        ("steel","井盖氧化铸铁","4a4c4a","8b8478",.74,11,175,.003),
        ("rim","浅色拉丝金属","727674","b4b6b4",.39,9,125,.001)]
    m={k:noise_mat("中北 · "+n,a,b,r,s,g,h,.45 if k in ("steel","rim") else 0)
       for k,n,a,b,r,s,g,h in rows}
    m["walk"]=pavers("灰米色人行方砖","a4a08e","c8c3ae",.395,.395,.0035,0.)
    m["apron"]=pavers("馆前冷灰铺装","969796","c2bfba",.79,.40,.003,.5)
    m["kerb"]=pavers("紧铺小条石","858378","bcb9ac",.29,.147,.003,.5)
    # Fade the local wearing layer back to the old 3D substrate at both ends.
    asphalt=m["asphalt"].node_tree
    nodes=asphalt.nodes
    links=asphalt.links
    pos=next(n for n in nodes if n.type=="NEW_GEOMETRY")
    channel=nodes.new("ShaderNodeSeparateXYZ")
    links.new(pos.outputs["Position"],channel.inputs[0])
    bs=nodes.get("Principled BSDF")
    for a,b in ((118.,139.),(212.,205.)):
        taper=nodes.new("ShaderNodeMapRange")
        taper.inputs["From Min"].default_value=a
        taper.inputs["From Max"].default_value=b
        taper.clamp=True
        links.new(channel.outputs["Y"],taper.inputs["Value"])
        old=bs.inputs["Base Color"].links[0].from_socket
        blend=nodes.new("ShaderNodeMixRGB")
        blend.inputs[1].default_value=rgb("414242")
        links.new(taper.outputs[0],blend.inputs[0])
        links.new(old,blend.inputs[2])
        links.new(blend.outputs[0],bs.inputs["Base Color"])
    for n,(a,b) in enumerate([("426626","88ae48"),("45762c","9ac94f"),
                              ("597a25","afce57"),("385126","75904d")]):
        mat=noise_mat("中北 · 透光阔叶 "+str(n+1),a,b,.73,6,60,.00045)
        nt=mat.node_tree
        bs=nt.nodes.get("Principled BSDF")
        bs.inputs["Specular IOR Level"].default_value=.21
        trans=nt.nodes.new("ShaderNodeBsdfTranslucent")
        nt.links.new(bs.inputs["Base Color"].links[0].from_socket,trans.inputs["Color"])
        mix=nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value=.24
        nt.links.new(bs.outputs[0],mix.inputs[1])
        nt.links.new(trans.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],nt.nodes.get("Material Output").inputs["Surface"])
        # Approximate partial transmission through thin, overlapping foliage.
        # Only shadow rays use this simplified filter; direct silhouette is geometric.
        shadow=nt.nodes.new("ShaderNodeLightPath")
        clear=nt.nodes.new("ShaderNodeBsdfTransparent")
        clear.inputs["Color"].default_value=(.30,.48,.20,1)
        filt=nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(shadow.outputs["Is Shadow Ray"],filt.inputs[0])
        nt.links.new(mix.outputs[0],filt.inputs[1])
        nt.links.new(clear.outputs[0],filt.inputs[2])
        nt.links.new(filt.outputs[0],nt.nodes.get("Material Output").inputs["Surface"])
        m["leaf"+str(n)]=mat
    return m


def strip(q,name,mat,v):
    # Upward-facing sloping quad, independent of the direction of travel.
    area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(v,v[1:]+v[:1]))
    if abs(area)<.0000001:return
    q.surf(name,mat,v,[(0,1,2,3) if area>0 else (3,2,1,0)])


def block(q,name,mat,a,b,side):
    # Chamfer the exposed edge instead of giving the pedestrian ramp a sharp lip.
    def profile(p):
        x,y,h=p
        return [(x+side*u,y,z) for u,z in ((0,-.026),(.204,-.026),(.204,h),
                                             (.013,h),(0,h-.011))]
    v=profile(a)+profile(b)
    f=[(4,3,2,1,0),(5,6,7,8,9)]+[(i,(i+1)%5,5+(i+1)%5,i+5) for i in range(5)]
    q.surf(name,mat,v,[p[::-1] for p in f] if side==1 else f)


def open_junction(scene):
    # The original 9 m long Yaolan curbs crossed both lanes at the junction.
    # Keep every other disconnected prism, removing only 3 at each edge.
    ob=next(o for o in scene.objects if o.name.startswith('路沿石 · 与地图道路轮廓一致'))
    if ob.get("中北路留口"):return
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    discard=[]
    for face in bm.faces:
        p=face.calc_center_median()
        if face.normal.z>.98 and 117<p.x<144 and 116.0<p.y<123.1:
            discard.extend(face.verts)
            for vert in face.verts:
                discard.extend(e.other_vert(vert) for e in vert.link_edges)
    discard=list(set(discard))
    if len(discard)!=48:
        bm.free()
        raise ValueError(f"Original curb geometry changed: {len(discard)} vertices; review before editing")
    bmesh.ops.delete(bm,geom=discard,context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    ob["中北路留口"]="只把横穿中北路的两侧各三段旧条石替换为圆角坡口；其余不变。"


def junction(q,m,s):
    for side in (-1,1):
        end=117 if side<0 else 144
        for dy in (-1,1):
            points=[s.corner(side,dy,j*PI/32) for j in range(17)]
            ax,ay=points[0]
            by=cross_section(s.cross,end,0)[dy>0]
            # Restore the approaches with a gradual descent.
            for i in range(12):
                def sample(t):
                    x=end+(ax-end)*t
                    y=cross_section(s.cross,x,0)[dy>0]
                    return x,y,.060+.158*max(0,1-1.41*t)
                a,b=sample(i/12),sample((i+1)/12)
                v=[(x,y+dy*u,z) for x,y,h in (a,b) for u,z in
                   ((-.099,-.021),(.104,-.021),(.104,h),(-.099,h))]
                f=[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,4+(j+1)%4,j+4) for j in range(4)]
                q.surf("摇篮路 · 降坡压边",m["stone2"],v,
                       [p[::-1] for p in f] if (b[0]-a[0])*dy>0 else f)
            bx,by=points[-1]
            # Recessed fan stitches together the curved stone and the pavement.
            far=s.outside(by,side)
            for i,(a,b) in enumerate(zip(points,points[1:])):
                def c(point,t):
                    x,y=point
                    d=math.hypot(x-ax,y-by)
                    return (x+t*(ax-x)/d,y+t*(by-y)/d,.060)
                strip(q,"转角扇形收边",m["stone" if i%4 else "stone2"],
                      [c(a,0),c(b,0),c(b,.204),c(a,.204)])
                v=[c(a,.204),c(b,.204),(ax,by,.060)]
                cr=(Vector(v[1])-Vector(v[0])).cross(Vector(v[2])-Vector(v[0]))
                q.surf("转角扇形地砖",m["walk"],v,[(0,1,2) if cr.z>0 else (0,2,1)])
            strip(q,"摇篮路口 · 接驳平坡",m["walk"],
                  [(ax,ay,.060),(far,cross_section(s.cross,far,0)[dy>0],.060),
                   (far,by,.060),(ax,by,.060)])
            # Fill the inside of the turn at road grade. The curved stones sit above.
            strip(q,"内转角底层",m["asphalt"],[(ax,ay,.0549),(bx,ay,.0549),
                                            (bx,by,.0549),(ax,by,.0549)])


def ground(scene,q,m,s):
    open_junction(scene)
    junction(q,m,s)
    rows=sorted(set([*range(118,213),119.537,119.600,119.631,196.141,196.176,196.249,200.412,200.556]))
    for a,b in zip(rows,rows[1:]):
        for lo,hi,mt,name in ((0,.135,"edge","压边骨料带"),(.135,5.365,"asphalt","路面细骨料"),
                              (5.365,5.5,"edge","压边骨料带")):
            strip(q,"中北路 · "+name,m[mt],[(s.x(t,-1)+(s.x(t,1)-s.x(t,-1))*u/5.5,t,ROAD)
                 for t,u in ((a,lo),(a,hi),(b,hi),(b,lo))])
    rng=random.Random(SEED+10)
    for side in (-1,1):
        prefix="西侧 · " if side<0 else "东侧 · "
        for start,end in s.span(side):
            n=math.ceil((end-start)/.91)
            split=sorted(set([start+i*(end-start)/n for i in range(n+1)]+[
                t for t in (159.427,195.684,196.141,196.176,196.249,200.412,200.556) if start<t<end]))
            for a,b in zip(split,split[1:]):
                x0,x1=s.x(a,side),s.x(b,side)
                h0,h1=level(a,side),level(b,side)
                far0,far1=s.outside(a,side),s.outside(b,side)
                t=min(.003,(b-a)*.052)
                col=rng.choice(("stone","stone","stone","stone2","stone3"))
                block(q,prefix+"倒角分块缘石",m[col],(x0,a+t,h0),(x1,b-t,h1),side)
                block(q,prefix+"深色伸缩缝",m["grout"],(x0+side*.003,a,h0-.004),
                      (x1+side*.003,b,h1-.004),side)
                def tile(name,ma,o0,o1,u0,u1,ha,hb,za,zb):
                    strip(q,prefix+name,m[ma],[(o0,a,ha),(o1,b,hb),(u1,b,zb),(u0,a,za)])
                tile("收边砖","kerb",x0+side*.204,x1+side*.204,x0+side*.503,x1+side*.503,h0,h1,h0,h1)
                def rear(t,h):
                    if side<0 or t<127 or t>198.50:return h
                    return max(h,.060+(DECK-.060)*min(1.,(198.50-t)/2.4))
                hz0,hz1=rear(a,h0),rear(b,h1)
                tile("日常步道","walk",x0+side*.503,x1+side*.503,x0+side*3.37,x1+side*3.37,h0,h1,hz0,hz1)
                tile("馆前接入铺面" if side==1 else "林下步道","apron" if side==1 else "walk",
                     x0+side*3.37,x1+side*3.37,far0,far1,hz0,hz1,hz0,hz1)
                # Lower the outer skirt into the old ground, retaining the building.
                q.surf(prefix+"地面侧收口",m["stone3"],[(far0,a,hz0),(far1,b,hz1),
                           (far1,b,-.024),(far0,a,-.024)],[(3,2,1,0) if side>0 else (0,1,2,3)])
                if side<0 and 125<a<192:
                    # Narrow strip of green beside the building-side grove, not a new park.
                    tile("树下疏草","lawn",far0,far1,112.24,112.24,.050,.050,.026,.026)
            for y,adj in ((start,.003),(end,-.003)):
                a,b=s.x(y,side),s.outside(y,side)
                q.surf(prefix+"步道端口",m["stone3"],[(a,y,.060),(b,y,.060),(b,y,-.022),(a,y,-.022)],
                       [(0,1,2,3) if side*adj>0 else (3,2,1,0)])
    # Short faded side paint at the two crossings, no change to zebra stripes.
    for side in (-1,1):
        for a,b in ((187.,190.75),(203.70,206.57)):
            strip(q,"过街旁旧黄边",m["yellow"],[(s.x(t,side)-side*u,t,.061)
                  for t,u in ((a,.17),(b,.17),(b,.254),(a,.254))])



def shorten_barrier(scene):
    """Open the gap in front of the doorway shown on the left face of 083."""
    # refine_zhongbei uses isolated 1 m prisms; the separate northern rail stays.
    for key in ("慢行低护栏 · 边线","慢行低护栏 · 下边","慢行低护栏 · 立柱","护栏蓝漆底段"):
        obj=scene.objects.get(key)
        if obj is None or obj.get("馆前留口"):continue
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        discard=set()
        for face in bm.faces:
            p=face.calc_center_median()
            if face.normal.z>.98 and 167.97<p.y<183.01 and 132.9<p.x<133.52:
                discard.update(face.verts)
                discard.update(e.other_vert(v) for v in face.verts for e in v.link_edges)
        if len(discard)!=15*8:
            bm.free()
            raise ValueError(f"Original handrail changed: {obj.name}, check before cutting")
        bmesh.ops.delete(bm,geom=list(discard),context='VERTS')
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
        obj["馆前留口"]="仅原护栏 y=168–183 的 15 米，西立面大门前留出平坡开口。"


def bicycle_bay(q,m,s):
    """Compact bicycle silhouettes along the side street, per 082 and 081."""
    # Extend the sidewalk into the observed parking recess. No motor traffic
    # or assumed bike markings. Do not let bicycle tires float above the slabs.
    for a,b in ((198.73,199.09),(199.09,200.55),(200.55,202.96)):
        strip(q,"支路旁停车凹位 · 方砖",m["walk"],
            [(s.outside(a,-1),a,level(a,-1)),(s.outside(b,-1),b,level(b,-1)),
             (111.8,b,level(b,-1)),(111.8,a,level(a,-1))])
    rng=random.Random(SEED+4)
    for i in range(8):
        px=113.25+i*.86
        py=201.76+rng.uniform(-.08,.14)
        ang=1.35+rng.uniform(-.10,.21)
        detail=("rim","blue","dark","rail","red","dark","steel","blue")[i]
        sn,cs=SIN(ang),COS(ang)
        def pos(x,y,z):
            return (px+x*cs-y*sn,py+x*sn+y*cs,z+DECK)
        def rod(key,a,b,r,ma,n=6):
            q.tube(key,m[ma],pos(*a),pos(*b),r,r,n)
        for axle in (-.495,.495):
            for j in range(20):
                u,v=j*PI/10,(j+1)*PI/10
                def rim(t,r):return (axle+r*COS(t),0,.322+r*SIN(t))
                rod("非机动车 · 外胎",rim(u,.303),rim(v,.303),.019,"dark")
                rod("非机动车 · 铝圈",rim(u,.278),rim(v,.278),.008,"rim",4)
                if j%2==0:rod("非机动车 · 辐条",(axle,0,.322),rim(u,.276),.0024,"rim",3)
            rod("非机动车 · 轮毂",(axle,-.05,.322),(axle,.05,.322),.031,"steel")
        for a,b in [
            ((-.495,0,.322),(-.18,0,.738)),((-.495,0,.322),(-.05,0,.275)),
            ((-.05,0,.275),(-.18,0,.738)),((-.05,0,.275),(.375,0,.661)),
            ((-.178,0,.706),(.36,0,.738)),((.36,0,.738),(.495,0,.322)),
            ((.36,0,.738),(.309,0,.964))]:
            rod("非机动车 · 车架",a,b,.021,detail)
        rod("非机动车 · 车撑",(-.16,0,.28),(-.32,-.13,.009),.009,"steel")
        rod("非机动车 · 车把",(.309,-.25,.964),(.309,.25,.964),.017,"rim")
        for k in (-1,1):
            rod("非机动车 · 握把",(.309,k*.141,.964),(.282,k*.25,.978),.023,"dark")
            rod("非机动车 · 脚踏",(-.05,0,.275),(-.05+k*.097,k*.097,.275+k*.069),.014,"steel")
        rod("非机动车 · 鞍座管",(-.18,0,.738),(-.204,0,.829),.016,"rim")
        q.ellipsoid("非机动车 · 鞍座",m["dark"],*pos(-.206,0,.834),.065,.119,.033,8,4)


def preview_filter(scene):
    # Offline Blender CPU builds can lack OIDN. Guide a small bilateral filter
    # by first-hit diffuse colour for optional stills only; never save it in the model.
    scene.use_nodes=True
    scene.view_layers[0].use_pass_diffuse_color=True
    nt=scene.node_tree
    nt.nodes.clear()
    inputs=nt.nodes.new("CompositorNodeRLayers")
    den=nt.nodes.new("CompositorNodeBilateralblur")
    den.iterations=1
    den.sigma_space=.69
    den.sigma_color=.055
    output=nt.nodes.new("CompositorNodeComposite")
    nt.links.new(inputs.outputs["Image"],den.inputs["Image"])
    nt.links.new(inputs.outputs["DiffCol"],den.inputs["Determinator"])
    nt.links.new(den.outputs[0],output.inputs["Image"])


# 083/b and 081/l: horizontal reading order in each approach lane.
# Normalised manual paint outlines; no replacement font or rasterised text.
# Values are handwritten design coordinates in a 100 x 100 local square, y up.
STENCIL={
'礼':[
 [(13,89),(22,96),(37,82),(28,74)],
 [(3,72),(43,72),(43,63),(34,50),(23,38),(6,24),(0,34),(15,47),(27,61),(3,61)],
 [(19,44),(31,54),(31,3),(19,3)],
 [(28,44),(35,52),(49,38),(42,29)],
 [(53,94),(66,94),(66,20),(68,17),(80,17),(83,19),(85,35),(97,32),(95,15),(92,9),(86,6),(63,6),(56,9),(53,16)]],
'让':[
 [(8,86),(17,95),(36,80),(28,70)],
 [(2,61),(29,61),(29,26),(41,36),(46,25),(23,6),(15,13),(17,20),(17,50),(2,50)],
 [(54,94),(67,94),(67,61),(92,61),(92,49),(67,49),(67,18),(97,18),(97,6),(36,6),(36,18),(54,18)]],
'行':[
 [(26,96),(38,89),(27,76),(8,63),(1,73),(17,84)],
 [(30,72),(40,66),(29,50),(29,3),(17,3),(17,37),(7,29),(1,40),(17,54)],
 [(46,89),(92,89),(92,78),(46,78)],
 [(41,63),(98,63),(98,51),(81,51),(81,14),(78,7),(72,4),(53,4),(50,16),(66,16),(68,18),(68,51),(41,51)]],
'人':[
 [(42,94),(56,94),(54,65),(49,45),(40,29),(28,16),(11,3),(1,13),(18,25),(30,39),(38,56),(41,71)],
 [(52,69),(62,48),(72,34),(83,23),(99,14),(90,3),(72,15),(59,30),(49,47),(46,58)]]}


def lettering(q,white,x0,y0,direction):
    from mathutils.geometry import tessellate_polygon
    def world(u,v,dz=.068):
        return (x0+direction*u,y0+direction*v,dz)
    for i,(char,parts) in enumerate(STENCIL.items()):
        for n,outline in enumerate(parts):
            # The orthogonal design stretches in the travel direction like the photographed paint.
            v=[world(.55+i*.371+(x-50)*.00317,(y-50)*.0064,.068+.00018*n) for x,y in outline]
            vec=[Vector(p) for p in v]
            if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(v,v[1:]+v[:1]))<0:
                v.reverse();vec.reverse()
            triangles=tessellate_polygon([vec])
            assert len(triangles)==len(v)-2, char
            q.surf("过街白漆 · "+("北向" if direction>0 else "南向")+" · "+char,white,v,triangles)
    # White side line and bicycle, visible on the right of the 083 approach.
    def paint(a,b,width,label):
        p=world(*a);t=world(*b)
        q.between(label,white,p,t,width,.0012)
    paint((1.872,-.684),(1.872,.649),.077,"非机动车白色短分隔")
    if direction<0:return
    def wheel(v):
        for j in range(22):
            def point(t):return (2.282+.109*COS(t),v+.147*SIN(t))
            paint(point(j*PI/11),point((j+1)*PI/11),.023,"非机动车白漆 · 双轮")
    wheel(-.202);wheel(.202)
    a=(2.28,-.202);b=(2.28,.202);c=(2.315,-.036);d=(2.174,-.065);e=(2.159,.135)
    for u,v in [(a,c),(c,d),(a,d),(c,e),(d,e),(b,e),(e,(2.137,.204)),
                ((2.137,.204),(2.182,.242)),((2.137,-.094),(2.137,-.018)),((2.137,-.065),d)]:
        paint(u,v,.026,"非机动车白漆 · 车架")


def corrected_markings(scene,q,s,m):
    white=bpy.data.materials["中北路旧交通白漆"]
    yellow=bpy.data.materials["中北路双黄交通漆"]
    black=bpy.data.materials["橡胶减速带暗块"]
    # Move only the misplaced southern bump off the side street. The existing
    # crosswalk strips themselves are never regenerated or duplicated.
    bump=[o for o in scene.objects if o.name.startswith("橡胶减速带 · 黄黑分块")]
    assert len(bump)==2
    for ob in bump:
        ob.data.materials[0]=black
        for v in ob.data.vertices:
            if v.co.y<200:
                v.co.y-=6.41
        ob.data.update()
        # Each original stud is a disconnected 8-vertex prism.
        for face in ob.data.polygons:
            if face.normal.z<.99:continue
            x,y,z=face.center
            for k in range(-2,3):
                q.box("橡胶减速带 · 每块五枚黄嵌条",yellow,x,y+k*.068,z+.0008,.212,.054,.0016,-.019)
            for sign in (-1,1):
                for j in (-1,1):
                    xx=x+sign*.133;yy=y+j*.109
                    q.tube("橡胶减速带 · 锚固点",m["dark"],(xx,yy,z),(xx,yy,z+.002),.009,.009,6)
    # At 082/f and 082/b, blue and yellow triangles are on the *inside*
    # of the pair of crossings. Recut existing trim; do not add another strip.
    old=[o for o in scene.objects if o.name.startswith("全景可见蓝黄白小格收边")]
    assert len(old)==3
    for ob in old:
        colour=ob.data.materials[0]
        verts=[];faces=[]
        for y,d in ((194.78,1),(207.42,-1)):
            x=sum(cross_section(s.axis,y))*.5
            for i in range(8):
                xx=x+(i-3.5)*.66
                a=(xx-.326,y,.073);b=(xx+.326,y,.073)
                c=(xx,y+d*.29,.073)
                mid=(xx,y,.073)
                if colour.name.startswith("过街收边蓝"):
                    poly=[a,mid,c]
                elif colour==yellow:
                    poly=[mid,b,c]
                else:
                    poly=[(xx-.033,y+.009*d,.0735),(xx+.033,y+.009*d,.0735),c]
                k=len(verts)
                verts+=poly
                faces.append((k,k+1,k+2) if d==1 else (k,k+2,k+1))
        ob.data.clear_geometry()
        ob.data.from_pydata(verts,[],faces)
        ob.data.update()
    for a,b in ((185.6,191.65),(210.55,213.5)):
        for side in (-1,1):
            for off,width,mat,z in ((.105,.117,yellow,.067),(.29,.107,white,.068)):
                strip(q,"中心漆 · 衔接至过街",mat,
                      [(sum(cross_section(s.axis,t))*.5+side*off+j*width/2,t,z)
                       for t,j in ((a,-1),(a,1),(b,1),(b,-1))])
    for y,d in ((191.,1),(211.39,-1)):
        lettering(q,white,sum(cross_section(s.axis,y))*.5,y,d)


def guardrails(q,m,s):
    # 084 shows the white bars and blue sleeve, 083 shows weighted feet.
    for side,start,end,existing in ((-1,129,188,False),(1,129,142,False),(1,143,168,True)):
        for y in range(start,end):
            xa=s.x(y,side)-side*.20
            xb=s.x(y+1,side)-side*.20
            if not existing:
                for z,h in ((.48,.046),(.17,.037)):
                    q.between("慢行栏杆 · 接续段",m["rail"],(xa,y,z),(xb,y+1,z),.035,h)
                q.box("慢行栏杆 · 竖向接续",m["rail"],xa,y,.28,.044,.046,.44)
                q.box("慢行栏杆 · 蓝漆接续",m["blue"],xa,y,.21,.049,.048,.127)
            for j in (.25,.50,.75):
                x=xa+j*(xb-xa)
                q.box("慢行栏杆 · 分隔竖管",m["rail"],x,y+j,.325,.024,.028,.304)
                q.box("慢行栏杆 · 蓝短套",m["blue"],x,y+j,.259,.026,.030,.12)
        for y in sorted(set([*range(start,end,3),end])):
            x=s.x(y,side)-side*.20
            q.box("护栏脚 · 防滑座",m["dark"],x,y,.073,.303,.244,.032)
            q.box("护栏脚 · 叠座",m["dark"],x,y,.104,.171,.194,.034)
            q.box("护栏脚 · 暖白节柱",m["rail"],x,y,.321,.082,.079,.454)
            q.box("护栏脚 · 红色反光片",m["red"],x,y,.463,.085,.082,.05)
            q.ellipsoid("护栏脚 · 弧形顶帽",m["rail"],x,y,.55,.055,.054,.045,8,4)
    # Deliberately leave the photo's open museum door zone unobstructed.


def accessories(q,m,s):
    # Specific small items visible on 082, not a generic street-furniture pack.
    for y in (194.79,197.45):
        q.ellipsoid("西侧支路 · 两颗圆墩",m["stone"],123.55,y,.364,.316,.316,.316,20,13)
        q.tube("西侧支路 · 圆墩底座",m["stone3"],(123.55,y,.02),(123.55,y,.127),.205,.205,16)
    for y in (198.13,199.04,201.89,202.63):
        x=s.x(y,1)+1.41
        for a,b,key in ((.052,.215,"yellow"),(.215,.321,"red"),(.321,.400,"yellow"),(.400,.418,"stone2")):
            q.tube("东侧支路 · 黄红短柱",m[key],(x,y,a),(x,y,b),.108,.106,12)
    for x,y in ((132.83,184.13),(132.22,200.62),(129.68,123.79)):
        q.tube("细石沥青 · 圆形铸铁盖边",m["dark"],(x,y,.0574),(x,y,.0595),.325,.325,32)
        q.tube("细石沥青 · 圆形铸铁盖",m["steel"],(x,y,.0595),(x,y,.061),.302,.302,32)
        for n in range(-6,7):
            d=n*.039
            w=math.sqrt(.271**2-d*d)
            q.box("铸铁面防滑纹",m["edge"],x+d,y,.0622,.006,2*w,.0022)
            q.box("铸铁面防滑纹",m["edge"],x,y+d,.0622,2*w,.006,.0023)


def spray(group,m,index):
    """One small, folded leaf rosette shared by the living canopy instances."""
    rng=random.Random(SEED+100+index)
    # Keep the emitter's source inside the trunk; Object Info supplies its
    # original mesh in local space, not its world transform.
    verts=[];faces=[];material=[]
    for j in range(10):
        t=j*2.39996+rng.uniform(-.3,.3)
        r=rng.uniform(.17,.59)
        h=rng.uniform(-.221,.223)
        dx,dy=COS(t),SIN(t)
        for i in range(6):
            at=i/7+.25
            x=r*dx*at;y=r*dy*at
            z=h*at+rng.uniform(-.046,.035)
            ang=t+(-1 if i%2 else 1)*rng.uniform(.31,1.84)
            l=rng.uniform(.119,.221);b=l*rng.uniform(.21,.42)
            slope=rng.uniform(-.63,.82)
            a=len(verts)
            colour=rng.choice([(index+1)%4,index,index,index,0,1,2,3])
            # Five-point silhouette and central crease catch the sun from both sides.
            for u,v,w in ((0,0,0),(.46,-1,.04),(1,0,-.11),(.46,1,.04),(.46,0,.149)):
                verts.append((x+l*u*COS(ang)-b*v*SIN(ang),y+l*u*SIN(ang)+b*v*COS(ang),z+l*(slope*u+w)))
            faces.extend([(a,a+1,a+4),(a+4,a+1,a+2),(a+2,a+3,a+4),(a+4,a+3,a)])
            material.extend([colour]*4)
    obj=mesh("枝梢叶片 · 可编辑母版 %02d"%(index+1),verts,faces,group,[m["leaf"+str(k)] for k in range(4)])
    for p,c in zip(obj.data.polygons,material):
        p.material_index=c
    obj.hide_render=True
    obj.hide_set(True)
    return obj


def sprig_nodes(template):
    g=bpy.data.node_groups.new(template.name+" · 叶簇分布","GeometryNodeTree")
    g.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry")
    g.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    n=g.nodes;l=g.links
    gi=n.new("NodeGroupInput");go=n.new("NodeGroupOutput")
    oi=n.new("GeometryNodeObjectInfo")
    oi.transform_space="ORIGINAL"
    oi.inputs["Object"].default_value=template
    inst=n.new("GeometryNodeInstanceOnPoints")
    l.new(gi.outputs["Geometry"],inst.inputs["Points"])
    l.new(oi.outputs["Geometry"],inst.inputs["Instance"])
    gi.location=(-360,280);oi.location=(-360,70)
    for k,name in enumerate(("Scale","Rotation")):
        node=n.new("GeometryNodeInputNamedAttribute")
        node.data_type="FLOAT_VECTOR"
        node.inputs["Name"].default_value="twig_"+name.lower()
        l.new(node.outputs["Attribute"],inst.inputs[name])
        node.location=(-360,-190-180*k)
    go.location=(260,40)
    l.new(inst.outputs["Instances"],go.inputs["Geometry"])
    return g


def leaves(group,graph,pts,name,rng):
    data=bpy.data.meshes.new(name)
    data.from_pydata([tuple(p) for p,s in pts],[],[])
    a=data.attributes.new("twig_scale","FLOAT_VECTOR","POINT")
    a.data.foreach_set("vector",[k for p,s in pts for k in (s,s*rng.uniform(.75,1.26),s*rng.uniform(.71,1.15))])
    b=data.attributes.new("twig_rotation","FLOAT_VECTOR","POINT")
    b.data.foreach_set("vector",[k for _ in pts for k in (rng.uniform(-.72,.72),rng.uniform(-.64,.64),rng.uniform(-PI,PI))])
    obj=bpy.data.objects.new(name,data)
    group.objects.link(obj)
    obj.modifiers.new("可复用的阔叶枝梢","NODES").node_group=graph
    obj["编辑提示"]="点位置控制枝梢；twig_scale / twig_rotation 为点属性。"


def grove(group,m,s):
    rng=random.Random(SEED)
    graphs=[sprig_nodes(spray(group,m,k)) for k in range(4)]
    trunks=Batches(group)
    positions=[]
    for y in (129,136.5,143.4,151.5,158.7,166.4,174.8,182.1,189.0,203.1):
        positions.append((s.x(y,-1)-1.23,y,level(y,-1),rng.uniform(10.6,13.6),rng.uniform(3.34,4.25),True))
    for y in (130.4,138.7,147.8,156.5,164.8,174.7,183.3,190.2):
        positions.append((117.39+rng.uniform(-1.52,.94),y,.045,rng.uniform(9.4,13.1),rng.uniform(3.2,4.4),False))
    for y in (129.47,138.3,148.70,157.84,189.4,205.46):
        positions.append((s.x(y,1)+1.22,y,level(y,1),rng.uniform(8.1,10.5),rng.uniform(2.66,3.19),True))
    for ix,(x,y,z,h,rad,curbed) in enumerate(positions):
        if curbed:
            # Flush-to-paving tree wells. No extruded tree bed in the running lane.
            trunks.box("人行道树池 · 细边框",m["stone3"],x,y,z+.002,.998,1.296,.007)
            trunks.box("人行道树池 · 露土表面",m["dirt"],x,y,z+.006,.872,1.184,.006)
            for _ in range(36):
                u,v=rng.uniform(-.374,.374),rng.uniform(-.542,.542)
                if abs(u)+abs(v)<.26:continue
                trunks.ellipsoid("树穴 · 小卵石",m["grout"],x+u,y+v,z+.011,
                                  rng.uniform(.015,.045),.026,.012,6,3)
        # Seven trunk stations, unpainted bark above an irregular chalk skirt.
        pts=[];r0=h*rng.uniform(.012,.017)
        lean=Vector((rng.uniform(-.56,.56),rng.uniform(-.53,.53),0))
        axis=[Vector((x,y,z+f*h))+lean*f+Vector((.10*SIN(7*f+ix)*f,.154*SIN(3*f+ix)*f,0))
              for f in (0,.028,1.16/h,.26,.405,.573,.729,.858)]
        radii=[1.4,1.12,1,.93,.78,.56,.32,.14]
        for j,(a,b) in enumerate(zip(axis,axis[1:])):
            trunks.tube("行道树 · 刷白树干" if j<2 else "行道树 · 老树皮",
                        m["lime" if j<2 else "bark"],a,b,r0*radii[j],r0*radii[j+1],12)
        for j in range(21):
            t=2.399963*j+rng.uniform(-.43,.43)
            f=j/20
            k=int(f*3.99)
            start=axis[3+k].lerp(axis[4+k],f*3.99-k)
            direction=Vector((COS(t),SIN(t),0))
            width=rad*(.66+.41*SIN(PI*f))*(1-.29*f)*rng.uniform(.84,1.12)
            tip=start+width*direction+Vector((0,0,h*rng.uniform(.082,.173)))
            mid=start.lerp(tip,.46)+Vector((-SIN(t)*.137,COS(t)*.137,.27))
            r=r0*(.404-.239*f)
            trunks.tube("行道树 · 自然主叉",m["bark"],start,mid,r,r*.61,7)
            trunks.tube("行道树 · 自然主叉",m["bark"],mid,tip,r*.61,.014,6)
            for u in range(6):
                point=mid.lerp(tip,(u+.13)/6)
                th=t+(-1 if u%2 else 1)*rng.uniform(.58,1.70)
                twig=point+Vector((COS(th),SIN(th),rng.uniform(-.19,1.36)))*rng.uniform(.32,.81)
                trunks.tube("行道树 · 二次枝",m["bark"],point,twig,.024,.008,5)
                for _ in range(3):
                    p=point.lerp(twig,rng.uniform(.25,1.06))
                    p+=Vector((rng.uniform(-.195,.195),rng.uniform(-.18,.18),rng.uniform(-.19,.23)))
                    pts.append((p,rng.uniform(.67,1.27)))
        for _ in range(48):
            pts.append((axis[-1]+Vector((rng.gauss(0,.48),rng.gauss(0,.48),rng.uniform(-.05,1.12))),rng.uniform(.67,1.04)))
        leaves(group,graphs[ix%4],pts,"中北路 · 林冠 %02d"%(ix+1),rng)
    for obj in trunks.flush():
        if obj.name.startswith("行道树"):
            for p in obj.data.polygons:
                if len(p.vertices)==4:p.use_smooth=True
    group["行道树数量"]=len(positions)


def camera(group,name,eye,target,lens):
    cam=bpy.data.cameras.new(name)
    cam.lens=lens;cam.clip_end=1900;cam.sensor_width=36
    ob=bpy.data.objects.new(name,cam)
    group.objects.link(ob)
    ob.location=eye
    ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return ob


def refine_zhongbei_walk(scene,parent,data):
    if any(c.name==TITLE for c in parent.children):
        raise ValueError("The street is already present. Rebuild from the base or use --inspect.")
    col=collection(TITLE,parent)
    col["官方全景"]=TOUR
    col["参考视点"]="085/084/083/082/081（场景 6664833–6664837）"
    col["建模边界"]="保留地图道路、原过街与楼栋；开通横穿交叉口的原路缘，实景参照下理想化补齐植物和步道，尺寸非测绘。"
    s=Street(data);m=palette()
    pavement=collection("步道 · 缘石与校史馆衔接",col)
    q=Batches(pavement)
    ground(scene,q,m,s)
    q.flush()
    fixtures=collection("分隔栏与路边细节",col)
    q=Batches(fixtures)
    shorten_barrier(scene)
    guardrails(q,m,s)
    bicycle_bay(q,m,s)
    accessories(q,m,s)
    q.flush()
    paint=collection("校史馆两处过街 · 路字和细部",col)
    paint["参照"]="083/b、081/l 与 081/d、082/f、082/b；路漆字体为独立轮廓估绘，不用系统字库。"
    q=Batches(paint)
    corrected_markings(scene,q,s,m)
    q.flush()
    plants=collection("中北路行道树 · 叶片母版和实体分叉",col)
    grove(plants,m,s)
    c=collection("中北路 · 静态观察",col)
    views={
      "marking":camera(c,"中北路 · 礼让行人",(131.86,186.97,2.82),(131.88,191.54,0),39),
      "street":camera(c,"中北路 · 林荫步道",(130.81,181.20,1.65),(126.15,157.11,3.35),30),
      "front":camera(c,"中北路 · 西侧树荫",(124.54,140.16,1.66),(125.32,174.01,2.89),32),
      "branch":camera(c,"中北路 · 支路转角",(128.54,201.69,1.72),(119.76,197.68,2.29),24),
    }
    scene["中北路步道依据"]=col["参考视点"]
    scene["中北路标线依据"]="083、081 过街白漆与非机动车符号；手工轮廓近似，非标准字体。"
    return views


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base",type=Path,default=LOD/"campus-finish/cugb-campus-integrated.blend")
    parser.add_argument("--layers",type=Path,default=LOD/"conference-east/scope-layers.json.gz")
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--views",nargs="*",default=[],choices=["street","front","branch","junction","marking"])
    parser.add_argument("--width",type=int,default=1080)
    parser.add_argument("--samples",type=int,default=32)
    parser.add_argument("--inspect",action="store_true")
    a=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    data=json.load(gzip.open(a.layers,'rt'))
    bpy.ops.wm.open_mainfile(filepath=str(a.base.resolve()))
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    a.out.mkdir(parents=True,exist_ok=True)
    parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
    if a.inspect:
        views={k:scene.objects["中北路 · "+v] for k,v in
               [("street","林荫步道"),("front","西侧树荫"),("branch","支路转角"),("marking","礼让行人")]}
    else:
        views=refine_zhongbei_walk(scene,parent,data)
        target=a.out.resolve()/"street-study.blend"
        if target==a.base.resolve():raise ValueError("Do not overwrite the input file.")
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    views["junction"]=scene.objects["中北路 · 静态过街"]
    if a.views:
        preview_filter(scene)
        scene.render.film_transparent=False
        scene.render.resolution_x=a.width
        scene.render.resolution_y=round(a.width/1.5)
        scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='JPEG'
        scene.render.image_settings.quality=96
        scene.cycles.samples=a.samples
        scene.cycles.use_denoising=False
        for key in a.views:
            scene.camera=views[key]
            scene.render.filepath=str(a.out.resolve()/(key+".jpg"))
            bpy.ops.render.render(write_still=True,scene=scene.name)


if __name__=="__main__":main()
