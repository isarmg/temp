"""Actual candidate-source compatibility and exact global static B013 allowlist replay on the cold local fixture."""
import ast,bpy,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
P=HERE/"cugb-campus-3d"/"lod"/"campus-finish"
sys.path[:0]=[str(P),str(P.parent),str(P.parent.parent)]
import build_integrated as build
import refine_b013_north_facade2027 as n
from refine_dorm18_eave import SWITCH,HIDE,set_enabled
assert build.apply_b013_north_facade is n.apply
# Executes candidate verifier's actual import/definition prefix, not a copied checker.
vp=P/"verify_integrated.py";text=vp.read_text();prefix=text.split("p=argparse.ArgumentParser(description=__doc__)")[0]
assert len(prefix)<len(text)
namespace={"__file__":str(vp),"__name__":"q127_actual_verify_preflight"}
exec(compile(prefix,str(vp),"exec"),namespace)
assert namespace["check_b013_north_facade"] is n.check
static=namespace["check_static_eave_controls"]
s=next(s for s in bpy.data.scenes if any(o.get("档案编号")=="B013" for o in s.objects))
bpy.context.window.scene=s;bpy.context.view_layer.update()
r=n.root_of(s);o=list(bpy.data.collections[n.COL].all_objects)
assert len(o)==10
def vis(enabled):
 set_enabled(s,r,enabled);static(s)
 d=bpy.context.evaluated_depsgraph_get()
 assert all((len(x.evaluated_get(d).data.polygons)>0)==enabled for x in o)
 assert all(x.modifiers[HIDE].show_viewport == (not enabled) and x.modifiers[HIDE].show_render==(not enabled) for x in o)
 print("Q127 STATIC DRIVER ACTUAL STATE",enabled,len(o),flush=True)
try:
 vis(True);vis(False)
finally:vis(True)
# Exact name and driver expression rejection, restoring before the real final check.
x=o[0];name=x.name
try:
 x.name="Q127 intentional unlisted test mesh"
 try:static(s)
 except AssertionError:print("Q127 NAME NEGATIVE REJECTED",flush=True)
 else:raise AssertionError("Global checker accepted invalid name")
finally:x.name=name
f=x.animation_data.drivers[0];expr=f.driver.expression
try:
 f.driver.expression="1-enabled+0"
 try:static(s)
 except AssertionError:print("Q127 DRIVER NEGATIVE REJECTED",flush=True)
 else:raise AssertionError("Global checker accepted invalid expression")
finally:f.driver.expression=expr
bpy.context.view_layer.update();static(s);assert n.check(s)["archive_toggle_works"]
# Validate actual placement of source calls: one build apply after original roof, two verification paths.
bt=ast.parse((P/"build_integrated.py").read_text());vt=ast.parse(text)
def positions(tree,name):
 return [q.lineno for q in ast.walk(tree) if isinstance(q,ast.Call) and isinstance(q.func,ast.Name) and q.func.id==name]
ba=positions(bt,"apply_b013_west_roof_blocks");bb=positions(bt,"apply_b013_north_facade");va=sorted(positions(vt,"check_b013_west_roof_blocks"));vb=sorted(positions(vt,"check_b013_north_facade"))
assert len(ba)==len(bb)==1 and bb[0]==ba[0]+1
assert len(va)==len(vb)==2 and vb==[i+1 for i in va]
print("Q127 EXACT SOURCE COMPATIBILITY",ba,bb,va,vb,flush=True)
