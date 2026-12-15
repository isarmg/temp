"""Reopened station-only QA, independently preserves both rows and the public arterials."""
import sys,gzip,json,hashlib
from array import array
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_ne_gate_parcel_strip import COL,OLD_WALK,START,END,COVER,cut
def check_rendered_ne_parcel(s,l):
    dg=s.view_layers[0].depsgraph
    c=bpy.data.collections[COL]
    road=next(k['polygon'][0] for k in l['road_surfaces'] if k['key']==OLD_WALK)
    def ypos(x):return sum(cut(road,x))/2
    def surface(x,y,z=1):
        hit,p,_,_,o,_=s.ray_cast(dg,(x,y,z),(0,0,-1),distance=4)
        return (o.name,round(p.z,5)) if hit else (None,None)
    v=[];fs=[];names=[]
    for o in c.objects:
     if o.type!='MESH':continue
     e=o.evaluated_get(dg);m=e.to_mesh();k=len(v)
     v.extend(o.matrix_world @ p.co for p in m.vertices)
     fs.extend(tuple(k+j for j in f.vertices) for f in m.polygons)
     names.extend([o.name]*len(m.polygons));e.to_mesh_clear()
    tree=BVHTree.FromPolygons(v,fs)
    for o in c.objects:
     if o.type!='MESH':continue
     v0=[o.matrix_world@Vector(p) for p in o.bound_box]
     assert max(p.y for p in v0)<346.45, (o.name,max(p.y for p in v0))
     assert min(p.y for p in v0)>340.95
    def ray(p,d,l):
     a,_,i,_=tree.ray_cast(Vector(p),Vector(d),l)
     return (a,names[i]) if a is not None else (None,None)
    air=floor=0
    for x in (START+.4,*range(351,419,2),END-.4):
     for dy in (-1.09,-.73,-.32,.06,.44,.68):
      y=ypos(x)+dy
      n,z=surface(x,y)
      assert n and (n.startswith('北侧驿站') or OLD_WALK in n or n=='OSM 校园地表'),(x,y,n,z)
      assert -.025<z<.17
      floor+=1
      for h in (.12,.55,1.05,1.66,2.20):
       a=Vector((x,y,h));delta=Vector((1,(ypos(x+.5)-ypos(x))/.5,0)).normalized()
       assert ray(a,delta,.54)[0] is None,(x,dy,h)
       air+=1
    joined=[]
    for x in (START-.6,START-.25,START,START+.20,START+.50,END-.5,END-.2,END,END+.15,END+.6):
     n,z=surface(x,ypos(x));assert n and (OLD_WALK in n or n.startswith('北侧驿站'))
     joined.append(z)
    assert max(abs(a-b) for group in (joined[:5],joined[5:]) for a,b in zip(group,group[1:]))<.014
    for x in (386.0,391.1,398.5,407.7,409.5):
     a,n=ray((x,ypos(x)+1.20,4),(0,0,-1),2)
     assert a and 2.39<a.z<2.65 and '灰波纹窄檐' in n
    for x in (368.0,381.8,414.4,417.1):
     assert ray((x,ypos(x)+1.15,4),(0,0,-1),1.62)[0] is None
    assert s.objects['地大快递驿站 · 东北门东侧北排临成府路小路'].get('档案编号') is None
    assert len([o for o in s.objects if o.get('档案编号')=='B103'])==1
    return {'station_group_objects':len(c.objects),'floor_samples':floor,'aisle_air_samples':air,'roof_samples':5,'open_sky_samples':4,'separate_road_to_keep':True}

if __name__=='__main__':
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();c=bpy.data.collections.get(COL)
    mode,record,layer=sys.argv[sys.argv.index('--')+1:]
    with gzip.open(layer,'rt') as f: l=json.load(f)
    road=next(k['polygon'][0] for k in l['road_surfaces'] if k['key']==OLD_WALK)
    def ypos(x):return sum(cut(road,x))/2
    base={}
    for o in s.objects:
     if c and c.objects.get(o.name) is not None:continue
     h=hashlib.sha256()
     if o.type=='MESH':
      for seq,attr,mul,dtype in [(o.data.vertices,'co',3,'f'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i'),(o.data.loops,'vertex_index',1,'i')]:
       a=array(dtype,[0])*(len(seq)*mul);seq.foreach_get(attr,a);h.update(a.tobytes())
     base[o.name]=[o.type,h.hexdigest(),str(o.matrix_world),o.hide_render,o.hide_viewport,[a.name for a in o.users_collection]]
    def surface(x,y,z=1):
     hit,p,_,_,o,_=s.ray_cast(dg,(x,y,z),(0,0,-1),distance=4)
     return (o.name, round(p.z,5)) if hit else (None,None)
    unmodified=[]
    for x in range(352,426,3):
     for y in (311.8,313.0,325.83,349.46,354.6,359.95,364.2):
      unmodified.append([x,y,*surface(x,y)])
    meta={'objects':base,'scenes':len(bpy.data.scenes),'ground':unmodified}
    if mode=='baseline':
     assert c is None
     Path(record).write_text(json.dumps(meta,ensure_ascii=False))
     print('BASE',len(base),len(unmodified));raise SystemExit(0)
    old=json.loads(Path(record).read_text())
    assert old['objects']==base and old['scenes']==len(bpy.data.scenes)
    for a,b in zip(unmodified,old['ground']):assert a[:3]==b[:3] and abs(a[3]-b[3])<.0001,('unchanged paths',a,b)
    print('PARCEL STRIP PASS',check_rendered_ne_parcel(s,l),len(base),'old objects unchanged',flush=True)
