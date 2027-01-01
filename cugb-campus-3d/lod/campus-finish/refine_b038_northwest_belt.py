"""B038 north-westward continuous glazed belt, observed from three Jan 2023 stations."""
import bpy,bmesh
from mathutils import Vector
from refine_b038_south import Strip
from refine_b038_north_street import axes,get_root,ROWS,B as START,Z1
from refine_b038_west_corner import NORTH_LEN,_tree
COL="B038 · 高三楼 | 北墙西段连续窗带"
MARK="B038北西灰白带实景"
END=axes()[3]-NORTH_LEN
N=26
ZMIN=3.1
OVERLAY=.068
class Belt(Strip):
    def __init__(self,c,root):
        super().__init__(c,root);self.a,self.t,self.n,self.w=axes()
    def create(self):
        parts=super().create()
        for o in parts:
            del o["B038南面精化"]
            o.name="B038北西窗带 · "+o.name.split(" · ",1)[1];o[MARK]=True
        return parts

def legacy(root):
    old,=[o for o in root.children if "示意门窗" in o.name]
    assert len(old.data.polygons)==172 and len(old.modifiers)==2
    a,t,n,w=axes();chosen=[]
    for f in old.data.polygons:
        vs=[old.matrix_world@old.data.vertices[i].co-a for i in f.vertices]
        u=[q.dot(t) for q in vs];d=[q.dot(n) for q in vs]
        if min(d)>-.13 and max(d)<.15 and max(u)>START and min(u)<END and min(q.z for q in vs)>ZMIN:
            assert min(u)>START and max(u)<END and max(d)<OVERLAY
            chosen.append(f.index)
    assert len(chosen)==18,len(chosen)
    return old,chosen

def apply_b038_northwest_belt(scene,parent,layers):
    bpy.context.view_layer.update();root=get_root(scene,layers);legacy(root)
    assert COL not in bpy.data.collections
    c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
    c["实景来源"]="百度成府路2023-01-03 12、13、14三个独立街景机位；白带两端、连续浅灰封板、细银灰窗梃。"
    c["范围"]="23.24184m灰白带，接续既有北墙中段和西北红端，26名义分格及十排实景窗带；低位3.1m以下和未知上部不补。"
    c["尺寸性质"]="沿现有北墙平面与原十排标高，视觉估配，不逐户实测。"
    mat={k:bpy.data.materials[name] for k,name in {"white":"B038北 · 灰白连续窗下板","shadow":"B038 · 窗洞及封阳台阴影","frame":"B038 · 银白窗梃","brick":"B038 · 暖赭橙砖"}.items()}
    glasses=[bpy.data.materials["B038 · 阳台玻璃 "+str(i)] for i in range(5)]
    s=Belt(c,root)
    def slab(group,material,u,v,z,Z,d,D):
        z=max(z,ZMIN)
        if min(v-u,Z-z,D-d)>.001:s.box(group,mat[material] if isinstance(material,str) else material,u,v,z,Z,d,D)
    slab("旧模板独立不透明背板","white",START,END,ZMIN,Z1,-.018,OVERLAY)
    for j,z in enumerate(ROWS):
        slab("灰白连续栏板","white",START,END,z,z+.97,.040,.215)
        slab("连续长窗暗衬","shadow",START,END,z+.97,z+2.19,.035,.175)
        for i in range(N):
            a=START+(END-START)*i/N;b=START+(END-START)*(i+1)/N
            slab("连续蓝灰玻璃",glasses[(j*7+i)%5],a+.034,b-.028,z+1.025,z+2.13,.16,.190)
            slab("浅灰密竖窗梃","frame",a,a+.038,z+.97,z+2.19,.186,.227)
        # Close the western transition visibly, but stop at its documented axis.
        slab("浅灰密竖窗梃","frame",END-.038,END,z+.97,z+2.19,.186,.227)
        slab("浅灰长窗横框","frame",START,END,z+.97,z+1.02,.185,.235)
        slab("浅灰长窗横框","frame",START,END,z+2.13,z+2.19,.185,.235)
        slab("灰白连续栏板","white",START,END,z+2.19,z+2.44,.045,.205)
    slab("可见上缘暖砖收边","brick",START,END,ROWS[-1]+2.44,Z1,.016,.145)
    parts=s.create();bpy.context.view_layer.update()
    return dict(meshes=len(parts),length_m=END-START,nominal_glass_panes=N*len(ROWS),old_template_faces_covered=18)

def check_b038_northwest_belt(scene,layers):
    root=get_root(scene,layers);old,chosen=legacy(root)
    parts=list(bpy.data.collections[COL].objects)
    assert len(parts)==7 and all(o.parent==root and o.get(MARK) and o.type=="MESH" for o in parts)
    bpy.context.view_layer.update()
    a,t,n,w=axes();up=Vector((0,0,1));dg=bpy.context.evaluated_depsgraph_get()
    for o in parts:
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>0
        bm.free()
        for v in o.data.vertices:
            p=o.matrix_world@v.co-a
            assert START-.001<p.dot(t)<END+.001 and ZMIN-.001<p.z<Z1+.001
    tree,names=_tree(parts)
    hits=0; scene_hits=0
    def probe(u,z,tag,depth,scene_sample=False):
        nonlocal hits,scene_hits
        origin=a+t*u+up*z+.5*n
        q,_,i,_=tree.ray_cast(origin,-n,.55)
        assert q and tag in names[i] and abs((q-a).dot(n)-depth)<.002,(u,z,names[i] if q else None)
        if scene_sample:
            ok,p,_,_,ob,_=scene.ray_cast(dg,origin,-n,distance=.55)
            assert ok and ob.get(MARK) and abs((p-a).dot(n)-depth)<.002,(u,z,ob.name if ob else None)
            scene_hits+=1
        hits+=1
    for z in ROWS:
        for i in range(N):
            l=START+(END-START)*i/N;r=START+(END-START)*(i+1)/N;x=(l+r)/2
            probe(x,z+1.48,"连续蓝灰玻璃",.190,i in (0,8,17,25))
            probe(l+.018,z+1.55,"浅灰密竖窗梃",.227,i in (3,13,22))
            probe(x,z+.69,"灰白连续栏板",.215,i in (2,13,23))
            probe(x,z+2.16,"浅灰长窗横框",.235,i in (6,19))
        probe(END-.018,z+1.55,"浅灰密竖窗梃",.227)
    cover=0
    for idx in chosen:
        f=old.data.polygons[idx]
        for v in [old.matrix_world@f.center]+[old.matrix_world@old.data.vertices[k].co for k in f.vertices]:
            q,_,i,_=tree.ray_cast(v+.35*n,-n,.37)
            assert q and (q-v).dot(n)>.006
            cover+=1
    negatives=0
    for u,zs in ((START-.15,(4,8,16,25)),(END+.15,(4,8,16,25)),(110,(1,2,3)),(120,(1,2,3))):
        for z in zs:
            q,_,_,_=tree.ray_cast(a+u*t+z*up+.5*n,-n,.55)
            assert q is None
            negatives+=1
    assert scene_hits==120 and hits==1050
    return dict(meshes=len(parts),length_m=END-START,pane_count=N*len(ROWS),surface_probes=hits,scene_surface_probes=scene_hits,legacy_cover_probes=cover,negative_scope_probes=negatives)
