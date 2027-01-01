import sys,bpy,json,hashlib,os
from pathlib import Path
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('mode',choices=['apply','reopen'])
parser.add_argument('--out',type=Path,required=True)
a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
p=a.out.resolve()
p.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_gym_west_roof import apply,check,NAME
scene=bpy.context.scene
def signature(obj):
    h=hashlib.sha256()
    for row in obj.matrix_world: h.update(bytes(str(tuple(row)), 'utf-8'))
    h.update(str((obj.name,obj.hide_render,tuple(sorted(c.name for c in obj.users_collection)))).encode())
    if obj.type=='MESH':
        for v in obj.data.vertices: h.update(str(tuple(v.co)).encode())
        for f in obj.data.polygons: h.update(str((tuple(f.vertices),f.material_index)).encode())
    return h.hexdigest()
def sigs():
    return {o.name:signature(o) for o in scene.objects if o.name.startswith('B005') and o.name!=NAME}
mode=a.mode
if mode=='apply':
    before=sigs()
    assert not scene.objects.get(NAME)
    apply(scene)
    bpy.context.view_layer.update()
    result=check(scene);assert sigs()==before
    json.dump({'before':before,'result':result,'scenes':len(bpy.data.scenes),'objects':len(scene.objects)},open(p/'gym-state.json','w'),indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=str(p/'gym-refined.blend'),compress=True)
else:
    a=json.load(open(p/'gym-state.json'))
    assert sigs()==a['before']; assert len(bpy.data.scenes)==a['scenes'] and len(scene.objects)==a['objects']
    assert check(scene)==a['result']
    print('gym old objects unchanged:',len(a['before']),'outdoor count',len(scene.objects),'scenes',len(bpy.data.scenes))
