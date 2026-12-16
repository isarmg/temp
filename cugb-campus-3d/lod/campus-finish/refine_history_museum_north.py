"""One local B065 north-facade observation only: ribbon window and sill."""
from mathutils import Matrix, Vector
from refine_history_museum import Face, UP, camera, collection, field, materials
from refine_history_museum_east import URL

TITLE="13N · B065 校史馆 | 北面横窗"
VIEW_NAMES={"museum-north-window":"北面横窗"}
SOURCES=((63820800,"r","081/r"),(63820801,"l","082/l"))
START,END=.325,.677
SILL,HEAD=1.64,2.65

def refine_history_museum_north(scene,parent,data):
    root,=[o for o in scene.objects if o.get("档案编号")=="B065"]
    assert root.get("西立面馆名")=="校史館" and root.get("东立面依据") and not root.get("北面横窗依据")
    lot=next(b for b in data["buildings"] if b["archive_code"]=="B065")
    f=Face(root,lot)
    # North edge from northeast to northwest so right-handed outward is N.
    f.a=Vector((*f.ring[0],0)); f.end=Vector((*f.ring[3],0))
    f.length=(f.end-f.a).length; f.t=(f.end-f.a).normalized(); f.n=f.t.cross(UP)
    f.pose=Matrix((f.t,-f.n,UP)).transposed().to_4x4()
    f.pose.translation=f.a
    assert 20.23<f.length<20.26 and f.n.y>.998
    col=collection(TITLE,parent)
    root["北面横窗依据"]="校方 2023 校园全景 081/r、082/l"
    for mat,face,station in SOURCES:
        col[station]=f"{URL}/{mat}/imgs/mobile_{face}.jpg"
    col["界限"]="只做实景可见横窗与下墙，不根据倒影虚构开启方式、竖口、圆徽图样或室内。"
    m=materials()
    a,b=START*f.length,END*f.length
    f.batch(collection("B065 · 北面横窗石槛与下墙",col))
    field(f,m,"北面横窗下石板",a-.035,b+.035,.128,[.08,.60,1.11,SILL-.042],10)
    f.panelbox("北横窗 · 石槛",m["stone0"],a-.034,b+.034,.013,.153,SILL-.043,SILL+.018)
    f.panelbox("北横窗 · 深色窗楣",m["recess"],a-.028,b+.028,.023,.129,HEAD-.012,HEAD+.047)
    f.flush()
    f.batch(collection("B065 · 北面横窗玻璃与深框",col))
    f.panelbox("北横窗 · 不透明室内背衬",m["gasket"],a,b,.011,.035,SILL,HEAD)
    for k in range(8):
        l=a+(b-a)*k/8; r=a+(b-a)*(k+1)/8
        f.panelbox("北横窗 · 连续烟灰玻璃",m["glass"],l+.036,r-.035,.051,.070,SILL+.055,HEAD-.052)
    for k in range(9):
        center=a+(b-a)*k/8
        f.panelbox("北横窗 · 竖向深色铝框",m["metal"],center-.037,center+.037,.021,.106,SILL,HEAD)
    for z in (SILL+.039,HEAD-.037):
        f.panelbox("北横窗 · 通长上下框",m["metal"],a,b,.018,.108,z-.028,z+.028)
    f.flush()
    cams=collection("B065 · 北面横窗检查机位",col)
    return {"museum-north-window":camera(cams,"校史馆 · 北面横窗",
            (135.5,207.9,2.78),f.point((a+b)/2,0,2.23),34.)}
