"""Real official exterior or selected actual Blender fixture; save then cold reopen."""
import bpy,sys,gzip,json,hashlib,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from admin_inner_fold_reveals import apply,check,P,MOD,MASK
import refine_admin_roof_core as roof
from refine_admin_building import Wall,SIDES,CAP
data=json.loads(gzip.decompress((HERE.parent/"conference-east"/"scope-layers.json.gz").read_bytes()))
scene=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B018" for o in s.objects));bpy.context.window.scene=scene
bpy.context.view_layer.update()
def signature():
 out={}
 for o in scene.objects:
    if o.name.startswith(P) or o.type!="MESH":continue
    h=hashlib.sha256()
    for v in o.data.vertices:h.update(struct.pack("3f",*v.co))
    for p in o.data.polygons:
        h.update(struct.pack("i",p.material_index))
        for i in p.vertices:h.update(struct.pack("i",i))
    out[o.name]=(h.hexdigest(),tuple(round(x,8)for row in o.matrix_world for x in row),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple(m.name for m in o.modifiers if m.name!=MOD),tuple(g.name for g in o.vertex_groups if g.name!=MASK))
 return hashlib.sha256(repr(sorted(out.items())).encode()).hexdigest(),len(out)
def oldchecks():
 dg=bpy.context.evaluated_depsgraph_get()
 root,=[o for o in scene.objects if o.get("档案编号")=="B018"];lot,=[r for r in data["buildings"] if r["archive_code"]=="B018"]
 assert len(root.data.vertices)==12 and len(root.evaluated_get(dg).data.vertices)==0
 assert all(o.hide_render for o in root.children if o.name.startswith(root.name+" · "))
 r={}
 for side,n in (("东",17),("南",8),("内院",12)):
    f=Wall(root,lot,side,{})
    o=scene.objects[f.name("石灰挑边")]
    assert len(o.data.vertices)==n*6*8
    assert len(scene.objects[f.name("栏格横杆")].data.vertices)==n*6*5*8
    r[side]=n*6
 r["roof"]=roof.check(scene)
 r["canopy"]=sum(len(o.data.vertices) for o in scene.objects if o.name.startswith("政楼 · 内院 · 院门短檐"))
 assert r["canopy"]>0
 return r
args=sys.argv[sys.argv.index("--")+1:]
if args[0]=="apply":
 s=signature();old=oldchecks();new=apply(scene,data);assert signature()==s and oldchecks()==old
 scene["admin_inner_fold_signature"]=s[0];scene["admin_inner_fold_old_count"]=s[1];scene["admin_inner_fold_old"]=json.dumps(old,sort_keys=True,ensure_ascii=False)
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()))
else:
 s=signature();old=oldchecks();new=check(scene,data)
 assert s==(scene["admin_inner_fold_signature"],scene["admin_inner_fold_old_count"])
 assert json.dumps(old,sort_keys=True,ensure_ascii=False)==scene["admin_inner_fold_old"]
print("B018_INNER_FOLD_RESULT",json.dumps({"mode":args[0],"old":old,"new":new,"signature":s},ensure_ascii=False,sort_keys=True),flush=True)
