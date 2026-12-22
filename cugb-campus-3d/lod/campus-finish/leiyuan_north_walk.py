"""Recover the photographed north walk and adjacent fenced lawn of Leiyuan.
Coordinates are fit to existing sign/grass, sidewalk mesh and park-access surface,
not a surveyed plan. Only the visible north entry and western connector are built.
"""
import bpy, bmesh, math, random
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
GROUP="磊园 · 北入口步道和矮木栅"
WALK="磊园北入口 · 暖灰砖步道"
TURF="磊园北入口 · 西侧石景草岛"
PICKETS="磊园北入口 · 木栅尖头立条"
RAILS="磊园北入口 · 木栅双横档"
CURB="磊园北入口 · 窄浅石收边"
ROCK="磊园北入口 · 西侧灰白景石"
SOURCE="校方115/63820834 f,l；116/63820835 b,r；磊园牌、体育馆和主路相对关系"
HEDGE="分段绿篱（非逐株定位）"
MASK=(46,47,48,49,50,51,52,53,54)
# x/y positions of model-fitted centre line; width 2.70m, taper to real old access edge
LINE=((36.06,111.85),(36.15,108.0),(36.22,104.9),(35.92,102.8),
      (35.08,101.2),(33.7,100.1),(31.7,99.5),(28.0,99.3))
HALF=1.35

def edge_positions(scene):
    o=scene.objects["摇篮路体育馆段 · 体育馆侧沥青外步道"]
    rows={}
    for v in o.data.vertices:
        q=o.matrix_world@v.co
        if 34.2<q.x<37.8 and q.z>.09:
            rows[q.x]=min(rows.get(q.x,1e9),q.y)
    line=sorted(rows.items())
    def at(x):
        for (a,y),(b,z) in zip(line,line[1:]):
            if a<=x<=b:return y+(z-y)*(x-a)/(b-a)
        raise RuntimeError(x)
    return line,at

def service_edge(scene,y):
    o=scene.objects["service · w658100016"]
    pts=[o.matrix_world@v.co for v in o.data.vertices]
    # Long side is the edge from south straight segment to the north cap start.
    # Select the edge explicitly by endpoints nearest the target expected coordinates.
    a=min(pts,key=lambda p:(p.x-31.16)**2+(p.y-50.41)**2)
    b=min(pts,key=lambda p:(p.x-26.8)**2+(p.y-117.47)**2)
    return a.x+(b.x-a.x)*(y-a.y)/(b.y-a.y)
def grass_edge(y):
    return 37.426998+(38.703999-37.426998)*(112.751999-y)/(112.751999-37.131)

def strips(scene):
    points=[Vector(p) for p in LINE];left=[];right=[]
    for i,p in enumerate(points):
        a=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        n=Vector((-a.y,a.x))
        q=p+n*HALF
        if i<4:q.x=min(q.x,grass_edge(q.y)-.04)
        left.append(tuple(q));right.append(tuple(p-n*HALF))
    line,at=edge_positions(scene)
    for side in (left,right):
        x,y=side[0];side[0]=(x,at(x))
        x,y=side[-1];side[-1]=(service_edge(scene,y),y)
    # Include native sidewalk boundary intermediate vertices exactly.
    ends=[left[0],*[(x,y) for x,y in line if min(left[0][0],right[0][0])<x<max(left[0][0],right[0][0])],right[0]]
    ends.sort(key=lambda p:p[0])
    return left,right,ends

def mat(name,col):
    m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"];p.inputs["Base Color"].default_value=(*col,1);p.inputs["Roughness"].default_value=.86
    return m

