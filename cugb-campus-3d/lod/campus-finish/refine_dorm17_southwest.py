"""Reproducible southwest tower of B021, preserving existing grade and steps."""
import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_dorm17_east import PREFIX,frame as dorm_frame,read_layers
from refine_dorm17_north import get_mats,root_of
from refine_dorm19_arcades import geometry_signature
from refine_priority_dorms import attach_meshes,dependencies,pane

SCOPE="21g · 学17楼 · 西南灰塔与低位收顶"
B="西南灰塔 · "
FACES=(7,8)
OLD_SCOPES=("B021 · 西南灰色折角 2","B021 · 西南灰色折角 3")
MASK="可逆切出西南灰塔低屋顶"
CUTTER=B+"收顶刀体（不渲染）"
KEEP_LOW=("深灰基座","灰角底部可见玻璃","折角石踏步")
TOP=42.05
BASE=4.75
SHADOW_GAPS=((9.11,15.06),(27.06,32.84))
# Visible runs of three rows above high band, below it, and one near the lower base.
WINDOWS=(6.58,17.27,20.56,23.85,34.10,37.16,40.07)
OFFICIAL="https://www.cugb.edu.cn/xyfg2/39116.jhtml"
EVIDENCE=(OFFICIAL,)+tuple(f"{PREFIX}{s}/imgs/mobile_{f}.jpg"
                         for s,f in ((63820813,"r"),(63820813,"u"),(63820815,"r"),(63820816,"l")))
LIMITS=("原主轮廓可逆切除 i7/i8 共同折角上部，仅局部估算。低收顶和轻质防护玻璃依据096右097左；"
        "窗带与两层竖格栅依据094右上和097左，两侧窄窗不再沿灰核心通长重复。"
        "首层车辆后方门和台阶未实测，不重做；保留其余主屋顶、回墙、首层和道路。")


def frame(layers):
    _,fs=dorm_frame(layers)
    a,b=[fs[i] for i in FACES]
    o=a.p(0.,0.,0.)
    assert (o-b.p(b.w,0.,0.)).length<.0001 and 5.75<a.w<5.77 and 6.41<b.w<6.42
    assert abs(a.v.dot(b.v))<.02 and a.n.y<-.999 and b.n.x<-.999
    return a,b,o


