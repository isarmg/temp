"""DRAFT, not yet Blender validated. B014 southwest exterior, public two-station evidence only."""
import bpy,bmesh,math,json
from mathutils import Vector
import refine_dorm14_south_upper114 as east
from refine_b023_north_east_grass_2027 import signature
COL="B014 · 学14楼南墙西段实见封窗"
P="学14南墙西段实证 · "
SRC="学校105/r近西及114/r独立近东：同一南长墙红裙浅框连窗和首层金属护栏；只做清楚近西组，非测绘。"
X0,X1=.40,10.80
SPANS=((.40,3.25,3),(3.80,7.50,4),(8.10,10.80,3))
ROWS=east.ROWS
def scene_ray(s,dg,x,z,start=.8):
 h,q,_,_,o,_=s.ray_cast(dg,east.pt(x,start,z),-east.N,distance=start+.15)
 assert h,(x,z)
 return o.name,(q-east.A).dot(east.N)
class Part(east.Shape):
 def finish(self,c,n,m):
  me=bpy.data.meshes.new(P+n);me.from_pydata(self.v,[],self.f);me.update()
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
  bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new(P+n,me);c.objects.link(o);me.materials.append(m);o["依据"]=SRC
  return o
def members(s):
 root=east.original(s)
 return [o for o in s.objects if o.type=="MESH" and not o.name.startswith(P) and
     (o==root or o.parent==root or o.name.startswith(("学14","B014")))]
def sample_old(s,dg):
 # Direct controls on original eastern upper window parts and near east lower grille,
 # plus nominal unknown gap untouched and opposite corner. Save exact name and depth.
 out=[]
 for x,z in [(east.L-3.8,1.91),(east.L-4.7,1.91),
             (east.L-3.8,4.86),(east.L-8.5,7.77),(east.L-13.1,10.68),
             (11.5,1.91),(11.5,4.86),(12.0,7.77),
             (.18,1.91),(.18,7.77)]:
  n,q=scene_ray(s,dg,x,z);out.append([x,z,n,round(q,5)])
 return out
def materials():
 return [east.material(n,key,col) for n,key,col in
   (("暖红墙","学14庭红砖",(.46,.24,.18)),
    ("窗裙","学14红砖窗下连续带",(.52,.29,.23)),
    ("暗槽","门窗阴影凹槽",(.15,.20,.20)),
    ("玻璃","暗绿灰窗玻璃",(.18,.29,.30)),
    ("窗框","浅灰乳白铝分格",(.63,.64,.59)),
    ("钢护栏","钢制旧护栏网格",(.24,.27,.25)))]
def lower_bars():
 n=math.ceil((X1-X0)/.15)
 return [X0+(X1-X0)*i/n for i in range(n+1)]
