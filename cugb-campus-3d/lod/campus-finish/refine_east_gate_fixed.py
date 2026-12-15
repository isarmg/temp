"""Photo-observed fixed pale grille behind the south arc, not the moving gate."""
import bpy
from mathutils import Vector
from build_east_gate import Batches,CFG,noise_mat

SCOPE="东门 · 南弧翼后固定浅灰栅"
MARK="东门南弧翼固定栅"
ATS=(.178,.290,.402,.514,.626,.738,.850)
FACE_OFFSET=1.13
BASE=.338
Z0,Z1=.48,1.82
ROWS=(.51,.70,.88,1.06,1.24,1.42,1.60,1.79)

def at(t,z):
    cy=CFG["gate_centre_y_local_m"];xi=CFG["gate_inner_x_local_m"];xo=CFG["gate_outer_x_local_m"]
    a,b=CFG["inner_open_halfwidth_m"],CFG["outer_end_halfwidth_m"]
    return Vector((xi+(xo-xi)*t**1.64-FACE_OFFSET,cy-(a+(b-a)*t),z))

def rail(b,k,m,a,c,width,depth):
    b.between(k,m,a,c,width,depth)

def apply_east_gate_fixed(scene,parent):
    assert SCOPE not in bpy.data.collections
    group=bpy.data.collections.new(SCOPE);parent.children.link(group)
    group["原图"]="校方全景 062/6664856 l：南石柱和六片赭红牌后浅灰密格；N509FZ 2025 学院路正照为第二机位。"
    group["范围"]="南翼已可辨中段；不换中央伸缩门，不加在道路上，不作为2026透景围墙。"
    grey=noise_mat("东门南翼固定栅 · 旧浅灰金属","8b9993","bdc9bc",.59,9,115,.001,.23)
    frame=noise_mat("东门南翼固定栅 · 灰绿边框","697d75","a2b0a3",.64,10,112,.001,.24)
    feet=noise_mat("东门南翼固定栅 · 浅灰石基面","787b73","9b9d95",.82,14,112,.002)
    b=Batches(group)
    for t in ATS:
        x,y,_=at(t,BASE)
        b.box("固定栅 · 平贴石面脚座",feet,x,y,BASE+.029,.168,.148,.076)
        b.box("固定栅 · 入座定位柱",frame,x,y,(BASE+Z1)/2,.058,.054,Z1-BASE+.021)
        b.box("固定栅 · 束口薄帽",frame,x,y,Z1+.004,.068,.065,.022)
    for i,(a,c) in enumerate(zip(ATS,ATS[1:]),1):
        k=f"固定栅 第{i}段"
        A,C=at(a,0),at(c,0)
        blocks=round((C-A).length/.106)
        for z in ROWS:
            M,N=A.copy(),C.copy()
            M.z=N.z=z
            rail(b,k+" · 水平钢丝与上下边",frame if z in (ROWS[0],ROWS[-1]) else grey,M,N,
                 .026 if z in (ROWS[0],ROWS[-1]) else .014,.018 if z in (ROWS[0],ROWS[-1]) else .012)
        for t in (j/blocks for j in range(1,blocks)):
            q=A.lerp(C,t);q.z=Z0+.028
            p=q.copy();p.z=ROWS[-1]+.006
            b.between(k+" · 透视网格竖杆",grey,q,p,.014,.014)
    objects=b.flush()
    for o in objects:o[MARK]=True
    return {"bays":len(ATS)-1,"fixed_posts":len(ATS),"editable_meshes":len(objects)}
