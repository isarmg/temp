"""B017 / 逸夫实验楼. Two different south entries on ONE L-shaped building.

Local +x runs along the rear wall towards the eastern gate, +d points south.
All dimensions beyond the archived footprint are visual approximations.
No external image, proprietary font, network service or animation required.
"""
import math
import random

import bpy
from mathutils import Vector, Matrix
from facade_landmarks import Batches, Block, collection, noise_mat, rgb

MAP_ID = "w244249228"
WALK_ID = "w1046074491"
CAMPUS = "https://www.cugb.edu.cn/pano/qjxy/b/"
PHOTO = "https://www.cugb.edu.cn/xyfg2/39103.jhtml"
REFS = ("025/6664893 b,r,u · 长翼门楣；026/6664892 f,r,b,u · 花台与窗轴；"
        "027/6664891 b,u,l,r · 东端雨篷；024/6664894 r · 檐口；"
        "019/6664899 f,l,u · 北面局部；021/6664897 f、023/6664895 f,u · 西端；060/6664858 r · 檐窗节奏")
WEST, EAST = 5.45, 58.615
LONG_D, END_D = 19.80, 38.535
TURN, WIDTH = 49.54, 67.69
FRONT, LINTEL, ROOF = 28.70, 31.48, 44.45
TITLE = "逸夫实验楼"


def frame(data):
    record, = [o for o in data["buildings"] if o["archive_code"] == "B017"]
    assert record["campus"] and record["key"] == MAP_ID
    ring = [Vector((*p, 0)) for p in record["polygon"][0]]
    c = ring[0]
    u = (ring[1]-c).normalized()
    v = Vector((u.y, -u.x, 0))
    check = [(0, 0), (WIDTH, 0), (WIDTH, END_D), (TURN, END_D), (TURN, LONG_D), (0, LONG_D)]
    assert len(ring) == 6 and max((p-c-u*x-v*d).length for p,(x,d) in zip(ring, check)) < .031
    # Both courts feed the existing short east/west footpath. No changes to
    # that object or its source geometry; reject a different site silently drifting.
    path, = [p for p in data["road_surfaces"] if p["key"] == WALK_ID]
    assert abs(max((Vector((*p,0))-c).dot(u) for p in path["polygon"][0])-35.73) < .12
    return c, u, v


