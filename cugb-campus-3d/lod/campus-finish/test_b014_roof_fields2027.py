import bpy,sys,hashlib,json
from array import array
from mathutils import Vector
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p));import refine_b014_roof_fields2027 as m
sc=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]; mode=args[0];out=Path(args[1]);sig=out.with_suffix('.json')
def signatures():
    r,_=m.original(sc);c=bpy.data.collections.get(m.COL);newset=set(c.objects) if c else set(); result={};cache={}
    for o in sc.objects:
        if o in newset:continue
        if o.type not in {'MESH','FONT','CURVE'}:continue
        if o.type=='MESH' and o!=r:
            vs=[o.matrix_world@Vector(v) for v in o.bound_box]
            if max(v.x for v in vs)<-3 or min(v.x for v in vs)>36 or max(v.y for v in vs)<164 or min(v.y for v in vs)>231:continue
        h=hashlib.sha256(repr((tuple(tuple(round(x,7)for x in row)for row in o.matrix_world),o.hide_get(),o.hide_render,o.type,tuple(v.name for v in o.modifiers),tuple(s.material.name if s.material else ''for s in o.material_slots))).encode())
        if o.type=='MESH':
            key=o.data.as_pointer()
            if key not in cache:
                hh=hashlib.sha256()
                for seq,attr,typ,count in ((o.data.vertices,'co','f',3),(o.data.loops,'vertex_index','i',1),(o.data.polygons,'loop_total','i',1),(o.data.polygons,'material_index','i',1)):
                    data=array(typ,[0])*(len(seq)*count);seq.foreach_get(attr,data);hh.update(data.tobytes())
                cache[key]=hh.digest()
            h.update(cache[key])
        result[o.name]=h.hexdigest()
    return result
print('ORIGINAL ROOT',m.original(sc)[0].name,flush=True)
if mode=='apply':
    s=signatures();sig.write_text(json.dumps(s));print('OLD SIGNATURES',len(s),flush=True);m.apply(sc);assert s==signatures();print('CHECK',m.check(sc),flush=True);bpy.ops.wm.save_as_mainfile(filepath=str(out));
else:
    s=json.loads(sig.read_text());assert s==signatures();print('COLD OLD SIGNATURES',len(s),flush=True);print('COLD CHECK',m.check(sc),flush=True)
    # reject altered rim geometry
    o=bpy.data.objects['B014 · 完整八边形薄屋缘'];o.location.z+=.1;bpy.context.view_layer.update()
    try:m.check(sc)
    except AssertionError as e:print('NEGATIVE displaced roof rim rejected',str(e)[:120]);
    else:raise RuntimeError('negative roof rim accepted')
