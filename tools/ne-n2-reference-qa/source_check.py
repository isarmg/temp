from pathlib import Path
exec(open(str(Path(__file__).resolve().with_name('common.py'))).read())
from refine_scope_correction import planar_crop
o=s.objects[n2.REFERENCE]
print('NATIVE SOURCE BEFORE CROP',o.name,o.data.name,len(o.data.vertices),len(o.data.polygons),n2.reference_fingerprint(o),flush=True)
assert planar_crop(o)
bpy.context.view_layer.update()
print('NATIVE SOURCE AFTER CROP',o.name,o.data.name,len(o.data.vertices),len(o.data.polygons),n2.reference_fingerprint(o),flush=True)
assert n2.native_reference(o)
print('ACTUAL SOURCE CROP EXACT REFERENCE MATCH',flush=True)
