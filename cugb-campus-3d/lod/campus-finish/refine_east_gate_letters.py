"""Replace the east gate's round stroke placeholders with solid VIS calligraphy.

Use after apply_east_signs or on an assembled scene. No downloads, extra
objects, image textures, fonts, scene changes or animated transforms.
"""
import json
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

VIS = "https://bm.cugb.edu.cn/vis/c/2017/05/22/493469.shtml"
TOUR = "https://www.cugb.edu.cn/pano/qjxy/b/"
SOURCE = Path(__file__).with_name("east-gate-vis.json")
MM_PER_POINT = 14.36  # common visual fit to 062 / f,l,r, not a survey
# Optical center of each character relative to center of the granite panel.
# Local right = viewer's right from Xueyuan Rd. Positive vertical = up.
OFFSETS = {"中":(-.010,.000), "国":(-.010,.005), "地":(.015,.040),
           "质":(.000,.040), "大":(-.006,.040), "学":(.014,.026)}
SIDE_GROUP = "东门 · 两翼12件定向金属题字（曲线）"
HALF_DEPTH = .014
ORDER = "学大质地国中"  # center towards the street ends of both curved wings


def _plaque_faces(panel):
    """Derive poses from *actual* stone fronts, not a second guessed arc."""
    mat = panel.matrix_world
    faces = []
    for p in panel.data.polygons:
        normal = (mat.to_3x3().inverted().transposed() @ p.normal).normalized()
        if normal.x <= .60 or abs(normal.z) > .001:
            continue
        v = [mat @ panel.data.vertices[k].co for k in p.vertices]
        # Reject the short .29-m side returns, even if their normals face east.
        width = max((b-a).length for a,b in zip(v,v[1:]+v[:1]) if abs(b.z-a.z)<.001)
        if width < .90:
            continue
        center = mat @ p.center
        up = Vector((0,0,1))
        tangent = up.cross(normal).normalized()
        if tangent.y <= 0:
            raise ValueError("Unexpected glyph orientation")
        faces.append((center,tangent,up,normal))
    if len(faces)!=6:
        raise ValueError("Expected six street-facing stone fronts: "+panel.name)
    return sorted(faces,key=lambda f:f[0].x)


def _write_curves(curve, rings, scale):
    """Closed editable 2D splines. Preserve source holes, handles and cusps."""
    curve.splines.clear()
    curve.dimensions = "2D"
    curve.fill_mode = "BOTH"
    curve.resolution_u = 6
    curve.render_resolution_u = 6
    curve.bevel_depth = .00065
    curve.bevel_resolution = 1
    curve.extrude = HALF_DEPTH
    curve.use_fill_caps = True

    def xy(coords):
        return (coords[0]*scale,coords[1]*scale,0)
    for ring in rings:
        if ring[0]!=ring[-1][-2:]:
            raise ValueError("Open calligraphy outline")
        spline = curve.splines.new("BEZIER")
        spline.use_cyclic_u = True
        spline.bezier_points.add(len(ring)-2)
        for i,p in enumerate(spline.bezier_points):
            seg_in = ring[i] if i else ring[-1]
            seg_out = ring[i+1]
            p.handle_left_type = p.handle_right_type = "FREE"
            p.co = xy(seg_in[-2:])
            p.handle_left = xy(seg_in[-4:-2]) if len(seg_in)==6 else p.co
            p.handle_right = xy(seg_out[:2]) if len(seg_out)==6 else p.co
            p.radius = 1


def apply_east_gate_letters(scene=None):
    """Patch only the existing 12 curve objects. Safe to reapply."""
    scene = scene or bpy.context.scene
    data = json.loads(SOURCE.read_text(encoding="utf8"))
    glyphs = data["glyphs"]
    if set(glyphs)!=set(ORDER) or data["ticks_per_pt"]!=256:
        raise ValueError("Unexpected gate wordmark asset")
    group = bpy.data.collections[SIDE_GROUP]
    edits = []
    for side in ("南翼","北翼"):
        plaque = scene.objects[side+"字牌 · 赭红石材"]
        for char,face in zip(ORDER,_plaque_faces(plaque)):
            ob = group.objects[side+" · "+char+" · 独立字形"]
            if ob.type!="CURVE" or ob.data.users!=1 or ob.parent or ob.name not in scene.objects:
                raise ValueError("Expected an independent gate curve: "+ob.name)
            edits.append((ob,char,face))
    if len(edits)!=12 or len(group.objects)!=12:
        raise ValueError("Unexpected east gate letter count")
    for ob,char,(center,tangent,up,normal) in edits:
        _write_curves(ob.data,glyphs[char],MM_PER_POINT*.001/data["ticks_per_pt"])
        dx,dz = OFFSETS[char]
        pose = Matrix((tangent,up,normal)).transposed().to_4x4()
        # The 0.65-mm rolled lip seats just within the stone, not in free air.
        pose.translation = center+tangent*dx+up*dz+normal*HALF_DEPTH
        ob.matrix_world = pose
        ob["字形"] = "中国地质大学（北京）VIS · 中文标准字墨稿第17页 · "+char
        ob["字形来源"] = VIS
        ob["字牌落位"] = "校方全景062；沿学院路东门两翼由外向中读，笔形不镜像。"
    group["字形精度"] = "校方中文标准字墨稿轮廓；独立曲线。金属厚度、大小、落位按实景估设，非石牌测绘。"
    group["全景"] = TOUR+" 062 / 6664856 / f、l、r"
    group["题字原稿"] = data["source"]
    bpy.context.view_layer.update()
    return [ob for ob,_,_ in edits]
