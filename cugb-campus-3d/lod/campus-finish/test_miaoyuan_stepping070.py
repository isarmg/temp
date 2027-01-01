import bpy,sys,os,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;s=Path(os.environ["CUGB_CAMPUS_SOURCE"])
sys.path[:0]=[str(p),str(s),str(s.parent),str(s.parent.parent)]
import refine_miaoyuan_stepping070 as m
scene=next(sc for sc in bpy.data.scenes if m.WALK in sc.objects)
def sig(o):
    h=hashlib.sha256(str((o.name,tuple(tuple(row) for row in o.matrix_world))).encode())
    if o.type=='MESH':
        for v in o.data.vertices:h.update(str(tuple(v.co)).encode())
        for f in o.data.polygons:h.update(str(tuple(f.vertices)).encode())
    return h.hexdigest()
bpy.context.view_layer.update()
if not bpy.data.collections.get(m.COL):
    before={o.name:sig(o) for o in scene.objects};count=len(scene.objects)
    m.apply_miaoyuan_stepping070(scene);bpy.context.view_layer.update()
    assert len(scene.objects)==count+5
    assert before=={name:sig(scene.objects[name]) for name in before}
    print("OLD OBJECTS UNCHANGED",len(before),flush=True)
print("NEW",m.check_miaoyuan_stepping070(scene),flush=True)
print("CENTERS",m.CENTERS,m.BASE,"STATION",m.STATION_X,m.STATION_Y,flush=True)
print("PASS",len(scene.objects),len(bpy.data.scenes),flush=True)
if os.environ.get("CUGB_STEPPING_OUT"):bpy.ops.wm.save_as_mainfile(filepath=os.environ['CUGB_STEPPING_OUT'])
