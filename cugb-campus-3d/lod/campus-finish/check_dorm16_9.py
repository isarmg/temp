"""Provenance/geometry checks after reopening the two west-side dorm additions."""
import argparse
import gzip
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import refine_dorm16 as b16
import refine_dorm9 as b9
import refine_dorm15 as b15
from refine_dorm16 import Front

COMPONENTS=(b16,b9,b15)


def boxes(o):
    verts=o.data.vertices
    for i in range(0,len(verts),8):
        yield [o.matrix_world@verts[j].co for j in range(i,i+8)]


def check_dorm16_9(scene,data,selection=("B028","B024","B026")):
    assert len({o.get("档案编号") for o in scene.objects if o.get("档案编号") and not (o.get("档案编号")=="B031" and o.get("东区单栋例外")) and (o.get("校区边界内") or o.get("档案编号")=="B023")})==56
    assert len([s for s in bpy.data.scenes if s!=scene])==21
    assert not bpy.data.actions and not bpy.data.libraries
    dg=scene.view_layers[0].depsgraph
    rows={}
    for c in COMPONENTS:
        if c.CODE not in selection:continue
        b,=[r for r in data["buildings"] if r["archive_code"]==c.CODE]
        o,=[o for o in scene.objects if o.get("档案编号")==c.CODE]
        assert o.get("地图ID")==c.KEY
        if c in (b16,b9): assert o["底图粗块估高 m"]==7.
        assert abs(o.dimensions.z-c.HEIGHT)<3e-4 and o["高度 m"]==c.HEIGHT
        xy={(round((o.matrix_world@v.co).x,3),round((o.matrix_world@v.co).y,3)) for v in o.data.vertices}
        assert xy=={tuple(p) for p in b["polygon"][0]}
        g=bpy.data.collections[c.GROUP]
        allparts=list(g.all_objects)
        assert len(allparts)>16 and all(x.type=="MESH" and x.data.vertices and x.parent==o for x in allparts)
        assert all(not x.hide_viewport and not x.hide_render and not x.data.library for x in allparts)
        ring=b["polygon"][0]
        side=Front(ring[3],ring[2])
        if c==b16:
            west=next(x for x in g.children if x.name=="西立面")
            glasses=[o for o in west.objects if o.name.startswith("连排封窗 · 下扇玻璃")]
            label=[x for x in west.objects if x.name.startswith("入口牌手绘笔画")]
            assert len(label)==1
            # Verify true six rows on the right of the pier, with glass at the
            # front, not accidentally hidden by an opaque frame or spandrel.
            rowzs=set()
            hits=0
            for x in glasses:
                for box in boxes(x):
                    p=sum(box,Vector((0,0,0)))/8
                    if (p-side.a).dot(side.v)>22:
                        rowzs.add(round(p.z,3))
                        if p.z>8 and hits<8:
                            q=p+side.n*.27
                            h=scene.ray_cast(dg,q,-side.n,distance=.41)
                            assert h[0] and h[4]==x,("B028 upper glazing visually blocked",p)
                            hits+=1
            assert len(rowzs)==6 and hits==8
            stair=next(x for x in west.objects if x.name.startswith("西门逐级灰石台阶"))
            planes=sorted({round(max(v.z for v in box),3) for box in boxes(stair)})
            assert len(planes)==c.STAIR_STEPS
            assert all(abs((b-a)-.152)<.001 for a,b in zip(planes,planes[1:]))
            rows[c.CODE]={"editable_meshes":len(allparts),"footprint_points":len(xy),
                          "window_rows":len(rowzs),"visible_upper_glazing_rays":hits,"steps":len(planes)}
        elif c==b9:
            south=next(x for x in g.children if x.name=="南长墙 · 公开可见")
            glass,=[x for x in south.objects if x.name.startswith("离散旧窗 · 玻璃")]
            zs={round(sum(v.z for v in box)/8,3) for box in boxes(glass)}
            assert len(zs)==4
            assert any("交叉细格" in x.name for x in allparts)
            assert not any("入口" in x.name for x in allparts)
            rows[c.CODE]={"editable_meshes":len(allparts),"footprint_points":len(xy),"window_rows":len(zs)}
        else:
            west=next(x for x in g.children if x.name=="西侧可证的窗与楼号牌")
            gl=[x for x in west.objects if x.name.startswith("上部连续封窗 · 下扇玻璃")]
            z={round(sum(v.z for v in box)/8,3) for x in gl for box in boxes(x)}
            assert len(z)==4
            labels=[x for x in west.objects if x.name.startswith("学15楼牌 · ")]
            assert {x.name.split(" · ")[-1] for x in labels}=={"学15楼","15"}
            assert not any("入口" in x.name for x in allparts)
            original=next(x for x in o.children if "示意门窗" in x.name)
            assert len(original.data.polygons)-len(original.evaluated_get(dg).data.polygons)==g["已遮挡的原示意窗格"]>0
            rows[c.CODE]={"editable_meshes":len(allparts),"footprint_points":len(xy),"visible_upper_window_rows":len(z),"handmade_sign_groups":len(labels)}
    return rows


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--layers",type=Path,required=True)
    p.add_argument("--which",nargs="+",choices=[c.CODE for c in COMPONENTS],default=[c.CODE for c in COMPONENTS])
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    print(json.dumps(check_dorm16_9(scene,json.load(gzip.open(a.layers,"rt")),a.which),ensure_ascii=False))
