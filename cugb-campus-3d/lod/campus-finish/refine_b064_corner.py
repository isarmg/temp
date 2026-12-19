"""Photograph-anchored 2026 southeast return of 学1楼; no footprint or passage edits."""
GROUP="学1楼 B064 · 2026东南转角"
PHOTO="https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314449.jpg"
EAST=((116.900,203.427),(116.525,226.628))
SOUTH=((62.099,202.533),(116.900,203.427))
EAST_ROWS=((8.57,(6.2,9.3,12.9,17.0)),(5.40,(6.2,9.3,12.9,17.0)),(2.15,(6.2,)))
# Distances along south wall measured westward from the corner.
SOUTH_ROWS=((8.12,(1.2,2.9,4.8)),(5.08,(1.2,2.9,4.8)),(1.98,(1.2,2.9,4.8)))
PORTAL=12.1
VIEWS={"east1-southeast-2026":("学1楼 · 2026东南转角",(129.0,196.0,1.72),(113.0,209.2,5.90),24)}

def apply_b064_corner(scene,parent,data):
    import bpy
    from build_blender import collection
    from build_east_gate import Batches, noise_mat
    from refine_east_pair import attach, materials, window
    from refine_priority_dorms import hand_letters
    from refine_teaching_1 import Front, condenser
    b=next(a for a in data["buildings"] if a["archive_code"]=="B064")
    p=list(map(tuple,b["polygon"][0]))
    assert b["key"]=="w980542745" and (p[1],p[0])==EAST and (p[2],p[1])==SOUTH
    root=next(o for o in scene.objects if o.get("档案编号")=="B064" and o.get("地图ID")==b["key"])
    h=max((root.matrix_world@v.co).z for v in root.data.vertices); assert 9.65<h<9.90
    e,s=Front(*EAST),Front(*SOUTH); assert e.n.x>.99 and s.n.y<-.99
    c=collection(GROUP,parent)
    c["照片"]=PHOTO; c["范围"]="东南角；东面确见窗，南露出门套与近端窗；不动屋面和北通道。"
    g=Batches(c); m=materials(noise_mat)
    m["brick"]=noise_mat("学1东南 · 暖红面砖","9c3125","b84a32",.83,10,154,.003)
    m["stone"]=noise_mat("学1南门 · 灰石门套","808282","a2a39d",.84,10,157,.003)
    m["shade"]=noise_mat("学1南门 · 暗退入","2c3032","3a4044",.85,10,156,.002)
    m["blue"]=noise_mat("学1门牌 · 蓝底蓝字","145e99","2b7cb2",.64,10,160,.001)
    m["white"]=noise_mat("学1门牌 · 白底白字","d9dfda","f4f4ed",.65,10,160,.001)
    # Use the observed continuous brick finish across both wall planes,
    # but only put modeled openings where the photograph resolves them.
    for f in (e,s):
        a0,b0=(-.105,f.w) if f is e else (0,f.w+.105)
        f.box(g,"转角 · 暖红面砖",m["brick"],(a0+b0)/2,.058,4.87,b0-a0,.116,9.73)
        plinth=((a0,b0),) if f is e else ((a0,f.w-PORTAL-1.65),(f.w-PORTAL+1.65,b0))
        for q,r in plinth:
            f.box(g,"转角 · 浅灰勒脚",m["edges"],(q+r)/2,.107,.315,r-q,.102,.68)
            f.box(g,"转角 · 深红水平压线",m["brick"],(q+r)/2,.127,1.46,r-q,.14,.09)
        a1,b1=(-.235,f.w) if f is e else (0,f.w+.235)
        f.box(g,"转角 · 薄深灰檐沿",m["roof"],(a1+b1)/2,.185,h-.030,b1-a1,.41,.105)
        f.box(g,"转角 · 浅灰檐底",m["eaves"],(a1+b1)/2,.134,h-.132,b1-a1,.32,.126)
    for z,xs in EAST_ROWS:
        for x in xs: window(e,g,m,x,z,1.52,1.75 if 4<z<6 else 1.56)
    for z,xs in SOUTH_ROWS:
        for x in xs: window(s,g,m,s.w-x,z,1.38,1.44)
    # Gray outer slab, shaded interior and one visible low threshold. No unknown door leaf.
    u=s.w-PORTAL
    for t in (-1,1):
        s.box(g,"南门 · 灰石侧垛",m["stone"],u+t*1.34,.25,1.52,.58,.42,3.04)
    s.box(g,"南门 · 灰石高门楣",m["stone"],u,.25,3.40,3.27,.42,.72)
    s.box(g,"南门 · 暗退入面",m["shade"],u,.137,1.62,2.11,.023,2.92)
    s.box(g,"南门 · 落地浅石门槛",m["stone"],u,.44,.132,3.28,.88,.264)
    for f,u0,t in ((e,.36,1),(s,s.w-.22,-1),(e,11.15,1),(s,s.w-5.55,-1)):
        f.tube(g,"转角 · 浅色落水管",m["frame"],(u0,.190,.22),(u0,.190,8.95),.035)
        f.tube(g,"转角 · 落水管檐下折口",m["frame"],(u0,.190,8.95),(u0+t*.16,.38,h-.14),.035)
    for x,zs in ((2.04,(2.28,3.00,5.24,5.96,8.32,9.03)),(3.88,(2.27,3.0,5.23,5.95)),(6.11,(2.25,4.95,5.68,8.05))):
        for z in zs: condenser(s,g,m,s.w-x,z,"南墙 · 可辨外机")
    # Legible Chinese and number only; do not guess the crest or small print.
    px,pz=1.32,6.83
    e.box(g,"东面 · 楼牌白底",m["white"],px,.135,pz,1.20,.047,.46)
    e.box(g,"东面 · 楼牌蓝底",m["blue"],px-.15,.168,pz+.035,.89,.025,.31)
    hand_letters(e,g,m,"学1楼",px-.54,pz-.053,.18,.184,"white")
    hand_letters(e,g,m,"1",px+.308,pz-.140,.27,.168,"blue")
    attach(g,root)
    return c
