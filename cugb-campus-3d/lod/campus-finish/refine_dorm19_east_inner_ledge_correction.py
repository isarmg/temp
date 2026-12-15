"""B012: retire only the old i6 upper balcony slivers beside the i7 corner."""
from __future__ import annotations

import bpy
from refine_dorm19_south_entry import Parts,root_of,PANO
from refine_dorm19_south_east_return import frame,TARGET
from refine_dorm19_east_inner_upper import FIRST_X,START

SCOPE="23s · 学19楼 · 东返近角旧白挑板纠错"
TAG="学19东返邻角 · "
BLADE=TAG+"原窄假挑板截除范围"
MOD="B012 · 东返近角旧悬板栏停显"
X=(-.024,FIRST_X+.029)
D=(-.063,.943)
Z=(START-.003,44.665)
CATEGORIES=(
    "凹庭开敞竖带 · 浅挑板",
    "凹庭开敞竖带 · 金属栏杆",
    "凹庭开敞竖带 · 横栏杆",
    "层间浅色窄线",
)
SOURCES=tuple(PANO+f"{n}/imgs/mobile_{f}.jpg" for n,f in (
    (63820795,"f"),(63820795,"r"),(63820795,"u"),(63820794,"r"),(63820794,"u"),
    (63820796,"b"),(63820796,"u"),
))


def targets(s,r):
    c=bpy.data.collections[TARGET]
    out=tuple(next(o for o in c.objects if o.name.startswith(prefix)) for prefix in CATEGORIES)
    assert all(o.type=="MESH" and o.parent==r and s.objects.get(o.name)==o for o in out)
    assert len(set(out))==4
    return out


def apply_dorm19_east_inner_ledge_correction(scene,parent,layers=None):
    assert bpy.data.collections.get(SCOPE) is None
    v=scene.view_layers[0];v.update()
    r=root_of(scene);f=frame(r)
    chosen=targets(scene,r)
    c=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(c)
    g=Parts(f,c,r,{})
    g.box(BLADE,None,X[0],X[1],D[0],D[1],Z[0],Z[1])
    cut=g.flush()[BLADE];cut.hide_render=True;cut.display_type="WIRE";cut.hide_set(True,view_layer=v)
    for o in chosen:
        m=o.modifiers.new(MOD,"BOOLEAN");m.solver="EXACT";m.operation="DIFFERENCE";m.object=cut
    c["范围"]="只停显 i6 原推测上层窄白挑板、同一批栏杆残边及 5 道跨格浅条的短残端，不涉及 i7 实景开敞格、i6 暗窗带、屋面或东西低区。"
    c["来源"]="\n".join(SOURCES)
    c["证据边界"]="076 近照可辨实际暗窗沿止于贴楼深灰窗带，并无模板里孤立的一列白片。075斜视核 i7 灰边和与其不同的外端真外机；077覆核外翼类型，其近 i7 边视线部分遮挡。仅剪同一旧模拟对象的外挑与栏件，不推断暗后界或拆真实侧窗。"
    v.update()
    return c

