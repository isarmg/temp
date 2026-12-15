"""B013 photo-verified south plinth, six stone rises, and recessed metal/glass lobby.

Only this B013 geometry is changed. Prospective west/north exteriors and the
building envelope height stay as existing. The shallow view void is not a dorm interior.
"""
import argparse
import gzip
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_blender import collection
from build_east_gate import Batches, noise_mat, rgb
from refine_priority_dorms import attach_meshes
from refine_teaching_1 import Front

SCOPE="22b · 学18楼 · 南门宽阶与双层基座"
OLD="B013 · 南墙阳台"
MARK="B013南门公开实景"
VG="B013 南基座继承件停显"
MASK="B013 · 南墙首两排实景替换"
CUT="B013 · 南口室外浅凹刀体"
CUT_COLS="B013 · 南墙旧矮段立柱切口"
CUT_MOD="B013 · 南门玻璃后浅凹"
CUT_COLS_MOD="B013 · 保留原高处立柱"
LOW,ROOF,HEIGHT_LIMIT=-.027,44.75,6.615
A,B=16.02,29.93
A_TOP,B_TOP=14.82,31.01
LEFT,RIGHT=16.56,29.42
FRONT=1.746
DEPTH=-.978
WELL_BACK=-2.264
PLATFORM=.937
STAIR_FRONT=3.603
N=6
RUN=.316
LAND_FRONT=STAIR_FRONT-N*RUN
APRON_FRONT=STAIR_FRONT+.91
APRON_TOP=-.020
APRON_BOTTOM=-.138
SILL=6.12
SKY_TOP=6.537
WEST_BAYS=((.51,5.05),(5.08,10.17),(10.19,15.52))
EAST_BAYS=((30.39,33.58),(33.61,37.18),(37.21,40.65),(40.68,43.45))
XBAYS=WEST_BAYS+EAST_BAYS
GLAZE_AXIS=(LEFT,17.78,19.49,21.33,23.21,25.67,27.54,RIGHT)
CLOSED=(19.36,21.744)
OPEN=(23.298,25.58)
door_groups=(CLOSED,OPEN)
FLOOR_DEFS=(.71,3.665)
WELLS=tuple((x-1.00,x+1.0) for x in (17.31,20.90,24.50,28.10))
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
LINKS=tuple(PANO+f"{n}/imgs/mobile_{t}.jpg" for n,t in (
    (69255117,"l"),(69255117,"b"),(69255117,"u"),(63820821,"b"),
    (63820819,"r"))) + ("https://www.dxsbb.com/news/16285.html",
    "https://img.dxsbb.com/upFiles/infoImg/2022082934836825.jpg",
    "https://hqjt.cugb.edu.cn/c/2023-05-31/780705.shtml")
LIMIT=("只替换学18楼南墙最低两排和南门实际构件；西/北面、东阳台、三排以上、檐高44.75m与"
       "项目边界原样。南门6级踏边、4只方形井、深退玻璃、斜金属包墙及浅色护栅据照片。"
       "跨距、进深、分缝、门扇角度为非测绘估配；只补门阶下和前方0.91m承托坪，不延西路；不建宿舍内部、不补西闸机和文字。")


def root_of(scene):
    r,=[o for o in scene.objects if o.get("档案编号")=="B013" and o.get("地图ID")=="w244249223"]
    assert r.get("东区单栋例外") and r["高度 m"]==ROOF and len(r.data.vertices)==16
    return r


def frame(full):
    r,=[p for p in full["buildings"] if p.get("key")=="w244249223" and p.get("name")=="学18楼"]
    ring=r["polygon"][0]
    fs=[Front(a,b) for a,b in zip(ring,ring[1:]+ring[:1])]
    f=fs[1]
    assert len(fs)==8 and f.n.y<-.999 and 43.94<f.w<43.98
    return f,fs


