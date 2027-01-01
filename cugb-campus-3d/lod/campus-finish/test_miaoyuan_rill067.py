import bpy,gzip,json,sys,os,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
s=Path(os.environ["CUGB_CAMPUS_SOURCE"])
sys.path[:0]=[str(p),str(s),str(s.parent),str(s.parent.parent)]
from refine_miaoyuan_rill067 import apply_miaoyuan_rill067,check_miaoyuan_rill067,COL
from refine_miaoyuan_platform067 import check_miaoyuan_platform067,COL as OLD
scene=next(sc for sc in bpy.data.scenes if '淼园067 · 连续石板平台' in sc.objects)
# For an object-only extracted fixture, recreate just the exact original 067
# collection linking. A full file already contains its original collection.
if not bpy.data.collections.get(OLD):
    c=bpy.data.collections.new(OLD);scene.collection.children.link(c)
    for o in scene.objects:
        if o.name.startswith('淼园067 ·'):c.objects.link(o)
def signature(o):
    h=hashlib.sha256()
    h.update(str((o.name,tuple(tuple(row) for row in o.matrix_world))).encode())
    if o.type=='MESH':
        for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
        for f in o.data.polygons:h.update(str(tuple(f.vertices)).encode())
    return h.hexdigest()
bpy.context.view_layer.update()
if not bpy.data.collections.get(COL):
    before={o.name:signature(o) for o in scene.objects}
    print('OLD BEFORE',check_miaoyuan_platform067(scene,None),flush=True)
    n=len(scene.objects)
    apply_miaoyuan_rill067(scene);assert len(scene.objects)==n+3
    bpy.context.view_layer.update()
    assert before=={name:signature(scene.objects[name]) for name in before}
    print('UNCHANGED OBJECTS',len(before),flush=True)
else:n=len(scene.objects)-3
print('NEW',check_miaoyuan_rill067(scene),flush=True)
print('OLD AFTER',check_miaoyuan_platform067(scene,None),flush=True)
print('PASS',len(bpy.data.scenes),len(scene.objects),flush=True)
if os.environ.get('CUGB_RILL_OUT'):bpy.ops.wm.save_as_mainfile(filepath=os.environ['CUGB_RILL_OUT'])
