"""Photographed high charcoal balcony screens of the B012 east inner return."""
from __future__ import annotations
import bpy
from refine_dorm19_south_entry import Parts,mat,root_of
from refine_dorm19_south_east_return import AXES,WIDTH,PANO,TARGET,OLD,OPEN_OLD,frame

SCOPE="23l · 学19楼 · 东内返九排成对深灰窗带"
TAG="学19东内返上段 · "
MASK="B012 · 东返旧大玻璃盒局部停止显示"
TRIM="B012 · 东返上段模板溢出局部裁切"
BLADE="B012 · 东返高段局部旧件裁刀"
START,END=12.313,44.647
H=(END-START)/9.
FIRST_X,LAST_X=1.731,19.20
SLIT=(15.941,16.348)
EVIDENCE=tuple(PANO+f"{n}/imgs/mobile_{f}.jpg" for n,f in ((63820795,"u"),(63820795,"f"),(63820795,"r"),(63820796,"b")))
PAIRS=tuple((AXES[i]-WIDTH[i]*.5-.174,AXES[i+1]+WIDTH[i+1]*.5+.169) for i in (0,2,4))
COLORS={
    "skin":("烟熏深灰横切面","43484b",.82,0.,None),
    "flank":("暗暖灰竖骨","3a3b39",.79,0.,None),
    "top":("浅一些的哑黑灰承口","525454",.79,0.,None),
    "baffle":("窗下哑黑条带","323634",.81,0.,None),
    "window":("阴影中浅银白框","a1b2b1",.54,.18,None),
    "pane":("封窗阴面青蓝灰","4f6666",.28,.08,None),
    "pane2":("稍亮的雨后冷窗面","658182",.32,.05,None),
    "slit":("原外端暗竖带纹理","494031",.88,0.,None),
}

def previous(r,f):
    c=bpy.data.collections[TARGET]
    masks={};cut=set();ribbon=[]
    for o in c.objects:
        n=o.name
        if n.startswith("层间浅色窄线"):
            ribbon.append(o)
            continue
        if not (n.startswith(OLD) or n.startswith(OPEN_OLD)):continue
        assert o.parent==r and len(o.data.vertices)%8==0
        pts=[f.local(o.matrix_world@v.co) for v in o.data.vertices]
        ids=[]
        for z in range(0,len(pts),8):
            X,D,Z=zip(*pts[z:z+8])
            if max(X)<=FIRST_X or min(Z)>=END or max(Z)<=START:continue
            if min(Z)>=START and max(Z)<=END and min(X)>=FIRST_X:
                ids.extend(range(z,z+8))
            elif min(Z)>=START-.52 and max(X)>2.02:
                cut.add(o)
            elif n.startswith(OPEN_OLD) and max(Z)>START:
                cut.add(o)
        if ids:masks[o]=ids
    assert len(ribbon)==1 and ribbon[0].parent==r and masks
    return masks,cut,ribbon[0]

