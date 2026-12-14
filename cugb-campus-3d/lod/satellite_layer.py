"""Add the packed, georeferenced native Sentinel-2 preview to a Blender scene."""
import json
from pathlib import Path
import bpy

def add_satellite(parent):
    root = Path(__file__).resolve().parent / "satellite"
    meta = json.loads((root / "scene.json").read_text(encoding="utf-8"))
    x, dx, skewx, y, skewy, dy = meta["geotransform"]
    assert (dx, dy, skewx, skewy, meta["utm_epsg"]) == (10, -10, 0, 0, 32650)
    ox, oy = meta["local_utm_origin"]
    width, height = meta["dimensions"]
    x, y = x - ox, y - oy
    right, bottom = x + width * dx, y + height * dy

    layer = bpy.data.collections.new("05 · Sentinel-2 对位底图（默认关闭）")
    parent.children.link(layer)
    mesh = bpy.data.meshes.new("Sentinel 10 m geoquad")
    mesh.from_pydata([(x,bottom,.32), (right,bottom,.32), (right,y,.32), (x,y,.32)],
                     [], [(0, 1, 2, 3)])
    mesh.update()
    for loop, uv in zip(mesh.uv_layers.new().data, [(0,0), (1,0), (1,1), (0,1)]):
        loop.uv = uv
    obj = bpy.data.objects.new(meta["id"], mesh)
    layer.objects.link(obj)
    for field in ("acquired_utc","native_resolution_m","stac_item","attribution"):
        obj[field] = meta[field]
    mat = bpy.data.materials.new("Sentinel-2 真彩色 · 不插值")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(root / "cugb-east-sentinel2-overlay.png"))
    tex.image.pack()
    tex.interpolation = "Closest"
    texture_color = nodes.new("ShaderNodeEmission")
    alpha = nodes.new("ShaderNodeMixShader")
    output = nodes.new("ShaderNodeOutputMaterial")
    links.new(tex.outputs["Color"], texture_color.inputs["Color"])
    links.new(tex.outputs["Alpha"], alpha.inputs[0])
    links.new(nodes.new("ShaderNodeBsdfTransparent").outputs[0], alpha.inputs[1])
    links.new(texture_color.outputs[0], alpha.inputs[2])
    links.new(alpha.outputs[0], output.inputs["Surface"])
    mesh.materials.append(mat)
    layer.hide_render = True
    layer.hide_viewport = True
    return layer
