"""Reopen compares fixed west curb and other assets. Validate graded access at five openings."""
from pathlib import Path
from array import array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy,gzip,hashlib,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_yaolan_east_road import COL,CURB,ROAD,LO,HI,OPENINGS,edge,sides,old_east,curb_islands


def check_yaolan_east_road(s,l):
    road=next(o["polygon"][0] for o in l["road_surfaces"] if o["key"]==ROAD)
    dg=s.view_layers[0].depsgraph
    c=bpy.data.collections[COL];co=s.objects[CURB]
    def z(x,y):
     h,a,n,i,o,m=s.ray_cast(dg,Vector((x,y,1.1)),Vector((0,0,-1)),distance=3)
     return (a.z,o.name) if h else (None,None)
    assert len(list(curb_islands(co)))==46
    xmin=xmax=None
    for o in c.objects:
     if o.type!='MESH':continue
     p0=[o.matrix_world @ Vector(x) for x in o.bound_box]
     x0,x1=min(p.x for p in p0),max(p.x for p in p0)
     assert x0>144.17 and x1<512.80,(o.name,x0,x1)
     xmin=x0 if xmin is None else min(xmin,x0);xmax=x1 if xmax is None else max(xmax,x1)
    verts=[];faces=[]
    for o in c.objects:
     if o.type!='MESH':continue
     e=o.evaluated_get(dg);m=e.to_mesh();k=len(verts)
     verts.extend(o.matrix_world @ v.co for v in m.vertices)
     faces.extend(tuple(k+j for j in q.vertices) for q in m.polygons);e.to_mesh_clear()
    tree=BVHTree.FromPolygons(verts,faces)
    def ray(o,d,dist):
     return tree.ray_cast(Vector(o),Vector(d),dist)[0]
    n_surface=n_cast=0
    for i in range(132):
     x=LO+.5+i*(HI-LO-1.)/131
     yl,yr=edge(road,-1,x),edge(road,1,x)
     for t in (.08,.18,.32,.5,.68,.82,.92):
      y=yl+(yr-yl)*t
      h,n=z(x,y)
      assert .050<h<.139,(x,y,h,n)
      assert all(ray((x,y,v),(1,0,0),.20) is None for v in (.156,.6,1.3,2.3))
      n_surface+=1;n_cast+=4
    passes=[]
    for side,seq in OPENINGS.items():
     for a,b,label in seq:
      for t in (.16,.31,.47,.52,.68,.82):
       x=a+(b-a)*t;v=edge(road,side,x)
       assert all(ray((x,v-side*.40,z),(0,side,0),1.52) is None for z in (.153,.35,1.2,2.1)),(x,label)
       hops=[z(x,v+side*k)[0] for k in (-.45,-.04,.15,.37,.58)]
       assert all(h is not None and .032<h<.14 for h in hops),(x,label,hops)
       assert max(abs(u-v) for u,v in zip(hops,hops[1:]))<.065,(x,label,hops)
       passes.extend(hops)
    for x in (156.0,170.,214.5,251.3,307.,374.0,424.0,484.0,499.0):
     a,b=(edge(road,j,x) for j in (-1,1))
     assert abs(b-a-7.18)<.006,(x,a,b)
     # New bounded approach widths and no through routes beyond existing footway gap.
    assert all(ray((x,133.5,1.3),(0,0,-1),2) is None for x in (513.0,515.1,517.4,520.4,522.0))
    return {"surface":n_surface,"clearance":n_cast,"slope_checks":len(passes),"retained_west_curbs":46,"extent":[xmin,xmax]}

if __name__=="__main__":
    mode,save,data=sys.argv[sys.argv.index('--')+1:]
    with gzip.open(data,'rt') as f:l=json.load(f)
    road=next(o['polygon'][0] for o in l['road_surfaces'] if o['key']==ROAD)
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
    old={};c=bpy.data.collections.get(COL);co=s.objects[CURB]
    for o in s.objects:
     if c and c.objects.get(o.name) is not None:continue
     h=hashlib.sha256()
     if o.type=='MESH' and o.name!=CURB:
      for seq,k,m,d in [(o.data.vertices,'co',3,'f'),(o.data.loops,'vertex_index',1,'i'),
        (o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i')]:
       a=array(d,[0])*(len(seq)*m);seq.foreach_get(k,a);h.update(a.tobytes())
     old[o.name]=[o.type,h.hexdigest(),str(o.matrix_world),o.hide_render,o.hide_viewport,[c.name for c in o.users_collection]]
    def z(x,y):
     h,a,n,i,o,m=s.ray_cast(dg,Vector((x,y,1.1)),Vector((0,0,-1)),distance=3)
     return (a.z,o.name) if h else (None,None)
    keep=[]
    for _,g in curb_islands(co):
     if not old_east(g):keep.append(sorted(tuple(round(k,4) for k in p) for p in g))
    keep.sort()
    off=[(x,y,*z(x,y)) for x in (125.7,127.4,129.6,132.0,134.2,136.5,142.5) for y in (113.6,115.6,117.1,119.8,121.67,123.41)]
    off += [(x,y,*z(x,y)) for x in (515.9,517.,519.,520.35,521.4,522.62,525.,530.87) for y in (132.05,133.89,135.85,138.25)]
    off += [(x,y,*z(x,y)) for x in (398,401.7,422.0,430.35,467.5,469.6,471.02) for y in (128.5,123.9,117.,89.,73.5,25.65) if 113>y]
    wrap={'old':old,'unchanged_west_curb':keep,'off':off,'nscene':len(bpy.data.scenes)}
    p=Path(save)
    if mode=='baseline':
     assert c is None;p.write_text(json.dumps(wrap,ensure_ascii=False));print(len(old),len(keep),len(off));raise SystemExit(0)
    b=json.loads(p.read_text());a=json.loads(json.dumps(wrap))
    for k in ('old','unchanged_west_curb','nscene'):assert b[k]==a[k],k
    for q,r in zip(a['off'],b['off']):
     assert q[:2]==r[:2] and q[-1]==r[-1] and abs((q[2] or 0)-(r[2] or 0))<.0002,(q,r)
    assert len(keep)==46,len(keep)
    print("YAOLAN EAST PASS",len(old),len(off),check_yaolan_east_road(s,l),flush=True)
