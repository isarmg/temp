"""B038 Building 29 north central upper/exposed wall from Jan 2023 street image.
Only the visible central strip, with two brick panels, not entire building.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b038_south import Strip,material,ROOF,ESTIMATED_TOP
from refine_b038_east import TAG as EAST_TAG

KEY="w658096480"
COL="B038 · 高三楼 | 成府路北墙实证中段"
MARK="B038北墙街景中段"
MASK="B038北墙中段旧示意遮罩 · 可恢复"
NE=(33.689,321.976);NW=(-101.435,319.780)
# Local axis east->west. Only a central visual section from a directly named
# road point; exact panel widths/axes are photo-based approximation.
A,B=28.0,105.0
RECESSES=((43.,55.,5),(81.,95.,4))
Z0,Z1=2.25,27.77
ROWS=tuple(2.63+2.44*i for i in range(10))
def axes():
    a=Vector((*NE,0));b=Vector((*NW,0));t=(b-a).normalized()
    return a,t,Vector((t.y,-t.x,0)),(b-a).length
class NorthStrip(Strip):
    def __init__(self,col,root):
        super().__init__(col,root);self.a,self.t,self.n,self.w=axes()
    def create(self):
        obs=super().create()
        for o in obs:
            del o["B038南面精化"]
            o.name="B038北墙 · "+o.name.split(" · ",1)[1]
            o[MARK]=True
        return obs
def get_root(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B038" and o.get("地图ID")==KEY]
    row,=[r for r in layers["buildings"] if r["archive_code"]=="B038"]
    assert all(p in [tuple(q) for q in row["polygon"][0]] for p in (NE,NW))
    assert root[ROOF]==ESTIMATED_TOP and root["校方平面图建筑名"]=="家属区29号楼"
    return root
def plan(root):
    old,=[o for o in root.children if "示意门窗" in o.name]
    a,t,n,w=axes();chosen=set();count=0
    for p in old.data.polygons:
        v=[old.matrix_world@old.data.vertices[i].co-a for i in p.vertices]
        u=[q.dot(t) for q in v];d=[q.dot(n) for q in v]
        if min(u)>A and max(u)<B and min(d)>-.125 and max(d)<.125 and min(q.z for q in v)>Z0:
            chosen.update(p.vertices);count+=1
    assert chosen and count>0
    # No half-selected old face: never slice a shared triangle or quad.
    for p in old.data.polygons:
        inds=set(p.vertices)
        assert not inds&chosen or inds<=chosen,(p.index,old.name)
    east=next((g for g in old.vertex_groups if g.name.startswith(EAST_TAG)),None)
    assert east
    east_indices={v.index for v in old.data.vertices for gg in v.groups if gg.group==east.index and gg.weight>.8}
    assert not east_indices&chosen
    return old,chosen,count,east_indices

def apply_b038_north_street(scene,parent,layers):
    bpy.context.view_layer.update()
    root=get_root(scene,layers);old,chosen,count,_=plan(root)
    assert COL not in bpy.data.collections and not old.modifiers.get(MASK)
    col=bpy.data.collections.new(COL);parent.children.link(col)
    col["实景来源"]="百度地图成府路2023年01月 0900220012230103144627746AP 北面及两侧斜视（2026地图明确标注29号楼）"
    col["边界"]="77m可辨中央段；十条可见窗带、下部五排局部红砖窗凹区；位置、轴距、标高为视觉估配；不作楼层计数、不延伸未知首层及两端。"
    col["旧北示意面"]=count
    s=NorthStrip(col,root);m={}
    for k,n in {"brick":"暖赭橙砖","finish":"窗下浅灰白封板","frame":"银白窗梃","shadow":"窗洞及封阳台阴影"}.items():
        m[k]=bpy.data.materials.get("B038 · "+n);assert m[k],n
    # The north photo has a substantially lighter nearly continuous horizontal
    # spandrel than the south balconies, and red-brick panels behind the glass plane.
    m["white"]=material("B038北 · 灰白连续窗下板",(.71,.715,.697),.79)
    m["brick_n"]=material("B038北 · 深暖灰赭砖",(.34,.145,.112),.83)
    glasses=[bpy.data.materials.get("B038 · 阳台玻璃 "+str(i)) for i in range(5)]
    assert all(glasses)
    def slab(group,mat,u,v,z,Z,d,D):
        if min(v-u,Z-z,D-d)>.001:s.box(group,m[mat] if isinstance(mat,str) else mat,u,v,z,Z,d,D)
    def white_run(u,v,z,j):
        slab("灰白连续栏板","white",u,v,z,z+.97,.040,.215)
        slab("连续长窗暗衬","shadow",u,v,z+.97,z+2.19,.035,.175)
        n=max(1,round((v-u)/.88))
        for i in range(n):
            a=u+(v-u)*i/n;b=u+(v-u)*(i+1)/n
            slab("连续蓝灰玻璃",glasses[(j*7+i)%5],a+.034,b-.028,z+1.025,z+2.13,.16,.190)
            slab("浅灰密竖窗梃","frame",a,a+.038,z+.97,z+2.19,.186,.227)
        slab("浅灰长窗横框","frame",u,v,z+.97,z+1.02,.185,.235)
        slab("浅灰长窗横框","frame",u,v,z+2.13,z+2.19,.185,.235)
        # Fine pale transition between successive levels, not a balcony door.
        slab("灰白连续栏板","white",u,v,z+2.19,z+2.44,.045,.205)
    def brick_panel(u,v,z,j,nwin):
        slab("凹区红砖墙","brick_n",u,v,z,z+2.44,.005,.048)
        slab("凹区浅层带","finish",u,v,z+.075,z+.19,.049,.092)
        pitch=(v-u)/nwin
        for i in range(nwin):
            x=u+pitch*(i+.5);ww=min(1.48,pitch-.42)
            # Dark reveal and silver-white paired window frame, all recessed
            # relative to the adjacent projecting glazed belt.
            slab("凹区独立窗暗衬","shadow",x-ww/2-.055,x+ww/2+.055,z+.62,z+1.81,.047,.085)
            slab("凹区独立白框","frame",x-ww/2,x+ww/2,z+.67,z+1.76,.085,.111)
            for a,b in ((x-ww/2+.046,x-.024),(x+.024,x+ww/2-.046)):
                slab("凹区独立双扇玻璃",glasses[(i+j)%5],a,b,z+.715,z+1.715,.110,.129)
            slab("凹区浅窗台","finish",x-ww/2-.070,x+ww/2+.070,z+.62,z+.68,.086,.172)
        for x in (u+.015,v-.10):slab("凹区竖向浅色收边","finish",x,x+.085,z,z+2.44,.051,.16)
    # Preserve original opaque prism. A veneer at the documented wall edge
    # is the recessed brick/background plane, not a claim of interior cavities.
    slab("北墙实景背衬","brick_n",A,B,Z0,Z1,-.018,.012)
    for j,z in enumerate(ROWS):
        if j<5:
            l=A
            for a,b,nwin in RECESSES:
                white_run(l,a,z,j);brick_panel(a,b,z,j,nwin);l=b
            white_run(l,B,z,j)
        else:white_run(A,B,z,j)
    # Upper stone/brick strip at the visibly reddish crown; roof datum unaltered.
    slab("可见上缘暖砖收边","brick",A,B,ROWS[-1]+2.44,Z1,.016,.145)
    # Continuous overhead lip visibly spans each lower recess; does not extend
    # the original footprint or model a rain canopy at street level.
    for a,b,_ in RECESSES:
        z=ROWS[5]
        slab("红砖凹区上方窗带底沿","finish",a,b,z-.08,z+.08,.048,.245)
    parts=s.create()
    vg=old.vertex_groups.new(name=MASK);vg.add(sorted(chosen),1,"REPLACE")
    mod=old.modifiers.new(MASK,"MASK");mod.vertex_group=vg.name;mod.invert_vertex_group=True;mod.use_smooth=False
    bpy.context.view_layer.update()
    return {"meshes":len(parts),"north_wall_modeled_m":B-A,"visible_rows_estimated":len(ROWS),"lower_brick_panels":len(RECESSES),"masked_old_north_quads":count}

def check_b038_north_street(scene,layers):
    from collections import Counter
    root=get_root(scene,layers);old,chosen,count,east=plan(root)
    col=bpy.data.collections[COL];parts=set(col.objects)
    assert parts and all(o.parent==root and o.get(MARK) and o.type=="MESH" and not o.data.validate() for o in parts)
    vg=old.vertex_groups[MASK];md=old.modifiers[MASK]
    assert md.type=="MASK" and md.invert_vertex_group and not md.use_smooth and md.vertex_group==vg.name
    assert md.show_viewport and md.show_render
    actual={v.index for v in old.data.vertices for g in v.groups if g.group==vg.index and g.weight>.8}
    assert chosen==actual
    def faces(mesh,masked=frozenset()):
        out=Counter()
        for p in mesh.polygons:
            inds=set(p.vertices)
            if inds<=masked:continue
            assert not inds&masked
            out[tuple(sorted(tuple(round(x,5) for x in mesh.vertices[i].co) for i in p.vertices))]+=1
        return out
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    assert faces(old.evaluated_get(dg).data)==faces(old.data,chosen|east)
    verts=[];polys=[];names=[]
    for o in parts:
        i=len(verts);verts.extend(o.matrix_world@v.co for v in o.data.vertices)
        for p in o.data.polygons:polys.append(tuple(i+j for j in p.vertices));names.append(o.name)
    tree=BVHTree.FromPolygons(verts,polys)
    a,t,n,w=axes();up=Vector((0,0,1))
    def hit(x,z,label):
        q,nn,i,d=tree.ray_cast(a+x*t+z*up+.5*n,-n,.54)
        assert q is not None and label in names[i],(x,z,label,names[i] if q is not None else None)
        return (q-a).dot(n)
    probes=0
    for z in ROWS:
        for x in (35.5,66.7,100.0):
            assert .18<hit(x,z+1.48,"连续蓝灰玻璃")<.20
            assert .19<hit(x,z+.46,"灰白连续栏板")<.23
            probes+=2
    for j,z in enumerate(ROWS[:5]):
        for l,r,nwin in RECESSES:
            x=l+(r-l)*.5/nwin
            assert .12<hit(x-.18,z+1.05,"凹区独立双扇玻璃")<.14
            assert .04<hit(x+(r-l)*.44/nwin,z+.38,"凹区红砖墙")<.06
            probes+=2
    for z in ROWS[5:]:
        for l,r,_ in RECESSES:
            assert .18<hit((l+r)/2+.19,z+1.48,"连续蓝灰玻璃")<.20
            probes+=1
    assert probes==90
    return {"meshes":len(parts),"north_wall_modeled_m":B-A,"north_surface_probes":probes,"masked_old_north_quads":count,"preserved_east_mask_vertices":len(east),"roof_m":root[ROOF]}
