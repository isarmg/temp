"""Read-only Blender reopen tests for the additive gate component."""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import hashlib,json,sys
import bpy

COL='37 · 中北门 · 成府路门廊'
MARKER='中国地质大学中北门 · 地图标记'
NE='中国地质大学东北门 · 地图标记'
GATE='中国地质大学中北门 · n1827417333'
def check_zhongbei_gate(scene):
    assert len(bpy.data.scenes)==22
    assert scene.objects[MARKER].hide_render and scene.objects[MARKER].hide_viewport
    assert not scene.objects[NE].hide_render and not scene.objects[NE].hide_viewport
    r=scene.objects[GATE]; center=r.matrix_world.translation
    assert abs(center.x-129.47476)<.001 and abs(center.y-335.09915)<.001
    c=bpy.data.collections[COL]
    assert all(o==r or o.parent==r for o in c.objects), 'component remains grouped/editable'
    for sign,body in [('北面金字','中國地質大學'),('南面金字','艱苦樸素　求真務實')]:
        o=scene.objects['中北门 · '+sign];assert o.type=='FONT' and o.data.body==body and o.data.font.packed_file
        assert ((1 if sign[0]=='北' else -1)*(o.matrix_world.to_3x3()@Vector((0,0,1))).y)>.999
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
        assert m and len(m.vertices)>300 and len(m.polygons)>40, (o.name,len(m.vertices))
        lowY,highY=min((o.matrix_world@v.co).y for v in m.vertices),max((o.matrix_world@v.co).y for v in m.vertices)
        assert lowY<center.y+1.015 if sign[0]=='北' else highY>center.y-1.015
        e.to_mesh_clear()
    verts,faces,labels=[],[],[];n=0
    deps=bpy.context.evaluated_depsgraph_get()
    for o in c.objects:
        if o.type!='MESH':continue
        e=o.evaluated_get(deps);m=e.to_mesh()
        verts.extend(o.matrix_world@v.co for v in m.vertices)
        faces.extend(tuple(i+n for i in p.vertices) for p in m.polygons)
        labels.extend([o.name]*len(m.polygons));n+=len(m.vertices)
        e.to_mesh_clear()
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=False)
    def hit(x,y,z,d,dist):
        p,_,i,_=tree.ray_cast(center+Vector((x,y,z)),Vector(d),dist)
        return (None,None) if p is None else (p-center,labels[i])
    ground=[]
    for u in (-9.11,9.11,-13.75,13.75,-5.13,-4.04,4.04,5.13,-10.19,10.19):
        y=2.25 if abs(u)==10.19 else 0.
        p,name=hit(u,y,-.09,(0,0,1),1.0)
        assert p and p.z< -.020,(u,p,name)
        ground.append(p.z)
    roads=[o for o in scene.objects if o.type=='MESH' and o not in c.objects[:] and '中北路' in o.name]
    assert roads
    nclear=0
    for x in (-3.35,-2.75,-1.8,-.9,0,.9,1.8,2.75,3.35):
        for z in (.19,1.1,2.0,3.1,4.38):
            p,name=hit(x,-4,z,(0,1,0),8)
            assert p is None,(x,z,p,name)
            nclear+=1
    head=[]
    for x in (-3.5,-2.75,-1.1,0,1.1,2.75,3.5):
        p,name=hit(x,0,2,(0,0,1),10)
        assert 4.79<p.z<4.90 and '主承重横梁' in name,(x,p,name)
        head.append(p.z)
    for side in (-1,1):
        for x in (side*6.36,side*6.67):
            for z in (.18,1.36,2.2):
                p,name=hit(x,-4,z,(0,1,0),8)
                assert p is None, (x,z,p,name)
    cols=[o for o in c.objects if o.name.endswith('· 石柱')]
    assert len(cols)==4
    for u in (-5.13,-4.04,4.04,5.13):
        p,name=hit(u,-4,2,(0,1,0),8)
        assert p is not None and '石柱' in name,(u,p,name)
    for s in (-1,1):
        for z in (1.816,2.882,3.948,5.014,6.080,7.146):
            p,name=hit(s*9.1,3,z,(0,-1,0),6)
            assert p is not None and '塔' in name
    p,name=hit(9.1,-4,3.603,(0,1,0),8)
    assert p is not None and '南面东塔 · 深色空白牌面' in name,(p,name)
    p,name=hit(-9.1,-4,3.603,(0,1,0),8)
    assert p is not None and '深色空白牌' not in name,(p,name)
    p,name=hit(9.1,-3,3.603,(0,1,0),5)
    assert p is not None and '南面东塔 · 深色空白牌面' in name,(p,name)
    p,name=hit(-9.1,-3,3.603,(0,1,0),5)
    assert p is not None and '深色空白牌' not in name,(p,name)
    assert len([o for o in c.objects if '伏爪' in o.name])==4
    return {"editable_objects":len(c.objects),"car_clear_rays":nclear,"walkway_clear_rays":12,"columns":len(cols),"stone_seam_rays":12,"beam_clearance_m":round(min(head),3),"foundation_low_m":round(min(ground),3)}

if __name__=="__main__":
    scene=bpy.context.scene
    mode=sys.argv[sys.argv.index('--')+1]; path=Path(sys.argv[-1])
    objects=[]
    for o in scene.objects:
        if COL in [c.name for c in o.users_collection]:continue
        # Exhaustive current base mesh + transform + per-object visibility except explicitly hidden marker.
        d=hashlib.sha256()
        if o.type=='MESH':
            for v in o.data.vertices:d.update(bytes(str(tuple(v.co)),'ascii'))
            for p in o.data.polygons:d.update(bytes(str((tuple(p.vertices),p.material_index)),'ascii'))
        flags=[o.hide_viewport,o.hide_render]
        if o.name==MARKER: flags=['known','known']
        objects.append((o.name,d.hexdigest(),o.type,str(o.matrix_world),flags,[c.name for c in o.users_collection]))
    objects.sort()
    if mode=='baseline':
        assert not scene.objects[MARKER].hide_viewport and not scene.objects[MARKER].hide_render
        path.write_text(json.dumps(objects,ensure_ascii=False))
        print('BASELINE',len(objects),flush=True)
        raise SystemExit(0)
    assert len(bpy.data.scenes)==22,len(bpy.data.scenes)
    assert json.loads(path.read_text())==json.loads(json.dumps(objects)), 'base object names, mesh, transform, visibility except target marker, or collection changed'
    print("ZHONGBEI PASS",check_zhongbei_gate(scene),len(objects),flush=True)
