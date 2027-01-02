from pathlib import Path
exec(open(str(Path(__file__).resolve().with_name('common.py'))).read())
from mathutils import Vector
def fresh():
 bpy.ops.wm.open_mainfile(filepath=str(out/'candidate.blend'))
 return bpy.context.scene
def reject(scene,label,expected):
 try:n2.check(scene,layers)
 except AssertionError as e:
  print('EXPECTED FAIL',label,str(e),flush=True)
  assert expected in str(e),(label,e)
 else:raise AssertionError('negative was accepted: '+label)
assert n2.native_reference(s.objects[n2.REFERENCE])
print('N2 COLD',n2.check(s,layers),flush=True)
print('OLD ROWS COLD',check_rows(s),flush=True)
print('OLD PARCEL COLD',check_parcel(s,layers),flush=True)
print('N1 COLD',check_n1(s,layers),flush=True)
# Original collision reproduction with exact old source. Geometry in the same
# candidate is loaded independently; the native annotation is the sole deltab.
import importlib.util
spec=importlib.util.spec_from_file_location('old_n2',Path(__file__).resolve().with_name('old_n2.py'))
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
try:old.check(s,layers)
except AssertionError as e:
 print('ORIGINAL FAILURE REPRODUCED',str(e),flush=True)
 assert '东续灰脚' in str(e) and n2.REFERENCE in str(e)
else:raise AssertionError('original exact failure was not reproduced')
# Fake same name, with wrong mesh geometry; keep all other metadata unchanged.
s=fresh();ref=s.objects[n2.REFERENCE];ref.data.vertices[0].co.x+=.2;ref.data.update();bpy.context.view_layer.update()
reject(s,'deformed native reference','invalid native campus reference')
# Same-name/collection/material fake solid is still not exempt.
s=fresh();ref=s.objects[n2.REFERENCE];ref.name='native reference control archive'
fake_mesh=bpy.data.meshes.new('same-name fake solid')
v,f=n2.geom(next(q for q in n2.specs() if q[0]=='东续灰脚'))
fake_mesh.from_pydata(v,[],f);fake_mesh.update();fake_mesh.materials.append(ref.data.materials[0])
fake=bpy.data.objects.new(n2.REFERENCE,fake_mesh);ref.users_collection[0].objects.link(fake);bpy.context.view_layer.update()
reject(s,'same-name physical solid','invalid native campus reference')
# A true added physical box wholly within the existing new gray foot: not
# ray-occluding from the north; native BVH overlap must be rejected.
s=fresh()
spec=next(q for q in n2.specs() if q[0]=='东续灰脚')
label,a,b,z0,z1,d0,d1,mat=spec
v,f=n2.geom(('test overlap',a+1.20,a+1.65,.10,.20,-.024,-.008,'foot'))
me=bpy.data.meshes.new('unregistered real physical collision');me.from_pydata(v,[],f);me.update()
obj=bpy.data.objects.new('未授权真实实体碰撞',me);s.collection.objects.link(obj);bpy.context.view_layer.update()
reject(s,'unrelated physical overlap','未授权真实实体碰撞')
s=fresh();assert n2.native_reference(s.objects[n2.REFERENCE]);print('ALL INDEPENDENT N2 REFERENCE QA PASS',flush=True)
