"""Closed-mesh new lanes, preserved tie-ins, sight lines and tree surrounds."""
from pathlib import Path
from array import array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy,gzip,json,hashlib,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_zhongbei_approach_road import COL,ROAD,LO,HI,FULL_START,FULL_END,CROSS_BEGIN,CROSS_END,SIDE_ADD,WALK,wfrac,cuts

def check_zhongbei_approach_road(s,l):
    road=next(t['polygon'][0] for t in l['road_surfaces'] if t['key']==ROAD)
    d=s.view_layers[0].depsgraph
    col=bpy.data.collections[COL]
    def ground(x,y,z=1.1):
     ok,p,n,i,o,m=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=3.)
     return (o.name,p.z) if ok else (None,None)
    from refine_dorm19_vehicle_entry import GROUND, SCOPE, U0, U1, frame, road_edge, road_fragments, root_of
    garage = bpy.data.collections.get(SCOPE)
    garage_frame = frame(root_of(s)) if garage else None
    nroad=nbike=nwalk=ncross=0
    for i in range(57):
     y=FULL_START+.2+i*(FULL_END-FULL_START-.4)/56
     a,b=cuts(road,y);x=(a+b)/2
     for k in (-2.55,-2.12,-1.21,0.,.92,1.98,2.55):
      n,z=ground(x+k,y)
      assert 0.054<z<.062,(x+k,y,n,z)
      nroad+=1
     for side in (-1,1):
      for extra in (.47,.76,1.11):
       n,z=ground((a,b)[side>0]+side*extra,y)
       assert 0.054<z<.062,(y,side,extra,n,z)
       nbike+=1
      wx=(a,b)[side>0]+side*(SIDE_ADD[side]+WALK[side]-.39)
      n,z=ground(wx,y)
      u,depth,_=garage_frame.local(Vector((wx,y,0.))) if garage_frame else (0.,0.,0.)
      if garage_frame and side>0 and U0+.002<u<U1-.002 and 9.281<depth<16.418:
       assert n==GROUND and .035<z<.063,(y,side,u,depth,n,z)
       edge,z_model=road_edge(garage_frame,road,u)
       asphalt=garage_frame.p(u,edge+.073,0.)
       apron=garage_frame.p(u,edge-.069,0.)
       an,az=ground(asphalt.x,asphalt.y);pn,pz=ground(apron.x,apron.y)
       assert '中北路' in an and pn==GROUND and abs(az-z_model)<.004 and abs(pz-az)<.004,(u,pn,an,pz,az)
       ncross+=1
      else:
       assert '人行' in n and .057<z<.132,(y,side,n,z)
      nwalk+=1
    join=[]
    for xrel in (-2.52,-1.41,0.,1.41,2.52):
     for ye in (LO,HI):
      zz=[]
      for i in range(46):
       y=ye-1.0+i*.045;a,b=cuts(road,y)
       n,z=ground((a+b)/2+xrel,y);assert .051<z<.06,(y,n,z)
       zz.append(z)
      assert max(abs(x-y) for x,y in zip(zz,zz[1:]))<.004
      join+=zz
    for o in s.objects:
     if o.type=='EMPTY' and o.name.startswith('中北门内 · 银杏'):
      p=o.matrix_world.translation
      if LO+.4<p.y<HI-.4:
       n,z=ground(p.x-.19,p.y+.33)
       assert n=='OSM 校园地表' and -.024<z<-.016,(o.name,n,z)
    vs=[];fs=[]
    for o in col.objects:
     if o.type!='MESH':continue
     ev=o.evaluated_get(d);m=ev.to_mesh();k=len(vs)
     vs.extend(o.matrix_world @ v.co for v in m.vertices);fs.extend(tuple(k+i for i in f.vertices) for f in m.polygons);ev.to_mesh_clear()
    bvh=BVHTree.FromPolygons(vs,fs,all_triangles=False)
    nclear=0
    for i in range(42):
     y=274.2+i*1.13;a,b=cuts(road,y);aa,bb=cuts(road,y+.8)
     for sy in (-1,1):
      for xoff in (.22,1.2,2.42,3.69):
       for z in (.15,.62,1.4,2.2):
        off=sy*xoff
        pa=Vector(((a+b)/2+off,y,z));pb=Vector(((aa+bb)/2+off,y+.8,z))
        assert bvh.ray_cast(pa,(pb-pa).normalized(),(pb-pa).length)[0] is None,(y,off,z)
        nclear+=1
    cy=(CROSS_BEGIN+CROSS_END)/2;a,b=cuts(road,cy)
    assert all(bvh.ray_cast(Vector((a-1.49,cy,z)),Vector((1,0,0)),8.45)[0] is None for z in (.15,.32,.53,.93,1.6))
    return {"carriageway":nroad,"slow_lanes":nbike,"sidewalk":nwalk,"vehicle_apron_crossings":ncross,"traditional_sidewalk":nwalk-ncross,"join_samples":len(join),"clearance":nclear,"editable_parts":len(col.objects),"crosswalk_open":True}

if __name__=="__main__":
    mode,save,src=sys.argv[sys.argv.index("--")+1:]
    with gzip.open(src,"rt") as f:l=json.load(f)
    s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get()
    col=bpy.data.collections.get(COL)
    def ground(x,y,z=1.1):
     ok,p,n,i,o,m=s.ray_cast(d,Vector((x,y,z)),Vector((0,0,-1)),distance=3.)
     return (o.name,p.z) if ok else (None,None)
    base={}
    for o in s.objects:
     if col and col.objects.get(o.name) is not None:continue
     h=hashlib.sha256()
     if o.type=='MESH':
      for seq,attr,mul,dt in [(o.data.vertices,'co',3,'f'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i'),(o.data.loops,'vertex_index',1,'i')]:
       ar=array(dt,[0])*(len(seq)*mul);seq.foreach_get(attr,ar);h.update(ar.tobytes())
     base[o.name]=[o.type,h.hexdigest(),str(o.matrix_world),o.hide_render,o.hide_viewport,[c.name for c in o.users_collection]]
    points=[(x,y,*ground(x,y)) for y in (118.1,119.6,121.3,211.48,236.2,266.83,269.5,325.9,327.8,329.,333.21,335.18)
             for x in (123.1,125.6,126.8,128.7,130.5,131.9,134.4)]
    points += [(x,y,*ground(x,y)) for x in range(351,421,6) for y in (325.69,344.62,353.1,360.2)]
    meta={'objects':base,'scenes':len(bpy.data.scenes),'tie':points}
    if mode=='baseline':
     assert col is None;Path(save).write_text(json.dumps(meta,ensure_ascii=False))
     print('BASE',len(base),len(points));raise SystemExit(0)
    old=json.loads(Path(save).read_text())
    assert old['objects']==base and old['scenes']==len(bpy.data.scenes)
    for a,b in zip(points,old['tie']):assert list(a[:3])==b[:3] and abs(a[3]-b[3])<.0001,(a,b)
    print("ZHONGBEI APPROACH PASS",len(base),len(points),json.dumps(check_zhongbei_approach_road(s,l)),flush=True)
