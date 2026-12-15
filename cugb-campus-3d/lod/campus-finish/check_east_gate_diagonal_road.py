"""Reopen: clipped curb only, continuous path width and retained side access."""
from pathlib import Path
from array import array
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bpy,hashlib,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_east_gate_diagonal_road import COL,CURB,OPEN,curve,outline,islands


def check_east_gate_diagonal_road(s):
    d=s.view_layers[0].depsgraph
    c=bpy.data.collections[COL]
    def z(x,y,h0=1.1):
     h,r,_,_,o,_=s.ray_cast(d,Vector((x,y,h0)),Vector((0,0,-1)),distance=3)
     return (o.name,r.z) if h else (None,None)
    fence=s.objects[CURB]
    verts=[];faces=[];names=[]
    for o in [fence]+[x for x in c.objects if x.type=='MESH']:
     e=o.evaluated_get(d);m=e.to_mesh()
     k=len(verts);verts.extend(o.matrix_world @ v.co for v in m.vertices)
     faces.extend(tuple(k+j for j in f.vertices) for f in m.polygons);names.extend([o.name]*len(m.polygons));e.to_mesh_clear()
    bvh=BVHTree.FromPolygons(verts,faces)
    st=curve();os=outline(st)
    n_ground=n_open=0;axial=[]
    for i,((x,y,a,b,w),(ll,rr,n)) in enumerate(zip(st,os)):
     if i==0 or i==len(st)-1:continue
     for ratio in (-.80,-.52,-.24,0,.24,.52,.80):
      t=(b if ratio>0 else a)*ratio
      xx=x+t*n[0];yy=y+t*n[1]
      lab,h=z(xx,yy)
      assert .044<h<.155,('unexpected surface',i,xx,yy,lab,h)
      if ratio==0:axial.append(h)
      n_ground+=1
      for hh in (.145,.34,.81,1.53,2.12):
       u,v,*_=st[i+1]
       vec=Vector((u-x,v-y,0));start=Vector((xx,yy,hh))
       hit,_,idx,_=bvh.ray_cast(start,vec.normalized(),vec.length)
       assert hit is None,(i,ratio,hh,hit,names[idx])
       n_open+=1
    assert max(abs(a-b) for a,b in zip(axial,axial[1:]))<.020
    # The known three branch axes keep continuous walkable surfaces near each edge.
    branches=[((401.6035,116.8509),(395.265,116.139)),((422.0127,85.9659),(428.98,86.114)),
              ((430.3047,73.4178),(430.59,65.1))]
    n_branch=0
    for k,((x,y),(u,v)) in enumerate(branches):
     zz=[]
     for i in range(50):
      f=i/49;name,h=z(x+(u-x)*f,y+(v-y)*f)
      assert .043<h<.13,(k,i,name,h)
      zz.append(h);n_branch+=1
     assert max(abs(a-b) for a,b in zip(zz,zz[1:]))<.020
    return {"surface":n_ground,"clearance":n_open,"branch_contacts":n_branch}

if __name__=="__main__":
    s=bpy.context.scene;d=bpy.context.evaluated_depsgraph_get();c=bpy.data.collections.get(COL)
    mode,path=sys.argv[sys.argv.index('--')+1:]
    p=Path(path)
    old={}
    for o in s.objects:
     if c and c.objects.get(o.name) is not None:continue
     h=hashlib.sha256()
     if o.type=='MESH' and o.name!=CURB:
      for seq,attr,mul,dt in [(o.data.vertices,'co',3,'f'),(o.data.polygons,'loop_total',1,'i'),(o.data.polygons,'material_index',1,'i'),(o.data.loops,'vertex_index',1,'i')]:
       a=array(dt,[0])*(len(seq)*mul);seq.foreach_get(attr,a);h.update(a.tobytes())
     old[o.name]=[o.type,h.hexdigest(),str(o.matrix_world),o.hide_render,o.hide_viewport,[a.name for a in o.users_collection]]
    def z(x,y,h0=1.1):
     h,r,_,_,o,_=s.ray_cast(d,Vector((x,y,h0)),Vector((0,0,-1)),distance=3)
     return (o.name,r.z) if h else (None,None)
    fence=s.objects[CURB]
    keep=[]
    for ids,ps in islands(fence):
     xx,yy,zz=zip(*ps)
     if min(xx)>386.95 and max(xx)<405.08 and 124.9<min(yy)<126.:continue
     keep.append(sorted([tuple(round(k,4) for k in p) for p in ps]))
    keep.sort()
    off=[]
    for base,yv,xv in [((132,120),(-2,-1,0,1,2),(-4.,-2.,0,2.,4.)),
                       ((509,11.87),(-2.6,-1.55,-.46,.22,1.2,2.1),(-.6,0,.4,1.2,2.33)),
                       ((396,129.4),(3.,3.9,4.1),(-6.,-2.5,.5,4.2))]:
     for yo in yv:
      for xo in xv:off.append((base[0]+xo,base[1]+yo,*z(base[0]+xo,base[1]+yo)))
    snap={'scene_count':len(bpy.data.scenes),'objects':old,'non_target_curbs':keep,'untouched_land':off}
    if mode=='baseline':
     assert c is None;p.write_text(json.dumps(snap,ensure_ascii=False));print('BASELINE',len(old),len(keep),len(off));raise SystemExit(0)
    b=json.loads(p.read_text());a=json.loads(json.dumps(snap))
    for key in ('scene_count','objects','non_target_curbs'):
     assert b[key]==a[key],key
    for sample,base in zip(off,b['untouched_land']):
     assert list(sample[:3])==base[:3] and abs((sample[3] or 0)-(base[3] or 0))<.0002,(sample,base)
    print("EAST DIAGONAL PASS",len(old),len(keep),len(off),check_east_gate_diagonal_road(s),flush=True)
