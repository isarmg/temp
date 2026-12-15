"""B012 street-facing north composition: two glass wings, recessed brick/glazed middle."""
from __future__ import annotations
import bpy
from refine_priority_dorms import attach_meshes, dependencies, pane, suppress_generic
from refine_dorm19_arcades import _surface, geometry_signature, root_of

SCOPE="23d · 学19楼 · 成府路北立面"
ARCHIVE="w244249222"
FRONT_IDS={11:"西翼北面",1:"中央退进北墙",3:"东翼北面"}
PANO="https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/63820808/imgs/mobile_l.jpg"
WINTER="https://cdn1.kybimg.com/docs/jpg/01/1213cd796f9c1dd2.jpg"
WINTER_PAGE="https://yz.kaoyan.com/cugb/zixun/13/378339/index_13.html"
VIEWS={"dorm19-street-north":("学19楼 · 成府路侧两端玻璃幕墙",(154,353.4,13.8),(186,320.2,24.3),24)}
Z0=-.027
ZTOP=44.75

def frames(data):
    _,_,_,Front=dependencies()
    row,=[b for b in data["buildings"] if b["key"]==ARCHIVE and b["archive_code"]=="B012"]
    ring=row["polygon"][0]
    fs=[Front(v,u) for u,v in zip(ring,ring[1:]+ring[:1])]
    assert len(fs)==12 and all(fs[i].n.y>.999 for i in FRONT_IDS)
    return fs

def mats():
    names={
        "wall":"学19 暖红细砖", "strip":"学19 红砖细柱", "slab":"学19 浅色水平带",
        "stone":"学19 首层暗石基座","frame":"学19 白色铝窗框",
        "glass":"学19 阳台蓝灰窗玻璃","glass2":"学19 浅青变化玻璃",
        "bar":"学19 暗灰栏杆","dark":"学19 开敞阳台阴影",
    }
    names["strip"]="学19 暖红细砖"
    return {key:bpy.data.materials[name] for key,name in names.items()}

def face_base(f,g,m):
    f.box(g,"学19北 · 暖橙墙身",m["wall"],f.w/2,.054,(ZTOP+Z0)/2,f.w,.133,ZTOP-Z0)
    f.box(g,"学19北 · 深灰石材勒脚",m["stone"],f.w/2,.118,1.53,f.w,.212,3.12)
    f.box(g,"学19北 · 藏入上沿",m["bar"],f.w/2,.12,44.58,f.w,.247,.111)

def wing_range(f,i):
    return (.68,12.05) if i==11 else (f.w-12.11,f.w-.62)

def wing(f,g,m,i):
    a,b=wing_range(f,i)
    w=b-a;u=(a+b)/2
    zlo,zhi=.65,44.42
    # Dark backing is behind the glass, not a painted window. Return strips
    # are shallow only, not new volumes outside the footprint.
    f.box(g,"学19北翼 · 幕墙暗背及侧框",m["bar"],u,.164,(zlo+zhi)/2,w+.19,.314,zhi-zlo)
    for u0 in (a,b):
        f.box(g,"学19北翼 · 幕墙侧竖灰边",m["bar"],u0,.365,(zlo+zhi)/2,.207,.318,zhi-zlo)
    floors=[zlo,3.22,6.44,9.66,12.88,16.10,19.32,22.54,25.76,28.98,32.20,35.42,38.64,41.86,zhi]
    for k,(lo,hi) in enumerate(zip(floors,floors[1:])):
        cap=.135 if k!=0 else .111
        f.box(g,"学19北翼 · 通长深色楼际压边",m["bar"],u,.410,hi-.08,w+.23,.252,cap)
        p=w/6
        for j in range(6):
            x=a+p*(j+.5)
            mid=lo+(hi-lo)*(.42 if (k+j)%4!=2 else .53)
            for l,(v0,v1) in enumerate(((lo+.075,mid),(mid,hi-.159))):
                material="glass2" if (j+3*k+l)%7 in (1,4,5) else "glass"
                f.box(g,"学19北翼 · 蓝灰独立玻璃板",m[material],x,.353,(v0+v1)/2,p-.044,.053,v1-v0)
            f.box(g,"学19北翼 · 细横梃",m["frame"],x,.384,mid,p-.017,.037,.046)
        for j in range(1,6):
            x=a+p*j
            f.box(g,"学19北翼 · 细竖梃",m["frame"],x,.383,(lo+hi-.10)/2,.059,.047,hi-lo-.10)
    # A few pale sidelight windows on the brick next to the glass, without
    # extrapolating a lobby/door hidden by the perimeter wall in this view.
    x=(b+f.w)/2 if i==11 else a/2
    ww=min(2.28,(f.w-w)*.26)
    for k in range(12):
        z=5.60+k*3.13
        pane(f,g,m,"学19北翼 · 暖砖侧窗",x,.175,z,ww,1.57,"glass2",2)
    for z in (3.25,9.64,16.06,22.52,28.98,35.44,41.84):
        l,h=(b+.13,f.w-.03) if i==11 else (.03,a-.13)
        f.box(g,"学19北翼 · 淡灰水平砖线",m["slab"],(l+h)/2,.139,z,h-l,.097,.056)

