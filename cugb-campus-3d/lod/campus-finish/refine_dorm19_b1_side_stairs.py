"""B012 exterior side steps down to B level beside the separate south main steps."""
from __future__ import annotations
import bpy
from refine_dorm19_south_entry import Parts,mat,root_of,frame,PANO,HALF_WIDTH
SCOPE="23m · 学19楼 · 南门两侧下行 B 层的室外梯井"
TAG="学19南门 B 层侧梯 · "
GROUND="OSM 校园地表"
MODEL_BASE="校园与街区模型底板"
BLADE="B012 · 左右外露梯井地面差集刀"
CUT="B012 · 南门两侧地平真实梯井"
STAIR_X0,STAIR_X1=12.546,16.784
OPEN_IN,OPEN_OUT=7.755,16.862
YO,YI=.731,3.552
CLEAR_Y0,CLEAR_Y1=.874,3.389
GRADE=-.020
LOW=-2.038
COUNT=13
RISE=(GRADE-LOW)/COUNT
RUN=(STAIR_X1-STAIR_X0)/COUNT
EVIDENCE=tuple(PANO+f"{n}/imgs/mobile_{f}.jpg" for n,f in ((63820795,"l"),(63820795,"f"),(63820794,"r")))+(
    "https://www.cugb.edu.cn/xyfg2/39118.jhtml",
    "https://www.cugb.edu.cn/xynews/48762.jhtml",
    "https://www.cugb.edu.cn/xynews/51419.jhtml",
)
MATERIALS={
    "core":("下台阶承托深灰石质","625f52",.85,0.,None),
    "walk":("走踏面略暖浅石","8f8a75",.76,0.,None),
    "nose":("踏步细磨白边","b0a892",.77,0.,None),
    "band":("踏步内阴线","575649",.85,0.,None),
    "base":("梯井青灰石基层","66665b",.87,0.,None),
    "inner":("靠楼侧暗暖灰分缝","7e735e",.88,0.,None),
    "rail":("照片外沿旧银栏","b1b5ac",.53,.47,None),
    "slope":("靠内侧暖灰斜扶手","86867b",.61,.30,None),
}
def sx(side,a,b):return (a,b) if side==1 else (-b,-a)
def step_xyz(side,i,y=2.13):
    """Local center of exterior lower tread. i=0 nearest outside plaza."""
    return side*(STAIR_X1-(i+.5)*RUN), y, GRADE-(i+1)*RISE
def _bed(g,side,label):
    x0,x1=sx(side,OPEN_IN,OPEN_OUT)
    g.box(BLADE,None,x0,x1,YO,YI,LOW-.43,.241)
    g.box(TAG+label+"侧井下踏整体有底支承","core",x0,x1,YO,YI,LOW-.348,LOW-.120)
    x0,x1=sx(side,OPEN_IN,STAIR_X0+.009)
    g.box(TAG+label+"侧下行见到的低平台","walk",x0,x1,CLEAR_Y0,CLEAR_Y1,LOW-.120,LOW)
    x0,x1=sx(side,STAIR_X1-.010,OPEN_OUT)
    g.box(TAG+label+"侧贴广场起步板","walk",x0,x1,CLEAR_Y0,CLEAR_Y1,LOW-.124,GRADE)
    for i in range(COUNT):
        b=STAIR_X1-i*RUN;a=b-RUN
        t=GRADE-(i+1)*RISE
        x0,x1=sx(side,a-.007,b+.003)
        g.box(TAG+label+"侧下行梯步承托","core",x0,x1,CLEAR_Y0,CLEAR_Y1,LOW-.125,t-.025)
        g.box(TAG+label+"侧下行梯步踏面","walk",x0,x1,CLEAR_Y0+.009,CLEAR_Y1-.009,t-.026,t)
        # Stair faces and nose point toward the B landing (the inside),
        # opposite the main entrance's upward run.
        x0,x1=sx(side,a-.016,a+.023)
        g.box(TAG+label+"侧下梯浅色踏鼻","nose",x0,x1,CLEAR_Y0+.024,CLEAR_Y1-.024,t-.031,t+.001)
        x0,x1=sx(side,a-.008,a+.011)
        g.box(TAG+label+"侧鼻口阴缝","band",x0,x1,CLEAR_Y0+.024,CLEAR_Y1-.025,t-.075,t-.030)
    x0,x1=sx(side,OPEN_IN,OPEN_OUT)
    # The wells are open to the sky/glass canopy. No B-level inner room
    # or unseen lower entrance door is generated.
    g.box(TAG+label+"侧面向庭院的梯井挡墙","base",x0,x1,CLEAR_Y1,YI,LOW-.164,GRADE-.011)
    g.box(TAG+label+"侧靠楼的阶下实墙","inner",x0,x1,YO,CLEAR_Y0,LOW-.167,GRADE-.011)
    g.box(TAG+label+"侧庭院边石压条","walk",x0,x1,CLEAR_Y1-.023,YI,GRADE-.031,GRADE+.040)
    g.box(TAG+label+"侧下部墙水平窄缝","core",x0,x1,CLEAR_Y1-.005,CLEAR_Y1+.007,LOW+.256,LOW+.273)
    for u in (8.31,9.16,13.91,15.92,16.63):
        a,b=sx(side,u-.005,u+.006)
        g.box(TAG+label+"侧挡墙竖向薄分缝","band",a,b,CLEAR_Y1-.009,CLEAR_Y1+.010,LOW+.053,GRADE-.059)
