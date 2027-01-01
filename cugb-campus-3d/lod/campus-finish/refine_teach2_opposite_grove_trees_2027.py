"""Two individually visible conifer-form trees on the photographed grove patch.
Approximate registration from the repeated teaching facade/young-tree anchors, not a botanical survey.
"""
import bpy,bmesh,math,random
from mathutils import Vector
from refine_teach2_opposite_grove_2027 import COL as GROUND_COL, MARK as GROUND_MARK, GRASS_Z
COL="教2对侧松林 · 两株实见常绿树"
MARK="教2对侧松林两株实见"
# 015/l, identifiable foreground left and middle-right trunks; model meters.
PLAN=((425.4,169.0,12.4,.205,3.45,20270101),(420.7,171.1,12.8,.217,3.65,20270102))
SOURCE="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
UP=Vector((0,0,1))
def mat(name,color,rough=.92):
    m=bpy.data.materials.new(COL+' · '+name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough
    return m
class Geometry:
    def __init__(self):self.v=[];self.f=[];self.mi=[]
    def add(self,v,f,mi):
        k=len(self.v);self.v.extend([tuple(p) for p in v]);self.f.extend(tuple(i+k for i in face) for face in f);self.mi.extend(mi if isinstance(mi,list) else [mi]*len(f))
    def tube(self,points,radii,n,matidx):
        points=list(map(Vector,points));v=[]
        for i,(p,r) in enumerate(zip(points,radii)):
            direction=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
            a=direction.cross(UP)
            if a.length<.0001:a=direction.cross(Vector((1,0,0)))
            a.normalize();b=direction.cross(a).normalized()
            v.extend(p+r*(a*math.cos(math.tau*j/n)+b*math.sin(math.tau*j/n)) for j in range(n))
        f=[tuple(range(n-1,-1,-1))];mi=[matidx[0] if isinstance(matidx,list) else matidx]
        for k in range(len(points)-1):
            for j in range(n):
                h=(j+1)%n;f.append((k*n+j,k*n+h,(k+1)*n+h,(k+1)*n+j));mi.append(matidx[k] if isinstance(matidx,list) else matidx)
        f.append(tuple(range((len(points)-1)*n,len(points)*n)));mi.append(matidx[-1] if isinstance(matidx,list) else matidx)
        self.add(v,f,mi)
    def foliage(self,center,r,angle,rng,mid):
        # Closed 8-sided, 3 intermediate-ring, low-complexity clump.
        center=Vector(center);rx,ry,rz=r;co,si=math.cos(angle),math.sin(angle)
        v=[center+Vector((0,0,-rz))]
        n=8
        for phi in (-math.pi/4,0,math.pi/4):
            for j in range(n):
                a=math.tau*j/n;rr=rng.uniform(.86,1.13)
                x=rx*math.cos(phi)*math.cos(a)*rr;y=ry*math.cos(phi)*math.sin(a)*rr
                v.append(center+Vector((x*co-y*si,x*si+y*co,rz*math.sin(phi)*rr)))
        v.append(center+Vector((0,0,rz)));f=[]
        for j in range(n):
            h=(j+1)%n;f.append((0,1+h,1+j))
            for k in range(2):f.append((1+k*n+j,1+k*n+h,1+(k+1)*n+h,1+(k+1)*n+j))
            f.append((1+2*n+j,1+2*n+h,len(v)-1))
        self.add(v,f,mid)
    def create(self,c,root,name,mats):
        d=bpy.data.meshes.new(name);d.from_pydata(self.v,[],self.f);d.update()
        for m in mats:d.materials.append(m)
        for p,i in zip(d.polygons,self.mi):p.material_index=i
        bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(d);bm.free()
        o=bpy.data.objects.new(name,d);c.objects.link(o);o.parent=root;o[MARK]=True
        return o
def hit(s,g,x,y,z=.65):
    h,p,n,i,o,m=s.ray_cast(g,Vector((x,y,z)),Vector((0,0,-1)),distance=1.)
    assert h,(x,y);return o,p.z
def tree(c,k,spec,wood,leaves):
    x,y,h,r,w,seed=spec;rng=random.Random(seed)
    root=bpy.data.objects.new(f"教2对侧松林 · 松类形体 {k}",None);c.objects.link(root);root.location=(x,y,GRASS_Z);root.empty_display_size=.2;root[MARK]=True
    root["估配说明"]="015/l两明显近景根；根据015/f已有幼樱/门廊/立面方向估配，非测绘、树种未鉴定。"
    trunk=Geometry();canopy=Geometry()
    lean=(rng.uniform(-.19,.19),rng.uniform(-.17,.17))
    def axis(z):return Vector((lean[0]*(z/h)**2,lean[1]*(z/h)**2,z))
    # Whitewashed lower trunk plus distinct yellow band on both visible trees.
    zs=(-.022,.06,1.15,1.40,2.4,4.2,6.6,8.9,10.8,h)
    radii=[r*(1-max(z,0)/h)**.77+.012 for z in zs];radii[-1]=.022
    trunk.tube([axis(z) for z in zs],radii,11,[1,1,2,0,0,0,0,0,0])
    for j in range(8):
        z=3.3+(h-4.0)*j/7
        length=w*(.96-.72*(j/7)**1.1)
        count=6 if j<5 else 4
        phase=rng.uniform(0,math.tau)
        for i in range(count):
            a=phase+math.tau*i/count+rng.uniform(-.21,.21)
            d=Vector((math.cos(a),math.sin(a),0))
            L=length*rng.uniform(.76,1.17)
            b=axis(z+rng.uniform(-.19,.19));p=b+d*(L*.42)+UP*rng.uniform(-.10,.17)
            m=b+d*(L*.76)+UP*rng.uniform(-.36,.04);e=b+d*L+UP*rng.uniform(-.25,.21)
            trunk.tube((b,p,m,e),(r*.36,r*.18,.045,.015),6,0)
            # Uneven small secondary boughs and flattened foliage pads.
            for q in range(4):
                t=.37+.19*q
                base=p.lerp(e,(t-.37)/.63)
                for side in (-1,1):
                    phi=a+side*rng.uniform(.35,.74);dd=Vector((math.cos(phi),math.sin(phi),0))
                    off=L*rng.uniform(.19,.33)*(1-.30*q/3)
                    tip=base+dd*off+UP*rng.uniform(-.10,.15)
                    trunk.tube((base,base.lerp(tip,.6),tip),(.032,.019,.008),5,0)
                    rr=max(.18,L*.14)
                    canopy.foliage(tip,(rr*rng.uniform(1.,1.4),rr*rng.uniform(.8,1.08),rr*rng.uniform(.42,.67)),phi,rng,rng.randrange(len(leaves)))
            canopy.foliage(e,(max(.17,L*.15),max(.16,L*.13),max(.13,L*.09)),a,rng,rng.randrange(len(leaves)))
    # Small terminal leaders, not an artificial perfectly conical crown.
    for j in range(5):
        a=rng.uniform(0,math.tau);z=h-.6+j*.13;d=Vector((math.cos(a),math.sin(a),0))
        canopy.foliage(axis(z)+d*.18,(.35,.25,.35),a,rng,rng.randrange(len(leaves)))
    trunk.create(c,root,f"教2对侧松林 · {k} 木质主干及分枝",wood)
    canopy.create(c,root,f"教2对侧松林 · {k} 平展针叶形冠层",leaves)
def build(scene,layers):
    assert bpy.data.collections.get(GROUND_COL) and not bpy.data.collections.get(COL)
    g=bpy.context.evaluated_depsgraph_get();controls=0
    for x,y,h,r,w,seed in PLAN:
        for dx,dy in ((0,0),(.35,0),(-.35,0),(0,.35),(0,-.35)):
            o,z=hit(scene,g,x+dx,y+dy)
            assert o.get(GROUND_MARK) and o.name.endswith("草地") and abs(z-GRASS_Z)<.002,(x+dx,y+dy,o.name,z)
            controls+=1
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    c["依据"]=SOURCE+"63820734/imgs/mobile_l.jpg ; "+SOURCE+"63820734/imgs/mobile_f.jpg ; "+SOURCE+"63820733/imgs/mobile_l.jpg"
    c["范围"]="仅015/l前景两独立常绿树干，估配位置与冠部可见;非树种测绘，不补其他遮挡树与石块。"
    c["原草地探针"]=controls
    wood=[mat("棕灰粗干",(.14,.107,.072)),mat("下干旧灰白涂层",(.51,.50,.43)),mat("实见暗黄缘带",(.52,.39,.085))]
    leaves=[mat("平展绿叶"+str(i),v) for i,v in enumerate(((.045,.085,.035),(.064,.12,.042),(.09,.15,.053),(.13,.19,.07)))]
    for k,spec in enumerate(PLAN,1):tree(c,k,spec,wood,leaves)
    bpy.context.view_layer.update();return c
apply_teach2_opposite_grove_trees_2027=build
def check(scene,layers):
    c=bpy.data.collections.get(COL);assert c and len(c.objects)==6
    roots=[o for o in c.objects if o.type=='EMPTY'];assert len(roots)==2
    n=0;vol=0;vcount=0;g=bpy.context.evaluated_depsgraph_get()
    for k,(x,y,h,r,w,seed) in enumerate(PLAN,1):
        root=next(o for o in roots if o.name.endswith(str(k)))
        assert (root.location-Vector((x,y,GRASS_Z))).length<1e-4
        assert len(root.children)==2
        wood=next(o for o in root.children if '木质' in o.name)
        leaf=next(o for o in root.children if '针叶' in o.name)
        assert min(v.co.z for v in wood.data.vertices)<-.01 and max(v.co.z for v in wood.data.vertices)>h-.05
        assert len(wood.data.materials)==3 and {p.material_index for p in wood.data.polygons}=={0,1,2}
        assert max(v.co.z for v in leaf.data.vertices)>h-.6
        for o in (wood,leaf):
            bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);vol+=bm.calc_volume();bm.free();vcount+=len(o.data.vertices)
        h0,p,n0,i,o,m=scene.ray_cast(g,Vector((x+.6,y,GRASS_Z+.30)),Vector((-1,0,0)),distance=.8)
        assert h0 and o==wood and x+.12<p.x<x+.3,(x,y,o.name if o else None,p)
        for dx,dy in ((.35,0),(-.35,0),(0,.35),(0,-.35)):
            o,z=hit(scene,g,x+dx,y+dy,.4);assert o.get(GROUND_MARK) and abs(z-GRASS_Z)<.002
            n+=1
    return {'visible_trees':2,'editable_meshes':4,'vertices':vcount,'closed_geometry_volume_m3':round(vol,3),'clear_grass_probes':n,'original_grass_probes':c['原草地探针']}
check_teach2_opposite_grove_trees_2027=check