def paving():
    m=mat("磊园 · 暖灰错缝石砖",(.58,.55,.47));n=m.node_tree.nodes;l=m.node_tree.links
    g=n.new("ShaderNodeNewGeometry"); b=n.new("ShaderNodeTexBrick");b.offset=.5;b.offset_frequency=2
    b.inputs["Color1"].default_value=(.52,.50,.44,1);b.inputs["Color2"].default_value=(.67,.64,.55,1)
    b.inputs["Mortar"].default_value=(.34,.32,.29,1);b.inputs["Scale"].default_value=1
    b.inputs["Brick Width"].default_value=.31;b.inputs["Row Height"].default_value=.16
    b.inputs["Mortar Size"].default_value=.003;b.inputs["Mortar Smooth"].default_value=.002
    l.new(g.outputs["Position"],b.inputs["Vector"]);p=n["Principled BSDF"];l.new(b.outputs["Color"],p.inputs["Base Color"])
    bu=n.new("ShaderNodeBump");bu.inputs["Strength"].default_value=.3;bu.inputs["Distance"].default_value=.003;bu.invert=True
    l.new(b.outputs["Fac"],bu.inputs["Height"]);l.new(bu.outputs["Normal"],p.inputs["Normal"])
    return m

def obj(col,name,vs,fs,material):
    d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update()
    assert not d.validate(verbose=False)
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
    o=bpy.data.objects.new(name,d);col.objects.link(o);d.materials.append(material);o["依据"]=SOURCE
    return o

def polygon_solid(col,name,poly,top,base,m):
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
    pts=[Vector((x,y,0)) for x,y in poly];vs=[(x,y,top(x,y)) for x,y in poly]+[(x,y,base) for x,y in poly];n=len(pts);fs=[]
    for ts in tessellate_polygon([pts]):
        ix=tuple(v if isinstance(v,int) else pts.index(v) for v in ts)
        fs.extend((ix,tuple(n+i for i in ix[::-1])))
    for i in range(n):
        j=(i+1)%n;fs.append((i,n+i,n+j,j))
    return obj(col,name,vs,fs,m)

def mask_hedge(scene):
    ob=scene.objects[HEDGE];mod=ob.modifiers["可编辑叶簇实例"];old=mod.node_group
    assert len(ob.data.vertices)==434
    assert all(38<=ob.data.vertices[i].co.x<=44.6 and 102<ob.data.vertices[i].co.y<112 for i in MASK)
    old.use_fake_user=True;g=old.copy();g.name="磊园北口 · 仅旧球篱局部退让";mod.node_group=g
    n=g.nodes;l=g.links;node=n.new("GeometryNodeDeleteGeometry");node.domain="POINT";idx=n.new("GeometryNodeInputIndex")
    sel=None
    for i in MASK:
        c=n.new("FunctionNodeCompare");c.data_type="INT";c.operation="EQUAL"
        a,b=[k for k in c.inputs if k.enabled and k.type=="INT" and k.name in ("A","B")]
        l.new(idx.outputs["Index"],a);b.default_value=i
        if sel:
            j=n.new("FunctionNodeBooleanMath");j.operation="OR";l.new(sel,j.inputs[0]);l.new(c.outputs[0],j.inputs[1]);sel=j.outputs[0]
        else:sel=c.outputs[0]
    l.new(n["Group Input"].outputs["Geometry"],node.inputs["Geometry"]);l.new(sel,node.inputs["Selection"])
    l.new(node.outputs["Geometry"],n["Instance on Points"].inputs["Points"])
    # This group also has selection/scale point attributes; deletion preserves them.
    ob["磊园北口原节点组"]=old.name;ob["磊园北口遮罩原点号"]=list(MASK)

class Pieces:
    def __init__(self):self.v=[];self.f=[]
    def add(self,verts,faces):
        k=len(self.v);self.v+=verts;self.f += [tuple(i+k for i in q) for q in faces]
    def bar(self,a,b,width,z0,z1):
        a,b=Vector(a),Vector(b);d=(b-a).normalized();v=Vector((-d.y,d.x))*width/2
        q=[a-v,b-v,b+v,a+v];vs=[(*p,z) for z in (z0,z1) for p in q]
        self.add(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def picket(self,p,d,z0,h):
        p=Vector(p);d=Vector(d);n=Vector((-d.y,d.x));s=[(-.032,z0),(.032,z0),(.032,z0+h-.034),(0,z0+h),(-.032,z0+h-.034)]
        self.add([(*(p+d*u+n*w),z) for w in (-.017,.017) for u,z in s],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)])

