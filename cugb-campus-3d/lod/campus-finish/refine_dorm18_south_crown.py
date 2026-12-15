"""B013 highest south balcony tiers and documented east/south short roof frame."""
from __future__ import annotations

import bpy
from build_east_gate import Batches
from refine_dorm18_east_crown import PANO_ROOT, _tiers
from refine_dorm18_eave import ROOF_Z, SWITCH, _toggle_new
from refine_dorm18_south import frame, root_of

SCOPE = "22f · 学18楼 · 南墙顶两层与东南透空屋框"
VIEWS = (PANO_ROOT+"63820819/imgs/mobile_r.jpg",
         PANO_ROOT+"63820820/imgs/mobile_l.jpg")
COLUMNS = 9
ROOF_FRAME_H = 1.44
SOUTH_LENGTH = 7.98
EAST_LENGTH = 22.8


def south_grid(f):
    start=.22
    pitch=(f.w-5.18-.48)/COLUMNS
    return pitch, tuple(start+(i+.5)*pitch for i in range(COLUMNS))


def apply_dorm18_south_crown(scene,parent,full):
    root=root_of(scene)
    assert root[SWITCH] == 1 and bpy.data.collections.get(SCOPE) is None
    f,faces=frame(full)
    assert f.n.y < -.999 and len(faces)==8
    # New addition group is independent from both the existing southern
    # street landscape and the earlier east facade completion.
    group=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(group)
    group["证据 100·r"],group["证据 101·l"]=VIEWS
    group["范围"]="南墙第15/16层；东南角两面已见的局部透空屋框。不改屋面标高、入口楼梯或两侧底层。"
    group["尺寸说明"]="底图位置+全景形态。标称屋框高1.44米，只是与层高的影像比例；屋框后的暗色细护栏不等同于墙。"
    spacing,centers=south_grid(f)
    _tiers(root,group,f,spacing,centers,f.w-.77,"南")

    roof=bpy.data.collections.new("B013 · 屋面轮廓 · 东南可见透空梁架")
    group.children.link(roof)
    b=Batches(roof)
    light=bpy.data.materials["学18 浅色阳台外缘"]
    dark=bpy.data.materials["学18 细竖金属栏杆"]
    raw=ROOF_Z
    for edge,fr,a,c,breaks in (
        ("东侧",faces[2],.130,EAST_LENGTH,(.130,5.32,7.39,11.19,15.03,18.87,EAST_LENGTH)),
        ("南侧",f,f.w-SOUTH_LENGTH,f.w-.125,(f.w-SOUTH_LENGTH,f.w-4.00,f.w-.125)),
    ):
        def put(part,mat,x,d,z,w,t,h):
            fr.box(b,f"B013 · 屋面{edge} · {part}",mat,x,d,z,w,t,h)
        # Posts are on the mapped roof, not beyond the pitch edge. Corners
        # are intentionally joined by a separate minimum-size quoin.
        put("浅色底坎",light,(a+c)/2,-.140,raw+.060,c-a,.36,.231)
        for j,u in enumerate(breaks):
            put("竖短柱",light,u,-.171,raw+.655,.239,.302,1.38)
        for u,v in zip(breaks,breaks[1:]):
            put("白色贯通顶梁",light,(u+v)/2,-.169,raw+ROOF_FRAME_H-.130,v-u+.032,.326,.26)
            if edge=="东侧" and v>7.40: continue
            # Low dark rods visible behind the white rectangular openings
            # near the corner of the photo, without filling the openings.
            n=round((v-u)/.20)
            for j in range(1,n):
                put("背后低细杆",dark,u+(v-u)*j/n,-.324,raw+.428,.022,.025,.62)
            put("背后低横杆",dark,(u+v)/2,-.322,raw+.733,v-u+.012,.04,.033)
    for o in b.flush():
        o.parent=root
        o.matrix_parent_inverse=root.matrix_world.inverted()
        _toggle_new(o,root)
        o["建模依据"]="100·r、101·l；可见白实心框与透空区，未推定背面。"
    return group