def apply(s):
 assert COL not in bpy.data.collections and X1+.25<east.START
 root=east.original(s);bpy.context.window.scene=s;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 # No replacement/masking: if actual old visible detailing exists, fail and review.
 old={}
 for i in range(22):
  x=X0+(X1-X0)*(i+.5)/22
  for z in (1.91,4.86,7.77,10.68,13.59):
   n,d=scene_ray(s,dg,x,z);assert n==root.name and abs(d)<.035,(x,z,n,d);old[(x,z)]=n
 controls=sample_old(s,dg);hist={o.name:signature(o) for o in members(s)}
 c=bpy.data.collections.new(COL);s.collection.children.link(c);c["依据"]=SRC;c["原签名"]=json.dumps(hist,ensure_ascii=False);c["原控制"]=json.dumps(controls,ensure_ascii=False);c["原墙探针"]=len(old)
 ma=materials();skin,skirt,back,glass,frame,guard=[Part() for _ in range(6)]
 skin.box(X0,X1,.001,.065,.06,15.12)
 # No invented door, AC or lower louver positions; continuous closed visual window band
 # and separate steel bars on the physically evidenced low facade zone.
 skirt.box(X0,X1,.066,.18,.10,1.08)
 back.box(X0,X1,.066,.105,1.10,2.72)
 bars=lower_bars()
 lower_count=10
 for i in range(lower_count):
  a=X0+(X1-X0)*i/lower_count;b=X0+(X1-X0)*(i+1)/lower_count
  glass.box(a+.028,b-.028,.108,.142,1.135,2.685)
 for i in range(lower_count+1):
  a=X0+(X1-X0)*i/lower_count;frame.box(a-.023,a+.023,.132,.178,1.10,2.72)
 for z in (1.12,2.15,2.70):frame.box(X0,X1,.132,.178,z-.023,z+.023)
 for x in bars:guard.box(x-.007,x+.007,.227,.259,1.11,2.70)
 # True horizontal rails, physically visible in both stations.
 for z in (1.12,1.68,2.24,2.69):guard.box(X0,X1,.225,.258,z-.0115,z+.0115)
 for i in range(6):
  x=X0+(X1-X0)*(i+.5)/6
  for z in (1.12,2.69):guard.box(x-.019,x+.019,.142,.259,z-.016,z+.016)
 for z in ROWS:
  for a,b,k in SPANS:
   skirt.box(a,b,.069,.255,z-1.44,z-.84)
   back.box(a,b,.068,.146,z-.78,z+.78)
   for j in range(k):
    lo=a+(b-a)*j/k;hi=a+(b-a)*(j+1)/k
    glass.box(lo+.028,hi-.028,.147,.184,z-.745,z+.28)
    glass.box(lo+.028,hi-.028,.147,.184,z+.325,z+.745)
   for j in range(k+1):
    u=a+(b-a)*j/k;frame.box(u-.024,u+.024,.169,.224,z-.79,z+.79)
   for h in (-.77,.30,.77):frame.box(a,b,.169,.224,z+h-.024,z+h+.024)
 for part,name,m in zip((skin,skirt,back,glass,frame,guard),
   ("暖红薄墙","连续窗裙和低砖脚","玻璃暗槽","连续封窗玻璃","乳白竖横框","首层钢护栏"),ma):
  part.finish(c,name,m)
 bpy.context.view_layer.update();return check(s)
def check(s):
 c=s.collection.children[COL];assert len(c.objects)==6
 hist=json.loads(c["原签名"]);assert all(signature(s.objects[n])==v for n,v in hist.items())
 bpy.context.window.scene=s;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 assert sample_old(s,dg)==json.loads(c["原控制"])
 n=0
 for z in ROWS:
  for a,b,k in SPANS:
   for j in range(k):
    x=a+(b-a)*(j+.5)/k
    for h,tag,dep in ((.07,"连续封窗玻璃",.184),(-1.10,"连续窗裙和低砖脚",.255),(.52,"连续封窗玻璃",.184)):
     name,d=scene_ray(s,dg,x,z+h);assert name==P+tag and abs(d-dep)<.001,(x,z,h,name,d);n+=1
 for x in lower_bars()[1:-1]:
  name,d=scene_ray(s,dg,x,1.90);assert name==P+"首层钢护栏" and abs(d-.259)<.001,(x,name,d);n+=1
 for o in c.objects:
  bm=bmesh.new();bm.from_mesh(o.data)
  try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
  finally:bm.free()
  for v in o.data.vertices:
   q=o.matrix_world@v.co-east.A;x=q.dot(east.U)
   assert X0-.026<=x<=X1+.026 and .0<q.dot(east.N)<.2601 and .05<=q.z<=15.13,(o.name,x,q)
 return {"new_closed_meshes":6,"protected_old_meshes":len(hist),"old_wall_probes":c["原墙探针"],"new_scene_probes":n,"old_outer_controls":len(json.loads(c["原控制"])),"nominal_west_extent_m":X1-X0,"upper_rows":4,"nominal_upper_groups":len(SPANS)}
