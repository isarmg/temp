"""B008 / 教3楼 — West face only. Three photo-resolved storeys. All geometry is native."""
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_east_gate import Batches
from refine_teaching_east import Edge

COL="B008 · 教3楼 | 西端整面"
MARK="B008西端窗墙实景"
SOURCE="校方 015/6664903 b（西北）、017/6664901 b（西南），与建设处2022教3改造后同角度照片交验。"
LIMIT="西端六轴三排、浅石窗裙。尺寸依实景比例与现有底图估配；不造西门、不补遮挡区标牌，不动原北凹面。"
# Fixed positions along this wall (north to south), not copied/normalized from B029.
AXES=(2.19,6.24,10.46,14.57,18.74,23.39)
WIDTH=(1.016,2.53,2.46,2.52,2.48,1.120)
ROWS=((2.475,1.973),(6.617,2.194),(11.208,2.312))
BAND=3.95
EAVE=14.60
PIPES=(.678,8.359,25.570)


def reference(scene,layers):
    r,=[a for a in layers["buildings"] if a["archive_code"]=="B008"]
    root,=[o for o in scene.objects if o.get("档案编号")=="B008"]
    assert root["地图ID"]==r["key"]=="w171762555"
    p=r["polygon"][0]
    assert len(p)==8
    e=Edge(p[7],p[6],-1)
    assert 26.35<e.l<26.38 and e.nx<-.99 and e.y<-.99 and r["height"]>EAVE+.33
    return root,e


def mat(label,rgb,rough=.67,metal=0.):
    name="教3西面 · "+label
    m=bpy.data.materials.get(name)
    if m is not None:return m
    m=bpy.data.materials.new(name)
    m.use_nodes=True;m.diffuse_color=(*rgb,1)
    b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*rgb,1)
    b.inputs["Roughness"].default_value=rough
    b.inputs["Metallic"].default_value=metal
    return m


def material_set(sc,e):
    source="南正立面（全景019） · "
    skin=mat("细暖红砖与浅灰勾缝",(.331,.108,.071),.83)
    tr=skin.node_tree; n=tr.nodes; l=tr.links
    if not n.get("教3西烧结砖"):
        geo=n.new("ShaderNodeNewGeometry")
        u=n.new("ShaderNodeVectorMath");u.operation="DOT_PRODUCT";u.inputs[1].default_value=(e.x,e.y,0)
        z=n.new("ShaderNodeSeparateXYZ");xy=n.new("ShaderNodeCombineXYZ")
        tex=n.new("ShaderNodeTexBrick");tex.name="教3西烧结砖";tex.offset=.5
        for key,val in (("Scale",1),("Brick Width",.231),("Row Height",.070),
                        ("Mortar Size",.0026),("Mortar Smooth",.0012),
                        ("Color1",(.353,.112,.075,1)),("Color2",(.278,.091,.062,1)),
                        ("Mortar",(.325,.246,.199,1))):
            tex.inputs[key].default_value=val
        bun=n.new("ShaderNodeBump");bun.inputs["Strength"].default_value=.214;bun.inputs["Distance"].default_value=.009
        for a,b in ((geo.outputs["Position"],u.inputs[0]),(geo.outputs["Position"],z.inputs["Vector"]),
                    (u.outputs["Value"],xy.inputs["X"]),(z.outputs["Z"],xy.inputs["Y"]),
                    (xy.outputs["Vector"],tex.inputs["Vector"]),(tex.outputs["Fac"],bun.inputs["Height"]),
                    (tex.outputs["Color"],n["Principled BSDF"].inputs["Base Color"]),
                    (bun.outputs["Normal"],n["Principled BSDF"].inputs["Normal"])):
            l.new(a,b)
    return {
        "brick":skin,
        "plinth":sc.objects[source+"低位深灰台基"].active_material,
        "stone":sc.objects[source+"米灰首层贯通横带"].active_material,
        "cornice":sc.objects[source+"宽平檐石压边"].active_material,
        "panel":mat("石质窗裙暗米底",(.531,.554,.512),.81),
        "frame":mat("黑灰铝窗梃",(.049,.072,.077),.46,.29),
        "glazing":mat("青灰反射玻璃",(.124,.210,.233),.225,.14),
        "sash":mat("青灰活动扇玻璃",(.105,.178,.200),.26,.13),
        "back":mat("窗内非通透暗止口",(.087,.099,.084),.84),
        "joint":mat("低对比石板缝",(.115,.133,.138),.82),
        "pipe":mat("暗灰落水管",(.121,.137,.141),.56,.25),
    }