def center(f,g,m):
    # Distinct low brick band with white punched windows and isolated dark louvres;
    # only upper band uses the projection/chequer of glazed bays.
    rng_start=.82
    p=(f.w-2*rng_start)/7
    for j in range(7):
        u=rng_start+(j+.5)*p
        for k,z in enumerate((1.86,4.85,8.10,11.27,14.49)):
            if j==3 and k in (1,2,3):
                w=p*.86
                f.box(g,"学19北中 · 矩形深灰百叶墙龛",m["bar"],u,.155,z,w,.131,2.51)
                for n in range(13):
                    f.box(g,"学19北中 · 百叶水平层片",m["dark"],u,.238,z-1.11+n*.182,w-.075,.078,.064)
            else:
                pane(f,g,m,"学19北中 · 低区白框多格窗",u,.197,z,p*.62,1.86 if k<1 else 1.72,
                     "glass2" if (j+k)%5==1 else "glass",2)
                f.box(g,"学19北中 · 白窗微挑底边",m["slab"],u,.212,z-.97,p*.65,.157,.081)
        for k in range(9):
            z=17.19+k*3.06
            bw=p*.78
            f.box(g,"学19北中 · 深色凸窗带",m["bar"],u,.253,z+1.12,bw+.14,.433,2.47)
            f.box(g,"学19北中 · 灰色薄凸窗台",m["bar"],u,.382,z+.065,bw+.22,.396,.158)
            pane(f,g,m,"学19北中 · 上区青灰封窗",u,.488,z+1.19,bw-.165,1.66,
                 "glass2" if (j+2*k)%5 in (1,2) else "glass",2)
            f.box(g,"学19北中 · 赭色竖间墙",m["wall"],u+p*.47,.169,z+1.28,.176,.285,2.56)
    # The central recess connects visually to the solid corner walls, without
    # guessing concealed subgrade rooms or a public doorway.
    f.box(g,"学19北中 · 上下带分界浅线",m["slab"],f.w/2,.143,16.62,f.w,.185,.137)

def apply_dorm19_street(scene,parent,data):
    if bpy.data.collections.get(SCOPE):raise RuntimeError("学19楼北立面已经存在")
    col_parent=parent or scene.collection
    scene.view_layers[0].update()
    root=root_of(scene)
    fs=frames(data)
    collection,Batches,_,_=dependencies()
    col=collection(SCOPE,col_parent)
    col["主要视角"]=PANO
    col["冬季异角互证"]=WINTER_PAGE+" · "+WINTER
    col["保留范围"]="只精修面向成府路的 11、1、3 段：两端幕墙及中央凹面。树与北侧界墙遮挡的地面门不可推断；不扩道路、不改南庭、回墙、地库或东西架空。"
    col["尺寸边界"]="格数、玻璃深度和百叶宽高为视觉估设，维持档案 44.75m。"
    col["原体量签名"]=geometry_signature(root)
    col["原北面示意窗组"]=suppress_generic(root,fs,set(FRONT_IDS))
    m=mats()
    for i,name in FRONT_IDS.items():
        g=Batches(collection("B012 · 成府路 · "+name,col))
        f=fs[i]
        face_base(f,g,m)
        center(f,g,m) if i==1 else wing(f,g,m,i)
        attach_meshes(g,root)
    return col

def check_dorm19_street(scene,data):
    v=scene.view_layers[0];v.update()
    deps=v.depsgraph
    r=root_of(scene);col=bpy.data.collections[SCOPE]
    fs=frames(data)
    assert geometry_signature(r)==col["原体量签名"] and len(r.data.vertices)==24
    assert abs(r["高度 m"]-44.75)<1.e-5 and len(col.children)==3
    from refine_dorm19_south_middle import SCOPE as LOWER_CENTRAL_ROOF
    roof_lowered=bpy.data.collections.get(LOWER_CENTRAL_ROOF) is not None
    counts={}
    street_probes=0
    absent_above_low_middle=0
    def probe(group,f,u,z,expected):
        nonlocal street_probes
        near,far=f.p(u,.77,z),f.p(u,0,z)
        ray=(far-near).normalized()
        hit=[]
        for name,mesh in group.items():
            if mesh is None:continue
            q=mesh.ray_cast(near,ray,.79)
            if q[0] is not None:hit.append((q[3],name))
        if expected is None:
            assert not hit,(u,z,"北中低屋面上不应残留旧高窗",sorted(hit)[:3])
        else:
            assert hit and min(hit)[1].startswith(expected),(u,z,expected,sorted(hit)[:3])
            street_probes+=1
    for i,name in FRONT_IDS.items():
        f=fs[i]
        batch=bpy.data.collections["B012 · 成府路 · "+name]
        assert all(o.type=='MESH' and o.parent==r for o in batch.objects)
        group={o.name:_surface(o,deps) for o in batch.objects}
        counts[name]=len(group)
        if i!=1:
            a,b=wing_range(f,i)
            for k in (0,2,4,5):
                for z in (1.31,10.8,25.12,43.11):
                    probe(group,f,a+(b-a)*(k+.54)/6,z,"学19北翼 · 蓝灰独立玻璃板")
        else:
            for j in (0,1,5,6):
                u=.82+(f.w-1.64)*(j+.47)/7
                for z in (4.97,18.40,30.63):
                    probe(group,f,u,z,"学19北中 · "+("低区白框多格窗" if z<10 else "上区青灰封窗"))
                if roof_lowered:
                    # Original north-center geometry no longer rises to the wings.
                    for z in (34.27,36.92,40.84,42.92,44.744):
                        probe(group,f,u,z,None)
                        absent_above_low_middle+=1
                else:
                    probe(group,f,u,42.92,"学19北中 · 上区青灰封窗")
            for z in (4.81,8.06,11.23):
                probe(group,f,f.w/2,z,"学19北中 ·")
    return dict(mesh_groups=counts,street_glass_rays=street_probes-3,louvre_probes=3,raw_footprint_points=12,
                absent_above_low_middle=absent_above_low_middle)