def fence_lines(scene):
    # north corners adjacent to the existing sign and the opposite west stone lawn.
    # Two bounded L returns; continued fencing beyond the visible segment is not inferred.
    return (((37.63,104.0),(37.63,111.54),(44.2,111.69)),
            ((29.5,111.40),(34.53,111.50),(34.68,104.0)))

def stone(col):
    m=mat("磊园 · 浅灰石英色风化石",(.46,.455,.39));n=m.node_tree.nodes;l=m.node_tree.links;p=n["Principled BSDF"]
    g=n.new("ShaderNodeTexNoise");g.inputs["Scale"].default_value=12;g.inputs["Detail"].default_value=5
    ramp=n.new("ShaderNodeValToRGB");ramp.color_ramp.elements[0].position=.24;ramp.color_ramp.elements[0].color=(.24,.24,.21,1);ramp.color_ramp.elements[1].position=.78;ramp.color_ramp.elements[1].color=(.75,.74,.64,1)
    l.new(g.outputs["Fac"],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs["Base Color"])
    bu=n.new("ShaderNodeBump");bu.inputs["Distance"].default_value=.08;bu.inputs["Strength"].default_value=.44;l.new(g.outputs["Fac"],bu.inputs["Height"]);l.new(bu.outputs["Normal"],p.inputs["Normal"])
    r=random.Random(575);vs=[];count=24
    for j,(z,rx,ry,dx,dy) in enumerate(((.01,.82,.55,0,0),(.20,.9,.63,-.02,.02),(.50,.73,.49,.04,.02),(.77,.51,.35,.12,.02),(.98,.22,.23,.20,.06))):
        for i in range(count):
            a=2*math.pi*i/count;f=.86+.25*r.random()+.04*math.sin(5*a+j)
            vs.append((32.1+dx+rx*f*math.cos(a),108.55+dy+ry*f*math.sin(a),.024+z+(0 if j==0 else r.uniform(-.055,.075))))
    fs=[tuple(reversed(range(count)))]
    for j in range(4):
        for i in range(count):
            k=(i+1)%count;a=j*count+i;b=j*count+k;c=(j+1)*count+k;d=(j+1)*count+i;fs.extend(((a,b,c),(a,c,d)))
    fs.append(tuple(4*count+i for i in range(count)))
    # Seat the bottom 14mm into the turf.
    vs=[(x,y,z-.024) for x,y,z in vs]
    return obj(col,ROCK,vs,fs,m)