def materials():
    p={
        "stone":("学18南门灰花岗石","8b8983","a6a6a0",.76,8,211,.0026),
        "apron":("学18南门小承托坪混凝土","878989","a6aba6",.88,8,184,.0025),
        "edge":("学18南门深灰踏边","666563","9d9b95",.79,8,195,.002),
        "base":("学18南墙首两排瓷白","b8c4c2","d0dbd5",.78,8,170,.0032),
        "recess":("学18南浅护栏内暗灰背墙","464a46","6b706a",.84,8,152,.003),
        "fill":("学18南门中性浅进深收口","a6aca8","c0c7c4",.88,8,167,.003),
        "clad":("学18南门浅灰铜暖铝板","96917e","a5a190",.42,7,164,.0012,.45),
        "seam":("学18南门金属包墙深缝","4c4d46","74746b",.67,8,145,.001),
        "clear":("学18南门青灰透射玻璃","435551","829a94",.25,8,160,.0007,.13),
        "tint":("学18南门青灰上亮玻璃","67817b","9cad9e",.28,8,160,.0007,.12),
        "sky":("学18南门方井乳白玻璃","aab7b5","c3cec8",.41,8,157,.0009,.05),
        "darkgl":("学18南入口浅框蓝灰玻璃","4c605e","7a9490",.36,8,175,.002,.10),
        "chrome":("学18南门旧银不锈钢","adb4ad","d0d8ce",.28,8,179,.001,.65),
        "bar":("学18南门护窗深银条","7c837e","a1aba2",.54,8,143,.002,.25),
        "light":("学18南门可见白色圆灯","ccd6ca","eef2e9",.52,8,143,.001,.05),
    }
    m={k:noise_mat(*v) for k,v in p.items()}
    for k,color,t,rough in (("clear","57716a",.39,.18),("tint","8a9b90",.19,.32),
                            ("darkgl","566d68",.19,.30),("sky","b9c9c5",.08,.43)):
        nt=m[k].node_tree
        sh=nt.nodes.get("Principled BSDF")
        for key in ("Base Color","Normal"):
            for link in list(sh.inputs[key].links):nt.links.remove(link)
        sh.inputs["Base Color"].default_value=rgb(color)
        sh.inputs["Transmission Weight"].default_value=t
        sh.inputs["Coat Weight"].default_value=.57 if k=="clear" else .32
        sh.inputs["Roughness"].default_value=rough
        if k=="sky":
            sh.inputs["Emission Color"].default_value=rgb("b9c9c4")
            sh.inputs["Emission Strength"].default_value=.095
    return m


def block(f,g,tag,mat,u0,u1,d0,d1,h0,h1):
    f.box(g,tag,mat,(u0+u1)*.5,(d0+d1)*.5,(h0+h1)*.5,u1-u0,d1-d0,h1-h0)


def solid(g,k,m,verts):
    g.surf(k,m,verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])


def mesh_clip(f,col,root,name,u0,u1,d0,d1,z0,z1):
    # Ensure the winding is outward even though local depth is normal to the
    # right side of the façade direction and the (axis,depth,z) frame is left-handed.
    verts=[f.p(u,d,z) for z in (z0,z1) for u,d in ((u0,d0),(u0,d1),(u1,d1),(u1,d0))]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    mesh.update()
    o=bpy.data.objects.new(name,mesh);col.objects.link(o)
    o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted()
    o.display_type="WIRE";o.hide_render=True;o.hide_set(True)
    o["作用"]="可编辑局部差集，可关闭以恢复原场景"
    return o


def difference(obj,label,blade):
    assert label not in obj.modifiers
    mod=obj.modifiers.new(label,"BOOLEAN")
    mod.object=blade;mod.operation="DIFFERENCE";mod.solver="EXACT"
    return mod


def old_lower(root,f):
    col=bpy.data.collections[OLD]
    assert all(o.parent==root and o.type=="MESH" for o in col.objects)
    sides=[o for o in col.objects if "浅色连续立柱" in o.name]
    assert len(sides)==1
    chosen={}
    for o in col.objects:
        if o in sides or "偏暖墙带" in o.name:
            continue
        pts=[o.matrix_world@q.co for q in o.data.vertices]
        assert len(pts)%8==0
        ids=[]
        for k in range(0,len(pts),8):
            box=pts[k:k+8]
            if max(q.z for q in box)<=HEIGHT_LIMIT+.008:
                assert all(-.058<(q-f.a).dot(f.v)<f.w+.058 for q in box)
                ids.extend(range(k,k+8))
        if ids:
            chosen[o.name]=ids
    return chosen,sides[0]