def course_edges(e,g,m):
    L=e.l
    key="教3西 · "
    def piece(name,mt,u,d,z,w,p,h):e.box(g,key+name,m[mt],u,d,z,w,p,h)
    piece("整面暖砖外皮","brick",L/2,.028,7.438,L-.029,.101,14.901)
    piece("通长深色石基","plinth",L/2,.107,.613,L-.025,.227,1.280)
    piece("深石与红砖间短压沿","plinth",L/2,.135,1.257,L-.027,.273,.070)
    piece("与南侧同高的通长浅腰线","stone",L/2,.142,BAND,L-.026,.289,.56)
    piece("腰线上沿浅细边","stone",L/2,.211,BAND+.263,L-.032,.158,.060)
    piece("浅青灰檐下石带","stone",L/2,.125,13.763,L-.029,.240,.723)
    piece("续接原南檐的西侧压檐","cornice",L/2,.157,EAVE,L-.029,.339,.660)
    piece("檐下窄压沿","cornice",L/2,.229,EAVE-.305,L-.032,.170,.062)
    for z in (.402,.822):
        piece("石勒脚水平薄缝","joint",L/2,.223,z,L-.031,.012,.011)
    for row in range(3):
        for i in range(1,30):
            u=.884*i+.392*(row%2)
            if u>L-.098:continue
            piece("错缝石板拼接","joint",u,.223,.187+row*.420,.012,.012,.398)
    for a,b in zip(AXES[1:4],AXES[2:5]):
        u=(a+b)/2
        piece("突出连续红砖肋","brick",u,.140,8.815,.737,.276,9.113)
    for u in (AXES[1]-1.62,AXES[4]+1.68):
        piece("窄端与宽窗群的收边砖肋","brick",u,.100,8.815,.521,.205,9.113)


def border(e,g,k,m,u,z,w,h,d,step=0.):
    """A small stepped/chamfered shallow moulding, not a photographic window sticker."""
    def profile(x,y):
        radius=min(.120,y*.60)
        path=[]
        for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            theta0=i*pi/2
            for j in range(5):
                theta=theta0+j*pi/8
                rr=radius if j!=2 else radius-step
                path.append((a*(x-radius)+rr*cos(theta),b*(y-radius)+rr*sin(theta)))
        return path
    a=profile(w/2,h/2);b=profile(w/2-.046,h/2-.037)
    n=len(a);pts=[e.p(u+x,d0,z+y) for d0,r in ((d,a),(d+.019,b),(d-.028,b),(d-.028,a)) for x,y in r]
    faces=[]
    for i in range(4):
        j=(i+1)%4
        for a in range(n):
            b=(a+1)%n
            faces.append((i*n+a,i*n+b,j*n+b,j*n+a))
    g.surf(k,m,pts,faces)