def panel_mat(key, color_a, color_b, kind, angle, size, metal=0):
    """Metric courses via object-space mortar instead of thousands of fake seams."""
    m = noise_mat("逸夫楼 · "+key, color_a, color_b, .62, 5.4, 150, .0025, metal)
    t = m.node_tree
    n = t.nodes.new
    coord = n("ShaderNodeTexCoord")
    rot = n("ShaderNodeVectorRotate")
    rot.rotation_type = "Z_AXIS"
    rot.inputs["Angle"].default_value = -angle
    t.links.new(coord.outputs["Object"], rot.inputs["Vector"])
    cut, out = n("ShaderNodeSeparateXYZ"), n("ShaderNodeCombineXYZ")
    t.links.new(rot.outputs[0],cut.inputs[0])
    for i,j in enumerate(kind):
        t.links.new(cut.outputs[j],out.inputs[i])
    tile = n("ShaderNodeTexBrick")
    tile.offset = 0
    for k,val in [("Scale",1), ("Brick Width",size[0]), ("Row Height",size[1]),
                  ("Mortar Size",.0055), ("Mortar Smooth",.004)]:
        tile.inputs[k].default_value = val
    tile.inputs["Color1"].default_value = rgb("fffefd")
    tile.inputs["Color2"].default_value = rgb("f2f1f0")
    tile.inputs["Mortar"].default_value = rgb("797673")
    t.links.new(out.outputs[0],tile.inputs["Vector"])
    p = t.nodes.get("Principled BSDF")
    mix = n("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = .87
    t.links.new(p.inputs["Base Color"].links[0].from_socket,mix.inputs[1])
    t.links.new(tile.outputs["Color"],mix.inputs[2])
    t.links.new(mix.outputs[0],p.inputs["Base Color"])
    return m


def glass(key,col,alpha=.0,metal=.35):
    m = bpy.data.materials.new("逸夫楼 · "+key)
    m.use_nodes = True
    m.diffuse_color = rgb(col)
    t = m.node_tree
    p = t.nodes.get("Principled BSDF")
    for k,val in [("Base Color",rgb(col)),("Roughness",.117),("Metallic",metal),
                  ("Coat Weight",.52),("Coat Roughness",.078)]:
        p.inputs[k].default_value = val
    if alpha:
        tr = t.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs[0].default_value = rgb("ecfafa")
        mix = t.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        t.links.new(p.outputs[0],mix.inputs[1])
        t.links.new(tr.outputs[0],mix.inputs[2])
        t.links.new(mix.outputs[0], t.nodes.get("Material Output").inputs[0])
    return m


def materials(angle):
    m = {}
    for j,orient in enumerate(("XZ","YZ")):
        m["iv"+str(j)] = panel_mat("干挂石灰岩"+str(j),"c6bba8","eee7d9",orient,angle,(.94,.84))
        m["cr"+str(j)] = panel_mat("上带浅灰板"+str(j),"879398","bec3c3",orient,angle,(.94,.84),.18)
    m["pave"] = panel_mat("方石铺地","a29e93","ddd7c9","XY",angle,(1.02,.64))
    m["soff"] = panel_mat("底檐铝板","938b83","d2cabd","XY",angle,(.84,.84),.17)
    for key,title,a,b,rough,metal in [
        ("trim","钛灰窗套","454946","87857a",.34,.47),
        ("light","阳极铝","96968b","f6f4e0",.29,.61),
        ("sink","暗银钢","30393c","586266",.34,.37),
        ("dark","结构阴影","101821","313333",.71,0),
        ("plinth","深色基脚","4d504f","7a7169",.62,0),
        ("grey","细灰花岗岩","777676","c8c5b9",.61,0),
        ("rose","紫砂花岗岩","8b6e6b","d0b5ac",.55,0),
        ("steel","磨砂钢","88949d","d9dee1",.26,.77),
        ("letter","银色题字","c2c2c3","fffcf4",.29,.50),
        ("gold","铜色板","846424","d8b658",.38,.59),
        ("drape","浅灰窗帘","798080","b3b7b0",.78,.0),
        ("white","浅色防撞条","c9d2d6","f8f9e6",.52,0),
        ("blue","蓝色圆徽","112955","224b89",.42,.22),
        ("teal","钢化玻璃边线","29494a","4f8277",.26,.3),
        ("wood","树皮","463629","806242",.85,0),
        ("seat","候坐椅","b17320","eeaf39",.59,.09),
        ("soil","土层","32241b","514435",.92,0),
        ("lawn","绿地","596633","94a451",.88,0),
        ("bud","月季绿","29512e","6b843e",.83,0),
        ("red","月季红","b0102a","ff4f65",.65,0),
        ("cream","月季淡黄","efbf48","fff4c3",.69,0),
        ("china","月季白","eadfd4","fffbe5",.73,0),
        ("bark","树干刷白","bdbaaa","f7f5e6",.78,0),
        ("band","树干黄环","c89626","f3cb39",.76,0),
        ("frond","夏木深叶","294221","4c773d",.80,0),
        ("sprig","夏木中叶","456628","8dad47",.78,0),
        ("tip","夏木顶芽","678a2b","bfd36b",.78,0)]:
        m[key]=noise_mat("逸夫楼 · "+title,a,b,rough,4.6,117,.0025,metal)
    for i,col in enumerate(("374957","516b77","536879","33424d","74878b")):
        m["g"+str(i)]=glass("深窗玻璃 "+str(i),col)
    m["entry"]=glass("门玻璃","324e4d",.52)
    m["side"]=glass("侧厅玻璃","597d78",.66)
    m["cover"]=glass("雨篷夹胶","a9c0bd",.70,.12)
    for key,color,strength in (("seat","ffbd51",.58),("letter","fff2db",.22)):
        p=m[key].node_tree.nodes.get("Principled BSDF")
        p.inputs["Emission Color"].default_value=rgb(color)
        p.inputs["Emission Strength"].default_value=strength
    for key,name,hue,power in (("foyer","门厅浅灰暖衬","c4bca5",.26),
                               ("screen","门厅展板蓝光","608ebe",.78),
                               ("ceiling","门厅柔光","fffbe7",2.12)):
        m[key]=glass(name,hue,0,.04)
        p=m[key].node_tree.nodes.get("Principled BSDF")
        p.inputs["Emission Color"].default_value=rgb(hue)
        p.inputs["Emission Strength"].default_value=power
        p.inputs["Roughness"].default_value=.70
        p.inputs["Coat Weight"].default_value=0
    return m


class Yifu(Block):
    def __init__(self,scene,data):
        self.root, = [o for o in scene.objects if o.get("档案编号")=="B017"]
        assert self.root["地图ID"]==MAP_ID and not self.root.get("两处南门")
        self.id="B017"
        self.c,self.u,self.v = frame(data)
        self.rot=math.atan2(self.u.y,self.u.x)
        self.mat=materials(self.rot)
        self.col=collection("B017 · 逸夫实验楼 | 双入口及转角",self.root.users_collection[0])
        for k,v in (
            ("参考站号及立方体面",REFS),("全景图集",CAMPUS),("校方照片",PHOTO),
            ("精度说明","保留原 L 形档案。两处南面按全景估形；北面仅西段局部可见。东面、屋顶、树木、花台与铺地为低精度推演。"),
            ("历史名称","旧网页校史馆资料不作现址标注。西端入口只写可读五字。东端圆徽、门侧小牌均不补配文字。")):
            self.col[k]=v
        self.root["两处南门"]="025 逸夫实验楼银色门楣；027 东端玻璃雨篷。不是两栋楼。"
        self.root["校方平面图别名"]=TITLE
        self.root["全景校对"]=REFS
        self.root["立面与楼层说明"]="长翼八排开口、端部高门厅、退进腰层与上部三排窄窗。窗排数不是测绘楼层数。"
        self.b=Batches(self.col)
        self.rng=random.Random(244249228)

    def finish(self):
        old=[o for o in self.root.children if o.name.startswith(self.root.name+" · ")
             and o.name.split(" · ")[-1] in {"glass","trim","research","charcoal","示意门窗"}]
        assert len(old)==5
        for o in old:
            o.hide_render=o.hide_viewport=True
        group=self.root.vertex_groups.new(name="逸夫楼原始估算轮廓（保留）")
        group.add(list(range(len(self.root.data.vertices))),1,"REPLACE")
        mask=self.root.modifiers.new("隐藏原始估算体量","MASK")
        mask.vertex_group=group.name
        mask.invert_vertex_group=True
        result=super().finish()
        result.update(superseded=len(old),letters=len(TITLE))
        return result


class Wall:
    """An oriented strip: first axis along its length, second outward from it."""
    def __init__(self,g,name,x,d,length,ux,ud):
        self.g,self.name,self.x,self.d,self.length=g,name,x,d,length
        self.ux,self.ud=ux,ud
        self.index=str(abs(ud))

    def box(self,label,k,t,n,z,w,r,h):
        assert min(w,r,h)>0,(self.name,label,w,r,h)
        self.g.box(self.name+" · "+label,k,self.x+self.ux*t-self.ud*n,
                   self.d+self.ud*t+self.ux*n,z,w if self.ux else r,r if self.ux else w,h)

    def stone(self,lo,hi,holes,crown=False,offset=0):
        """Solid reveals and jambs; no pasted quads across a flat block."""
        cuts=sorted({lo,hi}|{z for _,_,a,b in holes for z in (a,b)})
        assert cuts[0]==lo and cuts[-1]==hi
        for a,b in zip(cuts,cuts[1:]):
            spans=sorted((x0,x1) for x0,x1,z0,z1 in holes if z0<(a+b)/2<z1)
            t=0
            for u,v in spans+[(self.length,self.length)]:
                assert t<=u+.0001,(self.name,a,b,t,u)
                if u-t>.0001:
                    self.box("浅灰檐墙" if crown else "石墙",("cr" if crown else "iv")+self.index,
                             (u+t)*.5,offset-.27,(a+b)*.5,u-t,.54,b-a)
                t=v

    def window(self,holes,x,w,a,b,kind="普通",offset=0,detail=True):
        holes.append((x-w/2,x+w/2,a,b))
        h=b-a
        z=(a+b)/2
        inset = .51 if kind=="长窗" else .29 if detail else .17
        n=offset-inset
        key="g"+str(self.g.rng.choice((0,1,1,2,3,4)) if detail else 1)
        self.box(kind+"玻璃",key,x,n,z,w,.055,h)
        for s in (-1,1):
            self.box("窗框","trim",x+s*(w-.045)/2,n+.048,z,.045,.085,h)
        self.box("窗台","trim",x,(n+offset)/2+.023,a+.018,w,inset+.066,.041)
        self.box("铝压边","light",x,n+.062,b-.025,w,.06,.05)
        if detail:
            self.box("中梃","light",x,n+.067,a+h*.72,w,.065,.044)
            if w>1.32:
                self.box("中梃","light",x,n+.079,z,.05,.06,h)
            if self.g.rng.random()<.43:
                self.box("百叶帘","grey",x,n+.033,b-h*.094,w-.09,.012,h*.18)
        if kind=="长窗":
            # Curtains cover only part of the innermost light. Refer to 025;
            # the striped detail stays behind the outer aluminium mullions.
            if a<12:
                for j in range(15 if a<8 else 8):
                    self.box("纱帘褶面","drape" if j%3 else "grey",
                             x-w*.5+.135+.118*j,n+.033,z,.115,.008,h-.12)
                    self.box("纱帘缝","trim",x-w*.5+.084+.118*j,n+.040,z,.011,.005,h-.12)
            for j in range(1,6):
                self.box("整排竖梃","trim",x-w/2+w*j/6,n+.061,z,.062,.1,h)
            for j in range(24):
                self.box("防护竖杆","steel",x-w/2+w*(j+.5)/24,-.086,a+.34,.025,.028,.67)
            for top in (.55,.68):
                self.box("长窗栏杆","steel",x,-.086,a+top,w,.048,.045)


def walls(g):
    """Silhouette read from the archival view: pale base, dark recess, grey cap."""
    sw=Wall(g,"长翼南面",0,LONG_D,TURN,1,0)
    se=Wall(g,"端翼南面",TURN,END_D,WIDTH-TURN,1,0)
    link=Wall(g,"内转角",TURN,LONG_D,END_D-LONG_D,0,1)
    side=Wall(g,"西端",0,0,LONG_D,0,1)
    north=Wall(g,"北墙推演",WIDTH,0,WIDTH,-1,0)
    east=Wall(g,"东墙推演",WIDTH,END_D,END_D,0,-1)
    # Keep first-storey recesses behind the threshold and glass returns.
    for a,b,d0,d1,z0,z1 in [
        (.49,WIDTH-.49,.49,LONG_D-4,0,ROOF-.39),
        (.49,TURN,LONG_D-4,LONG_D-.49,4.7,FRONT),
        (11,TURN,LONG_D-4,LONG_D-.49,0,4.7),
        (TURN+.49,WIDTH-.49,LONG_D-4,END_D-4.5,0,ROOF-.39),
        (TURN+.49,WIDTH-.49,END_D-4.5,END_D-.49,6,FRONT),
        (.49,TURN+.49,LONG_D-4,LONG_D-.49,LINTEL,ROOF-.39),
        (TURN+.49,WIDTH-.49,END_D-4.5,END_D-.49,LINTEL,ROOF-.39)]:
        g.box("暗衬内壳","dark",(a+b)/2,(d0+d1)/2,(z0+z1)/2,b-a,d1-d0,z1-z0)
    hs=[(WEST-3.95,WEST+3.95,0,4.46)]
    for i in range(8):
        a,b=(1.18,4.34) if i==0 else (5.89+(i-1)*3.39,8.23+(i-1)*3.39)
        if i:
            sw.window(hs,WEST,8.25,a,b,"长窗")
        odd = i%2==1
        for x,w in ((11.70,1.19 if odd else .70),(13.79,.62 if odd else 1.19)):
            sw.window(hs,x,w,a,b,"双轴")
        for j in range(4):
            mid=18.90+8.15*j
            for k,(dx,w) in enumerate(zip((0,2.46,4.35),
                                           (1.84,1.34,.64) if odd else (1.84,.68,1.27))):
                if mid+dx+w*.5<TURN-.54:
                    sw.window(hs,mid+dx,w,a,b,"组窗")
    sw.stone(0,FRONT,hs)
    hs=[(1.15,WIDTH-TURN-1.15,0,5.44)]
    # Wider opening at alternate rows; large wall interval to the east pair.
    for i in range(6):
        for x,w in zip((4.05,5.96,8.0,13.58,15.68),((1.32,.68,1.06,1.45,.67)
                       if i%2 else (.69,1.28,1.06,.72,1.42))):
            se.window(hs,x,w,6.92+3.63*i,9.37+3.63*i,"五轴")
    se.stone(0,FRONT,hs)
    for face in (link,side,north,east):
        hs=[]
        for i in range(8):
            a,b=1.25+i*3.44,3.63+i*3.44
            if face is link:
                row=((2.08,.64),(4.23,1.26),(6.41,.87),(10.38,1.47),(12.76,.68),(14.35,1.0)) if i>0 else ()
            elif face is side:
                row=((2.56,1.2),(4.5,.62),(8.4,1.4),(13.5,1.22),(15.46,.68))
            elif face is north:
                row=[(WIDTH-x,w) for x,w in ((6.36,.86),(8.51,.73),(11.54,1.05)) if i or x!=11.54]
                for x in (15.57,19.44):
                    face.window(hs,WIDTH-x,.8,a+1.09,b,"小方窗",detail=False)
                row += [(WIDTH-(23+j*2.61),1.36 if j%3==1 else .70) for j in range(17)]
            else:
                row=[(j*2.71+2.4,.84 if j%3 else 1.35) for j in range(13) if i or j>0]
            for x,w in row:
                face.window(hs,x,w,a,b,"侧窗",detail=(face is link or face is side))
        if face is north:
            hs.append((WIDTH-12.26,WIDTH-10.82,0,3.50))
            face.box("北侧后门","trim",WIDTH-11.54,-.16,1.91,1.45,.11,3.18)
            face.box("门玻璃","g3",WIDTH-11.54,-.09,2.49,1.15,.04,1.59)
            face.box("雨眉","iv0",WIDTH-11.54,.36,3.60,2.21,.81,.22)
            for j in range(3):
                face.box("小台阶","grey",WIDTH-11.54,.40+j*.34,.307-.115*j,2.3,1.25,.134)
            face.box("北侧铺地","pave",WIDTH-11.54,3.09,.02,2.3,6.20,.044)
        face.stone(0,FRONT,hs)
    # Horizontal negative space and structural piers, not another window texture.
    for face,count in ((sw,6),(se,3),(link,2),(side,2),(north,8),(east,5)):
        face.box("退进腰层","g3",face.length*.5,-2.43,(FRONT+LINTEL)/2,face.length,.14,LINTEL-FRONT)
        face.box("腰层底板","iv0",face.length*.5,-1.49,FRONT+.035,face.length,2.98,.15)
        face.box("悬挑檐腹","soff",face.length*.5,-.79,LINTEL+.10,face.length,4.33,.32)
        spans=[j*(face.length-1.24)/count+.62 for j in range(count+1)]
        if face is se:
            spans=[.65,7.18,10.97,face.length-.65]
        for x in spans:
            face.box("外露石柱","iv"+face.index,x,-.79,(FRONT+LINTEL)/2,1.18,1.58,LINTEL-FRONT)
        if face in (se,sw,link):
            for j in range(count*4):
                face.box("檐底筒灯","sink",face.length*(j+.5)/(count*4),.84,LINTEL-.074,.13,.13,.034)
    # A darker projecting cap. The blue roundel spans the two upper tiers on
    # the end elevation only. Its small type is deliberately not reconstructed.
    for face,count in ((sw,30),(se,11),(link,11),(side,7),(north,27),(east,19)):
        n=1.37 if face is se else (.73 if face in (sw,link) else .15)
        hs=[]
        for i in range(3):
            a=32.46+i*3.84
            for j in range(count):
                if face is se and i>0 and j in (7,8,9):
                    continue
                x=1.08+(face.length-2.16)*j/(count-1)
                if face is link and j==0: continue
                face.window(hs,x,.83 if face in (sw,se,link) else 1.02,a,a+2.74,"檐窗",n,False)
        face.stone(LINTEL+.24,ROOF,hs,True,n)
        face.box("压顶","light",face.length/2,n-.19,ROOF+.026,face.length,.54,.102)
        face.box("背衬","dark",face.length/2,n-.63,37.91,face.length,.28,12.23)
    # Soffits, cap returns and roof surfaces at the L-shaped seam.
    for x,d,w,t in ((-.075,LONG_D+.286,.15,.88),(TURN-.36,END_D+.685,.73,1.37),
                    (WIDTH+.075,END_D+.685,.15,1.37),(WIDTH+.075,-.075,.15,.15),(-.075,-.075,.15,.15)):
        g.box("转折封边","cr0",x,d,37.97,w,t,12.96)
    g.box("屋面估形","grey",WIDTH/2,LONG_D*.5+.29,44.11,WIDTH+.24,LONG_D+.78,.24)
    g.box("屋面估形","grey",(TURN+WIDTH)/2-.29,(LONG_D+END_D)/2+.94,44.11,WIDTH-TURN+.8,END_D-LONG_D+.74,.24)
    g.box("西端高墙","iv1",-.19,3.55,23.51,.39,7.10,47.04)
    # West core has stacked paired slits visible above the tree line.
    for i in range(11):
        for d,w in ((3.04,1.02),(4.72,.58)):
            g.box("西端高墙窄窗","g2",-.399,d,2.4+i*3.85,.04,w,2.31)
    g.box("北部屋顶体块推演","iv0",39.1,5.9,45.39,8.86,7.2,2.54)
    for axis in range(9):
        g.box("屋顶百叶推演","trim",39.1,9.512,44.66+axis*.14,7.1,.062,.076)
    cx,fd,cz=TURN+1.08+(se.length-2.16)*.80,END_D+1.39,39.61
    g.box("圆徽背板","cr0",cx,fd-.036,cz,4.70,.07,6.37)
    for i,(radius,key) in enumerate(((2.155,"sink"),(2.095,"blue"),(1.93,"steel"),(1.86,"blue"),(1.49,"light"),(1.424,"blue"))):
        g.tube("东端圆徽 · 仅示意环形",key,(cx,fd+.027*i,cz),(cx,fd+.027*(i+1),cz),radius,n=72)
    for j in (-1,1):
        g.beam("圆徽折线简化","steel",(cx+j*1.12,fd+.191,cz-.39),(cx,fd+.191,cz+.86),.07,.146)
        g.beam("圆徽折线简化","steel",(cx+j*.91,fd+.194,cz-.69),(cx,fd+.194,cz-.30),.07,.117)


# Five freehand stroke studies of the *readable* title in 025. Each character
# stays a separate, round-tipped curve with individually movable stroke points.
# Coordinates are in a local 100-unit writing square, +y down. A third value
# overrides stroke radius. These are not a font or an exact calligraphic trace.
STROKES = {
 "逸":[[(11,10,.61),(19,15,1.12),(25,16,.72)],[(8,33,.71),(23,32),(19,45,.83),(22,54),(12,69,.76)],
       [(6,79,.6),(21,67),(41,72,.96),(78,88,1.37),(97,85,.36)],
       [(56,4,.86),(46,17),(33,26,.52)],[(49,13,.76),(76,11),(63,30,.84)],
       [(40,31,.76),(39,48,.99)],[(40,32,.74),(81,29),(79,45,.9),(39,48,.69)],
       [(60,31,.78),(55,50),(45,62,.91),(31,65,.48)],
       [(65,49,.76),(64,62),(76,68,.85),(91,64,.7)],[(78,53,.71),(84,58,1.04)]],
 "夫":[[(15,29,.70),(32,28,.99),(60,25,.94),(83,24,.45)],
       [(10,50,.60),(40,47,1.06),(67,45),(87,45,.64)],
       [(51,9,.84),(52,26,1.21),(47,50,1.05),(34,69,1.23),(13,80,1.26),(6,80,.60)],
       [(51,48,.65),(67,63,.99),(85,81,1.32),(96,81,.50)]],
 "实":[[(46,6,.57),(54,11,1.02)],[(12,20,.61),(10,35,1.08)],
       [(16,21,.72),(55,17,1.02),(90,19,.89),(84,32,.48)],
       [(30,30,.61),(45,35,.92)],[(24,45,.68),(41,49,.94)],
       [(11,64,.69),(54,59,1.10),(90,58,.57)],
       [(63,28,.85),(60,48,1.03),(49,69,1.12),(27,83,1.04),(14,84,.49)],
       [(60,66,.74),(71,77,1.16),(85,84,.55)]],
 "验":[[(7,15,.72),(33,14),(29,47,.93)],[(13,26,.75),(10,49),(37,47,.85),(34,83),(22,81,.64)],
       [(4,68,.65),(28,62,.9)],[(68,9,.90),(56,24),(40,35,.57)],
       [(68,12,.73),(83,28),(96,34,.76)],[(52,37,.73),(82,35,.84)],
       [(45,47,.66),(52,63,1.03)],[(62,46,.66),(67,58,1.01)],[(86,44,.88),(79,61,1.06),(70,73,.48)],
       [(40,80,.69),(68,77,1.04),(93,78,.67)]],
 "楼":[[(4,32,.59),(33,29,.9)],[(20,9,.66),(20,49),(21,91,.83)],
       [(19,35,.75),(11,49),(3,57,.48)],[(24,40,.57),(34,49,.91)],
       [(41,14,.58),(49,22,.93)],[(85,11,.89),(76,21,.56)],[(39,33,.67),(89,29,.86)],
       [(64,5,.74),(62,48,.9)],[(59,33,.74),(48,44),(38,49,.44)],[(68,34,.62),(88,45,.81)],
       [(36,59,.64),(68,57,.99),(94,58,.66)],[(59,50,.65),(50,70,.83),(71,75),(88,87,.64)],
       [(80,59,.78),(68,77,1.05),(53,85,.97),(36,86,.45)]]}


def letters(g):
    pose = Matrix((g.u,Vector((0,0,1)),g.v)).transposed().to_4x4()
    pose = pose @ Matrix.Diagonal((1.0,1.0,.62,1.0))
    for index,ch in enumerate(TITLE):
        x=WEST+(index-2)*1.264
        cr=bpy.data.curves.new("逸夫楼门楣 · "+ch,"CURVE")
        cr.dimensions="3D"
        cr.resolution_u=7
        cr.bevel_depth=.045
        cr.bevel_resolution=3
        cr.use_fill_caps=True
        cr.materials.append(g.mat["letter"])
        for i,stroke in enumerate(STROKES[ch]):
            spl=cr.splines.new("BEZIER")
            spl.bezier_points.add(len(stroke)-1)
            for j,point in enumerate(stroke):
                xy=spl.bezier_points[j]
                xy.co=((point[0]-50)*.0093,(50-point[1])*.0087,.0016*i)
                xy.radius=point[2] if len(point)>2 else 1.
                handle="AUTO"
                if j and j+1<len(stroke):
                    a,b,c=[Vector(p[:2]) for p in stroke[j-1:j+2]]
                    if (b-a).normalized().dot((c-b).normalized())<.3:handle="VECTOR"
                xy.handle_left_type=xy.handle_right_type=handle
        ob=bpy.data.objects.new("B017 · 西门银字 · "+ch,cr)
        g.col.objects.link(ob)
        ob.parent=g.root
        ob.matrix_parent_inverse=g.root.matrix_world.inverted()
        ob.matrix_world=Matrix.Translation(g.p(x,LONG_D+.096,5.136)) @ pose
        ob["立面归属"]="B017"
        ob["字序"]=index+1
        ob["题字"]=ch
        ob["判断依据"]="025/6664893 长翼南门可辨五字。独立手写曲线近似，并非原字拓印。"
        ob["估测"]=True
        for pt in (STROKES[ch][0][1],STROKES[ch][-1][1]):
            xx,zz=x+(pt[0]-50)*.0093,5.136+(50-pt[1])*.0087
            g.tube("题字支钉","trim",(xx,LONG_D-.006,zz),(xx,LONG_D+.101,zz),.014,n=8)


def stair(g,c,d,width,mat,name):
    # Six shallow treads, plate-nosings and solid cheek walls return to the sill.
    g.box(name+" · 平台",mat,c,d-.68,.457,width,3.72,.897)
    for i in range(6):
        n=d+1.36+.36*i
        z=.049+.1427*(6-i)
        g.box(name+" · 六阶",mat,c,n,z/2,width,.36,z)
        g.box(name+" · 挡水沿","plinth",c,n+.179,z-.036,width,.024,.039)
        g.box(name+" · 挑边",mat,c,n+.194,z-.012,width,.057,.023)
        for j in (-1,1):
            g.box(name+" · 踏步槽","plinth",c,n+.112+j*.021,z+.001,width,.009,.003)
    for side in (-1,1):
        x=c+side*(width*.5+.174)
        cut=1.38 if side<0 and c==EAST else 0
        g.box(name+" · 梯侧石栏","iv1",x,d+(3.34+cut)/2,.494,.348,3.34-cut,.952)
        g.box(name+" · 梯侧压顶","iv0",x,d+(3.34+cut)/2,.996,.407,3.36-cut,.062)


def plaque(g,x,d,z,mat,w,h):
    g.box("无字门牌边框","sink",x,d+.042,z,w+.023,.084,h+.022)
    g.box("无字门牌",mat,x,d+.092,z,w,.023,h)
    for dx in (-1,1):
        for dz in (-1,1):
            xx=x+dx*(w/2-.045)
            zz=z+dz*(h/2-.045)
            g.tube("门牌螺帽","light",(xx,d+.104,zz),(xx,d+.12,zz),.012,n=7)


def west_entry(g):
    c,d=WEST,LONG_D
    stair(g,c,d,8.46,"rose","长翼门厅")
    g.box("长翼深门洞","dark",c,d-3.2,2.52,8.1,.2,4.11)
    g.box("长翼洞顶","soff",c,d-1.78,4.53,7.94,3.5,.15)
    for sign in (-1,1):
        g.box("长翼门洞石侧板","iv1",c+sign*3.99,d-1.91,2.68,.084,3.3,3.55)
        for z in (3.22,4.12):
            plaque(g,c+sign*4.68,d,z,"steel",1.095,.819)
        g.box("长翼门厅内衬","foyer",c+sign*2.62,d-3.075,2.62,2.648,.042,3.84)
    g.box("长翼门厅内衬","foyer",c,d-3.068,3.89,2.61,.048,1.21)
    g.box("长翼门厅内衬","grey",c,d-2.67,.884,7.63,1.36,.039)
    for i in range(3):
        g.box("长翼门厅展板","screen",c+1.14+i*.815,d-2.675,2.688,.786,.056,1.265)
    g.box("长翼门厅柔光顶","ceiling",c,d-2.17,4.435,5.6,.546,.021)
    for x in (-3.88,-2.04,2.04,3.88):
        g.box("长翼门框","light",c+x,d-.39,2.68,.104,.126,3.54)
    for z in (.969,3.28,4.394):
        g.box("长翼门框","light",c,d-.39,z,7.85,.116,.105 if z!=3.28 else .18)
    for index,(a,b) in enumerate(((-3.88,-2.04),(-2.04,2.04),(2.04,3.88))):
        g.box("长翼上亮窗","entry",c+(a+b)/2,d-.415,3.855,b-a,.032,.985)
    for s in (-1,1):
        for a,b in ((1.01,2.04),(2.04,2.93),(2.93,3.88)):
            x=c+s*(a+b)/2
            g.box("长翼门玻璃","entry",x,d-.416,2.103,b-a,.035,2.222)
            g.box("防撞白带","white",x,d-.372,2.19,b-a-.05,.014,.134)
            g.box("防撞条小圆标","blue",x-.234,d-.359,2.19,.071,.013,.071)
            g.box("玻璃门细框","light",c+s*a,d-.38,2.103,.038,.04,2.23)
        for x in (2.83,3.035):
            g.tube("长拉手","steel",(c+s*x,d-.246,1.65),(c+s*x,d-.246,2.58),.022,n=10)
            for z in (1.73,2.49):
                g.tube("拉手座","light",(c+s*x,d-.38,z),(c+s*x,d-.246,z),.022)
    letters(g)


def canopy(g):
    c,d=EAST,END_D
    # Tapered, swept steel webs under laminated panes, point clamps above.
    for i in range(9):
        x=c+1.94*(i-4)
        section=[(d-.12,5.30),(d+2.93,5.465),(d+3.65,5.668),
                 (d+3.74,5.785),(d+3.45,5.80),(d-.12,5.728)]
        ring=[(x+s*.054,y,z) for s in (-1,1) for y,z in section]
        g.surf("玻璃雨篷 · 悬臂", "steel", ring,
               [(0,1,2,3,4,5),(11,10,9,8,7,6)]+[(i,i+6,(i+1)%6+6,(i+1)%6) for i in range(6)])
        g.beam("挑梁下缘","light",(x,d-.067,5.315),(x,d+2.94,5.474),.149,.048)
        g.beam("挑梁下缘","light",(x,d+2.94,5.474),(x,d+3.632,5.677),.151,.048)
        for j in range(4):
            y=d+.17+1.174*j
            z=5.927
            for s in (-1,1):
                g.tube("驳接爪","steel",(x,y,z-.185),(x+s*.108,y,z-.05),.015,n=7)
                g.tube("玻璃雨篷 · 点驳头","sink",(x+s*.108,y,z-.065),(x+s*.108,y,z+.018),.034,n=10)
    for j in range(3):
        g.tube("玻璃雨篷 · 横拉杆","light",(c-7.87,d+.40+1.25*j,5.69),
               (c+7.87,d+.40+1.25*j,5.69),.062,n=10)
    axes=[-8.24]+[1.94*(j-4) for j in range(9)]+[8.24]
    for x0,x1 in zip(axes,axes[1:]):
        for j in range(3):
            y=d+.656+j*1.302
            g.box("玻璃雨篷 · 夹胶分片","cover",c+(x0+x1)/2,y,5.899,x1-x0-.01,1.294,.03)
        g.box("玻璃雨篷 · 玻璃封边","teal",c+x0,d+1.95,5.918,.015,3.91,.019)
    for j in range(4):
        g.box("玻璃雨篷 · 玻璃封边","teal",c,d+.005+j*1.302,5.91,16.49,.015,.026)


def east_entry(g):
    c,d=EAST,END_D
    stair(g,c,d,13.8,"grey","端翼门厅")
    g.box("端翼门厅 · 门洞","dark",c,d-4.10,3.12,16.13,.21,5.9)
    g.box("端翼门厅 · 顶面","soff",c,d-1.99,5.471,16.1,4,.136)
    for s in (-1,1):
        g.box("端翼门厅 · 双石柱","iv0",c+3.03*s,d-.655,3.186,1.58,1.38,4.56)
        g.box("端翼门厅 · 侧厅后板","foyer",c+5.81*s,d-3.75,3,4.19,.142,4.53)
        g.box("端翼门厅 · 侧玻璃","side",c+5.884*s,d-.201,3.142,4.095,.022,4.46)
        g.box("端翼门厅 · 侧玻璃内回","side",c+3.945*s,d-2.064,3.142,.027,3.723,4.46)
        for k in range(6):
            x=c+(3.855+k*.809)*s
            g.box("端翼门厅 · 玻璃肋","teal",x,d-.223,3.13,.022,.099,4.41)
        g.box("端翼门厅 · 门口壁柱","iv1",c+7.984*s,d-1.817,3.17,.137,3.634,4.71)
        g.box("端翼门厅 · 压条","trim",c+5.896*s,d-.172,1.01,4.092,.118,.145)
        g.box("端翼门厅 · 侧厅底板","grey",c+5.89*s,d-3.18,.788,4.1,1.38,.214)
        g.box("端翼门厅 · 门侧挂板","iv1",c+2.286*s,d-2.51,3.1,.127,2.32,4.7)
        for j in range(5):
            g.box("端翼门厅 · 侧厅竖梃","trim",c+s*(3.914+j*1.019),d-3.629,3.004,.055,.123,4.44)
        g.box("端翼门厅 · 侧厅柔光顶","ceiling",c+s*5.91,d-2.19,5.376,3.64,.961,.018)
        g.box("端翼门厅 · 内衬","foyer",c+s*1.588,d-3.29,2.73,1.128,.102,3.75)
    for i in range(4):
        x=c-7.3+.83*i
        g.box("候座 · 坐垫","seat",x,d-1.48,1.42,.70,.79,.1)
        g.box("候座 · 靠背","seat",x,d-1.87,1.734,.69,.1,.55)
        for side in (-1,1):
            for y in (-1.78,-1.18):
                g.tube("候座 · 框架","light",(x+side*.3,d+y,.902),(x+side*.3,d+y,1.68),.024)
            g.tube("候座 · 扶手","light",(x+side*.3,d-1.78,1.68),(x+side*.3,d-1.18,1.68),.024)
    for a,b in ((-2.24,-1.034),(-1.034,1.034),(1.034,2.24)):
        for z,h in ((2.257,2.58),(4.435,1.50)):
            g.box("端翼门厅 · 正玻璃","entry",c+(a+b)/2,d-.183,z,b-a,.04,h)
    for x in (-2.2,-1.034,0,1.034,2.2):
        g.box("端翼门框","light",c+x,d-.125,3.1 if x else 2.278,.117,.141,4.353 if x else 2.646)
    for z in (.981,3.638,5.255):
        g.box("端翼门框","light",c,d-.113,z,4.51,.143,.112)
    for s in (-1,1):
        x=c+.059*s
        g.tube("端翼把手","steel",(x,d-.024,2.18),(x,d+.109,2.18),.035,n=10)
        g.tube("端翼把手","light",(x,d+.103,2.18),(x+s*.132,d+.103,2.18),.026,n=10)
    for z in (3.262,4.048):plaque(g,c-3.03,d+.04,z,"steel",1.073,.726)
    plaque(g,c+3.03,d+.04,3.544,"gold",1.069,.80)
    for j in range(8):
        x=c-7.23-j*.687
        g.tube("侧面栏杆","steel",(x,d+1.342,.826-.108*j),(x,d+1.342,1.785-.108*j),.032,n=10)
    for z in (1.56,1.785):
        g.tube("侧面栏杆","steel",(c-7.23,d+1.342,z),(c-12.039,d+1.342,z-.756),.036,n=10)
    g.beam("侧面接坡","grey",(c-6.89,d+.664,.821),(c-12.12,d+.664,-.036),1.397,.17)
    canopy(g)



def leaf_cluster(rng,n,puff):
    """Editable, local mesh prototype. Randomly folded leaves replace ellipsoids.
    The prototype's datablock is used only by its point-instancing node group,
    never linked as a visible or offstage object in another campus location.
    """
    vs,faces=[],[]
    for i in range(n):
        a=i*math.pi*2/(1.618034)
        scale=rng.uniform(.52,1.06)
        b=(i+.5)*2/n-1
        v=Vector((math.cos(a)*math.sqrt(1-b*b),math.sin(a)*math.sqrt(1-b*b),b))
        mid=v*scale
        tangent=Vector((-math.sin(a),math.cos(a),0))
        u=v.cross(tangent)
        phi=rng.uniform(-1.04,1.04)
        width=(tangent*math.cos(phi)+u*math.sin(phi)) * rng.uniform(.105,.25)*puff
        axial=(v*.7+u*.55+tangent*rng.uniform(-.22,.22)).normalized() * rng.uniform(.21,.44)*puff
        centre=mid+u*.063
        k=len(vs)
        vs.extend((mid-axial,mid-width,mid+axial,mid+width,centre))
        faces.extend((k+j,k+(j+1)%4,k+4) for j in range(4))
    name="逸夫楼 · 折叶原型 "+str(n)
    m=bpy.data.meshes.new(name)
    m.from_pydata(vs,[],faces)
    m.update()
    ob=bpy.data.objects.new(name,m)
    ob["原型说明"]="仅供节点组调用，不在主场景中另行放置。"
    return ob


def layered_leaves(g):
    library={}
    shapes={"夏木叶团":(124,1.24),"小梢叶片":(22,1.23),"月季叶簇":(21,1.14),"月季丛":(68,1.20)}
    for ob in g.col.objects:
        if not ob.modifiers or ob.modifiers[0].type!="NODES":continue
        for label,(n,m) in shapes.items():
            if label not in ob.name:continue
            if n not in library: library[n]=leaf_cluster(g.rng,n,m)
            group=ob.modifiers[0].node_group
            geo=group.nodes.new("GeometryNodeObjectInfo")
            geo.transform_space="ORIGINAL"
            geo.inputs["Object"].default_value=library[n]
            material=next(o for o in group.nodes if o.bl_idname=="GeometryNodeSetMaterial")
            group.links.new(geo.outputs["Geometry"],material.inputs["Geometry"])
            sphere=next(o for o in group.nodes if o.bl_idname=="GeometryNodeMeshIcoSphere")
            group.nodes.remove(sphere)
            ob["折叶原型"]=n
            break


def foliage(g,name,mat,x,d,z,rx,rd,rz):
    # Reuse editable node-instancing from the east gate, in the same local
    # parent frame as the building. No opaque photographic billboard.
    g.b.leaf("B017 · "+name,g.mat[mat],*g.p(x,d,z),rx,rd,rz)


def tree(g,x,d,h,r,z0=.042):
    rng=g.rng
    rt=.106*r**.65
    for z,top,mat in ((0,.92,"bark"),(.92,1.10,"band"),(1.10,1.31,"bark")):
        g.tube("行道树刷白",mat,(x,d,z+z0),(x,d,top+z0),rt-.018*z,rt-.018*top,n=11)
    base=(x,d,z0+1.31)
    vx,vd=rng.uniform(-.24,.24),rng.uniform(-.24,.24)
    crown=(x+vx,d+vd,h*.78)
    g.tube("行道树主干","wood",base,crown,rt-.024,.039,n=9)
    for j in range(17):
        f=(j+.3*rng.random())/17
        a=f*math.tau*4.71
        spread=(1.08-.5*f*f)*r*rng.uniform(.59,1.08)
        bx,bd=x+spread*math.cos(a),d+spread*math.sin(a)
        bz=h*(.51+.455*f)+rng.uniform(-.29,.37)
        junction=(x+(bx-x)*.78,d+(bd-d)*.78,bz-.21*h)
        t=.029+.883*f
        start=tuple(v+t*(w-v) for v,w in zip(base,crown))
        origin=Vector(start)
        control=Vector(junction)
        tip=Vector((bx,bd,bz))
        last=origin
        radius=rt*(.319-.14*f)
        for segment in range(1,6):
            k=segment*.2
            point=origin*(1-k)**2+2*control*k*(1-k)+tip*k*k
            point.x+=.089*math.sin(k*math.pi)*math.sin(j*.36+3*k)
            point.y+=.072*math.sin(k*math.pi)*math.cos(j*.54+2*k)
            size=rt*(.319-.14*f)*(1-k)+.012*k
            g.tube("树干分杈","wood",last,point,radius,size,n=6)
            if segment==3:
                branch=point+(tip-point)*.78+Vector((.56*math.cos(a+1.2),.56*math.sin(a+1.2),.12))
                g.tube("次生枝","wood",point,branch,.024,.008,n=5)
                foliage(g,"小梢叶片","frond",*branch,.253,.232,.260)
            last,radius=point,size
        for k in range(4):
            u=a+(.45+k)*math.tau/4
            xx=bx+r*.27*math.cos(u)
            dd=bd+r*.27*math.sin(u)
            zz=bz+r*rng.uniform(-.17,.16)
            g.tube("顶端细枝","wood",(bx,bd,bz-.63),(xx,dd,zz),.018,.005,n=4)
            scale=r*rng.uniform(.149,.257)
            col="frond" if f<.33 else ("tip" if f>.82 else "sprig")
            foliage(g,"夏木叶团",col,xx,dd,zz,scale*1.27,scale,scale*1.25)
            for _ in range(14):
                theta=rng.uniform(0,math.tau)
                t=rng.uniform(-1.1,1.13)
                s=scale*rng.uniform(.12,.47)
                dist=scale*(1.40-.67*abs(t))
                foliage(g,"小梢叶片",rng.choice(("frond","sprig",col,col,"tip")),
                         xx+dist*math.cos(theta),dd+dist*math.sin(theta),zz+scale*1.46*t,
                         s*1.16,s*.86,s*.88)


def roses(g,a,b,d):
    rng=g.rng
    c=(a+b)/2
    g.box("花台 · 侧石","iv0",c,d,.347,b-a,2.03,.70)
    g.box("花台 · 土层","soil",c,d,.718,b-a-.17,1.84,.064)
    for sign in (-1,1):
        g.box("花台 · 压顶","iv0",c,d+sign*.969,.738,b-a+.093,.177,.091)
        g.box("花台 · 端头","iv1",c+sign*(b-a)/2,d,.738,.121,1.8,.091)
    for _ in range(int((b-a)*13)):
        x=rng.uniform(a+.11,b-.11)
        y=rng.uniform(d-.75,d+.75)
        z=rng.uniform(.77,.96)
        r=rng.uniform(.15,.33)
        foliage(g,"月季丛","bud",x,y,z,r,r*.91,.9*r)
        for j in range(5):
            X=x+r*rng.uniform(-.92,.92)
            Y=y+r*rng.uniform(-.92,.92)
            foliage(g,"月季叶簇",rng.choice(("sprig","frond","bud","bud")),X,Y,z+r*.8,r*.422,.098,.082)
    for _ in range(int((b-a)*4.6)):
        x,y,z=rng.uniform(a+.15,b-.15),rng.uniform(d-.77,d+.77),rng.uniform(1.146,1.51)
        stem=(x+rng.uniform(-.13,.13),y+rng.uniform(-.07,.07),.898)
        g.tube("月季 · 花梗","bud",stem,(x,y,z),.008,.005,n=4)
        mat=rng.choice(["red"]*7+["cream","china","china"])
        for j in range(6):
            t=j*math.tau/6+.7
            foliage(g,"月季 · 花瓣",mat,x+.05*math.cos(t),y+.05*math.sin(t),z+.016*(j%2),.040,.044,.045)
        foliage(g,"月季 · 花心",mat,x,y,z+.037,.055,.052,.063)


def walk(g):
    # The as-built source footpath remains selectable and unobstructed between
    # the two interfaces. At its east cap, continue with a tangent curved strip.
    def edge(x):
        return 32.50+(x+19.58)*.87/54.43
    def pave(points,z=.049):
        g.surf("衔接步道","pave",[(x,d,z) for x,d in reversed(points)])
    pave([(-1.4,LONG_D-.04),(12.86,LONG_D-.04),(12.86,edge(12.86)+.064),(-1.4,edge(-1.4)+.064)])
    pave([(12.86,29.44),(34.19,29.78),(34.19,edge(34.19)+.064),(12.86,edge(12.86)+.064)])
    pave([(-1.40,edge(-1.40)+1.754),(34.19,edge(34.19)+1.754),(34.19,36.45),(-1.40,35.92)])
    # A continuous round bend with a clear 5 m corridor between the planting
    # bed and the southern lawn; not an additional interpretation of the GIS path.
    guide=[(34.19,33.08)]
    for j in range(1,12):
        a=j*math.pi/22
        guide.append((34.19+6.62*math.sin(a),39.70-6.62*math.cos(a)))
    guide.append((40.81,40.92))
    for j in range(1,12):
        a=j*math.pi/22
        guide.append((46.08-5.27*math.cos(a),40.92+5.27*math.sin(a)))
    def cross(i):
        x,d=guide[i]
        dx,dd=Vector(guide[min(len(guide)-1,i+1)])-Vector(guide[max(0,i-1)])
        if i in (0,len(guide)-1):dx,dd=1,0
        w=(3.348 if i==0 else 3.223)/math.hypot(dx,dd)
        return (x+dd*w,d-dx*w),(x-dd*w,d+dx*w)
    for i in range(1,len(guide)):
        a,b=cross(i-1)
        c,d=cross(i)
        pave([a,c,d,b],.053)
        g.beam("步道压边","grey",(*b,.055),(*d,.055),.136,.069)
    pave([(46.08,38.49),(70.15,38.49),(70.15,50.21),(46.08,50.21)])
    pave([(68.12,2.15),(71.44,2.15),(71.44,49.04),(70.15,49.04),(70.15,38.49),(68.12,38.49)])
    # Small courtyard service hatch; the ring is not a map feature.
    for i,(r,m) in enumerate(((.37,"plinth"),(.329,"grey"),(.31,"plinth"))):
        g.tube("广场井圈",m,(51.84,45.05,.047+i*.007),(51.84,45.05,.053+i*.007),r,n=40)
    for j in range(-3,4):
        g.box("广场井盖纹","grey",51.84+j*.079,45.05,.069,.026,.58-.06*abs(j),.006)
    # Continuous greensward behind the existing diagonal curb; no intrusive
    # rectangles over the neighbourhood street, GIS path or gate precinct.
    lawn=[(-12.43,-1.22),(78.9,-1.22),(78.9,63.61),(6.02,63.61),(-8.61,43.12),(-12.43,36.86)]
    g.surf("树下草地","lawn",[(x,d,.020) for x,d in reversed(lawn)])
    for xx,dd in ((-5.65,18.12),(60,52.42),(67.15,53.81),(73.05,21.33)):
        for j in range(64):
            x=xx+g.rng.uniform(-3.15,3.15)
            d=dd+g.rng.uniform(-.79,.79)
            h=g.rng.uniform(.21,.49)
            foliage(g,"月季丛","bud",x,d,h*.95,.44,.49,h)
    roses(g,11.32,37.91,27.67)
    roses(g,45.96,48.34,36.02)
    for x in (12.50,18.42,24.36,30.37,36.25):
        tree(g,x,27.64,g.rng.uniform(7.49,10.82),g.rng.uniform(1.13,1.74),.75)
    for x,d,h,r in [(-6.25,24.93,11.93,3.83),(-3.78,30.26,10.5,3.74),
                    (46.86,36.06,8.66,1.40),(14.8,41.33,10.63,3.15),
                    (23.5,40.50,8.48,2.72),(32.27,39.46,10.14,3.26),
                    (33.82,46.02,8.2,2.71),(18.03,49.32,9.66,3.46),
                    (73.66,36.38,12.6,3.61),(72.83,26.86,9.16,2.92),
                    (71.74,41.53,8.9,2.2),(7.98,44.85,10.71,3.52),
                    (-6.72,16.94,10.32,3.81),(-3.50,9.49,9.87,2.65),(-9.50,7.12,11.08,3.12),
                    (72.18,48.55,11.04,2.37),(68.84,53.92,8.42,2.35),(63.98,52.42,7.27,1.92),
                    (45.33,53.91,8.53,2.51),(53.72,52.65,9.81,2.69),(-9.84,20.09,9.49,2.97)]:
        tree(g,x,d,h,r)
    for r,z,k in ((1.37,.27,"iv0"),(1.21,.31,"soil")):
        g.tube("圆树池",k,(11.73,30.89,.052),(11.73,30.89,z),r,n=36)
    tree(g,11.73,30.89,11.3,3.65,.30)
    for j in (-1,1):
        g.box("双色垃圾箱","sink",-.76+j*.244,25.55,.537,.449,.551,.978)
        g.box("分类投口","dark",-.76+j*.244,25.83,.784,.289,.013,.16)
        g.box("分类面板","teal" if j==1 else "steel",-.76+j*.244,25.83,.374,.367,.022,.424)
    g.box("双筒箱盖","trim",-.76,25.55,1.055,1.102,.637,.074)


def view(label,eye,aim,lens):
    def to_site(x,d,z):
        return (440.355+.999311*x+.037118*d,120.074+.037118*x-.999311*d,z)
    return label,to_site(*eye),to_site(*aim),lens


YIFU_VIEWS={
    "yifu-west":view("逸夫楼 · 五字门楣",(1.74,32.28,1.70),(5.52,19.72,3.40),31.1),
    "yifu-east":view("逸夫楼 · 东端玻璃雨篷",(58.57,50.16,1.82),(58.62,38.55,3.25),21.3),
    "yifu-south":view("逸夫楼 · 双翼南面",(-7.14,89.1,2.64),(33.13,21.7,21.10),28.2),
    "yifu-roses":view("逸夫楼 · 月季花台",(34.39,35.98,1.96),(18.84,22.6,5.55),24),
}


def apply_yifu(scene,data):
    g=Yifu(scene,data)
    walls(g)
    west_entry(g)
    east_entry(g)
    walk(g)
    built=g.finish()
    layered_leaves(g)
    scene["逸夫楼 · 两处南门"]=built["objects"]+built["letters"]
    return built
