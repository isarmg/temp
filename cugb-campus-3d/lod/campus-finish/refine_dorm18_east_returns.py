"""B013, east near-gold tiers: open balcony side and add physical side guard."""
from __future__ import annotations

import bpy
from build_east_gate import Batches
from refine_dorm18_east_crown import PANO_ROOT, grid
from refine_dorm18_eave import SWITCH, _toggle_new, new_floor
from refine_dorm18_south import frame, root_of

SCOPE="22g · 学18楼 · 东墙金色竖带旁阳台侧栏"
CUTTER="B013 · 东侧转角柱 · 可逆修正工具"
MODIFIER="B013 · 金带角侧返开口"
LEVELS=tuple(range(6,12))
PIER_X=4.44
EVIDENCE=(PANO_ROOT+"63820819/imgs/mobile_r.jpg",
          PANO_ROOT+"63820820/imgs/mobile_l.jpg",
          PANO_ROOT+"63820821/imgs/mobile_b.jpg")


def first_pier():
    group=bpy.data.collections["B013 · 东墙阳台"]
    o,=[obj for obj in group.objects if "浅色连续立柱" in obj.name]
    return o


def apply_dorm18_east_returns(scene,parent,full):
    root=root_of(scene)
    p=first_pier()
    assert root[SWITCH] == 1 and p.parent==root and p.data.shape_keys is not None
    assert bpy.data.collections.get(SCOPE) is None and p.modifiers.get(MODIFIER) is None
    _,faces=frame(full)
    f=faces[2]
    spacing,centers=grid(f)
    align=centers[0]-(spacing-.21)/2
    assert abs(align-PIER_X-.105)<1e-8

    group=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(group)
    group["证据 100 101 102"]="；".join(EVIDENCE)
    group["范围"]="东墙金带侧第一列、7–12层；保留楼板、其他列、首层、15/16层和屋顶。"
    group["测绘说明"]="三机位看见突出楼板沿与侧面开口栏杆；均为影像比例，非现场测量。"
    g=Batches(group)
    metal=bpy.data.materials["学18 细竖金属栏杆"]
    for k in LEVELS:
        z=new_floor(k)
        h=new_floor(k+1)-z
        f.box(g,CUTTER,metal,PIER_X,.586,z+(h-.003)*.5,.289,.950,h-.177)
        x=align-.029
        for j in range(10):
            d=.18+j*(.897-.18)/9
            f.box(g,"B013 · 金带返侧 · 独立侧立杆",metal,x,d,z+.556,.037,.024,.965)
        for zz in (.115,1.031):
            f.box(g,"B013 · 金带返侧 · 实体侧横栏",metal,x,.532,z+zz,.042,.77,.041)
    for o in g.flush():
        o.parent=root
        o.matrix_parent_inverse=root.matrix_world.inverted()
        _toggle_new(o,root)
        if o.name!=CUTTER:
            o["建模依据"]="官方全景100-r/101-l/102-b：能穿视近黄带阳台侧缘，深度估计。"
            continue
        # The hidden editable cutter is an explicit restoration artifact:
        # when archive eave mode is off its evaluated mesh is empty and the
        # legacy pier remains unchanged.
        o.display_type="WIRE"
        o.hide_render=True
        o.hide_set(True,view_layer=scene.view_layers[0])
        mod=p.modifiers.new(MODIFIER,"BOOLEAN")
        mod.operation="DIFFERENCE"
        mod.solver="EXACT"
        mod.object=o
    return group
