"""B038: three low rooftop raised rectangles and eight visible capped stacks.

Geometry is constrained by two dated aerial views and the May 2026
south-facing official photo. Plan and height are approximate, not surveyed.
No existing wall, footprint, roof base or other building geometry is edited.
"""
import bpy
from mathutils import Vector
from refine_b038_south import Strip, material, axes, ROOF, ESTIMATED_TOP, CODE, KEY

COL="B038 · 高三楼 · 屋面三个低凸台与可见砖帽"
MARK="B038屋面实证"
PHOTO="https://www.cugb.edu.cn/u/cms/www/202605/13161025i38n.jpg"
# Positions relative to the existing west-to-east footprint axis.
# Aerial roof tops shift against the footprint; normalize against the same roof
# outline in each date rather than interpreting absolute aerial pixel positions.
RUNS=((.10,.304),(.420,.619),(.744,.944))
STACK_FRACTIONS=((.13,.48,.84),(.12,.84),(.11,.47,.79))
D0,D1=-13.35,-5.15
H=.72
CAP=.115
UP=Vector((0,0,1))

def get_root(scene,layers):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY]
    row,=[r for r in layers["buildings"] if r["archive_code"]==CODE and r["key"]==KEY]
    assert root[ROOF]==ESTIMATED_TOP and root["校方平面图建筑名"]=="家属区29号楼"
    vertices=[root.matrix_world@v.co for v in root.data.vertices]
    base_top=max(v.z for v in vertices)
    assert abs(base_top-ESTIMATED_TOP)<.0001
    xy={(round(x,3),round(y,3)) for ring in row["polygon"] for x,y in ring}
    assert {(round(v.x,3),round(v.y,3)) for v in vertices if abs(v.z-base_top)<.0001}==xy
    return root,xy

def apply_b038_roof(scene,parent,layers):
    bpy.context.view_layer.update()
    root,_=get_root(scene,layers)
    assert COL not in bpy.data.collections
    col=bpy.data.collections.new(COL);parent.children.link(col)
    col["来源"]="校方2026年5月13日应急演练照片 "+PHOTO+"；Esri Wayback 49999与12718，两期实际影像交叉读形"
    col["模型限制"]="三块高差区及八个可见砖帽为实景约束下的轮廓估配，绝非测绘；不延伸被遮住的烟道、内部、屋面管路或白色面块的实体高度。"
    s=Strip(col,root)
    wall=material("B038屋面 · 灰褐色矮凸台",(.32,.292,.255),.91)
    coping=material("B038屋面 · 浅灰压顶沿",(.56,.535,.49),.83)
    roof=material("B038屋面 · 深灰褐顶面",(.165,.155,.145),.92)
    brick=material("B038屋面 · 暖红砖帽",(.36,.165,.105),.86)
    shadow=material("B038屋面 · 帽下暗带",(.10,.086,.072),.88)
    w=s.w
    for i,((l,r),vents) in enumerate(zip(RUNS,STACK_FRACTIONS),1):
        l*=w;r*=w
        s.box(f"低凸台{i}主体",wall,l,r,ESTIMATED_TOP-.015,ESTIMATED_TOP+H,D0,D1)
        s.box(f"低凸台{i}灰色压沿",coping,l-.095,r+.095,ESTIMATED_TOP+H,ESTIMATED_TOP+H+CAP,D0-.095,D1+.095)
        # Visible top membrane itself is distinct from the lighter lip.
        s.box(f"低凸台{i}暗顶面",roof,l+.15,r-.15,ESTIMATED_TOP+H+CAP,ESTIMATED_TOP+H+CAP+.025,D0+.15,D1-.15)
        for j,f in enumerate(vents,1):
            u=l+(r-l)*f
            d=-9.4
            z=ESTIMATED_TOP+H+CAP+.025
            s.box(f"第{i}段可见砖帽{j}底座",brick,u-.275,u+.275,z-.003,z+.36,d-.275,d+.275)
            s.box(f"第{i}段可见砖帽{j}帽下暗带",shadow,u-.25,u+.25,z+.36,z+.46,d-.25,d+.25)
            s.box(f"第{i}段可见砖帽{j}盖板",brick,u-.365,u+.365,z+.46,z+.57,d-.365,d+.365)
    objs=s.create()
    for ob in objs:
        ob.name="B038屋面 · "+ob.name.split(" · ",1)[1]
        del ob["B038南面精化"]
        del ob["立面归属"]
        ob[MARK]=True
        ob["证据出处"]=PHOTO
        ob["尺寸来源"]="两期航空图相对屋缘估配及南立面高差比例，非测量"
    bpy.context.view_layer.update()
    return {"meshes":len(objs),"raised_roof_sections":len(RUNS),"visible_capped_stacks":sum(map(len,STACK_FRACTIONS))}

def check_b038_roof(scene,layers):
    from mathutils.geometry import intersect_point_quad_2d
    root,xy=get_root(scene,layers)
    col=bpy.data.collections[COL]
    parts=list(col.objects)
    assert len(parts)==33 and all(o.type=="MESH" and o.parent==root and o.get(MARK) and o.library is None and o.data.library is None and not o.data.validate() for o in parts)
    a,t,n,w=axes()
    ring,=[r["polygon"][0] for r in layers["buildings"] if r["archive_code"]==CODE and r["key"]==KEY]
    quad=[Vector(q) for q in ring]
    for o in parts:
        for v in o.data.vertices:
            p=o.matrix_world@v.co
            assert intersect_point_quad_2d(p.xy,*quad), (o.name,tuple(p))
            assert ESTIMATED_TOP-.017<p.z<ESTIMATED_TOP+1.435
    # Top-down probes check roof slopes/edge gaps and preserve original flat
    # root surface beyond evidence. Cap and body side probes use actual mesh
    # rays; eight covered stack tops must remain individually visible.
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    probes=0
    def roof_ray(u,d,expected,label=None):
        nonlocal probes
        org=a+u*t+d*n+UP*35
        hit,p,nn,idx,o,_=scene.ray_cast(dg,org,-UP,distance=10)
        assert hit and abs(p.z-expected)<.002,(u,d,p.z if hit else None,expected,o.name if hit else None)
        if label:
            assert o.get(MARK) and label in o.name,(label,o.name)
        else:
            assert o==root,o.name
        probes+=1
    for i,((l,r),fs) in enumerate(zip(RUNS,STACK_FRACTIONS),1):
        l*=w;r*=w
        for f in (.05,.35,.65,.95):
            u=l+(r-l)*f
            for d in (-12.5,-7.0):
                roof_ray(u,d,ESTIMATED_TOP+H+CAP+.025,"暗顶面")
            roof_ray(u,D1+.055,ESTIMATED_TOP+H+CAP,"灰色压沿")
        for j,f in enumerate(fs,1):
            u=l+(r-l)*f
            for off in (-.19,0,.19):
                roof_ray(u+off,-9.4,ESTIMATED_TOP+H+CAP+.025+.57,f"可见砖帽{j}盖板")
    gaps=((.035,.07),(.33,.39),(.65,.70),(.965,.982))
    for l,r in gaps:
        for f in (l,(l+r)/2,r):
            for d in (-12,-9,-6,-2.5):
                roof_ray(w*f,d,ESTIMATED_TOP)
    for f in (.13,.51,.81):
        for d in (-3.75,-2,-1):
            roof_ray(w*f,d,ESTIMATED_TOP)
    return {"editable_meshes":len(parts),"raised_rectangles":3,"visible_capped_stacks":8,"roof_surface_probes":probes,"original_footprint_vertices":len(xy),"original_base_roof_m":ESTIMATED_TOP}
