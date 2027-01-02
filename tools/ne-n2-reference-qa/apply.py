from pathlib import Path
exec(open(str(Path(__file__).resolve().with_name('common.py'))).read())
assert n2.native_reference(s.objects[n2.REFERENCE])
apply_n1(s,layers);bpy.context.view_layer.update()
print('N1 APPLY',check_n1(s,layers),flush=True)
# The historical source failure must actually reproduce with the real native
# reference included, not merely a synthetically named object.
try:n2.apply(s,layers)
except Exception:raise
print('N2 APPLIED',n2.check(s,layers),flush=True)
print('OLD ROWS',check_rows(s),flush=True)
print('OLD PARCEL',check_parcel(s,layers),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