def install_old(root,f,col):
    chosen,side=old_lower(root,f)
    n=sum(len(ids)//8 for ids in chosen.values())
    assert n>320
    for name,ids in chosen.items():
        o=bpy.data.objects[name]
        assert not o.hide_render and not o.hide_viewport and VG not in o.vertex_groups
        vg=o.vertex_groups.new(name=VG)
        vg.add(ids,1.,"REPLACE")
        mod=o.modifiers.new(MASK,"MASK")
        mod.vertex_group=vg.name;mod.invert_vertex_group=True;mod.use_smooth=False
    shell=mesh_clip(f,col,root,CUT,LEFT-.028,RIGHT+.028,WELL_BACK+.04,.339,PLATFORM-.058,6.168)
    difference(root,CUT_MOD,shell)
    clips=mesh_clip(f,col,root,CUT_COLS,-.083,f.w+.083,-.08,1.199,-.11,HEIGHT_LIMIT)
    difference(side,CUT_COLS_MOD,clips)
    return n


def apron(f,g,m):
    # Both photographs show continuous plain grey hardscape beneath the wide
    # treads. The master intentionally has no west-side ground here; model
    # only the stair landing/contact strip, not the missing campus roadway.
    a,b=A-.749,B+.684
    d0=LAND_FRONT-.168
    d1=APRON_FRONT
    corners=((a+.044,d0),(a,d0+.075),(a,d1-.173),(a+.146,d1),
             (b-.145,d1),(b,d1-.170),(b,d0+.076),(b-.043,d0))
    k=len(corners)
    vs=[f.p(u,d,z) for z in (APRON_BOTTOM,APRON_TOP) for u,d in corners]
    faces=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]
    faces.extend((j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k))
    g.surf("南门 · 仅门阶下和前方的局部灰坪",m["apron"],vs,faces)


def steps(f,g,m):
    a,b=A-.584,B+.525
    rise=(PLATFORM-LOW)/N
    for j in range(1,N+1):
        d0=STAIR_FRONT-j*RUN
        d1=STAIR_FRONT-(j-1)*RUN
        z=LOW+rise*j
        block(f,g,"南门 · 六级实地灰石宽阶",m["stone"],a,b,d0-.014,d1,LOW,z-.026)
        block(f,g,"南门 · 台阶浅灰整石盖面",m["stone"],a-.015,b+.015,d0-.015,d1+.023,z-.028,z)
        block(f,g,"南门 · 每级灰条踏鼻阴缝",m["edge"],a-.015,b+.015,d1-.009,d1+.024,z-.054,z-.028)
    block(f,g,"南门 · 深退入口顶平台",m["stone"],A-.574,B+.522,WELL_BACK+.018,LAND_FRONT+.017,LOW,PLATFORM)
    def step_at(d):
        return min(N,max(0,int(math.floor((STAIR_FRONT-d)/RUN))+1))*rise+LOW
    for u in (a+.158,b-.157):
        depths=(STAIR_FRONT-.129,3.013,2.389,1.804,1.413)
        heights=[]
        for d in depths:
            z=step_at(d)
            heights.append(z+.949)
            block(f,g,"南门 · 双侧栏杆落脚方钢",m["chrome"],u-.071,u+.071,d-.059,d+.059,z-.009,z+.034)
            f.tube(g,"南门 · 银色护栏立管",m["chrome"],(u,d,z+.025),(u,d,z+.949),.028)
        for j,(xa,xb) in enumerate(zip(depths,depths[1:])):
            for zdrop,r in ((0.,.027),(.33,.020),(.638,.018)):
                f.tube(g,"南门 · 跟随坡度的三道横向栏杆",m["chrome"],
                       (u,xa,heights[j]-zdrop),(u,xb,heights[j+1]-zdrop),r)


