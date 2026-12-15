"""Replace only the observed original NW-entry teaching-building plaque (B019)."""
import argparse,gzip,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
from campus_crest import add_crest

KEY="w299166720"
OLD="B019 · 立体门牌 · 教12楼"
SCOPE="B019 · 教12楼西北入口 · 实景活字"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
VIEW=("教12楼 · 西北入口的真实牌面",(241.23,263.71,3.19),(245.58,260.05,5.52),40)
BLUE=(.012,.067,.205)
SILVER=(.76,.779,.701)
WHITE=(.90,.923,.86)
INK=(.018,.040,.103)

def reference_pose(layers):
    # Match the existing bilinear footprint used for this specific inset return.
    r,=[x for x in layers["buildings"] if x["archive_code"]=="B019"]
    assert r["key"]==KEY
    byy=sorted(r["polygon"][0],key=lambda x:x[1])
    sw,se=sorted(byy[:2]);nw,ne=sorted(byy[2:])
    sw,se,nw,ne=(Vector((*p,r["base"]+.04)) for p in (sw,se,nw,ne))
    ss=.5-.5*(17.4-4.46+.172)/17.4
    tt=.5+.5*15.77/16.5
    south=sw.lerp(se,ss);north=nw.lerp(ne,ss)
    up=Vector((0,0,1))
    horizontal=(south-north).normalized()
    normal=horizontal.cross(up)
    mat=Matrix((horizontal,up,normal)).transposed().to_4x4()
    mat.translation=south.lerp(north,tt)+up*5.42
    return mat

def display_pose(layers):
    # The old placeholder was 172 mm off the modelled return and too broad:
    # its right edge overlapped the nearby north-facing inward window frame.
    # Mount flush, 110 mm left of that legacy center, with photo-like proportion.
    return reference_pose(layers)@Matrix.Translation((-.110,0,-.176))

def legacy_points_removed(owner,pose):
    # Old glyphs for both west and north shared batches. Remove only the west island.
    check=pose.inverted()
    count=0;retained=0
    for obj in tuple(owner.children):
        if not obj.name.startswith(OLD) or obj.type!="MESH":continue
        m=obj.matrix_world.copy()
        src=obj.data
        vert=[check@(m@v.co) for v in src.vertices]
        def nearby(p):
            return abs(p.x)<.82 and abs(p.y)<.34 and abs(p.z)<.25
        gone={k for k,p in enumerate(vert) if nearby(p)}
        if not gone:continue
        valid=[p for p in src.polygons if not any(i in gone for i in p.vertices)]
        assert all(not any(i in gone for i in p.vertices) or all(i in gone for i in p.vertices)
                   for p in src.polygons)
        assert valid,"Don't remove an entire archive mesh used in existing facade counts"
        todo=sorted({i for p in valid for i in p.vertices})
        mapping={j:i for i,j in enumerate(todo)}
        mesh=bpy.data.meshes.new(src.name+" · 保留未核北面旧牌")
        mesh.from_pydata([src.vertices[i].co.copy() for i in todo],[],
                        [tuple(mapping[n] for n in p.vertices) for p in valid])
        mesh.update()
        for mat in src.materials:mesh.materials.append(mat)
        for p,q in zip(mesh.polygons,valid):
            p.material_index=q.material_index;p.use_smooth=q.use_smooth
        count+=len(src.polygons)-len(valid)
        retained+=len(valid)
        obj.data=mesh
        if not src.users:bpy.data.meshes.remove(src)
    assert count>100 and retained>100,(count,retained)
    return count,retained

def apply_teach12_sign(scene,parent,layers,asset_dir=None):
    from build_blender import collection
    from refine_east_signs import box,metal,text
    title="教12楼"
    assert bpy.data.collections.get(SCOPE) is None
    owner,=[o for o in scene.objects if o.get("档案编号")=="B019" and o.get("地图ID")==KEY]
    cleared,retained=legacy_points_removed(owner,reference_pose(layers))
    pose=display_pose(layers)
    g=collection(SCOPE,parent)
    g["证据"]=PANO+" · 074/6664844 b，北路转角上的乳白侧门和上方西向蓝白牌。"
    g["可读文字"]="活字仅做 教12楼 和 12；徽位按全景，轮廓参照同批揭牌照片的新版盾徽，微小字样不另猜。色块与位置非测量。"
    g["保留旧北牌面数"]=retained
    g["仅移除旧西牌面数"]=cleared
    if not asset_dir:asset_dir=Path(__file__).resolve().parent
    else:asset_dir=Path(asset_dir)
    f=bpy.data.fonts.load(str(asset_dir/"Teach12PlacardSans.otf"),check_existing=True)
    if not f.packed_file:f.pack()
    f.filepath="//Teach12PlacardSans.otf"
    blue=metal("教12楼西北门牌 · 深钴蓝",BLUE,.28,.41)
    silver=metal("教12楼西北门牌 · 暖灰白衬面",SILVER,.21,.42)
    white=metal("教12楼西北门牌 · 白字",WHITE,.07,.40)
    dark=metal("教12楼西北门牌 · 暗蓝数字",INK,.05,.42)
    box(g,"教12西北门牌 · 浅灰白整板",silver,pose,1.22,.515,.050)
    box(g,"教12西北门牌 · 左半钴蓝矩形",blue,pose,.845,.432,.018,-.173,.026,.05)
    box(g,"教12西北门牌 · 下侧细白横线",white,pose,.583,.017,.008,-.235,-.097,.073)
    add_crest(g,"B019 教12楼西北牌 · 校徽",pose@Matrix.Translation((.138,.084,.071)),.124,white,blue)
    text(g,"教12西北门牌 · 白色中文活字",title,f,white,pose,.214,-.257,.077,.074,1.015,maxw=.530)
    text(g,"教12西北门牌 · 深蓝大号活字","12",f,dark,pose,.296,.395,-.017,.061,1.012,maxw=.287)
    for o in g.objects:
        w=o.matrix_world.copy()
        o.parent=owner
        o.matrix_parent_inverse=owner.matrix_world.inverted()
        o.matrix_world=w
    if not bpy.data.texts.get("教12门牌 · 替代字体及 SIL OFL"):
        bpy.data.texts.new("教12门牌 · 替代字体及 SIL OFL").write(
            (asset_dir/"OFL-Teach12.txt").read_text(encoding="utf-8"))
    return g

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--project",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    sys.path[:0]=[str(a.project),str(a.project/"lod"),str(a.project/"lod/campus-finish")]
    with gzip.open(a.project/"lod/conference-east/scope-layers.json.gz","rt") as f:d=json.load(f)
    scene=bpy.context.scene
    g=apply_teach12_sign(scene,scene.collection,d)
    print("SIGN_12_BUILD",len(g.objects),g["仅移除旧西牌面数"],g["保留旧北牌面数"])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()),compress=True,relative_remap=False)
