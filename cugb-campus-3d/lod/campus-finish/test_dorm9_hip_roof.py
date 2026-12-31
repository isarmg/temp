"""Independent actual Blender build/verify and re-open; optionally append real source root."""
import bpy,bmesh,sys,pathlib
from mathutils import Vector
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import refine_dorm9_hip_roof as p
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'reopen' in args:
    print('B024_REOPEN',p.check(bpy.context.scene))
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    if args and args[0].endswith('.blend'):
        with bpy.data.libraries.load(args[0],link=False) as (src,dst):
            names=[n for n in src.objects if n.startswith('B024')]
            print('B024_SOURCE_NAMES',names)
            # Full actual model root has exact archive number; only root and B024
            # named meshes appended, not the campus or indoor scene.
            dst.objects=names
        for ob in dst.objects:
            if ob:scene.collection.objects.link(ob)
    else:
        v=[(x,y,z) for z in (.04,13.12) for x,y in p.POLY]
        f=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
        m=bpy.data.meshes.new('B024 footprint test');m.from_pydata(v,[],f);m.update()
        ob=bpy.data.objects.new('B024 fixture',m);scene.collection.objects.link(ob)
        ob['档案编号']='B024';ob['地图ID']='w312370921'
    bpy.context.view_layer.update()
    root,top=p.original(scene)
    fingerprint=lambda o: tuple(tuple(o.matrix_world@v.co) for v in o.data.vertices)
    original={o.name:fingerprint(o) for o in scene.objects if o.type=='MESH'}
    p.apply(scene)
    assert original=={n:fingerprint(scene.objects[n]) for n in original}
    print('B024_CHECK',p.check(scene))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/cugb-south0101/b024-local.blend',compress=True)
