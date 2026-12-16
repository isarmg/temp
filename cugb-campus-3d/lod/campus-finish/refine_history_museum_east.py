"""B065 museum, East cladding geometry derived from official panoramas."""
from mathutils import Matrix, Vector
from refine_history_museum import Face, UP, camera, collection, field, materials

TITLE="13E · B065 校史馆 | 东立面"
VIEW_NAMES={"museum-east":"东立面与双门"}
URL="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7"
SOURCES=((63820777,"r","058/r"),(63820776,"l","057/l"),(63820776,"b","057/b"))
# Fractional wall stations from south to north, from the site perspective.
STRIPS=((.156,.200,"door"),(.244,.264,"slit"),(.362,.413,"wide"),
        (.689,.751,"door"),(.820,.861,"slit"))
LOW,MID,TOP=3.42,7.29,11.33

def refine_history_museum_east(scene,parent,data):
    root,=[o for o in scene.objects if o.get("档案编号")=="B065"]
    if root.get("地图ID")!="w980542746" or not root.get("西立面馆名") or root.get("东立面依据"):
        raise ValueError("Apply one B065 east overlay after the existing museum west module")
    lot=next(b for b in data["buildings"] if b["archive_code"]=="B065")
    f=Face(root,lot)
    f.a=Vector((*f.ring[1],0)); f.end=Vector((*f.ring[0],0))
    f.length=(f.end-f.a).length; f.t=(f.end-f.a).normalized(); f.n=f.t.cross(UP)
    f.pose=Matrix((f.t,-f.n,UP)).transposed().to_4x4()
    f.pose.translation=f.a
    assert 36.60<f.length<36.65 and f.n.x>.99
    col=collection(TITLE,parent)
    for mat,face,station in SOURCES:
        col[station]=f"{URL}/{mat}/imgs/mobile_{face}.jpg"
    col["模型依据"]="校方 2023 校园全景；位置、尺度与分缝均为对照估值，不是测绘。"
    col["未确认"]="北南两面完整分格、屋面与室内，不由东面反推。"
    root["东立面依据"]="校方全景 058/r、057/l、057/b"
    m=materials()
    def u(x): return f.length*x
    f.batch(collection("B065 · 东面石板分格与分层带",col))
    breaks=sorted({0.,1.,*(s for a,b,k in STRIPS for s in (a,b))})
    for a,b in zip(breaks,breaks[1:]):
        if any(x<=(a+b)/2<=y for x,y,_ in STRIPS):
            continue
        for j,(lo,hi) in enumerate(((LOW+.05,MID-.05),(MID+.05,TOP))):
            zs=[lo+(hi-lo)*i/5 for i in range(6)]
            field(f,m,"东立面上部",u(a),u(b),.121,zs,max(1,round(u(b-a)/.66)),j)
        for z in (LOW,MID):
            f.panelbox("东面深灰分层带",m["trim"],u(a),u(b),.006,.122,z-.048,z+.048)
    for a,b in ((0.,STRIPS[0][0]),(STRIPS[0][1],STRIPS[2][0]),(STRIPS[3][1],1.)):
        zs=[.075+(LOW-.124)*i/5 for i in range(6)]
        field(f,m,"东立面下部",u(a),u(b),.121,zs,max(1,round(u(b-a)/.66)))
    f.flush()

    f.batch(collection("B065 · 东面五组竖窗与连续下窗",col))
    def pane(deck,a,z,b,label,columns,rows):
        h,w=z-deck,b-a
        for j in range(columns):
            sa,sb=a+w*j/columns,a+w*(j+1)/columns
            for k in range(rows):
                t,p=deck+h*k/rows,deck+h*(k+1)/rows
                f.panelbox(label+" · 可编辑玻璃",m["glass"],sa+.021,sb-.021,.041,.058,t+.021,p-.021)
        for j in range(columns+1):
            x=a+w*j/columns
            f.panelbox(label+" · 窗柱",m["metal"],x-.023,x+.023,.011,.088,deck,z)
        for j in range(rows+1):
            y=deck+h*j/rows
            f.panelbox(label+" · 横框",m["metal"],a,b,.011,.09,y-.025,y+.025)

    for i,(a,b,k) in enumerate(STRIPS,1):
        pane(LOW+.05,u(a),TOP-.021,u(b),f"东竖窗{i}",2 if k=="wide" else 1,8)
        if k=="door":
            pane(.201,u(a),LOW-.075,u(b),f"东门{i}",2,2)
    a,b=u(STRIPS[2][0]),u(STRIPS[3][0])-.015
    pane(.206,a,1.71,b,"东面底层连续窗下",16,1)
    pane(1.71,a,LOW-.11,b,"东面底层连续窗上",16,1)
    f.flush()

    f.batch(collection("B065 · 东面两座玻璃小雨篷及门槛",col))
    for i,(a,b,k) in enumerate(STRIPS,1):
        if k!="door":
            continue
        a,b=u(a)-.24,u(b)+.24
        f.panelbox(f"东口{i} · 石质门槛",m["pad"],a,b,.042,.44,.049,.187)
        f.panelbox(f"东口{i} · 雨篷灰色边框",m["arm"],a,b,.96,1.02,3.15,3.21)
        f.panelbox(f"东口{i} · 浅灰玻璃片",m["door"],a,b,.09,.96,3.191,3.213)
        for j in range(3):
            x=a+(b-a)*j/2
            f.panelbox(f"东口{i} · 雨篷窄支撑梁",m["arm"],x-.026,x+.026,.025,1.,3.139,3.187)
    f.flush()
    cams=collection("B065 · 东面实景比对机位",col)
    return {"museum-east":camera(cams,"校史馆 · 东立面与双门",
                                  Vector((180,195,2.55)),
                                  f.point(.48*f.length,0,5.36),21.)}