def grille(f,g,m,a,b,z,w,h,lower):
    u=(a+b)/2
    # Continuous painted concrete bays have depressed grey panels; steel grid
    # remains model geometry (closer to square on the lowest floor).
    block(f,g,"南墙低 · 窗格暗灰后墙",m["recess"],a+.07,b-.07,-.024,.187,z+.181,z+2.610)
    block(f,g,"南墙低 · 原实见冷灰玻璃",m["darkgl"],u-w*.36,u+w*.36,.209,.259,z+.61,z+2.501)
    block(f,g,"南墙低 · 矮格窗下灰铝横叶",m["bar"],a+.23,b-.23,.572,.739,z+.274,z+.797)
    for j in range(4):
        block(f,g,"南墙低 · 窗下哑光细横片",m["seam"],a+.314,b-.315,.737,.781,z+.365+j*.108,z+.394+j*.108)
    e0,e1=a+.271,b-.279
    n=max(12,round((e1-e0)/.162))
    for i in range(n+1):
        u0=e0+i*(e1-e0)/n
        f.tube(g,"南墙低 · 真实立护栅",m["bar"] if lower else m["chrome"],(u0,.737,z+.824),(u0,.737,z+2.63),.021)
    for s in (z+.812,z+1.277,z+2.64):
        f.tube(g,"南墙低 · 细护栅横框",m["bar"],(e0-.05,.735,s),(e1+.05,.735,s),.033)
    if lower:
        for i in range(n):
            u0,u1=e0+i*(e1-e0)/n,e0+(i+1)*(e1-e0)/n
            um=(u0+u1)*.5
            for zbase,sign in ((z+.820,1),(z+2.603,-1)):
                f.tube(g,"南墙低 · 实见折线钢护条",m["bar"],(u0,.770,zbase),(um,.770,zbase+.218*sign),.014)
                f.tube(g,"南墙低 · 实见折线钢护条",m["bar"],(um,.770,zbase+.218*sign),(u1,.770,zbase),.014)
    for u0 in (a+.119,b-.117):
        block(f,g,"南墙低 · 浅瓷白混凝土立柱",m["base"],u0-.132,u0+.132,-.011,.851,z-.133,z+2.948)
    block(f,g,"南墙低 · 浅白分层起挑板",m["base"],a-.036,b+.033,-.026,.858,z+.060,z+.322)


def base(f,g,m):
    for a,b in ((.026,LEFT-.025),(RIGHT+.025,f.w-.019)):
        block(f,g,"南墙低 · 两侧灰基座裹面",m["base"],a,b,-.018,.129,LOW,6.265)
        block(f,g,"南墙低 · 两端灰脚贴地",m["stone"],a,b,.108,.286,LOW,.516)
    for a,b in XBAYS:
        for j,z in enumerate(FLOOR_DEFS):
            grille(f,g,m,a,b,z,b-a,2.64,j==0)
    # Only the right return's downpipe is pinned by the independent photo.
    ux=B+.338
    f.tube(g,"南墙低 · 门右浅色落水管",m["base"],(ux,.839,.346),(ux,.839,3.658),.061)
    f.tube(g,"南墙低 · 门右弯管向墙",m["base"],(ux,.839,3.658),(ux-.203,.747,3.758),.059)


def shell_walls(f,g,m):
    def u_at(side,z,depth):
        t=(z-PLATFORM)/(SILL-PLATFORM)
        d=(depth-DEPTH)/(FRONT-DEPTH)
        if side==0:
            return LEFT*(1-d)+(A+(A_TOP-A)*t)*d
        return RIGHT*(1-d)+(B+(B_TOP-B)*t)*d
    for side,sign in ((0,-1),(1,1)):
        zlevels=[PLATFORM+j*(SILL-PLATFORM)/6 for j in range(7)]
        ds=[DEPTH,DEPTH+.834,DEPTH+1.71,FRONT]
        for i,(d0,d1) in enumerate(zip(ds,ds[1:])):
            for j,(z0,z1) in enumerate(zip(zlevels,zlevels[1:])):
                def cubical(gap,near,th,k,key):
                    corners=[(d,z) for d,z in ((d0+gap,z0+gap),(d1-gap,z0+gap),(d1-gap,z1-gap),(d0+gap,z1-gap))]
                    verts=[f.p(u_at(side,z,d)+sign*u,d,z) for u in (near,th) for d,z in corners]
                    if side==1:
                        verts=[verts[i] for i in (3,2,1,0,7,6,5,4)]
                    solid(g,key,m[k],verts)
                cubical(.007,-.032,.428,"clad","南门 · 微斜返墙逐块暖灰金属包板")
                cubical(0,.011,.078,"seam","南门 · 斜返墙板间深缝基层")
        # Vertical stone at the visible front ends is modeled separately from the glass.
        z0,z1=PLATFORM,SILL
        corners=[(FRONT-.052,z0),(FRONT+.068,z0),(FRONT+.068,z1),(FRONT-.052,z1)]
        vs=[f.p(u_at(side,z,d)+sign*u,d,z) for u in (0,.391) for d,z in corners]
        if side:vs=[vs[i] for i in (3,2,1,0,7,6,5,4)]
        solid(g,"南门 · 前口金属压边",m["clad"],vs)
    rearA,rearB=LEFT-.041,RIGHT+.039
    block(f,g,"南门 · 浅景深顶收口",m["fill"],rearA,rearB,WELL_BACK,DEPTH+.137,5.953,6.188)
    block(f,g,"南门 · 浅景深中性后墙",m["fill"],rearA,rearB,WELL_BACK-.043,WELL_BACK+.043,PLATFORM,6.119)


