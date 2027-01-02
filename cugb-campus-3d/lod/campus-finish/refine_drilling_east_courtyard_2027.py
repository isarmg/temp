"""Modest proven hard ground in the existing drilling centre east courtyard; no equipment."""
import bpy,bmesh,hashlib
from mathutils import Vector
from refine_drilling_practice_low import COL as OLD_COL
COL='现代钻探实践中心 · 东院灰硬地保守内带 2027'
NAME='钻探东院 · 连续灰混凝土地面'
GROUND='OSM 校园地表'
# Existing north wing outer east wall x=433.98; reserve 0.02m to wall and >.47m to old blue exhibits.
X0,X1=434.00,442.48;Y0,Y1=-88.55,-82.25;TOP=.029;BOTTOM=-.04
SRC='https://www.cugb.edu.cn/u/cms/www/202601/23173553aarc.jpg'
def sig(o):return hashlib.sha256(repr((tuple(tuple(r)for r in o.matrix_world),tuple(tuple(v.co)for v in o.data.vertices),tuple((tuple(p.vertices),p.material_index)for p in o.data.polygons),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)).encode()).hexdigest()
def ray(scene,g,x,y):
 hit,p,_,_,o,_=scene.ray_cast(g,Vector((x,y,.38)),Vector((0,0,-1)),distance=.65)
 return (o,p.z)if hit else(None,None)
def samples():
 for i in range(1,33):
  for j in range(1,25):yield X0+(X1-X0)*i/33,Y0+(Y1-Y0)*j/25
def ground_probes(scene,g,name,top):
 n=0
 for x,y in samples():
  o,z=ray(scene,g,x,y);assert o and o.name==name and abs(z-top)<.0003,(x,y,o.name if o else None,z,name);n+=1
 return n
def apply_drilling_east_courtyard_2027(scene,layers=None):
 assert not bpy.data.collections.get(COL);old=bpy.data.collections[OLD_COL];assert all(o.type=='MESH' for o in old.objects);g=bpy.context.evaluated_depsgraph_get();n=ground_probes(scene,g,GROUND,-.02)
 c=bpy.data.collections.new(COL);scene.collection.children.link(c);c['原低房签名']='\n'.join(sorted(o.name+' '+sig(o) for o in old.objects));c['原地表签名']=sig(scene.objects[GROUND]);c['实证']='学校2026-01-23安全检查23173553aarc；独立校方038/b，同钢架、低红屋檐、连续硬地；原生z19 2026-01-11可辨东侧局部开放面。';c['限定']='仅东院保守内带；不建钢架、临时物料/围栏、不恢复任何排除建筑，不称院完整实测。';c['旧裸地采样']=n
 m=bpy.data.materials.new('钻探东院 · 灰色混凝土地面（非测绘）');m.use_nodes=True;m.diffuse_color=(.37,.39,.39,1);t=m.node_tree;bs=t.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.91;bs.inputs['Specular IOR Level'].default_value=.21
 geo=t.nodes.new('ShaderNodeNewGeometry');nt=t.nodes.new('ShaderNodeTexNoise');nt.inputs['Scale'].default_value=8;nt.inputs['Detail'].default_value=2;t.links.new(geo.outputs['Position'],nt.inputs['Vector']);cr=t.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.25;cr.color_ramp.elements[0].color=(.31,.33,.34,1);cr.color_ramp.elements[1].position=.75;cr.color_ramp.elements[1].color=(.43,.44,.43,1);t.links.new(nt.outputs['Fac'],cr.inputs[0]);t.links.new(cr.outputs['Color'],bs.inputs['Base Color']);micro=t.nodes.new('ShaderNodeTexNoise');micro.inputs['Scale'].default_value=110;micro.inputs['Detail'].default_value=2;t.links.new(geo.outputs['Position'],micro.inputs['Vector']);b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.0015;t.links.new(micro.outputs['Fac'],b.inputs['Height']);t.links.new(b.outputs['Normal'],bs.inputs['Normal'])
 r=[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)];vs=[(x,y,z)for z in (BOTTOM,TOP)for x,y in r];fs=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4)for i in range(4)];d=bpy.data.meshes.new(NAME);d.from_pydata(vs,[],fs);d.update();bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges)and bm.calc_volume(signed=True)>0;bm.to_mesh(d);bm.free();d.update();d.materials.append(m);o=bpy.data.objects.new(NAME,d);c.objects.link(o);bpy.context.view_layer.update();return c
def check_drilling_east_courtyard_2027(scene,layers=None):
 c=bpy.data.collections[COL];old=bpy.data.collections[OLD_COL];assert len(c.objects)==1 and c['原低房签名']=='\n'.join(sorted(o.name+' '+sig(o) for o in old.objects)) and c['原地表签名']==sig(scene.objects[GROUND]);o=c.objects[NAME];bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);v=bm.calc_volume(signed=True);bm.free();assert v>0
 g=bpy.context.evaluated_depsgraph_get();n=ground_probes(scene,g,NAME,TOP);outside=0;near=0
 for j in range(1,15):
  y=Y0+(Y1-Y0)*j/15
  for x in (X0-.10,X1+.16):
   h,z=ray(scene,g,x,y);assert h and h!=o;outside+=1
  h,z=ray(scene,g,X0+.04,y);assert h==o and abs(z-TOP)<.0003;near+=1
 for i in range(1,17):
  x=X0+(X1-X0)*i/17
  for y in (Y0-.16,Y1+.16):
   h,z=ray(scene,g,x,y);assert h and h!=o;outside+=1
 return {'editable_closed_meshes':1,'new_footprint_m2':round((X1-X0)*(Y1-Y0),3),'volume_m3':round(v,4),'original_bare_ground_probes':c['旧裸地采样'],'actual_surface_probes':n,'near_existing_wall_probes':near,'outside_controls':outside,'original_low_building_unchanged':True}
