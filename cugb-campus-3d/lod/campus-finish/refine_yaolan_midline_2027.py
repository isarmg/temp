"""Small independently photographed run of yellow dashed paint on retained Yaolan road."""
import bpy,hashlib,math,struct
from mathutils import Vector
from refine_yaolan_east_road import edge,sides,ROAD
COL='摇篮路东段 · 金石坪可辨黄虚中线 2027'
BASE='摇篮路东段 · 东段连续沥青双向轴'
PAINT='摇篮路东段 · 路缘局部黄漆'
MARK='摇篮路 · 金石坪独立黄虚中线'
# Conservative modeled interior only, not surveyed lengths or line ends.
RANGES=tuple((315.8+i*7.4,319.0+i*7.4) for i in range(5)); WIDTH=.13; OFFSET=.0015
SRC='https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/'
def line(layers):return next(r['polygon'][0] for r in layers['road_surfaces'] if r['key']==ROAD and r['name']=='摇篮路')
def center(p,x):
 a,b=sides(p,x); return (a+b)/2
def sig(o):
 return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),tuple(tuple(v.co) for v in o.data.vertices),tuple((tuple(p.vertices),p.material_index) for p in o.data.polygons),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport,tuple((m.name,m.type,m.show_viewport,m.show_render)for m in o.modifiers))).encode()).hexdigest()
def ray(scene,dg,x,y):
 h,p,_,_,o,_=scene.ray_cast(dg,Vector((x,y,.28)),Vector((0,0,-1)),distance=.55)
 assert h,(x,y)
 return o,p.z
def corners(p,x):
 y=center(p,x);slope=(center(p,x+.01)-center(p,x-.01))/.02;d=math.hypot(1,slope);nx=-slope/d;ny=1/d
 return [(x+i*nx*WIDTH/2,y+i*ny*WIDTH/2)for i in (-1,1)]
def apply_yaolan_midline_2027(scene,layers):
 assert not bpy.data.collections.get(COL);p=line(layers);old=scene.objects[BASE];edgepaint=scene.objects[PAINT];m=edgepaint.data.materials[0];dg=bpy.context.evaluated_depsgraph_get();n=0;vs_all=[]
 for a,b in RANGES:
  rows=[]
  for i in range(9):
   x=a+(b-a)*i/8;row=[]
   for xx,yy in corners(p,x):
    o,z=ray(scene,dg,xx,yy);assert o==old and .050<z<.06,(xx,yy,o.name,z);row.append((xx,yy,z+OFFSET));n+=1
   rows.extend(row)
  vs_all.append(rows)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['原连续道路签名']=sig(old); c['原黄缘签名']=sig(edgepaint);c['施工前道路采样']=n;c['证据']='045/63820764 b；046/63820765 b；047/63820766 b；2026-08校友返校原图312867';c['限定']='只复原金石坪西段附近可见黄虚中线的保守建模内带；照片近距呈连续虚线，无实测线端和间隔；不推及2026-08-29另一机位白线位置、道路管理或其他路段。'
 for j,rows in enumerate(vs_all,1):
  name=f'{MARK} {j:02d}';f=[(k,k+2,k+3,k+1)for k in range(0,len(rows)-2,2)];me=bpy.data.meshes.new(name);me.from_pydata(rows,[],f);me.update();me.materials.append(m);o=bpy.data.objects.new(name,me);c.objects.link(o);o[MARK]=True
 bpy.context.view_layer.update();return c
def check_yaolan_midline_2027(scene,layers):
 p=line(layers);c=bpy.data.collections[COL];old=scene.objects[BASE];edgepaint=scene.objects[PAINT];assert len(c.objects)==len(RANGES) and sig(old)==c['原连续道路签名'] and sig(edgepaint)==c['原黄缘签名'];dg=bpy.context.evaluated_depsgraph_get();n=0;flank=0;gap=0
 for j,(a,b)in enumerate(RANGES,1):
  mark=c.objects[f'{MARK} {j:02d}'];assert len(mark.data.polygons)==8 and mark.data.materials[0]==edgepaint.data.materials[0]
  for i in range(8):
   x=a+(b-a)*(i+.5)/8;y=center(p,x)
   o,z=ray(scene,dg,x,y);assert o==mark and abs(z-(.0559+OFFSET))<.0002,(x,y,o.name,z);n+=1
   for dy in (-.28,.28):
    o,z=ray(scene,dg,x,y+dy);assert o==old and abs(z-.0559)<.0002,(x,y+dy,o.name,z);flank+=1
  for x in (a-.4,b+.4):
   o,z=ray(scene,dg,x,center(p,x));assert o==old and abs(z-.0559)<.0002;gap+=1
 total=sum(math.hypot(b-a,center(p,b)-center(p,a))for a,b in RANGES)
 return {'paint_meshes':len(c.objects),'marked_length_m':round(total,3),'run_extent_m':round(RANGES[-1][1]-RANGES[0][0],2),'preexisting_road_support':c['施工前道路采样'],'actual_paint_probes':n,'clear_road_side_probes':flank,'dashed_gaps':gap,'original_edges_unchanged':True}
