from pathlib import Path
exec(open(str(Path(__file__).resolve().with_name('common.py'))).read())
candidate=out/'candidate.blend'
def fresh():
 bpy.ops.wm.open_mainfile(filepath=str(candidate))
 scene=bpy.context.scene
 original=json.loads(bpy.data.collections[blue.COL]['原实体签名'])
 original_red=json.loads(bpy.data.collections[red.COL]['原实体签名'])
 blue.assert_protected(scene,blue.protected(scene),original)
 blue.assert_protected(scene,red.protect(scene),original_red)
 return scene,original,original_red
def original_mesh(scene,r,rr):
 return next(n for n in sorted(r) if n!=blue.GROUND and n in rr and len(scene.objects[n].data.vertices)>0)
# Each negative test starts from the exact separately saved file; never attempt
# to "restore" Blender's evaluated data using a potentially invalid RNA handle.
s,r,rr=fresh()
name=original_mesh(s,r,rr);obj=s.objects[name]
obj.data.vertices[0].co.x+=.07;obj.data.update();bpy.context.view_layer.update()
fail(lambda:blue.assert_protected(s,blue.protected(s),r),'old geometric change blue')
fail(lambda:blue.assert_protected(s,red.protect(s),rr),'old geometric change red')
s,r,rr=fresh()
mesh=bpy.data.meshes.new('unauthorized-test');mesh.from_pydata([(0,0,0),(1,0,0),(0,1,0)],[],[(0,1,2)])
o=bpy.data.objects.new('西场 · 未授权测试',mesh);s.collection.objects.link(o);bpy.context.view_layer.update()
fail(lambda:blue.assert_protected(s,blue.protected(s),r),'new arbitrary prefix blue')
fail(lambda:blue.assert_protected(s,red.protect(s),rr),'new arbitrary prefix red')
s,r,rr=fresh()
name=original_mesh(s,r,rr);o=s.objects[name]
for col in list(o.users_collection):col.objects.unlink(o)
bpy.context.view_layer.update()
fail(lambda:blue.assert_protected(s,blue.protected(s),r),'missing original blue')
fail(lambda:blue.assert_protected(s,red.protect(s),rr),'missing original red')
s,r,rr=fresh()
outer_group=bpy.data.collections[outer.GROUP];outer_group['实景']='incorrect source marker'
fail(lambda:blue.assert_protected(s,blue.protected(s),r),'unverified later group blue')
fail(lambda:blue.assert_protected(s,red.protect(s),rr),'unverified later group red')
s,r,rr=fresh()
print('INDEPENDENT ORIGINAL FILE NEGATIVE CONTROLS PASS',flush=True)
