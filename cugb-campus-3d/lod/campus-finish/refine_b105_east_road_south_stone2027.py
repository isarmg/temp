"""B105 east principal route south section: reversible node-only grey slab continuation.
Photographic registration is nominal, never changes road geometry or adjacent grass.
Requires exact original teach14 east apron module, preserving its historical verification.
"""
import bpy,json,hashlib
from mathutils import Vector
import refine_teach14_east_apron2027 as legacy
P=legacy.P+'南段续石 · '
Y0,Y1=210.,236.7
ROAD=legacy.R
SOURCE='校方002/f,l和独立003/f,b实见教14东入口南段灰大石面。仅原w437731463已存在车行/通行面y210–236.7，同材质无几何增删，保留旧草缘、门、相邻路和旧北区。尺度非测绘。'

def node_data(t):
    # Fingerprint every historical node and link, including initial 001 material branch.
    out=next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL' and q.is_active_output)
    prior=t.nodes[legacy.P+'原沥青保留外层']
    ns=[]
    for n in sorted(t.nodes,key=lambda q:q.name):
        if n.name.startswith(P):continue
        attrs=[(k,legacy.val(getattr(n,k))) for k in ('operation','data_type','blend_type','noise_dimensions','noise_type','voronoi_dimensions','feature','distance','offset','offset_frequency','squash','squash_frequency','is_active_output','normalize','distribution','subsurface_method','invert') if hasattr(n,k)]
        ins=[(i.identifier,legacy.val(i.default_value)) for i in n.inputs if hasattr(i,'default_value')]
        ramp=None
        if hasattr(n,'color_ramp'):
            r=n.color_ramp;ramp=(r.interpolation,r.color_mode,r.hue_interpolation,[(float(e.position),tuple(e.color)) for e in r.elements])
        ns.append((n.name,n.bl_idname,attrs,ins,ramp))
    ll=[(l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier) for l in t.links if not(l.from_node.name.startswith(P) or l.to_node.name.startswith(P))]
    historical=(prior.name,prior.outputs[0].identifier,out.name,out.inputs['Surface'].identifier)
    if historical not in ll:ll.append(historical)
    return hashlib.sha256(json.dumps([ns,sorted(ll)],sort_keys=True).encode()).hexdigest()

def context(s):
    r=s.objects[ROAD]; assert r.data.materials[0].name==legacy.MAT
    m=r.data.materials[0]; assert m.users==1 and r.data.users==1
    t=m.node_tree; old=t.nodes[legacy.P+'原沥青保留外层']
    out=next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL' and q.is_active_output)
    sep=t.nodes[legacy.P+'世界Y']
    return r,m,t,old,out,sep

def historical(s):
    # Run untouched historic original full check using its exact historical output;
    # restore current graph even if any old assertion fails.
    r,m,t,old,out,sep=context(s)
    n=t.nodes.get(P+'当前完整混合')
    if n is None:return legacy.check(s)
    assert out.inputs['Surface'].links[0].from_node==n
    t.links.new(old.outputs[0],out.inputs['Surface'])
    try:return legacy.check(s)
    finally:
        t.links.new(n.outputs[0],out.inputs['Surface'])
        assert out.inputs['Surface'].links[0].from_node==n

def addn(t,k,label):
    n=t.nodes.new(k);n.name=P+label;n.label=P+label;return n

def samples(s):
    edges=legacy.context(s)
    for j in range(140):
        y=Y0+(Y1-Y0)*(j+.5)/140;a,b=edges(y)
        for k in range(10):yield a+(b-a)*(k+.5)/10,y
def roadpoint(bv,x,y):
    p=bv.ray_cast(Vector((x,y,.4)),Vector((0,0,-1)),.5)[0]
    assert p and abs(p.z-legacy.Z)<.0001,(x,y,p)
    return p

