"""B059 学2楼 · September 2026's north wall only."""
ARTICLE="https://hqjt.cugb.edu.cn/c/2026-09-04/856787.shtml"
PHOTO="https://hqjt.cugb.edu.cn/upload/resources/image/2026/09/08/314450.jpg"
GROUP="学2楼 B059 · 2026北立面"
EDGE=((113.132,261.928),(58.333,260.257))
# Station along the north wall from east to west, not a uniform grid or survey.
WINDOWS=(1.57,4.38,8.55,11.32,15.32,19.12,22.55,25.87,29.61,33.13,36.35,39.89,43.14,46.40,50.02,53.00)
PORTALS=((15.79,4.79),(46.23,4.58))

def skirting_spans(L):
    a=0
    for center,w in PORTALS:
        yield a,center-w/2
        a=center+w/2
    yield a,L

def apply_b059_north(scene,parent,data):
    import bpy
    from build_blender import collection
    from build_east_gate import Batches,noise_mat
    from refine_east_pair import attach,materials
    from refine_teaching_1 import Front,condenser
    assert GROUP not in bpy.data.collections
    entry=next(b for b in data["buildings"] if b["archive_code"]=="B059")
    assert entry["key"]=="w743552440"
    poly=entry["polygon"][0]
    assert (tuple(poly[0]),tuple(poly[5]))==EDGE
    e=Front(*EDGE)
    assert e.n.y>.99 and 54.82<e.w<54.84
    root=next(o for o in scene.objects if o.get("档案编号")=="B059" and o.get("地图ID")==entry["key"])
    h=max((root.matrix_world@v.co).z for v in root.data.vertices)
    if not 9.65<h<9.90:
        raise ValueError("B059 layer must follow 2026 east-pair baseline")
    c=collection(GROUP,parent)
    c["照片"]=PHOTO
    c["边界"]="只补东北角向西的长墙；牌位、远端、东墙与路面不另推。"
    g=Batches(c)
    m=materials(noise_mat)
    m["portal"]=noise_mat("学2北门灰石","838383","a5a5a2",.80,10,154,.003)
    m["brick_n"]=noise_mat("学2北墙 · 暖深红新漆","963d29","ab4935",.83,10,153,.002)
    m["grey_film"]=noise_mat("学2低窗遮蔽灰玻璃","777e7e","9ba3a0",.46,10,152,.001)
    m["entry_dk"]=noise_mat("学2门口阴影","303438","414349",.82,9,152,.001)
    m["joint"]=noise_mat("学2灰石间缝","737473","7c7e7b",.88,10,150,.001)
    # Clearance above the connected portal recess; this skin does not cut the structural root.
    for a,b in skirting_spans(e.w):
        e.box(g,"北墙 · 红砖饰壳",m["brick_n"],(a+b)/2,.036,4.92,b-a,.072,9.72)
        e.box(g,"北墙 · 浅灰勒脚",m["edges"],(a+b)/2,.115,.34,b-a,.153,.68)
    for x,w in PORTALS:
        e.box(g,"北墙 · 门楣上方红砖",m["brick_n"],x,.036,7.09,w,.072,5.38)
    e.box(g,"北檐 · 浅檐底",m["eaves"],e.w/2,.22,h-.14,e.w,.51,.17)
    e.box(g,"北檐 · 深灰檐沿",m["roof"],e.w/2,.28,h-.012,e.w,.60,.115)
    # Photograph shows two grey surround slabs, with the original openings still in place.
    for x,w in PORTALS:
        jamb=.64
        for side in (-1,1):
            u=x+side*(w-jamb)/2
            e.box(g,"北门 · 灰石侧垛",m["portal"],u,.21,1.67,jamb,.43,3.34)
            for z in (.66,1.35,2.03,2.71):
                e.box(g,"北门 · 石板分缝",m["joint"],u,.428,z,jamb,.012,.012)
        e.box(g,"北门 · 灰石门楣",m["portal"],x,.21,3.82,w,.43,.96)
        e.box(g,"北门 · 暗退入开口",m["entry_dk"],x,.025,1.96,w-2*jamb,.048,3.24)
        # Old panoramas show stepped approaches; no guessed door leaves or sign lettering.
        for j in range(3):
            d=1.13-.25*j; rise=.135*(j+1)
            e.box(g,"北门 · 三级石阶",m["portal"],x,d/2,rise/2,w+.22,d,rise)
    for j,x in enumerate(WINDOWS):
        for level,z in enumerate((2.18,5.12,8.19)):
            crossing=any(abs(x-p)<w/2+.29 for p,w in PORTALS)
            if level==0 and crossing:
                continue
            w=1.06 if crossing and level==1 else 1.48
            ht=1.57 if level==2 else 1.73
            e.box(g,"北窗 · 深窗沿",m["opening"],x,.074,z,w+.10,.078,ht+.11)
            pane=m["grey_film"] if level==0 else m["glass"]
            e.box(g,"北窗 · 灰蓝玻璃",pane,x,.12,z,w,.031,ht)
            for du in (-w/2,.04,w/2):
                e.box(g,"北窗 · 银白竖框",m["frame"],x+du,.148,z,.052,.069,ht+.068)
            for dz in (-ht/2,ht*.26,ht/2):
                e.box(g,"北窗 · 银白横框",m["frame"],x,.15,z+dz,w+.07,.073,.049)
            e.box(g,"北窗 · 浅色窗眉",m["eaves"],x,.162,z+ht/2+.087,w+.19,.19,.092)
            e.box(g,"北窗 · 红砖浅窗台",m["brick_n"],x,.144,z-ht/2-.064,w+.18,.225,.09)
    for x in (.25,10.3,24.6,38.08):
        e.tube(g,"北墙 · 浅色雨落管",m["frame"],(x,.31,.42),(x,.31,h-1.24),.036)
        e.tube(g,"北墙 · 浅色雨落管弯头",m["frame"],(x,.31,h-1.24),(x+.23,.45,h-.12),.036)
    # Only the clearly resolved eastern stacks; do not turn obscured units into a grid.
    for x in (3.29,10.04,17.54,24.15):
        for z in (2.47,3.19,5.36,6.08,8.34,9.06):
            if x==17.54 and z<3.3:
                continue
            condenser(e,g,m,x,z,"北墙 · 可辨外机")
    attach(g,root)
    return c