def colors(noise):
    m=get_mats()
    palette={
        "core":("学17西南蓝灰石质板面","777b83","9397a1",.78,8,177,.0026),
        "rib":("学17西南折角横肋灰铝","626973","858e98",.49,8,168,.002,.24),
        "shade":("学17西南深灰回槽","484b50","626875",.78,8,155,.0026),
        "light":("学17西南格栅淡银青","aeb5b7","d0d4cf",.46,9,161,.001,.21),
        "edge":("学17西南窄窗石边","9fa4ad","b7b9bf",.76,8,140,.002),
        "floor":("学17西南灰塔低平台","969187","b4b0a2",.86,8,150,.0024),
        "guard":("学17西南顶护栏浅反光玻璃","7d9aa6","a2bec9",.19,5,145,.001,.02),
        "cavity":("学17西南顶西南灰塔后方赭砖内折墙","946141","b48058",.82,8,171,.0024),
    }
    m.update({k:noise(*v) for k,v in palette.items()})
    bsdf=next(n for n in m["guard"].node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    bsdf.inputs["Transmission Weight"].default_value=.87
    bsdf.inputs["IOR"].default_value=1.43
    return m


def exact_cutter(col,root,a,b,o,m):
    if root.modifiers.get(MASK):
        raise RuntimeError("West corner cutter already present")
    def p(x,y,z):
        return o+x*a.v-y*b.v+Vector((0,0,z))
    outline=((-1.35,-1.35),(a.w-.158,-1.35),(a.w-.158,b.w-.168),(-1.35,b.w-.168))
    vs=[tuple(p(x,y,z)) for z in (TOP,52.33) for x,y in outline]
    qs=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh=bpy.data.meshes.new(CUTTER)
    mesh.from_pydata(vs,[],qs)
    mesh.update()
    mesh.materials.append(m["floor"])
    mesh.materials.append(m["cavity"])
    for face in mesh.polygons:
        face.material_index=0 if face.index in (0,1) else 1
    cutter=bpy.data.objects.new(CUTTER,mesh)
    col.objects.link(cutter)
    cutter.hide_render=True
    cutter.display_type="WIRE"
    cutter.hide_set(True)
    cutter["作用"]="关闭 B021 的此布尔修改器即可恢复原单一平顶"
    cut=root.modifiers.new(MASK,"BOOLEAN")
    cut.operation="DIFFERENCE"
    cut.solver="EXACT"
    cut.material_mode="TRANSFER"
    cut.object=cutter
    return cutter


def external_faces(a,b,o,g,m):
    common=a.n+b.n
    # Edge plane anchors stay on the old footprint; 0.52m is a visible projection estimate.
    for i,f in enumerate((a,b)):
        c0=(i==0)
        def u(t):
            return t if c0 else f.w-t
        def box(label,mat,t,*rest):
            f.box(g,B+label,m[mat],u(t),*rest)
        w=f.w
        box("灰翼连续板背","shade",w*.5,.076,(TOP+BASE)/2,w-.025,.172,TOP-BASE-.02)
        for lo,hi in SHADOW_GAPS:
            box("真实间缝内侧暗墙","shade",w*.50,.132,(lo+hi)/2,w-.037,.08,hi-lo)
            # At the elbow the glass and bars sit on a distinct bay in front of the recess.
            pane(f,g,m,B+"格栅后折角玻璃",u(.73),.245,(lo+hi)/2,1.31,hi-lo-.16,"glass2",2)
            for t in range(1,int(w/.119)):
                rr=t*w/int(w/.119)
                box("折角真实细竖格条","light",rr,.416,(lo+hi)/2,.029,.046,hi-lo-.023)
            for h in (lo+.021,lo+(hi-lo)*.335,lo+(hi-lo)*.670,hi-.023):
                box("格栅横向浅铝连接","light",w*.5,.435,h,w-.054,.052,.057)
            box("格栅下挑檐浅色底板","floor",w*.5,.235,lo-.040,w-.014,.53,.109)
            box("格栅上挑檐侧折","rib",w*.5,.235,hi+.046,w-.014,.53,.109)
        spans=((BASE,SHADOW_GAPS[0][0]),(SHADOW_GAPS[0][1],SHADOW_GAPS[1][0]),(SHADOW_GAPS[1][1],TOP))
        for l,r in spans:
            r-=.003
            wing_from=1.52
            box("灰侧翼带正立面板","core",(w+wing_from)*.5,.196,.5*(l+r),w-wing_from-.024,.284,r-l)
            box("转角连续金属带背","rib",wing_from*.5,.292,.5*(l+r),wing_from-.03,.481,r-l)
            for z in WINDOWS:
                if not l+.63<z<r-.64:
                    continue
                pane(f,g,m,B+"转角青蓝玻璃窗带",u(.786),.535,z,1.442,1.192,"glass2",2)
                for k in range(6):
                    box("转角窗下银灰六横线","rib",.783,.579,z-.655-k*.13,1.486,.053,.035)
                for t in (2.09,3.30,4.49):
                    if t+.29>w: continue
                    pane(f,g,m,B+"侧灰翼三独立窄窗",u(t),.359,z,.445,1.001,"glass" if i else "glass2",1)
                    box("侧翼小窗石下沿","edge",t,.384,z-.544,.537,.178,.08)
        box("顶层灰石平冠","floor",w*.5,.164,TOP-.084,w-.014,.366,.158)
        # A single low rooftop glass guard with posts, kept below neighboring main roof.
        box("低冠顶玻璃护屏","guard",w*.5,.213,TOP+.633,w-.08,.041,.99)
        for h in (TOP+.176,TOP+1.117):
            box("顶玻璃护边上下银条","light",w*.5,.231,h,w-.07,.074,.073)
        for j in range(6):
            box("玻璃护边银色立挺","light",.077+(w-.154)*j/5,.238,TOP+.64,.048,.076,1.005)
    def wrap(label,mat,z,d,t,h):
        join=o+common*d
        for f in (a,b):
            ray=o+f.n*d
            g.between(B+label,m[mat],Vector((ray.x,ray.y,z)),Vector((join.x,join.y,z)),t,h)
    for lo,hi in ((BASE,SHADOW_GAPS[0][0]),(SHADOW_GAPS[0][1],SHADOW_GAPS[1][0]),(SHADOW_GAPS[1][1],TOP)):
        wrap("连续灰铝角缝衬板","rib",.5*(lo+hi),.510,.051,hi-lo)
    for z in WINDOWS:
        t=o+common*.549
        wrap("转角折面连缀真玻璃","glass2",z,.547,.031,1.178)
        wrap("转角折面上银边","rib",z+.610,.568,.043,.049)
        wrap("转角折面下银边","rib",z-.607,.568,.041,.049)
        for k in range(6):
            wrap("转角窗下连续转弯六横线","rib",z-.655-k*.13,.580,.045,.035)
        g.box(B+"转角实心接缝窄框",m["frame"],float(t.x),float(t.y),z,.067,.067,1.273,a.theta)
    for lo,hi in SHADOW_GAPS:
        t=o+common*.417
        for z in (lo+.021,lo+(hi-lo)*.335,lo+(hi-lo)*.670,hi-.023):
            wrap("折角格栅横连银边","light",z,.431,.051,.057)
        for f in (a,b):
            for d in (.110,.214,.319):
                p=o+f.n*.417+(common-f.n)*d
                g.box(B+"转弯处细立格栅",m["light"],p.x,p.y,.5*(lo+hi),.033,.044,hi-lo,a.theta)
        g.box(B+"格栅折角竖向合缝",m["light"],float(t.x),float(t.y),.5*(lo+hi),.079,.079,hi-lo,a.theta)
    t=o+common*.216
    wrap("顶护屏接角玻璃","guard",TOP+.633,.215,.053,.990)
    for z in (TOP+.176,TOP+1.117):
        wrap("顶玻璃护边转角银条","light",z,.231,.074,.074)
    g.box(B+"低冠玻璃转角柱",m["light"],float(t.x),float(t.y),TOP+.643,.074,.074,1.033,a.theta)


def apply_dorm17_southwest(scene,parent,layers):
    assert not bpy.data.collections.get(SCOPE)
    scene.view_layers[0].update()
    a,b,o=frame(layers)
    root=root_of(scene)
    old=[z for name in OLD_SCOPES for z in bpy.data.collections[name].objects]
    keep=tuple(z for z in old if z.name.startswith(KEEP_LOW))
    other=tuple(z for z in old if z not in keep)
    assert len(keep)>=9 and len(other)>=18 and all(z.parent==root for z in old)
    collection,batches,noise,_=dependencies()
    col=collection(SCOPE,parent or scene.collection)
    col["格栅与屋顶证据"]="\n".join(EVIDENCE)
    col["范围估值"]=LIMITS
    col["保留西南首层对象"]=len(keep)
    col["可逆隐藏旧西南上区对象"]=len(other)
    col["原体量签名"]=geometry_signature(root)
    materials=colors(noise)
    exact_cutter(col,root,a,b,o,materials)
    for q in other:
        q.hide_render=q.hide_viewport=True
    g=batches(col)
    external_faces(a,b,o,g,materials)
    attach_meshes(g,root)
    return col

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scope_layers",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    col=apply_dorm17_southwest(bpy.context.scene,None,read_layers(args.scope_layers))
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()),compress=True)
    print("DORM17_SW",len(col.objects),col["保留西南首层对象"])
