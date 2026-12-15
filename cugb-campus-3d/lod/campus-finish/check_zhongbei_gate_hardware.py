"""Read-only fit tests after reopening; separate masonry envelope and equipped operation."""
import json,sys,hashlib
from array import array
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_zhongbei_gate_hardware import ROOT,TITLE

def check_zhongbei_gate_hardware(scene):
    hw=bpy.data.collections[TITLE]
    arch=scene.objects[ROOT]
    center=arch.matrix_world.translation
    assert len(bpy.data.scenes)==22
    assert hw.objects['中北门门具 · 示意开启态'].parent==arch

    deps=bpy.context.evaluated_depsgraph_get()
    gates=[o for o in scene.objects if o.parent==arch and o.type=='MESH']
    operational=[o for o in hw.objects if o.type=='MESH']
    def tree(oo):
        vs=[]; fs=[];names=[]
        for o in oo:
            e=o.evaluated_get(deps);m=e.to_mesh();q=len(vs)
            vs.extend(o.matrix_world @ v.co for v in m.vertices);fs.extend(tuple(q+j for j in f.vertices) for f in m.polygons)
            names.extend([o.name]*len(m.polygons));e.to_mesh_clear()
        return BVHTree.FromPolygons(vs,fs),names
    a,an=tree(gates);full,names=tree(gates+operational);b,bn=tree(operational)
    def ray(tr,p,d,l):
        bv,n=tr
        r,_,i,_=bv.ray_cast(center+Vector(p),Vector(d),l)
        return (r-center,n[i]) if r is not None else (None,None)
    for x in (-3.5,-2.75,-1.1,0,1.1,2.75,3.5):
        p,n=ray((a,an),(x,0,2),(0,0,1),6)
        assert p and abs(p.z-4.844)<.01 and '主承重横梁' in n
    for x in (-3.35,-2.75,-1.8,-.9,0,.9,1.8,2.75,3.35):
        for z in (.19,1.1,2.0,3.1,4.38):
            assert ray((a,an),(x,-4,z),(0,1,0),8)[0] is None
    assert '中岛' in ray((b,bn),(0,-3.33,-.1),(0,0,1),1)[1]
    # Central cabin/median is occupied by design, now explicitly excluded from the bare masonry claim.
    assert '车亭' in ray((b,bn),(0,-5.0,1.61),(0,1,0),9)[1]
    ncar=nwalk=0
    for side in (-1,1):
        # 2.79m tested each side (0.73–3.52); across actual depth and both traffic directions.
        for z in (.17,.30,.65,1.10,1.6,2.14,2.75,3.30,3.78,4.31,4.72):
            for i in range(25):
                xx=side*(.73+(3.52-.73)*i/24)
                for direc in (-1,1):
                    r,n=ray((full,names),(xx,-direc*6.25,z),(0,direc,0),12.5)
                    assert r is None,(xx,z,r,n)
                    ncar+=1
        # Clear side passage 1.13m across the portal after parked apparatus.
        for z in (.18,.50,.90,1.25,1.67,2.10,2.27):
            for i in range(12):
                xx=side*(5.95+(7.08-5.95)*i/11)
                for direc in (-1,1):
                    r,n=ray((full,names),(xx,-direc*6.25,z),(0,direc,0),12.5)
                    assert r is None,(xx,z,r,n)
                    nwalk+=1
    arms=[o for o in operational if '竖直开启' in o.name]
    assert len(arms)==2
    for arm in arms:
        angle=(arm.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
        assert angle.z>.98,angle
    assert len([o for o in operational if 'X 型剪叉管' in o.name])==48
    return {"meshes":len(operational),"vehicle_clear_rays":ncar,"pedestrian_clear_rays":nwalk,"tested_vehicle_lane_m":2.79,"tested_walkway_m":1.13}

if __name__=='__main__':
    scene=bpy.context.scene
    mode,signature=sys.argv[sys.argv.index('--')+1:]
    hw=bpy.data.collections.get(TITLE)
    old={}
    for o in scene.objects:
        if hw is not None and hw.objects.get(o.name) is not None:continue
        x=''
        if o.type=='MESH':
            v=array('f',[0])*(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v)
            idx=array('i',[0])*len(o.data.loops);o.data.loops.foreach_get('vertex_index',idx)
            ns=array('i',[0])*len(o.data.polygons);o.data.polygons.foreach_get('loop_total',ns)
            mat=array('i',[0])*len(o.data.polygons);o.data.polygons.foreach_get('material_index',mat)
            dig=hashlib.sha256(v.tobytes());dig.update(idx.tobytes());dig.update(ns.tobytes());dig.update(mat.tobytes());x=dig.hexdigest()
        old[o.name]=[o.type,x,str(o.matrix_world),o.hide_viewport,o.hide_render,[c.name for c in o.users_collection]]
    arch=scene.objects[ROOT]; center=arch.matrix_world.translation
    memo={'count_scene':len(bpy.data.scenes),'main':old}
    path=Path(signature)
    if mode=='baseline':
        assert hw is None
        path.write_text(json.dumps(memo,ensure_ascii=False))
        print('BASELINE',len(old));raise SystemExit(0)
    assert len(bpy.data.scenes)==22 and json.loads(path.read_text())==memo
    print('ZHONGBEI OPEN PASS',check_zhongbei_gate_hardware(scene),len(old),'older objects unchanged',flush=True)
