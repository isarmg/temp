import bpy,sys,json
from pathlib import Path
p=Path(__file__).resolve().parent;src=Path(sys.argv[-1]);sys.path[:0]=[str(src),str(src.parent),str(src.parent.parent)]
import refine_gym_north_grass_walk_2027 as north,refine_gym_southeast_stair_maker as se
from check_gym_northeast_stair import check_gym_northeast_stair as ne
from refine_gym_east_paving import check as east
s=bpy.context.scene
if not s.collection.children.get(se.GROUP):
 prior=north.check(s);oldne=ne(s);oldeast=east(s);print('BEFORE',prior,flush=True)
 st=se.apply(s);print('SE',st,flush=True)
 assert north.check(s)==prior and ne(s)==oldne and east(s)==oldeast
 (p/'prior.json').write_text(json.dumps({'north':prior,'ne':oldne,'east':oldeast,'se':st}))
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'candidate.blend'),compress=True)
else:
 prior=json.loads((p/'prior.json').read_text())
 assert north.check(s)==prior['north'] and ne(s)==prior['ne'] and east(s)==prior['east'] and se.check(s)==prior['se']
 assert all(s.objects[n].hide_viewport and s.objects[n].hide_render for n in se.LEGACY)
 # Fault injection: a raw old object transform edit must not escape old
 # signature validator; finally must restore the active correction.
 obj=s.objects[se.LEGACY[0]];origin=obj.location.copy();obj.location.x+=.01;bpy.context.view_layer.update()
 try:
  north.check(s)
 except AssertionError as e:
  assert str(e)==obj.name,e
 else:raise AssertionError('historical mutation escaped')
 finally:
  obj.location=origin;bpy.context.view_layer.update()
 assert all(s.objects[n].hide_viewport and s.objects[n].hide_render for n in se.LEGACY)
 assert north.check(s)==prior['north'] and se.check(s)==prior['se']
 print('PASS actual joint cold reopen; current grass physical checks, historical signatures + injected raw mutation caught; active SE restored',flush=True)