def soffit(f,g,m):
    left,right=A_TOP-.335,B_TOP+.311
    top=SKY_TOP
    d0,d1=-.061,1.218
    # Metal roof plate surrounds, rather than paints over, the four square light wells.
    block(f,g,"南门 · 金属挑檐前包沿",m["clad"],left,right,FRONT-.234,FRONT+.091,SILL-.028,top)
    block(f,g,"南门 · 后排完整挂顶",m["clad"],LEFT-.058,RIGHT+.057,DEPTH+.029,d0,SILL,top)
    block(f,g,"南门 · 檐下前排铝板",m["clad"],left,right,d1,FRONT-.167,SILL,top)
    ends=[(left,WELLS[0][0])]+[(WELLS[j][1],WELLS[j+1][0]) for j in range(3)]+[(WELLS[-1][1],right)]
    for a,b in ends:
        block(f,g,"南门 · 方井之间实心吊顶框",m["clad"],a,b,d0,d1,SILL,top)
    for a,b in WELLS:
        fx=(a+b)/2
        for e in (a,b):
            block(f,g,"南门 · 方井内壁铝框",m["clad"],e-.059,e+.059,d0,d1,SILL+.016,top)
        for e in (d0,d1):
            block(f,g,"南门 · 方井内壁铝框",m["clad"],a,b,e-.051,e+.051,SILL+.022,top)
        block(f,g,"南门 · 四方井深处的浅玻璃",m["sky"],a+.060,b-.059,d0+.062,d1-.061,top-.079,top-.043)
        for d in (DEPTH+.232,1.504):
            f.tube(g,"南门 · 原位圆形顶灯",m["light"],(fx,d,SILL-.028),(fx,d,SILL+.020),.092)
    for u in (15.53,17.30,19.11,20.90,22.71,24.51,26.30,28.10,29.90):
        for a,b in ((DEPTH+.063,d0-.004),(d1+.004,FRONT-.241)):
            f.tube(g,"南门 · 金属吊顶分格细缝",m["seam"],(u,a,SILL-.01),(u,b,SILL-.01),.012)


