"""Only the visibly stone-paved straight part of Teach4 north road; no geometry changes."""
import bpy,math,hashlib,struct,json
from mathutils import Vector
ROAD='residential · w627111140'
MAT='教4北支路 · 实见浅灰大石板（仅可辨直段）'
X0,X1=300.,340.
Y0,Y1=164.,172.
ANGLE=math.atan2(166.1479949951172-164.3560028076172,346.7309875488281-296.114013671875)
WIDTH=1.12;ROW=.58
SRC='校方012/6664906 l、013/6664905 r独立全景，可辨教4北侧大小铺面，不改变原5米名义路宽及标高；源影像同位2023/2025/2026航影不提供测绘边线。'
def sig(o):
 h=hashlib.sha256()
 for r in o.matrix_world:h.update(struct.pack('4d',*r))
 for v in o.data.vertices:h.update(struct.pack('3d',*v.co))
 for p in o.data.polygons:h.update(str((tuple(p.vertices),p.material_index)).encode())
 h.update(str((len(o.data.vertices),len(o.data.polygons),o.hide_render,o.hide_viewport)).encode());return h.hexdigest()
def material_sig(m):
 t=m.node_tree
 h=hashlib.sha256(str((tuple(m.diffuse_color),[(n.name,n.bl_idname)for n in t.nodes],[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name)for l in t.links])).encode());return h.hexdigest()
def road_borders(o,x):
 vs=[o.matrix_world@v.co for v in o.data.vertices];a=[]
 for i,p in enumerate(vs):
  q=vs[(i+1)%len(vs)]
  if min(p.x,q.x)<=x<max(p.x,q.x):
   a.append(p.y+(q.y-p.y)*(x-p.x)/(q.x-p.x))
 assert len(a)==2,(x,a)
 return min(a),max(a)
def checks(s):
 o=s.objects[ROAD];d=bpy.context.view_layer.depsgraph;count=0;outside=0;occlusions=[]
 for x in [296.5,298.5]+[300.25+i*.5 for i in range(80)]+[341.5,344.5,346.5]:
  a,b=road_borders(o,x);assert abs(b-a-5.00327)<.004,(x,a,b)
  for f in (.035,.24,.50,.76,.965):
   y=a+(b-a)*f
   hit=s.ray_cast(d,Vector((x,y,1.25)),Vector((0,0,-1)),distance=1.4)
   # Only original surface must be under the existing local objects. If there is an
   # actual above-road tree/curb (not invented), re-ray the unchanged road object.
   if not hit[0] or hit[4].name!=ROAD:
    h=o.ray_cast(o.matrix_world.inverted()@Vector((x,y,1.25)),Vector((0,0,-1)),distance=1.4)
    assert h[0] and abs((o.matrix_world@h[1]).z-.0528)<.0001,(x,y,hit[4].name if hit[0]else None)
    occlusions.append((round(x,4),round(y,4),hit[4].name if hit[0]else 'none'))
   else:assert abs(hit[1].z-.0528)<.0001
   inside=X0<x<X1 and Y0<y<Y1
   if inside:count+=1
   else:outside+=1
 assert count==400 and outside==25
 return count,outside,occlusions
