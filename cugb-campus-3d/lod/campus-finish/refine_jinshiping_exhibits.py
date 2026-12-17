"""Editable stone exhibits on Jinshiping, from eight named CUGB panorama stations."""
from math import atan, cos, pi, sin, tau
from random import Random

import bpy
from mathutils import Matrix, Vector

COL = "金石坪 · 图书馆南侧标本序列"
SOURCE = "https://www.cugb.edu.cn/pano/qjxy/b/"
ROOT = "金石坪 · 051现状环境"
X0, SLOPE = 247.49, .034
ANG = atan(SLOPE)
# Site IDs, material names, and east-to-west order from official tour hotspots.
# X positions are road-referenced fits, not mapped coordinates from surveyed points.
# Row: station, name, English label, center X, rock width/depth/height, red base
# width/depth, in-plane rotation, rock colors (dark, main, line/patch).
SITES = (
    (47, "锑铅锌矿石", "Antimony Lead Zinc Ore", 298.7, (1.44,1.25,1.00), (1.94,1.66), .16,
     ((.075,.069,.055),(.197,.180,.141),(.282,.272,.226))),
    (48, "矽卡岩型铅锌矿石", "Skarn Lead Zinc Ore", 285.9, (1.62,1.08,.69), (1.98,1.57), -.32,
     ((.042,.037,.030),(.118,.109,.092),(.231,.225,.200))),
    (49, "铜镍硫化物矿石", "Copper and Nickel Sulfide Ore", 272.9, (.91,.83,1.02), (1.87,1.61), .13,
     ((.027,.025,.024),(.080,.074,.069),(.178,.163,.137))),
    (50, "铜金矿石", "Copper Gold Ore", 259.8, (1.08,.95,.78), (1.65,1.52), -.29,
     ((.112,.101,.079),(.243,.241,.205),(.410,.409,.359))),
    (52, "矽卡岩型铜矿石", "Skarn Copper Ore", 234.8, (1.51,1.37,1.12), (1.88,1.73), .07,
     ((.106,.068,.044),(.207,.151,.107),(.364,.358,.302))),
    (53, "斑岩型铜矿石", "Porphyry Copper Ore", 221.9, (.89,.65,1.43), (1.69,1.53), -.18,
     ((.153,.093,.041),(.337,.234,.104),(.093,.140,.185))),
    (54, "石英脉型金矿石", "Quartz Vein Gold Ore", 209.0, (.82,.76,1.13), (1.91,1.60), .22,
     ((.060,.055,.050),(.149,.139,.123),(.379,.366,.336))),
    (55, "蚀变岩型金矿石", "Altered Rock Type Gold Ore", 196.1, (1.47,1.09,1.37), (1.79,1.58), -.13,
     ((.147,.154,.132),(.260,.278,.239),(.418,.423,.368))),
)
# Five hand-edited cross-sections per individual stone.
# Each profile ring is height fraction, X/Y radius, and center shear X/Y.
PROFILES = {
    47: ((0,.68,.65,.04,.02),(.19,.87,.84,-.03,-.04),(.44,1,1,-.04,.06),
         (.74,.79,.77,.08,.05),(.96,.45,.52,.16,.02),(1,.20,.23,.10,.04)),
    48: ((0,.72,.62,-.02,.02),(.18,.90,.87,-.03,.06),(.51,1,.99,-.04,-.02),
         (.76,.90,.83,.01,-.02),(.94,.67,.64,.17,.03),(1,.31,.41,.22,.07)),
    49: ((0,.57,.60,.04,.02),(.14,.76,.80,.03,.02),(.45,.90,.92,-.02,.05),
         (.76,1,1,-.04,.06),(.94,.82,.86,.03,.05),(1,.69,.59,.08,.04)),
    50: ((0,.82,.81,-.03,.03),(.18,1,.97,-.01,-.05),(.41,.91,.89,-.04,-.03),
         (.66,.69,.68,-.12,.02),(.88,.51,.50,-.16,.04),(1,.19,.22,-.17,.07)),
    52: ((0,.77,.71,.01,.02),(.20,.99,.84,.04,-.04),(.47,.96,1,-.02,.03),
         (.77,.80,.91,-.06,.03),(.94,.76,.77,-.09,.04),(1,.68,.68,-.06,.02)),
    53: ((0,.86,.62,.04,-.07),(.24,1,.91,-.02,-.04),(.52,.82,1,.08,.01),
         (.73,.68,.81,.15,.09),(.90,.46,.61,.15,.12),(1,.13,.23,.17,.12)),
    54: ((0,.71,.65,.01,-.03),(.20,.55,.66,.02,-.02),(.44,.72,.81,.07,.03),
         (.70,.92,1,.01,.06),(.93,1,.96,-.09,.01),(1,.78,.74,-.09,.02)),
    55: ((0,.70,.73,.04,.05),(.18,.89,.86,.05,.02),(.48,1,1,.02,-.03),
         (.76,.84,.89,-.08,-.04),(.91,.62,.63,-.16,-.02),(1,.26,.30,-.19,.06)),
}