def rear_glazing(f,g,m):
    front=DEPTH+.161
    frame_top=6.098
    door_top=PLATFORM+2.347
    y=[PLATFORM+.053,door_top,4.846,frame_top-.065]
    for k,(z0,z1) in enumerate(zip(y,y[1:])):
        for a,b in zip(GLAZE_AXIS,GLAZE_AXIS[1:]):
            segments=[(a,b)]
            if k==0:
                for l,r in door_groups:
                    new=[]
                    for u,w in segments:
                        if w<=l or u>=r:
                            new.append((u,w))
                        else:
                            if u<l:new.append((u,l))
                            if w>r:new.append((r,w))
                    segments=new
            for j,(a0,b0) in enumerate(segments):
                if b0-a0>.072:
                    block(f,g,"南门 · 暖绿灰高透幕墙板",
                          m["tint"] if k==2 and (int(a0*2.)%3!=0) else m["clear"],
                          a0+.02,b0-.022,front-.036,front+.014,z0+.028,z1-.025)
    for x in GLAZE_AXIS:
        # Middle and upper tall panes separated by fine dark metal, doors have their own jambs.
        z0=door_top if any(a+.001<x<b-.001 for a,b in door_groups) else PLATFORM+.039
        block(f,g,"南门 · 幕墙深灰立梃",m["seam"],x-.027,x+.027,front-.024,front+.055,z0,frame_top)
    for z in (*y[1:],frame_top-.031):
        block(f,g,"南门 · 幕墙分层横梃",m["seam"],LEFT,RIGHT,front-.03,front+.062,z-.029,z+.029)
    for a,b in door_groups:
        for u in (a,b):
            block(f,g,"南门 · 两樘独立银色门套",m["chrome"],u-.049,u+.049,front-.152,front+.076,PLATFORM,door_top+.096)
        block(f,g,"南门 · 两樘独立银色门套",m["chrome"],a-.05,b+.051,front-.119,front+.082,door_top-.044,door_top+.092)

    def leaf(a,b,angle,hinge_right,state):
        w=b-a
        h=2.177
        hu=b if hinge_right else a
        xa=-1 if hinge_right else 1
        az=math.radians(angle)
        du=lambda u:hu+xa*u*math.cos(az)
        dd=lambda u:front-u*math.sin(az)
        def P(x,t,z):
            return f.p(du(x),dd(x)+t,z)
        x0,x1=.040,w-.033
        z0,z1=PLATFORM+.027,PLATFORM+.027+h
        verts=[P(x,d,z) for d in (-.018,.021) for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1))]
        if hinge_right:verts=[verts[i] for i in (3,2,1,0,7,6,5,4)]
        solid(g,"南门 · "+state,m["clear"],verts)
        for x in (x0,x1):
            g.tube("南门 · 门边细银框",m["chrome"],P(x,.032,z0),P(x,.032,z1),.023,.023,6)
        for z in (z0,z1):
            g.tube("南门 · 门边细银框",m["chrome"],P(x0,.027,z),P(x1,.027,z),.024,.024,6)
        xp=w-.132
        for d in (-.117,.123):
            g.tube("南门 · 门把双面立管",m["chrome"],P(xp,d,PLATFORM+.792),P(xp,d,PLATFORM+1.61),.025,.025,9)
            for z in (PLATFORM+.862,PLATFORM+1.516):
                g.tube("南门 · 门把间隔杆",m["chrome"],P(xp,d,z),P(xp,0,z),.022,.022,7)
    for pair,index in ((CLOSED,0),(OPEN,1)):
        a,b=pair
        mid=(a+b)/2
        leaf(a+.051,mid-.021,0 if index==0 else 74,False,"左双扇玻璃门" if index==0 else "右双扇玻璃门 · 活叶")
        leaf(mid+.021,b-.051,0 if index==0 else 69,True,"左双扇玻璃门" if index==0 else "右双扇玻璃门 · 活叶")
    u=(GLAZE_AXIS[-2]+RIGHT)/2
    # Right-hand glazing's visible shallow dark frame is not a new entry.
    block(f,g,"南门 · 右侧横向凸框",m["seam"],u-.691,u+.692,front+.023,front+.111,PLATFORM+1.041,PLATFORM+2.177)
    block(f,g,"南门 · 右侧凸框青灰玻璃",m["darkgl"],u-.619,u+.617,front+.114,front+.135,PLATFORM+1.116,PLATFORM+2.114)


def apply_dorm18_south(scene,parent,full):
    if bpy.data.collections.get(SCOPE):raise RuntimeError("学18南墙最低两排已处理")
    scene.view_layers[0].update()
    r=root_of(scene)
    f,_=frame(full)
    col=collection(SCOPE,parent or scene.collection)
    col["来源"]="校方专设全景18号楼l/b/u以及2022独立近照；100/102联校医院确认南侧"
    col["照片"]="\n".join(LINKS)
    col["范围及估配"]=LIMIT
    col["南面原旧饰件可关闭遮罩块数"]=install_old(r,f,col)
    g=Batches(col)
    m=materials()
    base(f,g,m)
    apron(f,g,m)
    steps(f,g,m)
    shell_walls(f,g,m)
    soffit(f,g,m)
    rear_glazing(f,g,m)
    attach_meshes(g,r)
    for o in col.objects:
        o[MARK]="南墙首两排近景"
    return col


def read_layers(path):
    with gzip.open(path,"rt",encoding="utf-8") as s:return json.load(s)


def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("campus_layers",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    c=apply_dorm18_south(bpy.context.scene,None,read_layers(a.campus_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(a.output.resolve()),compress=True)
    print("DORM18_SOUTH",len(c.objects),c["南面原旧饰件可关闭遮罩块数"],a.output)


if __name__=="__main__":
    cli()
