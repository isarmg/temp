"""One photo-verified B011 north-pier plate; no unknown small copy."""
import bpy
from mathutils import Matrix, Vector
from campus_crest import add_crest
from refine_east_signs import box, metal, text

MARK="B011北主门楼牌"
PHOTO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820791/imgs/mobile_f.jpg"
WALL_NAME="北面高出女儿墙两端浅色柱"
WALL_DEPTH=.581
HEIGHT=.38


def axes():
    a=Vector((300.436,258.028,0))
    east=Vector((35.785,.492,0)).normalized()
    north=Vector((-east.y,east.x,0))
    up=Vector((0,0,1))
    pose=Matrix((-east,up,north)).transposed().to_4x4()
    pose.translation=a+.91*east+WALL_DEPTH*north+4.62*up
    return pose


def font_for(filename):
    f,=[f for f in bpy.data.fonts if f.filepath.rsplit("/",1)[-1]==filename]
    assert f.packed_file,f"{filename}: upstream font must already be packed"
    return f


def apply_teach13_north(scene,parent,layers):
    """Call after east signs and Teach10; no new fonts and no texture payload."""
    root,=[o for o in scene.objects if o.get("档案编号")=="B011"]
    assert not any(o.get(MARK) for o in scene.objects)
    sans=font_for("EastCampusPlacardsSans.otf")
    numeral_one=font_for("B033PortalSans.otf")
    pose=axes()
    col=bpy.data.collections.new("教13楼北门 · 蓝白楼牌")
    parent.children.link(col)
    col["现场依据"]=PHOTO
    col["尺寸说明"]="072前面实景定版式；长、宽、标高按工程近似，不是实测。模糊小字留空。"
    base=metal("教13北门 · 浅银安装底",(.49,.53,.56),.25,.52)
    blue=metal("教13北门 · 深蓝珐琅",(.017,.076,.25),.10,.46)
    white=metal("教13北门 · 暖白文字",(.90,.91,.87),.06,.43)
    parts=[]
    parts.append(box(col,"教13北门牌 · 贴柱安装背板",base,pose,.94,HEIGHT-.042,.019,x=.094,y=-.035,z=-.005))
    parts.append(box(col,"教13北门牌 · 蓝地",blue,pose,.79,HEIGHT-.040,.030,x=-.174,y=.039,z=-.005))
    parts.append(box(col,"教13北门牌 · 右白号码区",white,pose,.93,HEIGHT-.05,.003,x=.094,y=-.035,z=.014))
    for char,font,x in zip("教13楼",(sans,numeral_one,sans,sans),(-.464,-.365,-.291,-.190)):
        parts.append(text(col,"教13北门牌 · 左组"+char,char,font,white,pose,.142,x,.063,.029))
    parts.append(text(col,"教13北门牌 · 右组1","1",numeral_one,blue,pose,.233,.332,-.044,.020))
    parts.append(text(col,"教13北门牌 · 右组3","3",sans,blue,pose,.233,.434,-.044,.020))
    crestpose=pose@Matrix.Translation((.080,.063,.027))
    parts.extend(add_crest(col,"教13北门牌 · 新版校徽",crestpose,.118,white,blue))
    bpy.context.view_layer.update()
    root_inv=root.matrix_world.inverted()
    for i,obj in enumerate(parts,1):
        world=obj.matrix_world.copy()
        obj.parent=root
        obj.matrix_parent_inverse=root_inv
        obj.matrix_world=world
        obj[MARK]=i
        obj["立面归属"]="B011"
    return col