def _guards(g,side,label):
    # Public silver guard runs along the lawn/plaza edge, as photographed.
    # Keep an access gap on the OUTER end; rail must not cap the top step.
    first,last=7.859,16.66
    parts=9
    y=3.466
    top=GRADE+.906
    for i in range(parts+1):
        x=side*(first+(last-first)*i/parts)
        g.rod(TAG+label+"侧下井沿水平银栏立柱","rail",(x,y,GRADE+.032),(x,y,top),.023,8)
        a,b=sorted((x-.072,x+.072))
        g.box(TAG+label+"侧下井沿栏杆底片","core",a,b,y-.051,y+.054,GRADE+.039,GRADE+.062)
    for z in (top-.014,top-.139,GRADE+.131):
        g.rod(TAG+label+"侧沿广场横护栏","rail",(side*first,y,z),(side*last,y,z),.019,8)
    for i in range(parts*5):
        x=side*(first+(last-first)*(i+.5)/(parts*5))
        g.rod(TAG+label+"侧照片细银竖栏","rail",(x,y,GRADE+.135),(x,y,top-.138),.012,6)
    # Distinct sloped inner handrail. Its elevation follows real editable
    # treads and does not depend on the outdoor safety rail.
    y=.937
    for i in (0,3,6,9,12):
        x,_,z=step_xyz(side,i,y=y)
        g.rod(TAG+label+"侧坡栏下脚","slope",(x,y,z+.006),(x,y,z+.883),.023,8)
    x,z0=side*(STAIR_X1+.016),GRADE
    w,z1=side*(STAIR_X0-.070),LOW
    g.rod(TAG+label+"侧贴楼下行斜扶手","slope",(x,y,z0+.920),(w,y,z1+.870),.032,10)
    g.rod(TAG+label+"侧斜扶手低端短平收口","slope",(w,y,z1+.870),(side*(STAIR_X0-.602),y,z1+.870),.028,8)
    g.rod(TAG+label+"侧平台扶手收脚","slope",(side*(STAIR_X0-.604),y,z1+.014),(side*(STAIR_X0-.604),y,z1+.865),.024,8)

def grade_surfaces(scene):
    top=scene.objects[GROUND]
    foundation=scene.objects.get(MODEL_BASE)
    assert top.type=="MESH"
    depths=[(top.matrix_world@v.co).z for v in top.data.vertices]
    assert max(depths)-min(depths)<.00010
    if foundation:
        assert foundation.type=="MESH"
        # The found slab's top is 80 mm below the OSM surface in this
        # courtyard. Cut it locally through the stair horizon; its deeper
        # extent is irrelevant and remains as model support if present.
    return (top,foundation) if foundation else (top,)


def apply_dorm19_b1_side_stairs(scene,parent,layers=None):
    assert bpy.data.collections.get(SCOPE) is None and HALF_WIDTH<OPEN_IN
    r=root_of(scene);v=scene.view_layers[0];v.update();f=frame(r)
    surfaces=grade_surfaces(scene)
    ground=surfaces[0]
    assert abs((ground.matrix_world@ground.data.vertices[0].co).z-GRADE)<.00011
    c=bpy.data.collections.new(SCOPE);(parent or scene.collection).children.link(c)
    materials={k:mat(*values) for k,values in MATERIALS.items()}
    for k,m in materials.items():m.name=TAG+MATERIALS[k][0]
    b=Parts(f,c,r,materials)
    for side,label in ((-1,"西"),(1,"东")):_bed(b,side,label);_guards(b,side,label)
    pieces=b.flush()
    knife=pieces[BLADE];knife.hide_render=True;knife.display_type="WIRE";knife.hide_set(True,view_layer=v)
    for ground_host in surfaces:
        cut=ground_host.modifiers.new(CUT,"BOOLEAN")
        cut.operation="DIFFERENCE";cut.solver="EXACT";cut.use_hole_tolerant=True;cut.object=knife
    c["依据"]="\n".join(EVIDENCE)
    c["实景识别"]="用户现场纠正：南门两侧是下到B层的楼梯；校方076两侧斜扶手分别向中下降，前面银色栏杆为开口护边，正中八阶仍上行。"
    c["精度边界"]="13踏、约2.018m下落和各边界都是可复现视觉估配；看不见的B层门和室内不生成。模型不是施工图。"
    c["落空切层"]=len(surfaces)
    c["不影响"]="地表和场景底板（存在时）仅开两小井；不挪正门八阶、正门相邻窗、柱或屋檐。禁用这一刀+隐藏本集合恢复原地坪。"
    v.update()
    return c
