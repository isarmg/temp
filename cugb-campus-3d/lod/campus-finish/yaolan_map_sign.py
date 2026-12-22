"""Editable wayfinding panel and local grey pavers at Yaolan/diagonal-road junction."""
from pathlib import Path
import bpy, bmesh, math, gzip, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from refine_east_signs import basis, box, metal, text
from campus_crest import add_crest
from leiyuan_sign import slab

GROUP="摇篮路 · 斜路口北侧导览牌"
# Existing model tree root at (396.25,133.56) and stone-pit envelope
# determine the local relative position. Coordinates are a visual fit, not survey.
CENTER=(397.14,132.96)
WIDTH,HEIGHT,DEPTH=.90,2.12,.074
ZP=.117
X0,X1=380.65,398.15
Y0,Y1=132.42,135.55
PITS=((381.24,382.27,132.72,133.76),(395.75,396.76,133.02,134.10))
def south(x): return Y0-.018*(X1-x)
def north(x): return Y1-.017*(X1-x)

def surface_z(x):
    # End blends meet the archived lower sidewalk rather than leave a hard model step.
    d=min(x-X0,X1-x)
    return .004+(ZP-.004)*max(0,min(1,d/.55))

def patch(col,name,x0,x1,y0,y1,mat):
    # Include blend breakpoints to keep adjacent strips exactly joined.
    xs=sorted({x0,x1,*[x for x in (X0+.55,X1-.55) if x0<x<x1]})
    verts=[]; faces=[]
    for x in xs:
        a=y0(x) if callable(y0) else y0
        b=y1(x) if callable(y1) else y1
        verts.extend(((x,a,-.021),(x,b,-.021),(x,b,surface_z(x)),(x,a,surface_z(x))))
    faces.append((3,2,1,0))
    for i in range(len(xs)-1):
        k=4*i
        for j in range(4):
            faces.append((k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j))
    k=4*(len(xs)-1);faces.append((k,k+1,k+2,k+3))
    return slab(col,name,verts,faces,mat)

def map_art(scene,col,data,pose,matlist):
    # A compact original diagram drawn from this model's OSM footprint data;
    # the small printed labels in the photograph are not traceable or reproduced.
    polys=[];vs=[];mi=[]
    actual={o.get("地图ID") for o in scene.objects if o.get("档案编号")}
    omit=json.loads(Path(__file__).with_name("owner-scope-exclusions.json").read_text(encoding="utf8"))["building_ids"]
    rows=[r for r in data["buildings"] if (r.get("campus") or r["archive_code"]=="B023") and r["archive_code"] not in omit]
    full=Path(__file__).resolve().parents[2]/"model/campus-layers.json.gz"
    with gzip.open(full,"rt") as stream:
        rows.extend(r for r in json.load(stream)["buildings"] if r["key"] in ("w244249223","w436059505"))
    rows=sorted(rows,key=lambda r:r["key"])
    assert len(rows)==46 and len({r["key"] for r in rows})==46 and all(r["key"] in actual for r in rows)
    # Use the available scoped campus footprints only as a board graphic, not as physical buildings.
    points=[p for r in rows for p in r["polygon"][0]]
    minx,maxx=min(p[0] for p in points),max(p[0] for p in points)
    miny,maxy=min(p[1] for p in points),max(p[1] for p in points)
    scale=min(.70/(maxx-minx),.45/(maxy-miny))
    for r in rows:
        ring=r["polygon"][0]
        if len(ring)<3:continue
        k=len(vs)
        vs.extend(((p[0]-(minx+maxx)/2)*scale,(p[1]-(miny+maxy)/2)*scale+.09,.0814) for p in ring)
        polys.append(tuple(range(k,len(vs))))
        mi.append(1 if any(q in r.get('name','') for q in ('学','宿舍')) and '教学' not in r.get('name','') else 0)
    mesh=bpy.data.meshes.new("导览牌 · 底图衍生平面示意");mesh.from_pydata(vs,[],polys);mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh);col.objects.link(obj);obj.matrix_world=pose
    for m in matlist:mesh.materials.append(m)
    for p,i in zip(mesh.polygons,mi):p.material_index=i
    obj["说明"]="用现范围内已存OSM底图重新绘制的示意，不是原告示印刷图，也不是场景新增楼宇。"
    return obj