def apply(s,layers=None):
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    r,m,t,old,out,sep=context(s)
    assert not t.nodes.get(P+'当前完整混合') and out.inputs['Surface'].links[0].from_node==old
    before=legacy.check(s); before_hash=node_data(t)
    bv=legacy.bv(r);histmask=legacy.exact_mask(t,old)
    n=visible=0; hits=[];dg=bpy.context.evaluated_depsgraph_get()
    for x,y in samples(s):
        p=roadpoint(bv,x,y);assert legacy.maskvalue(histmask,p)==0
        h=legacy.cast(s,dg,x,y)
        assert h and (h[0]==ROAD or h[1]>=legacy.Z-.0001),(x,y,h)
        hits.append((h[0],round(h[1],6)));visible+=int(h[0]==ROAD);n+=1
    # Confirm actual exposed road, not a hidden mesh; retain all preexisting first hits.
    assert visible>=.95*n,(visible,n)
    m[P+'原实际首击']=json.dumps(hits,ensure_ascii=False);m[P+'原道路可见探针']=visible
    m[P+'历史完整节点SHA']=before_hash
    m[P+'原道路网格']=json.dumps(legacy.sig(r,False))
    m[P+'旧原探针']=n;m[P+'证据']=SOURCE
    a=addn(t,'ShaderNodeMath','南界');a.operation='GREATER_THAN';a.inputs[1].default_value=Y0;t.links.new(sep.outputs['Y'],a.inputs[0])
    b=addn(t,'ShaderNodeMath','北界');b.operation='LESS_THAN';b.inputs[1].default_value=Y1;t.links.new(sep.outputs['Y'],b.inputs[0])
    mask=addn(t,'ShaderNodeMath','南段限域');mask.operation='MULTIPLY';t.links.new(a.outputs[0],mask.inputs[0]);t.links.new(b.outputs[0],mask.inputs[1])
    mix=addn(t,'ShaderNodeMixShader','当前完整混合')
    t.links.new(mask.outputs[0],mix.inputs[0]);t.links.new(old.outputs[0],mix.inputs[1]);t.links.new(old.inputs[2].links[0].from_socket,mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs['Surface'])
    assert historical(s)==before
    return check(s,layers)

def check(s,layers=None):
    r,m,t,old,out,sep=context(s)
    assert m.get(P+'证据')==SOURCE and json.loads(m[P+'原道路网格'])==legacy.sig(r,False)
    assert node_data(t)==m[P+'历史完整节点SHA']
    a,b,mask,mix=[t.nodes[P+n]for n in ('南界','北界','南段限域','当前完整混合')]
    assert {n.name for n in t.nodes if n.name.startswith(P)}=={a.name,b.name,mask.name,mix.name}
    assert out.inputs['Surface'].links[0].from_node==mix
    assert mix.inputs[1].links[0].from_socket==old.outputs[0] and mix.inputs[2].links[0].from_socket==old.inputs[2].links[0].from_socket
    assert mix.inputs[0].links[0].from_node==mask and mask.operation=='MULTIPLY'
    for k,n,oper,y in ((0,a,'GREATER_THAN',Y0),(1,b,'LESS_THAN',Y1)):
        assert mask.inputs[k].links[0].from_node==n and n.operation==oper
        assert n.inputs[0].links[0].from_socket==sep.outputs['Y']
        assert not n.inputs[1].is_linked and abs(n.inputs[1].default_value-y)<.00002
    oldmask=legacy.exact_mask(t,old)
    newmask=mix.inputs[0].links[0].from_socket
    edges=legacy.context(s);bv=legacy.bv(r);n=visible=0;area=0.;hits=[];dg=bpy.context.evaluated_depsgraph_get()
    for x,y in samples(s):
        p=roadpoint(bv,x,y)
        assert legacy.maskvalue(oldmask,p)==0 and legacy.maskvalue(newmask,p)==1
        h=legacy.cast(s,dg,x,y);assert h;hits.append([h[0],round(h[1],6)]);visible+=int(h[0]==ROAD);n+=1
    assert n==int(m[P+'旧原探针']) and visible==int(m[P+'原道路可见探针']) and hits==json.loads(m[P+'原实际首击'])
    for j in range(140):
        y=Y0+(Y1-Y0)*(j+.5)/140;a,b=edges(y);area+=(b-a)*(Y1-Y0)/140
    controls=0
    for y,expected_old,expected_new in ((165.,0,0),(180.,0,0),(194.,0,0),(209.95,0,0),(210.05,0,1),(225.,0,1),(236.65,0,1),(236.75,0,0),(237.0,0,0),(237.35,1,0),(245.,1,0),(254.75,1,0),(254.85,0,0),(262.,0,0)):
        l,h=edges(y)
        for x in(l+.055,(l+h)/2,h-.055):
            p=roadpoint(bv,x,y);assert legacy.maskvalue(oldmask,p)==expected_old and legacy.maskvalue(newmask,p)==expected_new,(x,y)
            controls+=1
    return {'material_only':True,'road_geometry_unchanged':True,'historic_graph_preserved':True,'nominal_length_m':Y1-Y0,'nominal_material_area_m2':round(area,4),'actual_road_mesh_probes':n,'old_visible_road_probes':visible,'old_new_branch_controls':controls}