def _dark_bay(g,a,b,lo,hi,indices):
    # The dark screen is attached when there is no glazed portion; at a
    # short glazed band its perimeter surrounds separate recessed panes.
    depth=.555
    g.box(TAG+"连续竖带旧色厚边","flank",a,a+.111,.076,depth+.048,lo,hi)
    g.box(TAG+"连续竖带旧色厚边","flank",b-.112,b,.076,depth+.048,lo,hi)
    g.box(TAG+"暗灰楼层基底","skin",a+.089,b-.091,.075,depth,lo,lo+.771)
    g.box(TAG+"灰暗凹幕台口","top",a+.095,b-.095,.076,depth+.028,lo+.787,lo+.925)
    hi_glass=lo+2.342
    low_glass=lo+1.209
    # A continuous dark apron encloses the two independent glass runs.
    g.box(TAG+"双窗下窗裙","skin",a+.101,b-.101,.076,depth,lo+.907,low_glass+.012)
    g.box(TAG+"双窗上方原深灰榫","flank",a+.102,b-.102,.076,depth,hi_glass-.012,hi-.006)
    bounds=[]
    for j in indices:
        x=AXES[j];w=WIDTH[j]
        bounds.append((x-w*.475,x+w*.473))
    (u0,u1),(u2,u3)=bounds
    for x,y in ((a+.110,u0),(u1,u2),(u3,b-.111)):
        if y-x>.012:g.box(TAG+"两扇之间独立暗柱","skin",x,y,.076,depth,low_glass-.003,hi_glass+.008)
    for u,w in bounds:
        g.box(TAG+"暗窗龛的浅内底","flank",u-.008,w+.008,.102,.226,low_glass-.011,hi_glass+.009)
        xs=(u+.024,u+(w-u)*.501,w-.023)
        hs=(low_glass+.034,hi_glass-.029)
        for j,(m,n) in enumerate(zip(xs,xs[1:])):
            material="pane2" if ((round(lo*20)+j+round(u*3))%7 in (3,5)) else "pane"
            g.box(TAG+("内缩青灰窗叶" if material=="pane" else "略亮内缩窗叶"),material,
                  m+.017,n-.017,.308,.337,hs[0]+.018,hs[1]-.018)
        for x in xs:
            g.box(TAG+"浅银白短竖梃","window",x-.018,x+.019,.323,.378,low_glass+.018,hi_glass-.016)
        for z in hs:
            g.box(TAG+"短窗上框和下框","window",xs[0]-.021,xs[-1]+.020,.321,.378,z-.019,z+.019)
        # Fine horizontal bands read as a dark apron, not as open glazing.
        for h in (lo+.28,lo+.404,lo+.527):
            g.box(TAG+"照片窗下横向深条","baffle",u+.010,w-.010,depth-.005,depth+.012,h-.010,h+.009)

def apply_dorm19_east_inner_upper(scene,parent,layers=None):
    assert bpy.data.collections.get(SCOPE) is None
    r=root_of(scene);v=scene.view_layers[0];v.update();f=frame(r)
    selected,partial,old_band=previous(r,f)
    c=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(c)
    materials={k:mat(*item) for k,item in COLORS.items()}
    for k,vv in materials.items():vv.name=TAG+COLORS[k][0]
    g=Parts(f,c,r,materials)
    g.box(BLADE,None,FIRST_X,LAST_X,-.031,.913,START,END)
    for row in range(9):
        lo=START+row*H;hi=START+(row+1)*H
        for k,(x,y) in enumerate(PAIRS):
            _dark_bay(g,x,y,lo,hi,(2*k,2*k+1))
    # Continuation of the photographed slim dark seam, not a glass plate.
    g.box(TAG+"外端暗竖带上段 · 非玻璃","slit",SLIT[0],SLIT[1],.087,.109,11.883,44.432)
    g.box(TAG+"外端暗竖带与下段连续短接","slit",SLIT[0],SLIT[1],.102,.150,11.875,11.954)
    objects=g.flush()
    cut=objects[BLADE];cut.hide_render=True;cut.display_type="WIRE";cut.hide_set(True,view_layer=v)
    for o in {*partial,old_band}:
        m=o.modifiers.new(TRIM,"BOOLEAN");m.solver="EXACT";m.operation="DIFFERENCE";m.object=cut
    for o,ids in selected.items():
        vg=o.vertex_groups.new(name=MASK);vg.add(ids,1.,"REPLACE")
        m=o.modifiers.new(MASK,"MASK");m.vertex_group=vg.name;m.invert_vertex_group=True
    c["影像"]="\n".join(EVIDENCE)
    c["范围"]="075/076与077观测：上段九排，每排分三组六个独立封窗；各组是连贯炭灰幕带。仅 i6 高段约12.3–44.6m。不动内角 i7 开敞柱梁格。".replace("075/076","076")
    c["估设"]="窗楣、投深、灰带间距依据照片拟合；旧根体量、弧顶、窗边实际面保持。周围遮挡与未知不延展。"
    c["旧盒影子"]=sum(len(ids)//8 for ids in selected.values())
    v.update()
    return c
