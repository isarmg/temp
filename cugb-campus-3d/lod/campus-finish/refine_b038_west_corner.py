"""B038 photograph-visible NW corner of 29#; retain raw and evaluated old windows.
Independent surfaces only over visually identified warm-brick wall sections,
not the remaining unknown western end and not the unobserved lower level.
"""
import math
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refine_b038_south import Strip,material,ROOF,ESTIMATED_TOP
from refine_b038_north_street import get_root as get_north_root, axes as north_axes

COL="B038 · 高三楼 | 西北端局部实景"
MARK="B038西北端实景"
KEY="w658096480"
NW=(-101.435,319.780);SW=(-101.092,304.959);NE=(33.689,321.976)
WEST_LEN=8.10
NORTH_LEN=6.90
ZMIN=3.10; ZMAX=27.78
# Actual estimate from independent 17-115, not a declaration of total floors.
CENTERS=(4.25,6.39,8.44,10.59,12.71,14.94,17.14,19.32,21.33,23.43,25.59)
WEST_WINDOWS=((2.52,.64,1),(5.12,.94,2))
NORTH_WINDOWS=((1.85,1.52,2),(4.75,1.14,2)) # measured from NW along north red strip
OVERLAY=.068 # projected farther outward than raw .042 m old flat quads
def west_axes():
    a=Vector((*NW,0));b=Vector((*SW,0));t=(b-a).normalized()
    return a,t,Vector((t.y,-t.x,0)),(b-a).length
class Face(Strip):
    def __init__(self,col,root,kind):
        super().__init__(col,root);self.kind=kind
        self.a,self.t,self.n,self.w=west_axes() if kind=="西墙" else north_axes()
    def put(self,label,m,*args):
        return self.box(self.kind+" · "+label,m,*args)
    def create(self):
        obs=super().create()
        for o in obs:
            del o["B038南面精化"]
            o.name="B038西北端 · "+o.name.split(" · ",1)[1]
            o[MARK]=True
        return obs
def _legacy_faces(root):
    old,=[o for o in root.children if "示意门窗" in o.name]
    ans={}
    for tag,axis,lo,hi in (("west",west_axes,0,WEST_LEN),("north",north_axes,north_axes()[3]-NORTH_LEN,north_axes()[3])):
        a,t,n,w=axis();inside=[];outside=[]
        for f in old.data.polygons:
            v=[old.matrix_world@old.data.vertices[i].co-a for i in f.vertices]
            u=[q.dot(t) for q in v];d=[q.dot(n) for q in v];z=[q.z for q in v]
            if min(d)>-.13 and max(d)<.15 and min(u)>0 and max(u)<w and min(z)>ZMIN:
                if min(u)>lo and max(u)<hi:
                    assert max(d)<OVERLAY,(tag,f.index,"cannot cover old quad")
                    inside.append(f.index)
                else:
                    assert max(u)<=lo+.001 or min(u)>=hi-.001,(tag,f.index,"partially covered legacy quad")
                    outside.append(f.index)
        ans[tag]=inside
    assert len(ans["west"])==6 and len(ans["north"])==6,ans
    return old,ans
def apply_b038_west_corner(scene,parent,layers):
    assert not bpy.data.collections.get(COL)
    bpy.context.view_layer.update()
    root=get_north_root(scene,layers)
    row,=[r for r in layers["buildings"] if r["archive_code"]=="B038"]
    assert all(p in [tuple(q) for q in row["polygon"][0]] for p in (NW,SW,NE))
    _legacy_faces(root)
    c=bpy.data.collections.new(COL);(parent or scene.collection).children.link(c)
    c["实景来源"]="百度成府路2023-01-03站13/14/15/16/17，西向侧面和朝北红砖端区。"
    c["范围"]="仅西短面北段8.10m、北墙西端6.90m的可辨红砖墙面及窗口；不改楼高或原模板，未知南端与低位保留。"
    c["数据"]="名义屋顶27.8m、请求FOV投影和设备高2.32m，非测绘。"
    wall=material("B038西北端 · 暖赭红砖整墙",(.38,.173,.127),.83)
    band=material("B038西北端 · 层间浅灰细石线",(.63,.61,.56),.79)
    shadow=material("B038西北端 · 窗暗槽",(.105,.105,.091),.86)
    frame=material("B038西北端 · 银灰窗扇",(.62,.64,.60),.56,.12)
    glass=material("B038西北端 · 青灰玻璃",(.113,.168,.190),.29,.08)
    sill=material("B038西北端 · 浅石窗台",(.54,.53,.49),.82)
    seam=material("B038西北端 · 砖墙窄浅缝",(.52,.48,.43),.85)
    wface=Face(c,root,"西墙");nface=Face(c,root,"北端")
    # Solid opaque covers are deliberately in front of legacy flat quads. Old
    # meshes, all vertices and both original modifier/vertex-group sets stay intact.
    wface.put("暖砖覆面",wall,-.067,WEST_LEN,ZMIN,ZMAX,-.014,OVERLAY)
    nface.put("暖砖覆面",wall,nface.w-NORTH_LEN,nface.w,ZMIN,ZMAX,-.014,OVERLAY)
    bounds=[(CENTERS[i]+CENTERS[i+1])/2 for i in range(len(CENTERS)-1)]
    bounds=[3.19]+bounds+[26.72]
    for s,lo,hi in ((wface,-.047,WEST_LEN),(nface,nface.w-NORTH_LEN,nface.w)):
        for z in bounds:s.put("逐排浅灰水平细带",band,lo,hi,z-.055,z+.055,OVERLAY,.124)
    # A single faint narrow vertical seam between observed narrow axes on west
    # elevation; not led to unobserved south zone.
    wface.put("浅灰窄竖缝",seam,3.64,3.706,ZMIN,ZMAX,OVERLAY,.112)
    def window(s,u,w,mull,z):
        h=1.02 if w<.75 else 1.14
        z0=z-h/2;z1=z+h/2;u0=u-w/2;u1=u+w/2
        s.put("暗衬",shadow,u0-.048,u1+.048,z0-.045,z1+.045,OVERLAY,.095)
        # One face plate + projecting rails; glass is independently editable.
        s.put("银白窗框",frame,u0,u1,z0,z1,.091,.118)
        for i in range(mull):
            a=u0+(u1-u0)*i/mull;b=u0+(u1-u0)*(i+1)/mull
            s.put("青灰玻璃",glass,a+.047,b-.047,z0+.050,z1-.050,.118,.137)
        s.put("浅石窗台",sill,u0-.071,u1+.071,z0-.080,z0-.014,.088,.189)
    for z in CENTERS:
        for u,w,m in WEST_WINDOWS:window(wface,u,w,m,z)
        for from_nw,w,m in NORTH_WINDOWS:window(nface,nface.w-from_nw,w,m,z)
    out=wface.create()+nface.create()
    bpy.context.view_layer.update()
    return {"meshes":len(out),"visible_west_m":WEST_LEN,"visible_north_return_m":NORTH_LEN,"visible_window_rows":len(CENTERS)}