def point(x, y, z):
    return (x, y + (x - X0) * SLOPE, z)


def material(name, palette, scale=10., roughness=.83, relief=.012, band=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*palette[1], 1.)
    n = m.node_tree.nodes
    l = m.node_tree.links
    p = n.get("Principled BSDF")
    p.inputs["Roughness"].default_value = roughness
    g = n.new("ShaderNodeNewGeometry").outputs["Position"]
    coarse = n.new("ShaderNodeTexNoise")
    coarse.inputs["Scale"].default_value = scale
    coarse.inputs["Detail"].default_value = 4.
    coarse.inputs["Roughness"].default_value = .71
    l.new(g, coarse.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    c = ramp.color_ramp
    c.elements[0].position, c.elements[0].color = .23, (*palette[0],1.)
    c.elements[1].position, c.elements[1].color = .64, (*palette[2],1.)
    c.elements.new(.49).color = (*palette[1],1.)
    l.new(coarse.outputs["Fac"], ramp.inputs[0])
    if band:
        wav = n.new("ShaderNodeTexWave")
        wav.wave_type = "BANDS"
        wav.bands_direction = band[0]
        wav.inputs["Scale"].default_value = band[1]
        wav.inputs["Distortion"].default_value = 7.0
        wav.inputs["Detail"].default_value = 3.0
        wav.inputs["Detail Scale"].default_value = 2.5
        l.new(g,wav.inputs["Vector"])
        line = n.new("ShaderNodeMapRange")
        line.inputs["From Min"].default_value = band[2]
        line.inputs["From Max"].default_value = 1.
        line.inputs["To Max"].default_value = band[3]
        l.new(wav.outputs["Fac"],line.inputs["Value"])
        mix = n.new("ShaderNodeMixRGB")
        mix.inputs[2].default_value = (*palette[2],1.)
        l.new(line.outputs[0],mix.inputs[0])
        l.new(ramp.outputs["Color"],mix.inputs[1])
        l.new(mix.outputs[0],p.inputs["Base Color"])
    else:
        l.new(ramp.outputs["Color"],p.inputs["Base Color"])
    fine = n.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 94.
    fine.inputs["Detail"].default_value = 3.
    l.new(g, fine.inputs["Vector"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .38
    bump.inputs["Distance"].default_value = relief
    l.new(fine.outputs["Fac"],bump.inputs["Height"])
    l.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m


def mesh(col, name, verts, faces, mat, bevel=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    me.update()
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    if bevel:
        be = o.modifiers.new("实物细倒棱", "BEVEL")
        be.width, be.segments = bevel, 2
        no = o.modifiers.new("石面法线", "WEIGHTED_NORMAL")
        no.keep_sharp = True
    return o


def prism(col, name, x1, x2, y1, y2, z1, z2, mat, bevel=0):
    poly = ((x1,y1),(x2,y1),(x2,y2),(x1,y2))
    return mesh(col, name,[point(x,y,z) for z in (z1,z2) for x,y in poly],
        [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], mat, bevel)


def specimen(col, label, station, x, z, dims, a, mat):
    # Ordered geological breaks, hand-shaped silhouette rings, and seed-specific
    # rough edges. These all remain simple editable meshes, not texture billboards.
    rng = Random(6664918 - station)
    levels = PROFILES[station]
    count = {47:17,48:18,49:16,50:18,52:16,53:15,54:15,55:17}[station]
    w,d,h = dims
    vertices, faces = [], []
    base_angle = rng.uniform(-pi/count,pi/count)
    contour = [rng.uniform(.86,1.12) for _ in range(count)]
    # Close the base. Keep contact on the red stone rather than "floating".
    for j,(f,sx,sy,dx,dy) in enumerate(levels):
        for k in range(count):
            theta = tau*k/count + base_angle + rng.uniform(-.045,.045)*(j>0)
            ex = {48:.69,49:.69,52:.55,53:.78,54:.74}.get(station,.80)
            major = cos(theta)
            minor = sin(theta)
            r = contour[k] * rng.uniform(.94,1.06)
            xx = (w/2)*(sx*r*(1 if major>=0 else -1)*abs(major)**ex + dx)
            yy = (d/2)*(sy*r*(1 if minor>=0 else -1)*abs(minor)**.78 + dy)
            zz = z + h*f + (rng.uniform(-.031,.031)*h if j else 0.)
            vertices.append(point(x + cos(a)*xx - sin(a)*yy,
                   114.39 + sin(a)*xx + cos(a)*yy, zz))
    faces.append(tuple(range(count-1,-1,-1)))
    for j in range(len(levels)-1):
        for k in range(count):
            a0 = j*count+k
            b = j*count+(k+1)%count
            c = b+count
            e = a0+count
            if (k+j)%2:
                faces.extend(((a0,b,e),(b,c,e)))
            else:
                faces.extend(((a0,b,c),(a0,c,e)))
    j = (len(levels)-1)*count
    apex = sum((Vector(v) for v in vertices[j:]),Vector())/count
    apex.z += .009
    vertices.append(tuple(apex))
    faces.extend((j+k,j+(k+1)%count,len(vertices)-1) for k in range(count))
    return mesh(col,label+" · 标本",vertices,faces,mat)


def plaque(col,label,x,y,plate,dark,title):
    # Tour shows a sloped light information plate on a tapering brushed body.
    # Ground staff and solar/lighting equipment are not part of the specimen set.
    def sides():
        return [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    lower=((x-.29,y-.16,.020),(x+.29,y-.16,.020),
           (x+.29,y+.17,.020),(x-.29,y+.17,.020))
    upper=((x-.27,y-.15,.694),(x+.27,y-.15,.694),
           (x+.27,y+.20,.455),(x-.27,y+.20,.455))
    body = mesh(col,label+" · 说明牌身", [point(*p) for p in lower+upper],sides(),dark,.009)
    face_plane=[(x-.278,y-.156,.709),(x+.278,y-.156,.709),
                (x+.278,y+.206,.462),(x-.278,y+.206,.462)]
    bottom=[(a,b,c-.019) for a,b,c in face_plane]
    mesh(col,label+" · 斜面标牌", [point(*v) for v in bottom+face_plane],sides(),plate,.008)
    data = bpy.data.curves.new(label+" · 官方英文标本名","FONT")
    data.body = title
    data.align_x = "CENTER"
    data.size = min(.037,.54/(.57*len(title)))
    data.materials.append(dark)
    text = bpy.data.objects.new(data.name,data)
    col.objects.link(text)
    text.location = point(x,y+.008,.602)
    u = Vector((-cos(ANG),-sin(ANG),0.))
    v = Vector((sin(ANG),-cos(ANG),.247/.362)).normalized()
    text.rotation_mode = "QUATERNION"
    text.rotation_quaternion = Matrix((u,v,u.cross(v))).transposed().to_quaternion()
    return body


def verge(col, gray, grass):
    """New grass rectangles and short walk joins outside the former local patch."""
    # Retain the old 051 grass, curb, paving and fence section literally intact.
    for side, xa, xb in (("西",193.72,239.31),("东",258.23,301.51)):
        sites = sorted((x,base[0]) for _,_,_,x,_,base,_,_ in SITES if xa<x<xb)
        # Use the visible northern planting edge rather than landscaping the court.
        def rear(x):
            return 108.74 if side=="西" else 109.11+1.84*min((x-xa)/17.,1.)
        intervals=[]
        current=xa
        for x,w in sites:
            hw=w/2+.28
            if x-hw-current>.04:
                intervals.append((current,x-hw,117.02))
            intervals.append((x-hw,x+hw,112.69))
            current=x+hw
        if xb-current>.04:
            intervals.append((current,xb,117.02))
        for j,(a,b,edge) in enumerate(intervals):
            poly=[(a,rear(a)),(b,rear(b)),(b,edge),(a,edge)]
            name=f"金石坪标本 · {side}段草面 {j+1:02d}"
            v=[point(x,y,z) for z in (-.035,.022) for x,y in poly]
            mesh(col,name,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],grass)
        prism(col,f"金石坪标本 · {side}段草边",xa,xb,117.02,117.127,-.025,.045,gray,.007)
        prism(col,f"金石坪标本 · {side}段人行层",xa,xb,117.13,118.83,-.035,.067,gray,.008)


def apply_jinshiping_exhibits(scene, parent=None):
    if bpy.data.collections.get(COL):
        raise ValueError("Jinshiping exhibit sequence already present")
    for name in (ROOT,"金石坪 · 矽卡岩型铜多金属矿石","操场围网 · 七立柱"):
        if scene.objects.get(name) is None:
            raise ValueError("Expected previously verified Jinshiping objects: "+name)

    c = bpy.data.collections.new(COL)
    (parent or scene.collection).children.link(c)
    c["依据"] = "校方校园全景047–055及场景热点命名；051甲玛原样保留。"
    c["证据地址"] = SOURCE
    c["空间精度"] = "中心线为图书馆南侧的原模型051样点、学校点位序列及对街楼角的视觉拟合。非测绘坐标。"
    gray = bpy.data.materials.get("金石坪 · 浅灰窄砖与条石")
    red = bpy.data.materials.get("金石坪 · 中国红花岗岩")
    if gray is None:
        gray=material("金石坪标本 · 浅米灰板石",((.247,.245,.210),(.330,.329,.288),(.427,.427,.365)),54,.90,.006)
    if red is None:
        red=material("金石坪标本 · 红褐花岗岩座",((.182,.048,.029),(.258,.071,.045),(.329,.103,.075)),42,.45,.006)
    plate=material("金石坪标本 · 淡灰说明板",((.38,.382,.333),(.54,.539,.486),(.626,.623,.561)),120,.69,.003)
    dark=material("金石坪标本 · 斜牌字及拉丝基材",((.073,.079,.071),(.20,.215,.188),(.32,.327,.276)),79,.51,.006)
    grass = bpy.data.materials.get("金石坪 · 修剪短草")
    if grass is None:
        grass=material("金石坪标本 · 矮草",((.063,.117,.013),(.136,.217,.034),(.165,.276,.041)),.83,.96,.010)
    verge(c,gray,grass)
    for station,name,en,x,dims,base,angle,palette in SITES:
        tag=f"金石坪标本 · {station:03d} {name}"
        b = bpy.data.objects.new(tag,None)
        c.objects.link(b)
        b.empty_display_type = "PLAIN_AXES"
        b.empty_display_size = .20
        b.location = point(x,114.39,0.)
        b["站点"] = 6664918-station
        b["来源"] = SOURCE
        b["标本名称"] = name
        b["英文名"] = en
        before=set(c.objects)
        part=f"展位 {station:03d}"
        w,d=base
        # Pad ends at photographed near grass edge. Nothing crosses the road.
        lo,hi=x-w/2-.28,x+w/2+.28
        prism(c,part+" · 灰板接地",lo,hi,112.69,117.065,-.040,.057,gray,.011)
        for k in (0,1):
            u=lo+.055 if k==0 else hi-.055
            prism(c,part+f" · 台位浅石缘 {k+1}",u-.035,u+.035,112.70,117.03,.050,.087,gray,.007)
        prism(c,part+" · 红花岗岩座",x-w/2,x+w/2,114.39-d/2,114.39+d/2,.052,.310,red,.026)
        bm={49:("Z",2.5,.70,.12),52:("Z",1.75,.65,.44),
            53:("X",1.42,.21,.93),54:("Z",1.28,.69,.62),55:("X",1.03,.73,.38)}.get(station)
        ox=material(tag+" · 石质和矿化斑纹",palette,4.6+station%4,.831,.018,bm)
        o=specimen(c,part,station,x,.304,dims,angle,ox)
        o["外形依据"]=f"{station:03d}/f，和同一廊段相邻站侧脸互核；照片形态拟合，不作地质标本量测。"
        # Front-facing (north) plaque appears to the stone's left when looking south.
        plaque(c,part,x+w/2+.56,115.22,plate,dark,en)
        # True collection and independent parent transforms, retained through export.
        for o in set(c.objects)-before:
            # Mesh coordinates were drafted in world frame.
            o.parent=b
            o.matrix_parent_inverse.translation = -b.location
            # Child text's local transform is deliberately left in world frame so
            # the same parent inverse applies to text and the mesh parts together.
    return {"sites":len(SITES),"meshes":sum(o.type=="MESH" for o in c.objects),
            "labels":sum(o.type=="FONT" for o in c.objects)}
