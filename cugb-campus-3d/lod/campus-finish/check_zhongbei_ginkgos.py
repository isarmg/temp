"""Reopen check: e2e baseline geometry, foliage silhouette, ground and road airspace."""
import bpy, gzip, hashlib, json, sys
from pathlib import Path
from array import array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_zhongbei_ginkgos import TITLE,west,STATIONS,OFFSETS,sectors_number
from refine_zhongbei_approach_road import COL as APPROACH_COLLECTION, LO as ROAD_LO, HI as ROAD_HI

def check_zhongbei_ginkgos(scene,layers):
    c=bpy.data.collections[TITLE]
    assert len(c.objects)==18 and len(bpy.data.scenes)==22
    assert '中国地质大学中北门 · n1827417333' in scene.objects
    assert '中国地质大学东北门 · 地图标记' in scene.objects
    road=next(o['polygon'][0] for o in layers['road_surfaces'] if o['key']=='w136728280')
    d=bpy.context.evaluated_depsgraph_get()
    verts=[]; faces=[]
    for i in range(6):
        n=f'中北门内 · 银杏 {i+1:02d}';r=c.objects[n]
        x,y,z=r.matrix_world.translation
        assert abs(y-STATIONS[i])<2e-5 and abs(x-(west(road,y)-OFFSETS[i]))<2e-5
        assert r['物种']=='银杏 Ginkgo biloba'
        cs=[o for o in c.objects if o.parent==r]
        assert len(cs)==2
        wood=next(o for o in cs if '主干' in o.name)
        leaf=next(o for o in cs if '扇叶' in o.name)
        assert min(v.co.z for v in wood.data.vertices)<-.032
        assert len(leaf.data.vertices)==15*sectors_number() and len(leaf.data.polygons)==14*sectors_number()
        assert min(p.co.z for p in leaf.data.vertices)>2.85
        # Width and two lobes of first leaf's actual rim, independent of world orientation.
        vl=[v.co for v in leaf.data.vertices[:15]]
        assert (vl[4]-vl[11]).length>(vl[1]-vl[13]).length*1.25
        assert (vl[7]-vl[0]).length<min((vl[k]-vl[0]).length for k in (5,9))
        # Ground ray starts below lowest branch but offsets side of the tree where no foliage/wood can occlude.
        # Check inside the tree pit, not on the edge of the added sidewalk or curb.
        # On older revisions retain the original offset, outside the original trunk.
        has_pits=bpy.data.collections.get(APPROACH_COLLECTION)
        if has_pits and ROAD_LO+.4<y<ROAD_HI-.4:
            offsets=((-.19,.33),)
        else:
            offsets=((.52,0.),)
        for dx,dy in offsets:
            a,p,normal,_,o,_=scene.ray_cast(d,Vector((x+dx,y+dy,1.7)),Vector((0,0,-1)),distance=2.2)
            assert a and abs(p.z-z)<.08 and normal.z>.7,(r.name,o,p)
            if has_pits and ROAD_LO+.4<y<ROAD_HI-.4:
                assert o.name=="OSM 校园地表",(r.name,o.name)
        for o in (wood,leaf):
            k=len(verts); verts.extend(o.matrix_world @ v.co for v in o.data.vertices)
            faces.extend(tuple(k+j for j in f.vertices) for f in o.data.polygons)
    bvh=BVHTree.FromPolygons(verts,faces,all_triangles=False)
    clear=0
    for off in (-.98,-.72,.19,1.,2.45,4.05,5.25):
        for h in ((.13,.65,1.85,2.35) if off<0 else (.15,.8,1.7,2.55,3.75,4.45)):
            for ya,yb in zip(range(265,320,4),range(269,324,4)):
                a=Vector((west(road,ya)+off,ya,h));b=Vector((west(road,yb)+off,yb,h))
                assert bvh.ray_cast(a,(b-a).normalized(),(b-a).length)[0] is None,(off,h,ya,yb)
                clear+=1
    return {"trees":6,"edited_fan_leaves":6*sectors_number(),"clear_rays":clear}

if __name__=='__main__':
    scene=bpy.context.scene
    mode,signature,layer_file=sys.argv[sys.argv.index('--')+1:]
    sig=Path(signature)
    c=bpy.data.collections.get(TITLE)
    stack={}
    for o in scene.objects:
        if c and o in c.objects[:]:continue
        mesh=''
        if o.type=='MESH':
            v=array('f',[0])*(3*len(o.data.vertices));o.data.vertices.foreach_get('co',v)
            a=array('i',[0])*len(o.data.loops);o.data.loops.foreach_get('vertex_index',a)
            f=array('i',[0])*len(o.data.polygons);o.data.polygons.foreach_get('loop_total',f)
            mi=array('i',[0])*len(o.data.polygons);o.data.polygons.foreach_get('material_index',mi)
            h=hashlib.sha256(v.tobytes());h.update(a.tobytes());h.update(f.tobytes());h.update(mi.tobytes())
            mesh=h.hexdigest()
        stack[o.name]=[o.type,mesh,str(o.matrix_world),o.hide_render,o.hide_viewport,[s.name for s in o.users_collection]]
    wrap={'scene_count':len(bpy.data.scenes),'main':stack}
    if mode=='baseline':
        assert c is None
        sig.write_text(json.dumps(wrap,ensure_ascii=False))
        print(f'Baseline verified {len(stack)} objects',flush=True)
        raise SystemExit(0)
    assert len(c.objects)==18 and json.loads(sig.read_text())==wrap
    assert '中国地质大学中北门 · n1827417333' in stack
    assert '中国地质大学东北门 · 地图标记' in stack
    with gzip.open(layer_file,'rt') as fh: layers=json.load(fh)
    print('GINKGO PASS',check_zhongbei_ginkgos(scene,layers),len(stack),'old objects unchanged',flush=True)