def build(scene,data):
    assert not bpy.data.collections.get(GROUP)
    col=bpy.data.collections.new(GROUP);scene.collection.children.link(col)
    col["取证"]="2023 校方全景 041/6664877/f（正面）和018/6664900/r（侧面）；040/l 树池和铺面旁证。"
    col["范围"]="仅原树旁导览牌及约17.5米北侧局部灰砖（040至041双站可见连续步道）；尺寸与落位为模型估配。旧车道、树位、道路宽度及其他路口不修改。"
    grey=metal("导览牌旁 · 灰地砖",(.39,.40,.39),.0,.78)
    grey.use_nodes=True;nt=grey.node_tree;bs=nt.nodes.get('Principled BSDF')
    tex=nt.nodes.new('ShaderNodeTexBrick');tex.inputs['Scale'].default_value=5.0
    tex.inputs['Brick Width'].default_value=1.0;tex.inputs['Row Height'].default_value=.5
    tex.inputs['Mortar Size'].default_value=.009
    tex.inputs['Color1'].default_value=(.38,.40,.39,1);tex.inputs['Color2'].default_value=(.42,.435,.42,1);tex.inputs['Mortar'].default_value=(.25,.27,.25,1)
    coords=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(coords.outputs['Object'],tex.inputs['Vector']);nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    last=X0
    for i,(a,b,c,d) in enumerate(PITS,1):
        patch(col,f"导览牌旁 · 灰砖 连续段{i}",last,a,south,north,grey)
        patch(col,f"导览牌旁 · 灰砖 树池{i}南",a,b,south,c,grey)
        patch(col,f"导览牌旁 · 灰砖 树池{i}北",a,b,d,north,grey)
        last=b
    patch(col,"导览牌旁 · 灰砖 东段",last,X1,south,north,grey)
    blue=metal("导览牌 · 蓝色包边",(.015,.14,.36),.12,.55)
    white=metal("导览牌 · 浅灰板",(.74,.76,.74),.0,.65)
    ink=metal("导览牌 · 深蓝字",(.026,.095,.22),.0,.7)
    field=metal("导览牌 · 淡灰图面",(.61,.66,.68),.0,.82)
    mapgrey=metal("导览牌 · 示意建筑浅灰",(.36,.40,.42),.0,.8)
    mapblue=metal("导览牌 · 示意建筑浅蓝",(.20,.43,.57),.0,.8)
    seam=metal("导览牌 · 板缝",(.27,.31,.34),.0,.75)
    # Sign north-facing; on the fixed tree's road-facing east side. Local Z is face-normal.
    pose=basis(Vector((CENTER[0],CENTER[1]+DEPTH/2,ZP+HEIGHT/2)),Vector((-1,0,0)))
    body=box(col,"导览牌 · 封闭蓝色薄箱",blue,pose,WIDTH,HEIGHT,DEPTH,z=-DEPTH)
    box(col,"导览牌 · 正面浅灰板",white,pose,WIDTH-.044,HEIGHT-.022,.003,z=.0001)
    box(col,"导览牌 · 背面浅灰板",white,pose,WIDTH-.044,HEIGHT-.022,.003,z=-DEPTH-.003)
    for k,y in enumerate((.64,-.57)):
        box(col,f"导览牌 · 分板缝 {k+1}",seam,pose,WIDTH-.044,.0025,.0007,y=y,z=.0033)
    box(col,"导览牌 · 平面图底板",field,pose,.785,.46,.002,y=.09,z=.004)
    # Map coordinates in art mesh use local face-normal=.0814; move back to just over map board.
    art=map_art(scene,col,data,pose@Matrix.Translation((0,0,-.0749)),[mapgrey,mapblue])
    font=bpy.data.fonts.load(str(Path(__file__).with_name("YaolanMapSign.otf")),check_existing=True)
    if not font.packed_file:font.pack()
    text(col,"导览牌 · 校名（活字）","中国地质大学",font,ink,pose,.074,.09,.83,.004,maxw=.57)
    text(col,"导览牌 · 英文（活字）","CHINA UNIVERSITY OF GEOSCIENCES",font,ink,pose,.021,.09,.76,.004,maxw=.57)
    text(col,"导览牌 · 北京（活字）","北京",font,ink,pose,.025,.065,.72,.004,maxw=.12)
    text(col,"导览牌 · BEIJING（活字）","BEIJING",font,ink,pose,.020,.15,.72,.004,maxw=.12)
    add_crest(col,"导览牌 · 盾徽",pose@Matrix.Translation((-.278,.81,.004)),.14,ink,white)
    # Low-contrast globe line motif, not a photographic print.
    curve=bpy.data.curves.new("导览牌 · 底部经纬弧线","CURVE");curve.dimensions='3D';curve.bevel_depth=.001;curve.bevel_resolution=1
    for j in range(5):
        sp=curve.splines.new('POLY');sp.points.add(13)
        for i,p in enumerate(sp.points):
            x=-.40+i*.8/13;y=-.88+j*.045+.025*math.cos(x*7)
            p.co=(x,y,.0038,1)
    ob=bpy.data.objects.new(curve.name,curve);col.objects.link(ob);ob.matrix_world=pose;curve.materials.append(field)
    bpy.context.view_layer.update()
    return check(scene)