def _tree(parts):
    verts=[];polys=[];names=[]
    for o in parts:
        idx=len(verts);verts.extend(o.matrix_world@v.co for v in o.data.vertices)
        for f in o.data.polygons:
            polys.append(tuple(idx+i for i in f.vertices));names.append(o.name)
    return BVHTree.FromPolygons(verts,polys),names
def check_b038_west_corner(scene,layers):
    root=get_north_root(scene,layers);old,legacy=_legacy_faces(root)
    c=bpy.data.collections[COL];parts=list(c.objects)
    assert len(parts)==13 and all(o.parent==root and o.get(MARK) and o.type=="MESH" for o in parts)
    assert len(old.modifiers)==2 and len(old.data.polygons)==172
    bpy.context.view_layer.update()
    for o in parts:
        bm=bmesh.new();bm.from_mesh(o.data)
        assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>0,(o.name,"invalid solid")
        bm.free()
    tree,names=_tree(parts);up=Vector((0,0,1))
    dg=bpy.context.evaluated_depsgraph_get()
    hits=0
    def ray(a,t,n,u,z,tag,target,check_scene=True):
        nonlocal hits
        org=a+u*t+z*up+.5*n
        q,nn,i,d=tree.ray_cast(org,-n,.55)
        assert q is not None and tag in names[i],(u,z,tag,names[i] if q else None)
        assert abs((q-a).dot(n)-target)<.002,(u,z,tag,q,target)
        if check_scene:
            ok,p,_,_,ob,_=scene.ray_cast(dg,org,-n,distance=.55)
            assert ok and ob.get(MARK) and abs((p-a).dot(n)-target)<.002,(u,z,ob.name if ob else None)
        hits+=1
    for axis,tag,start,width,windows in ((west_axes,"西墙",0,WEST_LEN,WEST_WINDOWS),
        (north_axes,"北端",north_axes()[3]-NORTH_LEN,NORTH_LEN,tuple((north_axes()[3]-u,w,m) for u,w,m in NORTH_WINDOWS))):
        a,t,n,w=axis()
        for z in CENTERS:
            for u,ww,m in windows:
                ray(a,t,n,u-ww/4,z,tag+" · 青灰玻璃",.137)
                ray(a,t,n,u-ww/2+.015,z,tag+" · 银白窗框",.118)
            ray(a,t,n,start+width*.85,z,tag+" · 暖砖覆面",OVERLAY)
        for z in [(CENTERS[i]+CENTERS[i+1])/2 for i in range(len(CENTERS)-1)]:
            ray(a,t,n,start+width*.20,z,tag+" · 逐排浅灰水平细带",.124)
    # Verify each replaced legacy polygon is occluded by independent veneer
    # on its original plane, without any collection/mask/raw mesh edits.
    coverprobes=0
    for tag,axis in (("west",west_axes),("north",north_axes)):
        a,t,n,w=axis()
        for idx in legacy[tag]:
            f=old.data.polygons[idx]
            for vv in [old.matrix_world@f.center]+[old.matrix_world@old.data.vertices[k].co for k in f.vertices]:
                p,nn,i,d=tree.ray_cast(vv+.35*n,-n,.37)
                assert p and (p-vv).dot(n)>.006,(tag,idx,tuple(vv),p)
                coverprobes+=1
    # Scope exclusion: unknown southern portion and low level / unsurveyed
    # remaining north white band are deliberately left unchanged.
    neg=0
    for axis,us in ((west_axes,(8.5,10,13)),(north_axes,(112,120,127))):
        a,t,n,w=axis()
        for u in us:
            for z in (5.0,12.7,22.,26.):
                q=tree.ray_cast(a+u*t+z*up+.5*n,-n,.55)[0]
                assert q is None,(u,z,q)
                neg+=1
        for u in ((1.8,5.0) if axis==west_axes else (w-1.8,w-5.0)):
            assert tree.ray_cast(a+u*t+2.0*up+.5*n,-n,.55)[0] is None
            neg+=1
    return {"editable_meshes":len(parts),"visible_west_m":WEST_LEN,"visible_north_return_m":NORTH_LEN,
            "window_surface_probes":hits,"legacy_occlusion_probes":coverprobes,"unmodified_area_probes":neg,
            "old_raw_window_faces":len(old.data.polygons),"old_modifiers":len(old.modifiers)}
