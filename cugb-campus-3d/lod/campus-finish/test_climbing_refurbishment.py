"""Usage: blender -b existing-integrated.blend --python test_climbing_refurbishment.py
After independent module application, assert old checks and new checks together.
No source model is saved by this test.
"""
import bpy,gzip,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from refine_outdoor_climbing_wall import COL as OLD,check_outdoor_climbing_wall
from refine_climbing_refurbishment import (COL,apply_climbing_refurbishment,check_climbing_refurbishment)
data=json.load(gzip.open(HERE.parent/'conference-east'/'scope-layers.json.gz'))
old=bpy.data.collections[OLD]
scene=next(s for s in bpy.data.scenes if next(iter(old.objects)).name in s.objects)
parent=next(c for c in bpy.data.collections if old.name in c.children)
if not bpy.data.collections.get(COL):
    apply_climbing_refurbishment(scene,parent,data)
bpy.context.view_layer.update()
print("OLD",json.dumps(check_outdoor_climbing_wall(scene,data),ensure_ascii=False))
print("NEW",json.dumps(check_climbing_refurbishment(scene,data),ensure_ascii=False))