def check(scene):
    col=scene.collection.children[GROUP]
    body=col.objects["导览牌 · 封闭蓝色薄箱"]
    bm=bmesh.new();bm.from_mesh(body.data);assert all(e.is_manifold for e in bm.edges);assert abs(bm.calc_volume(signed=True)-WIDTH*HEIGHT*DEPTH)<.001;bm.free()
    for ob in col.objects:
        if ob.name.startswith("导览牌旁 · 灰砖"):
            b=bmesh.new();b.from_mesh(ob.data)
            assert all(e.is_manifold for e in b.edges) and b.calc_volume(signed=True)>0,ob.name
            b.free()
    dg=bpy.context.evaluated_depsgraph_get()
    names={o.name for o in col.objects}
    # Probe pad and sign at their shared ground, outside the old tree pit.
    for x in (CENTER[0]-.35,CENTER[0],CENTER[0]+.35):
        ok,p,n,i,o,m=scene.ray_cast(dg,Vector((x,CENTER[1],.08)),Vector((0,0,1)),distance=.20)
        assert ok and (o.name.startswith("导览牌旁 · 灰砖") or o==body), (x,o.name if ok else None)
    for x,y in ((381.75,132.85),(381.75,133.65),(396.25,133.2),(396.25,133.91)):
        ok,p,n,i,o,m=scene.ray_cast(dg,Vector((x,y,.20)),Vector((0,0,-1)),distance=.5)
        assert ok and not o.name.startswith("导览牌旁"),(x,y,o.name if ok else None)
    # A traversable strip north of both pits: 1.3 m local clearance in the model.
    for x in (382,386,390,394,396.25,397.2):
        for y in (134.25,134.75,135.20):
            ok,p,n,i,o,m=scene.ray_cast(dg,Vector((x,y,.40)),Vector((0,0,-1)),distance=.6)
            assert ok and o.name.startswith("导览牌旁 · 灰砖"),(x,y,o.name if ok else None)
    # Road probes stay on the original vehicle surface, never the new pavers.
    for x in (381,384,388,392,394,396,398):
        for y in (128,130,131):
            ok,p,n,i,o,m=scene.ray_cast(dg,Vector((x,y,.8)),Vector((0,0,-1)),distance=1)
            assert ok and o.name.startswith("摇篮路东段 · 东段连续沥青"),(x,y,o.name if ok else None)
    assert len(col.objects["导览牌 · 底图衍生平面示意"].data.polygons)==46
    letters=[o for o in col.objects if o.type=='FONT']
    assert len(letters)==4 and all(o.data.font and o.data.font.packed_file for o in letters)
    actual={o.data.body for o in letters}
    assert {'中国地质大学','CHINA UNIVERSITY OF GEOSCIENCES','北京','BEIJING'}==actual
    # Local physical obstacles: use actual evaluated geometry when bbox near board.
    bv=BVHTree.FromPolygons([body.matrix_world@v.co for v in body.data.vertices],[tuple(f.vertices) for f in body.data.polygons]);n=0
    q=[body.matrix_world@Vector(v) for v in body.bound_box]
    lo=[min(v[k] for v in q) for k in range(3)];hi=[max(v[k] for v in q) for k in range(3)]
    for o in scene.objects:
        if any(c.name.startswith('05 · Sentinel-2 对位底图') for c in o.users_collection):
            assert o.get('stac_item') and len(o.data.polygons)==1
            continue
        if o.type!='MESH' or o.name in names or o.hide_render or o.get('非实物参考') or '卫星' in o.name:continue
        try: bb=[o.matrix_world@Vector(p) for p in o.bound_box]
        except:continue
        if any(max(p[i] for p in bb)<lo[i] or min(p[i] for p in bb)>hi[i] for i in range(3)):continue
        ev=o.evaluated_get(dg);m=ev.to_mesh()
        try:
            if not m.polygons:continue
            other=BVHTree.FromPolygons([ev.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
            assert not bv.overlap(other),o.name;n+=1
        finally:ev.to_mesh_clear()
    return dict(objects=len(col.objects),editable_labels=len(letters),ground_checks=3,pit_checks=4,road_checks=21,walk_checks=18,nearby_meshes=n,center=list(CENTER))
