"""B013 east façade: finish the two balcony rows documented at the eave."""
from __future__ import annotations

import bpy

from build_east_gate import Batches
from refine_dorm18_eave import ROOF_Z, SWITCH, _toggle_new, new_floor
from refine_dorm18_south import frame, root_of

SCOPE = "22e · 学18楼 · 东墙檐口两层阳台"
COLUMNS = 5
START = .22 + 4.22
PANO_ROOT = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
EVIDENCE = (PANO_ROOT+"63820820/imgs/mobile_l.jpg", PANO_ROOT+"63820821/imgs/mobile_b.jpg")
LEVELS = (14,15)


def grid(f):
    width=(f.w-4.22-.48)/COLUMNS
    return width, tuple(START+(j+.5)*width for j in range(COLUMNS))


def apply_dorm18_east_crown(scene, parent, full):
    root = root_of(scene)
    assert root[SWITCH] == 1 and bpy.data.collections.get(SCOPE) is None
    _, faces = frame(full)
    f=faces[2]
    assert f.n.x > .999 and 27.38<f.w<27.40
    width, centers=grid(f)
    group=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(group)
    group["公开影像1"],group["公开影像2"]=EVIDENCE
    group["范围"]="只补东墙第15和16层与紧邻金色纵带的两道窄窗；连续立柱和原标称层带保持不动。"
    group["测绘说明"]="101、102全景均见东墙阳台格直达女儿墙；沿用已建东墙轴线，构件近似，非现场测绘。"
    _tiers(root,group,f,width,centers,.30+.63,"东")
    return group


def _tiers(root,group,f,width,centers,window_x,orientation):
    m={key:bpy.data.materials[name] for key,name in {
        "deck":"学18 浅色阳台外缘","bal":"学18 阳台暗墙和立柱缝",
        "blue":"学18 灰蓝玻璃","frame":"学18 阳台门浅铝框",
        "bar":"学18 细竖金属栏杆"}.items()}
    for k in LEVELS:
        col=bpy.data.collections.new(f"B013 · {orientation}墙檐口 · 第{k+1}层")
        group.children.link(col)
        g=Batches(col)
        z=new_floor(k)
        top=new_floor(k+1)
        pitch=top-z
        def box(key, mat, x, d, h, w, t, v):
            f.box(g, f"B013{orientation}墙{k+1:02d} · {key}",m[mat],x,d,h,w,t,v)
        for j,x in enumerate(centers):
            w=width-.21
            # Slab runs slightly into the facade and into the continuous
            # pier fronts; the existing eave datum ledger stays seated.
            box("整块挑台楼板","deck",x,.460,z,w+.045,.974,.173)
            box("背墙","bal",x,.071,z+pitch/2,w,.161,pitch)
            box("双扇玻璃","blue",x,.172,z+1.230,w*.53,.036,2.28)
            for q in (-1,0,1):
                box("双扇竖边框","frame",x+q*w*.265,.192,z+1.234,.055,.041,2.32)
            for v in (.088,2.382):
                box("双扇横边框","frame",x,.194,z+v,w*.53,.046,.055)
            # Guard low field is distinct from the finer screening above;
            # bar feet overlap the slab top rather than hanging in space.
            count=max(12,round(w/.167))
            for q in range(1,count):
                bx=x+w*(q/count-.5)
                box("栏杆立条","bar",bx,.898,z+.557,.022,.028,.956)
                box("阳台高细竖栅","bar",bx,.896,z+(pitch+1.00)/2-.029,.013,.019,pitch-1.055)
            for v in (.113,1.033):
                box("护栏横杆","bar",x,.900,z+v,w+.018,.039,.037)
            box("高细竖栅顶部压杆","bar",x,.897,top-.062,w+.018,.035,.032)
            # Matching underside for last upper bay visually meeting eave.
            if k == LEVELS[-1]:
                box("檐口实体顶板","deck",x,.452,ROOF_Z-.095,w+.062,.951,.188)
        # Existing east yellow strip is subtracted from the balcony grid.
        # The two windows anchor exactly above the inherited strip frames.
        x=window_x
        box("暖黄纵带窄窗","blue",x,.118,z+1.38,.59,.054,1.44)
        for q in (-.296,0,.296):
            box("窄窗竖框","frame",x+q,.149,z+1.38,.042,.044,1.474)
        for v in (.66,2.10):
            box("窄窗横框","frame",x,.150,z+v,.63,.050,.047)
        box("窄窗浅阈","frame",x,.148,z+.63,.72,.15,.08)
        for o in g.flush():
            o.parent=root
            o.matrix_parent_inverse=root.matrix_world.inverted()
            _toggle_new(o,root)
            o[f"{orientation}墙上排层序"]=k
            o["全景校对"]="东南多个机位核见连续格；宽度沿旧轴线估计。"
