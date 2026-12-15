"""Reopen audit for two low rows and connected lane, preserving all other footprints."""
from pathlib import Path
from array import array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import hashlib,json,sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_ne_gate_low_rows import COL,LEGACY,LANE,WIDTH,NORTH,SOUTH
def check_rendered_ne_rows(s):
    d=s.view_layers[0].depsgraph
    c=bpy.data.collections[COL]
    assert len(c.objects)==17
    def ground(x,y,z=1):
        h,p,n,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=6)
        assert h,(x,y,z)
        return o.name,p.z
    previous=next(o for o in s.objects if o.get('档案编号')=='B103' and o.get('地图ID')==LEGACY)
    assert previous.hide_render and previous.hide_viewport
    assert all(o.hide_render and o.hide_viewport for o in s.objects if o.name.startswith(previous.name+' · ') or o.name=='B103 · 屋顶编号')
    assert sum(t.get('档案编号')=='B103' for t in s.objects)==1
    lanes=0
    for (xa,ya),(xb,yb) in zip(LANE,LANE[1:]):
        for i in range(13):
            k=i/13;x=xa+k*(xb-xa);y=ya+k*(yb-ya)
            for dy in (-1.52,-1.1,-.55,0,.55,1.1,1.52):
                n,z=ground(x,y+dy)
                assert z>=.0105 and ('中间' in n or '之间' in n or 'w627111141' in n), (x,y+dy,n,z)
                for az in (.25,1.25,2.2):
                    # Horizontal clearance against new wall masses; old OSM road remains visible.
                    h,_,_,_,ob,_=s.ray_cast(d,Vector((x,y+dy,az)),Vector((1,0,0)),distance=min(.26,xb-x+0.001))
                    assert not h,(x,y+dy,az,ob.name)
                lanes+=1
    join=[]
    for i in range(81):
        x=343+2.0*i/80
        n,z=ground(x,325.22)
        assert z>.047,(x,z,n)
        join.append(z)
    assert max(abs(y-x) for x,y in zip(join,join[1:]))<.002
    for tag,row in [('北排',NORTH),('南排',SOUTH)]:
        for i,coords in enumerate(row,1):
            x,y=(sum(p[k] for p in coords[:4])/4 for k in (0,1));name,z=ground(x,y,5)
            assert f'{tag} {i}' in name and 3.<z<4.3
            foundation=c.objects[f'东北门内 · {tag} {i} · 基部']
            assert min(v.co.z for v in foundation.data.vertices)<-.025
    return {'open_lane_samples':lanes,'middle_lane_air_probes':lanes*3,'preserved_low_rows':5,'joins':len(join)}

if __name__=='__main__':
    s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
    mode,record=sys.argv[sys.argv.index('--')+1:];path=Path(record)
    c=bpy.data.collections.get(COL); signature={}
    for o in s.objects:
        if c and c.objects.get(o.name) is not None:continue
        h=hashlib.sha256()
        if o.type=='MESH':
            for prop,count,kind,attr in [('vertices',3,'f','co'),('loops',1,'i','vertex_index'),('polygons',1,'i','loop_total'),('polygons',1,'i','material_index')]:
                group=getattr(o.data,prop);a=array(kind,[0])*(count*len(group));group.foreach_get(attr,a);h.update(a.tobytes())
        flags=(o.hide_viewport,o.hide_render) if not (o.get('地图ID')==LEGACY or o.name.startswith('B103 · 未标名建筑 · '+LEGACY+' · ') or o.name=='B103 · 屋顶编号') else ('expected-only','expected-only')
        recorded=(tuple(o.location),tuple(o.rotation_euler),tuple(o.scale),str(o.matrix_parent_inverse),o.parent.name if o.parent else None) if flags[0]=='expected-only' else str(o.matrix_world)
        signature[o.name]=(o.type,h.hexdigest(),recorded,flags,[z.name for z in o.users_collection])
    def ground(x,y,z=1):
     hit,p,n,_,o,_=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=6)
     return o.name if hit else None,p.z
    samples=[[x,y,*ground(x,y)] for x in (351,358,365,372,387,401,415,428) for y in (310.4,311.2,312.4,313.12)]
    meta={'objects':signature,'scenes':len(bpy.data.scenes),'southern_gap':samples}
    if mode=='baseline':
        assert c is None
        path.write_text(json.dumps(meta,ensure_ascii=False))
        print(f'Base {len(signature)} objects');raise SystemExit(0)
    assert len(c.objects)==17
    old=json.loads(path.read_text());cur=json.loads(json.dumps(meta))
    assert cur['scenes']==old['scenes']
    a,b=cur['objects'],old['objects']
    diff=[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]
    assert not diff,'Unrelated objects/geometry changed: '+str([(k,a.get(k),b.get(k)) for k in diff[:3]])
    assert len(samples)==len(old['southern_gap'])
    for a,b in zip(samples,old['southern_gap']):
        assert a[:3]==b[:3] and abs(a[-1]-b[-1])<3e-5,('South opening changed',a,b)

    print('NE LOW ROWS PASS',check_rendered_ne_rows(s),len(signature),'old records preserved',flush=True)