def build(scene):
    assert GROUP not in scene.collection.children
    col=bpy.data.collections.new(GROUP);scene.collection.children.link(col)
    col["依据"]=SOURCE;col["精度"]="双视角比例及原模型约束估配，非测量；不扩大车行面。"
    l,r,ends=strips(scene)
    # Build one closed strip with native-width cross sections as top quads:
    # retain the exact edge at north and west. Only north seam uses 0.106 m top.
    poly=list(ends)+l[1:]+r[:0:-1]
    # endpoint order:
    # north edge sorted west->east, then follow east side south, west side back north.
    if l[0][0]<r[0][0]:poly=list(ends)+r[1:]+l[:0:-1]
    def top(x,y):
        return .05+.056*min(1,max(0,(y-109.4)/2.35))
    # Strip top uses cross sections with y-dependent slope; triangulation is deterministic.
    polygon_solid(col,WALK,poly,top,-.024,paving())
    west=[(29.5,103.25),(31.1,101.5),(33.2,102.0),(34.48,104.0),(34.58,111.56),(29.44,111.46)]
    polygon_solid(col,TURF,west,lambda x,y:.024,-.022,scene.objects["冬日广场 · 原边界草皮"].data.materials[0])
    curb=Pieces();rails=Pieces();picks=Pieces();n=0
    for line in fence_lines(scene):
        for a,b in zip(line,line[1:]):
            a,b=Vector(a),Vector(b);d=(b-a).normalized();dist=(b-a).length
            curb.bar(a,b,.115,-.022,.075)
            offset=Vector((-d.y,d.x))*.014
            for z in (.145,.247):rails.bar(a+offset,b+offset,.032,z,z+.035)
            count=max(1,round(dist/.155))
            for i in range(count):
                p=a+(i+.5)/count*(b-a);picks.picket(p,d,.073,.280+(i%4)*.004);n+=1
    obj(col,CURB,curb.v,curb.f,mat("磊园 · 窄浅石沿",(.43,.42,.39)))
    wood=mat("磊园 · 风化暖棕木",(.26,.15,.085));obj(col,PICKETS,picks.v,picks.f,wood);obj(col,RAILS,rails.v,rails.f,wood)
    col["立条数"]=n;stone(col);mask_hedge(scene);bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    col=scene.collection.children[GROUP]; assert set(o.name for o in col.objects)=={WALK,TURF,PICKETS,RAILS,CURB,ROCK}
    dg=bpy.context.evaluated_depsgraph_get();z=Vector((0,0,-1));l,r,ends=strips(scene)
    def ray(x,y,expected):
        h,p,no,i,o,m=scene.ray_cast(dg,Vector((x,y,2)),z,distance=3)
        assert h and o.name==expected,(x,y,p,o.name if h else None,expected)
        return p.z
    n=0
    for a,b,c,d in zip(l,l[1:],r,r[1:]):
        for q in (.20,.5,.8):
            vv=Vector(a).lerp(Vector(b),q);ww=Vector(c).lerp(Vector(d),q)
            for u in (.23,.50,.77):
                x,y=vv.lerp(ww,u); assert .045<=ray(x,y,WALK)<=.11;n+=1
    for x,y in ((30.1,105),(31.1,107),(32.9,105),(33.5,109.8)):
        assert abs(ray(x,y,TURF)-.024)<1e-4
    for x,y in ((39.6,105),(42,107),(44,109)):
        assert abs(ray(x,y,"冬日广场 · 原边界草皮")-.024)<1e-4
    # Ensure sidewalk only north of the seam, no new material spills over it.
    for (a,y),(b,w) in zip(ends,ends[1:]):
        x=(a+b)/2;yy=(y+w)/2
        assert ray(x,yy-.05,WALK)>.09
        assert ray(x,yy+.05,"摇篮路体育馆段 · 体育馆侧沥青外步道")>.09
    # West connector exactly meets the existing east edge of the access strip.
    a,b=l[-1],r[-1]
    for t in (.2,.4,.6,.8):
        p=Vector(a).lerp(Vector(b),t)
        assert .045<ray(p.x+.08,p.y,WALK)<.06
        assert abs(ray(p.x-.08,p.y,"service · w658100016")-.05)<.003
    for o in col.objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume()>0,o.name
        bm.free()
    assert col["立条数"]*10==len(col.objects[PICKETS].data.vertices)
    assert len(bpy.data.scenes)==22
    return {"meshes":len(col.objects),"path_probes":n,"seam_probes":2*(len(ends)-1)+8,"pickets":col["立条数"],"masked_hedge_points":len(MASK)}

if __name__=="__main__":
    import sys
    scene=bpy.context.scene
    args=sys.argv[sys.argv.index("--")+1:]
    if args[0]=="apply":
        print(build(scene),flush=True);bpy.ops.wm.save_as_mainfile(filepath=args[1],compress=True)
    else: print(check(scene),flush=True)