def apply(scene=None):
 s=scene or bpy.context.scene;o=s.objects[ROAD];assert len(o.data.vertices)==66 and len(o.data.polygons)==64 and len(o.data.materials)==1
 old=o.data.materials[0];assert old.name=='旧干沥青' and o.data.users==1
 bpy.context.view_layer.update();inside,outside,occlusion=checks(s)
 m=old.copy();m.name=MAT;m['原路网格']=sig(o);m['原公用沥青图']=material_sig(old);m['原材质']=old.name;m['已有遮挡点']=json.dumps(occlusion,ensure_ascii=False);m['范围']=SRC;m['视觉估计石板尺寸']=[WIDTH,ROW];m['几何无变化']=True
 o.data.materials[0]=m;t=m.node_tree
 out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output);old_surface=out.inputs['Surface'].links[0].from_socket
 def node(kind,name):
  q=t.nodes.new(kind);q.name=name;q.label=name;return q
 def mathop(name,op,a,b):
  q=node('ShaderNodeMath',name);q.operation=op
  for j,v in enumerate((a,b)):
   if isinstance(v,(int,float)):q.inputs[j].default_value=v
   else:t.links.new(v,q.inputs[j])
  return q.outputs[0]
 def dot(name,a,b):
  q=node('ShaderNodeVectorMath',name);q.operation='DOT_PRODUCT';t.links.new(a,q.inputs[0]);q.inputs[1].default_value=b;return q.outputs['Value']
 g=node('ShaderNodeNewGeometry','真实世界位置');xyz=node('ShaderNodeSeparateXYZ','保留范围世界坐标');t.links.new(g.outputs['Position'],xyz.inputs[0]);x,y=xyz.outputs['X'],xyz.outputs['Y']
 xlo=mathop('已核西界','GREATER_THAN',x,X0);xhi=mathop('已核东界','LESS_THAN',x,X1);ylo=mathop('安全南界','GREATER_THAN',y,Y0);yhi=mathop('安全北界','LESS_THAN',y,Y1)
 mask=mathop('只换可证直段','MULTIPLY',mathop('东西段','MULTIPLY',xlo,xhi),mathop('南北段','MULTIPLY',ylo,yhi))
 c,si=math.cos(ANGLE),math.sin(ANGLE)
 u=dot('顺原路向',g.outputs['Position'],(c,si,0));v=dot('横原路向',g.outputs['Position'],(-si,c,0))
 comb=node('ShaderNodeCombineXYZ','顺路石板局部坐标');t.links.new(u,comb.inputs['X']);t.links.new(v,comb.inputs['Y'])
 brick=node('ShaderNodeTexBrick','真实浅灰大石板纹样');brick.offset=.5;brick.offset_frequency=2;brick.squash=1.;brick.squash_frequency=2
 brick.inputs['Scale'].default_value=1;brick.inputs['Brick Width'].default_value=WIDTH;brick.inputs['Row Height'].default_value=ROW;brick.inputs['Mortar Size'].default_value=.0035;brick.inputs['Mortar Smooth'].default_value=.0012
 brick.inputs['Color1'].default_value=(.42,.43,.41,1);brick.inputs['Color2'].default_value=(.53,.54,.51,1);brick.inputs['Mortar'].default_value=(.29,.30,.28,1);t.links.new(comb.outputs[0],brick.inputs['Vector'])
 noise=node('ShaderNodeTexNoise','花岗质视觉颗粒');noise.inputs['Scale'].default_value=95;noise.inputs['Detail'].default_value=2;t.links.new(comb.outputs[0],noise.inputs['Vector'])
 bump1=node('ShaderNodeBump','微石粒法线（无位移）');bump1.inputs['Distance'].default_value=.0012;bump1.inputs['Strength'].default_value=.20;t.links.new(noise.outputs['Fac'],bump1.inputs['Height'])
 bump2=node('ShaderNodeBump','石缝凹法线（无位移）');bump2.invert=True;bump2.inputs['Distance'].default_value=.002;bump2.inputs['Strength'].default_value=.28;t.links.new(brick.outputs['Fac'],bump2.inputs['Height']);t.links.new(bump1.outputs['Normal'],bump2.inputs['Normal'])
 stone=node('ShaderNodeBsdfPrincipled','浅灰石板表面');stone.inputs['Roughness'].default_value=.91;stone.inputs['Specular IOR Level'].default_value=.18;t.links.new(brick.outputs['Color'],stone.inputs['Base Color']);t.links.new(bump2.outputs['Normal'],stone.inputs['Normal'])
 mix=node('ShaderNodeMixShader','原沥青与实见浅石板');t.links.new(mask,mix.inputs[0]);t.links.new(old_surface,mix.inputs[1]);t.links.new(stone.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs['Surface'])
 # Keep old graph layout, new independent nodes visible in one block.
 for i,n in enumerate(t.nodes):
  if n.name in ('Principled BSDF','Material Output','Geometry','Noise Texture','Color Ramp','Noise Texture.001','Bump'):continue
  n.location=(-1250+(i%5)*260,-660-(i//5)*200)
 mix.location=(700,-100);stone.location=(350,-300);out.location=(1000,-100)
 bpy.context.view_layer.update();return check(s)
def check(scene=None):
 s=scene or bpy.context.scene;o=s.objects[ROAD];m=o.data.materials[0];assert m.name==MAT and m.users==1 and m['原路网格']==sig(o)
 assert material_sig(bpy.data.materials[m['原材质']])==m['原公用沥青图']
 assert all(abs((o.matrix_world@v.co).z-.0528)<.0001 for v in o.data.vertices)
 t=m.node_tree;mix=t.nodes['原沥青与实见浅石板'];assert mix.inputs[0].links[0].from_node.name=='只换可证直段';assert mix.inputs[1].links[0].from_node.name=='Principled BSDF';assert mix.inputs[2].links[0].from_node.name=='浅灰石板表面'
 for n,op,val in (('已核西界','GREATER_THAN',X0),('已核东界','LESS_THAN',X1),('安全南界','GREATER_THAN',Y0),('安全北界','LESS_THAN',Y1)):
  q=t.nodes[n];assert q.operation==op and q.inputs[1].default_value==val and q.inputs[0].is_linked
 b=t.nodes['真实浅灰大石板纹样'];assert abs(b.inputs['Brick Width'].default_value-WIDTH)<1e-5 and abs(b.inputs['Row Height'].default_value-ROW)<1e-5 and b.inputs['Vector'].is_linked
 out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output);assert not out.inputs['Displacement'].is_linked
 a,n,occ=checks(s);assert occ==[tuple(x)for x in json.loads(m['已有遮挡点'])]
 print('Teach4 north road material',a,'stone mask probes',n,'outside original material probes',len(occ),'existing occlusion re-rays; mesh 66/64 unchanged, original shared asphalt graph retained',flush=True)
 return a+n
