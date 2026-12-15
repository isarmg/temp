"""B009's recessed north façade seen from Miaoyuan, not the south entrance."""
import bpy
from refine_teaching_east import Edge
from build_east_gate import Batches,noise_mat

SCOPE="B009 · 淼园侧北凹面"
MARK="B009北凹面全景实证"
Z=(2.45,5.88,9.08,12.24)
N=18
W=(2.70,2.76,2.76,2.76)

def wall(layers):
    p=next(b for b in layers["buildings"] if b["archive_code"]=="B009")["polygon"][0]
    e=Edge(p[1],p[2],1)
    assert 68<e.l<70 and e.ny>.99
    return e

def window_center(e,i):
    return .40+(e.l-.80)*(i+.5)/N

def material(k,c,r=.61,metallic=0):
    m=bpy.data.materials.new("教2北 · "+k)
    m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value=(*c,1);p["Roughness"].default_value=r;p["Metallic"].default_value=metallic
    return m

def skirt(g,e,k,m,x,z,w,h):
    # Only the shallow bevel gets an inside gap; center is original pale infill.
    def cyc(w,h,cut):
        return [(-w/2+cut,-h/2),(w/2-cut,-h/2),(w/2,-h/2+cut),(w/2,h/2-cut),
                (w/2-cut,h/2),(-w/2+cut,h/2),(-w/2,h/2-cut),(-w/2,-h/2+cut)]
    outer=cyc(w,h,.114);inner=cyc(w-.144,h-.119,.087)
    vs=[e.p(x+u,d,z+v) for d,ring in [(.107,outer),(.195,outer),(.167,inner)] for u,v in ring]
    fs=[]
    for i in range(8):
        j=(i+1)%8
        fs.extend(((i,j,j+8,i+8),(i+8,j+8,j+16,i+16)))
    g.surf(k+" · 截圆角浅灰窗裙线",m,vs,fs)

def apply_teach2_north(scene,parent,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B009"]
    assert root["地图ID"]=="w171762556" and not root.get(MARK)
    e=wall(layers);L=e.l
    group=bpy.data.collections.new(SCOPE);parent.children.link(group)
    group["参照"]="068/6664850 b、r 与 067/6664851 b、l；淼园南缘两机位可见北侧双肩与连续凹墙。"
    group["控制"]="保留既有高度、足迹、其他三面与进出通行。规则中段窗距按图拟合，非全数测绘；北面短翼保留原貌。"
    m={
        "base":noise_mat("教2北 · 深灰板石","4a4e4d","626b69",.83,7,154,.004),
        "red":noise_mat("教2北 · 首层暖砖红","8b4c40","a76353",.87,6,175,.003),
        "pale":noise_mat("教2北 · 灰米浅板","b7b8a6","d0cdbb",.82,5,155,.003),
        "trim":material("浅灰窗裙与腰线",(.625,.632,.549),.77),
        "frame":material("暗灰墨色金属框",(.063,.083,.079),.44,.35),
        "glass":material("反树影灰蓝玻璃",(.094,.164,.207),.23,.12),
        "glass2":material("较暗活动窗扇",(.068,.117,.135),.29,.08),
        "reveal":material("灰黑窗内止口",(.095,.102,.090),.81),
        "joint":material("石基薄压缝",(.107,.132,.128),.86),
    }
    g=Batches(group)
    def cube(key,mat,x,d,z,w,dp,h):e.box(g,"教2北 · "+key,m[mat],x,d,z,w,dp,h)
    cube("连续深灰接地勒脚","base",L*.5,.055,.665,L-.018,.182,1.379)
    cube("首层暖砖连续墙","red",L*.5,.044,2.46,L-.020,.123,2.26)
    cube("浅灰上三层面","pale",L*.5,.045,9.38,L-.019,.127,11.13)
    cube("首层顶腰带","pale",L*.5,.135,3.67,L-.020,.197,.315)
    cube("连续顶檐见光板","pale",L*.5,.175,14.85,L-.020,.38,.225)
    for j in range(1,3):
        cube("勒脚浅水平缝","joint",L*.5,.147,.435*j,L-.030,.012,.012)
    for i in range(1,int(L/.85)):
        for j in range(3):
            p=.85*(i+.5*(j%2))
            if p>L-.02:continue
            cube("勒脚分块细缝","joint",p,.149,.220+j*.432,.011,.011,.419)
    for i in range(N):
        x=window_center(e,i);k=f"窗轴{i+1:02d}"
        if i%2==1 and i<N-1:
            div=(x+window_center(e,i+1))*.5
            cube("上部砖红细肋","red",div,.122,9.29,.58,.149,9.94)
        for j,z in enumerate(Z):
            w=W[j];h=1.53 if j==0 else 1.61
            win=f"{k}.{j+1}"
            cube(win+" · 暗窗洞线","reveal",x,.119,z,w+.105,.086,h+.097)
            cube(win+" · 蓝灰玻璃","glass",x-.237,.171,z,w-.48,.049,h-.038)
            cube(win+" · 活动扇蓝灰玻璃","glass2",x+w*.5-.23,.172,z,.47,.048,h-.038)
            for dx in (-w*.5,-.452,.49,w*.5):
                cube(win+" · 深灰竖梃","frame",x+dx,.214,z,.053,.078,h+.047)
            for zz in (-h*.5,.28,h*.5):
                cube(win+" · 深灰横梃","frame",x,.212,z+zz,w,.077,.053)
            if j!=0:
                cube(win+" · 窗台压口","trim",x,.174,z-h*.5-.071,w+.087,.185,.074)
            if 0<j<3:
                skirt(g,e,"教2北 · "+win,m["trim"],x,z-1.53,w-.070,.79)
    # Two observed dark vertical water lines at brick ribs; no wiring/door assumed.
    for i in (5,13):
        x=(window_center(e,i)+window_center(e,i+1))*.5+.125
        e.tube(g,"教2北 · 棕灰落水线",m["frame"],(x,.242,.121),(x,.242,14.71),.041,.041,10)
    bpy.context.view_layer.update()
    inv=root.matrix_world.inverted()
    objects=g.flush()
    for ob in objects:
        tr=ob.matrix_world.copy()
        ob.parent=root;ob.matrix_parent_inverse=inv;ob.matrix_world=tr
        ob[MARK]=True;ob["立面归属"]="B009"
    root[MARK]="067/068目视确认的北面回缩长墙；其他方向不改。"
    return {"window_rows":4,"photo_fit_window_axes":N,"editable_meshes":len(objects),"wall_length_m":round(L,3)}
