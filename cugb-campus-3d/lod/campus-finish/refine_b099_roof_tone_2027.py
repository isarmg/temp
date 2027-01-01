"""Evidence limited to the B099 rooftop cool green-grey colour family."""
import bpy,hashlib,json
from mathutils import Vector
KEY='w1046074495'
MAT='B099 · 影像青灰屋面（色相估配）'
MARK='B099屋面色相独立校正'
RGBA=(.40,.49,.46,1.)

def _root(scene):
    hits=[o for o in scene.objects if o.get('档案编号')=='B099' and o.get('地图ID')==KEY]
    assert len(hits)==1
    return hits[0]

def _signature(o):
    return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[(tuple(p.vertices),p.material_index) for p in o.data.polygons],tuple(m.name for m in o.data.materials),tuple(tuple(row) for row in o.matrix_world),o.hide_render,o.hide_viewport)).encode()).hexdigest()

def apply_b099_roof_tone_2027(scene,layers):
    o=_root(scene);assert not o.get(MARK) and bpy.data.materials.get(MAT) is None
    assert len(o.data.vertices)==8 and len(o.data.polygons)==8
    slot=o.material_slots[1];old=slot.material
    assert old.name=='灰色屋顶' and slot.link=='DATA'
    o[MARK]=_signature(o);o['原屋面色槽']=old.name
    m=old.copy();m.name=MAT;m.diffuse_color=RGBA
    bs=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'];assert len(bs)==1
    bs[0].inputs['Base Color'].default_value=RGBA
    slot.link='OBJECT';slot.material=m
    o['屋面观测边界']='current/34007/41468/49999；只纠正相对青灰色相；坡形/高度/材料类别未测，不作精确色值标定。'
    return m

def check_b099_roof_tone_2027(scene,layers):
    o=_root(scene);assert _signature(o)==o[MARK]
    slot=o.material_slots[1];m=slot.material
    assert slot.link=='OBJECT' and m.name==MAT and o.data.materials[1].name==o['原屋面色槽']=='灰色屋顶'
    assert all(abs(a-b)<1e-6 for a,b in zip(m.diffuse_color,RGBA))
    bs=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'];assert len(bs)==1
    assert all(abs(a-b)<1e-6 for a,b in zip(bs[0].inputs['Base Color'].default_value,RGBA))
    row=next(r for r in layers['buildings'] if r['archive_code']=='B099');assert row['key']==KEY
    top=max((o.matrix_world@v.co).z for v in o.data.vertices);assert abs(top-(row['height']+.04))<.001
    polys=[p for p in o.data.polygons if p.material_index==1];assert len(polys)==2 and all(p.normal.z>.999 for p in polys)
    assert abs(sum(p.area for p in polys)-row['area'])<.01
    for other in scene.objects:
        if other!=o and other.type=='MESH':assert all(s.material!=m for s in other.material_slots)
    dg=bpy.context.evaluated_depsgraph_get();hits=0
    for p in polys:
        vs=[o.matrix_world@o.data.vertices[i].co for i in p.vertices];c=sum(vs,Vector())/len(vs)
        for q in [c,*[c.lerp(v,.55) for v in vs]]:
            ok,hit,n,idx,obj,_=scene.ray_cast(dg,q+Vector((0,0,2)),Vector((0,0,-1)),distance=2.01)
            assert ok and obj==o and abs(hit.z-top)<.001 and obj.evaluated_get(dg).data.polygons[idx].material_index==1,(q,obj)
            hits+=1
    return {'roof_area_m2':round(sum(p.area for p in polys),2),'raw_geometry_unchanged':True,'original_peak_m':round(top,3),'roof_material_slot_object_override':True,'actual_roof_surface_probes':hits,'roof_pitch_unverified':True}