def west_windows(e,g,m):
    for i,(u,w) in enumerate(zip(AXES,WIDTH),1):
        wide=1<i<6
        for j,(z,h) in enumerate(ROWS):
            k=f"教3西 · 轴{i:02d}层{j+1}"
            def cube(t,color,at,d,high,dx,dp,dz):
                e.box(g,k+" · "+t,m[color],at,d,high,dx,dp,dz)
            d=.151 if wide else .108
            lo,hi=z-h/2,z+h/2
            cube("窗内暗止口","back",u,.075,z,w+.092,.061,h+.085)
            divider=(z+.23*h)
            def glazing(s,color,x,zz,ww,hh):
                cube(s,color,x,d-.014,zz,ww,.024,hh)
            if wide:
                # Visible transom and tall lower panes, not a single repeated gray rectangle.
                for left,right,material in ((-.485,-.132,"glazing"),(-.132,.143,"sash"),(.143,.485,"glazing")):
                    glazing("下窗玻璃",material,u+(left+right)*w/2,(lo+divider)/2,
                            (right-left)*w-.016,divider-lo-.030)
                    glazing("窗上亮", "glazing",u+(left+right)*w/2,(divider+hi)/2,
                            (right-left)*w-.016,hi-divider-.038)
                posts=(-.50,-.132,.143,.50)
            else:
                for x in (-.24,.24):
                    glazing("下窗玻璃","glazing",u+x*w,(lo+divider)/2,w*.478,divider-lo-.029)
                    glazing("窗上亮","glazing",u+x*w,(divider+hi)/2,w*.478,hi-divider-.039)
                posts=(-.50,0,.50)
            for x in posts:
                cube("深灰金属竖框","frame",u+x*w,d+.021,z,.049,.075,h+.039)
            for z1 in (lo,divider,hi):
                cube("深灰金属横框","frame",u,d+.024,z1,w+.053,.073,.057)
            cube("浅石窗台","stone",u,d+.047,lo-.042,w+.157,.227,.074)
            if j>0 and wide:
                z1=BAND+.291 if j==1 else ROWS[1][0]+ROWS[1][1]/2+.031
                z2=lo-.049
                q=(z1+z2)/2;span=z2-z1
                cube("完整浅石窗裙嵌板","panel",u,.130,q,w+.081,.155,span)
                border(e,g,k+" · 窗裙内收线",m["stone"],u,q,w-.259,span*(.438 if j==1 else .726),.221,.018 if j==1 else 0.)
            if wide:
                for x in (-w*.5-.033,w*.5+.033):
                    cube("可见深窗线收边","frame",u+x,d-.008,z,.020,.033,h+.054)


def existing_pipe_axes(e,g,m):
    for u in PIPES:
        k="教3西 · 暗灰落水明管"
        e.tube(g,k,m["pipe"],(u,.257,.109),(u,.257,14.42),.041,.041,12)
        e.tube(g,k,m["pipe"],(u,.257,14.42),(u,.331,14.68),.041,.041,12)
        for z in (1.23,4.68,8.82,12.54):
            e.box(g,"教3西 · 管身固定托",m["pipe"],u,.163,z,.131,.204,.054)
            e.tube(g,"教3西 · 管身固定托",m["pipe"],(u,.257,z-.023),(u,.257,z+.023),.057,.057,12)


def apply_teach3_west(scene,parent,layers):
    bpy.context.view_layer.update()
    root,e=reference(scene,layers)
    assert COL not in bpy.data.collections and not any(o.get(MARK) for o in root.children)
    c=bpy.data.collections.new(COL);parent.children.link(c)
    c["西面依据"],c["边界"]=SOURCE,LIMIT
    b=Batches(c)
    m=material_set(scene,e)
    course_edges(e,b,m)
    west_windows(e,b,m)
    existing_pipe_axes(e,b,m)
    children=b.flush()
    inv=root.matrix_world.inverted()
    for o in children:
        pose=o.matrix_world.copy()
        o.parent=root;o.matrix_parent_inverse=inv;o.matrix_world=pose
        o[MARK]=True;o["立面归属"]="B008"
    bpy.context.view_layer.update()
    return {"editable_meshes":len(children),"west_axis_centres_m":AXES,"three_window_levels":len(ROWS)}


def read_layers(path):
    import gzip,json
    with gzip.open(path,"rt",encoding="utf-8") as f:
        return json.load(f)


if __name__=="__main__":
    src,dest=sys.argv[sys.argv.index("--")+1:]
    p=Path(dest).resolve()
    if p.exists() or p.suffix!=".blend":
        raise ValueError("Use a new .blend path; will not overwrite the input.")
    s=bpy.context.scene; layers=read_layers(src)
    print("TEACH3_WEST",apply_teach3_west(s,s.collection,layers))
    from check_teach3_west import check_teach3_west
    print("TEACH3_WEST_QA",check_teach3_west(s,layers))
    assert "FINISHED" in bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
