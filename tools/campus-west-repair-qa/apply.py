from pathlib import Path
exec(open(str(Path(__file__).resolve().with_name('common.py'))).read())
print('BLUE APPLY:',blue.apply(s),flush=True)
print('RED APPLY:',red.apply(s),flush=True)
print('WEST APPLY:',west.apply(s),flush=True)
print('OUTER APPLY:',outer.apply(s,data),flush=True)
delta(blue.COL,blue.protected);delta(red.COL,red.protect)
# Prove main86 stage passes before later south geometry exists.
print('MAIN86 BLUE:',blue.check(s),flush=True);print('MAIN86 RED:',red.check(s),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'main86-local.blend'),compress=True)
print('SOUTH APPLY:',south.apply(s,data),flush=True)
delta(blue.COL,blue.protected);delta(red.COL,red.protect)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'candidate.blend'),compress=True)
