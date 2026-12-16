"""Add the observed panel seams and embedded round lights to the original canopy."""
import bpy
from refine_teaching_east import modules
from refine_teach13_east_galleries import material, walks

COL='教13东侧入口 · 雨棚分板与嵌灯'
CANOPY='东侧宽灰白悬挑檐'
MARK='教13东门雨棚灯缝核对'
LIGHT_OFFSETS=(-2.31, 2.31)
DEPTH=1.72

def frame(scene, layers):
    root,=[o for o in scene.objects if o.get('档案编号')=='B011']
    canopy,=[o for o in root.children if o.name==CANOPY]
    e,*_=walks(layers)
    vs=[canopy.matrix_world@v.co for v in canopy.data.vertices]
    def vals(x,y):
        return [(v.x-e.ax)*x+(v.y-e.ay)*y for v in vs]
    u,d=vals(e.x,e.y),vals(e.nx,e.ny)
    return root,e,min(u),max(u),min(d),max(d),min(v.z for v in vs)

def apply_teach13_east_soffit(scene,parent,layers):
    _,Batches,_=modules()
    root,e,a,b,back,front,z=frame(scene,layers)
    assert not root.get(MARK)
    g=bpy.data.collections.new(COL)
    parent.children.link(g)
    g['官方依据']='https://www.cugb.edu.cn/pano/qjxy/b/ · 064/6664854 mobile_f / mobile_l'
    g['精度']='照片确认分板与圆形嵌灯；灯位和缝距仅近似。'
    joint=material('教13雨棚细暗缝',(.31,.305,.281),.86)
    rim=material('教13雨棚圆灯浅金属边',(.55,.55,.48),.54,.27)
    lens=material('教13雨棚不发光乳白灯芯',(.82,.808,.73),.39)
    q=Batches(g)
    mid=(a+b)/2
    for off in (-3.6,-1.2,1.2,3.6):
        e.box(q,'东门雨棚 · 横接缝',joint,mid+off,(back+front)/2,z-.001,.012,front-back-.07,.006)
    e.box(q,'东门雨棚 · 贯通接缝',joint,mid,1.17,z-.001,b-a-.08,.012,.006)
    for off in LIGHT_OFFSETS:
        u=mid+off
        e.tube(q,'东门雨棚 · 浅金属灯圈',rim,(u,DEPTH,z-.014),(u,DEPTH,z+.004),.106,.106,24)
        e.tube(q,'东门雨棚 · 乳白圆灯芯',lens,(u,DEPTH,z-.017),(u,DEPTH,z-.010),.084,.084,24)
    for o in q.flush():
        world=o.matrix_world.copy()
        o.parent=root
        o.matrix_parent_inverse=root.matrix_world.inverted()
        o.matrix_world=world
        o[MARK]=True
    root[MARK]='仅新增原雨棚底部的缝与两枚圆灯，原构件不改。'
