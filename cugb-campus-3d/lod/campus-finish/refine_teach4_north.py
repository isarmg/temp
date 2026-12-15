"""Teach 4: replace only the evidenced central three bays of its north recess."""
from __future__ import annotations

import bpy
from mathutils import Vector

CODE, KEY = "B029", "w381398540"
SCOPE = "B029 · 教4楼 | 北凹三列裙板实景"
OLD = "教4北院照片中的窗列 · "
TAG = "教4北凹 · "
LOW_BAND = OLD + "连续石腰带"
FACE = OLD + "红砖主体面"
MASK = TAG + "中段旧窗可逆遮罩"
VG = TAG + "原四排窗选定中段"
POCKETS = TAG + "九个浅窗龛刀体"
BAND_CUT = TAG + "原低石带移位刀体"
BOOLD = TAG + "实景窗浅龛"
BOOLB = TAG + "只移中间旧石带"
START, STOP = 10.19, 24.37
CONFIRMED = ((11.89,2.36),(17.12,2.56),(22.57,2.39))
ROWS = ((1.43,4.145),(6.27,8.875),(11.03,13.78))
OLD_CENTERS = (12.261,15.689,19.116,22.544)
OLD_PARTS = (
    "奶灰窗裙嵌板","横窗梃","浅石窗台","深灰竖分框","深窗洞","玻璃门窗",
    "砖红竖向分隔墩","窄浅色窗竖带","窗裙二次收边",
)
PANO = "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/"
REFERENCES = tuple(PANO+f"{p}/imgs/mobile_{t}.jpg" for p,t in (
    (63820732,"f"),(63820732,"u"),(63820731,"l"),(63820731,"u"),
))


class F:
    def __init__(self,a,b):
        self.a=Vector((*a,0))
        line=Vector((*b,0))-self.a
        self.w=line.length
        self.u=line.normalized()
        self.n=self.u.cross(Vector((0,0,1)))
        self.up=Vector((0,0,1))

    def world(self,x,d,h):
        return self.a+x*self.u+d*self.n+h*self.up

    def local(self,p):
        v=p-self.a
        return v.dot(self.u),v.dot(self.n),p.z


def frame(layers):
    rec,=[b for b in layers["buildings"] if b["key"]==KEY]
    q=rec["polygon"][0]
    if len(q)!=12:
        raise RuntimeError("Teach4 outline changed")
    a=min(q,key=lambda p:(p[0]-350.678)**2+(p[1]-157.861)**2)
    b=min(q,key=lambda p:(p[0]-315.881)**2+(p[1]-157.129)**2)
    f=F(a,b)
    if not (34.78<f.w<34.83 and f.n.y>.999 and 15.22<rec["height"]<15.27):
        raise RuntimeError("Teach4 north face baseline changed")
    return f,q


def root_of(scene):
    root,=[o for o in scene.objects if o.get("档案编号")==CODE and o.get("地图ID")==KEY]
    return root


def windows():
    return [(i,k,x-w/2,x+w/2,a,b) for i,(x,w) in enumerate(CONFIRMED)
            for k,(a,b) in enumerate(ROWS)]


def components(o):
    adj=[[] for _ in o.data.vertices]
    for e in o.data.edges:
        a,b=e.vertices
        adj[a].append(b);adj[b].append(a)
    remain=set(range(len(adj)))
    while remain:
        t=remain.pop()
        group=[t]
        for n in group:
            for k in adj[n]:
                if k in remain:
                    remain.remove(k);group.append(k)
        yield group


def legacy(root,f):
    objects={o.name:o for o in root.children}
    picked={}
    for name in OLD_PARTS:
        o=objects[OLD+name]
        if o.type!="MESH" or o.hide_render:
            raise RuntimeError("Teach4 north legacy face ownership changed")
        ids=[];n=0
        loc=[f.local(o.matrix_world@v.co) for v in o.data.vertices]
        for block in components(o):
            x,d,z=zip(*(loc[i] for i in block))
            if max(d)<-.015 or min(d)>.53:
                raise RuntimeError(f"Non-north block found in {o.name}")
            if min(x)<STOP-.005 and max(x)>START+.005:
                if not (START < min(x) and max(x) < STOP):
                    raise RuntimeError(f"Legacy component intersects scope boundary: {o.name} {min(x):.3f}..{max(x):.3f}")
                ids.extend(block);n+=1
        if ids:
            picked[name]=(o,ids,n)
    if picked["玻璃门窗"][2]!=len(OLD_CENTERS)*4 or picked["窄浅色窗竖带"][2]!=len(OLD_CENTERS):
        raise RuntimeError("Missing expected 16 source glazing blocks and four north strips")
    return picked


class Meshes:
    def __init__(self, f, col, root):
        self.f,self.c,self.root=f,col,root
        self.batch={}

    def shape(self,name,mat,verts,faces):
        vs,fs,m=self.batch.setdefault(name,([],[],mat))
        assert m==mat
        a=len(vs)
        vs.extend(self.f.world(*p) for p in verts)
        fs.extend(tuple(a+v for v in face) for face in faces)

    def box(self,name,mat,a,b,p,q,z,h):
        assert a<b and p<q and z<h
        v=[(x,d,k) for k in (z,h) for x,d in ((a,p),(a,q),(b,q),(b,p))]
        self.shape(name,mat,v,((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

    def flush(self):
        result={}
        for name,(v,polygons,mat) in self.batch.items():
            mesh=bpy.data.meshes.new(name)
            mesh.from_pydata(v,[],polygons)
            mesh.update()
            o=bpy.data.objects.new(name,mesh)
            self.c.objects.link(o)
            if mat is not None:
                mesh.materials.append(mat)
            o.parent=self.root
            o.matrix_parent_inverse=self.root.matrix_world.inverted()
            o["建筑档案编号"]=CODE
            result[name]=o
        return result


def _rings(g,name,m,field,a,b,z,h):
    # The photograph shows trimmed corners rather than semicircle ends.
    def ring(x0,x1,z0,z1,slant,d):
        x=min(slant,(x1-x0)*.23); t=min(slant,(z1-z0)*.28)
        return [(u,d,k) for u,k in ((x0+x,z0),(x1-x,z0),(x1,z0+t),(x1,z1-t),
                                  (x1-x,z1),(x0+x,z1),(x0,z1-t),(x0,z0+t))]
    outer=ring(a,b,z,h,.123,.246)
    radius=.083 if h-z>.63 else .121
    rim=ring(a+.031,b-.031,z+.033,h-.033,radius,.290)
    bevel=ring(a+.081,b-.081,z+.081,h-.081,max(.034,radius-.047),.265)
    sides=[]
    for n in (0,8):
        for i in range(8):
            j=(i+1)%8
            sides.append((n+i,n+j,n+j+8,n+i+8))
    g.shape(name,m,outer+rim+bevel,sides)
    inset=lambda d:ring(a+.076,b-.076,z+.076,h-.076,max(.033,radius-.044),d)
    closed=[tuple(reversed(range(8))),tuple(range(8,16))]
    closed.extend((i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8))
    g.shape(TAG+"窗裙凹心",field,inset(.246)+inset(.257),closed)


def _mat(name,c,roughness,metal=0.0):
    m=bpy.data.materials.new(TAG+name)
    m.diffuse_color=(*c,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=m.diffuse_color
    bs.inputs["Roughness"].default_value=roughness
    bs.inputs["Metallic"].default_value=metal
    return m


def new_face(g,m):
    for i,k,a,b,z,h in windows():
        g.box(TAG+"暗部后衬（外观）",m["dark"],a,b,-.451,-.427,z,h)
        shade=m["glass"][k]
        g.box(TAG+("近地深玻璃","中层窗玻璃","上层窗玻璃")[k],shade,a+.044,b-.044,-.245,-.211,z+.043,h-.045)
        for x0,x1 in ((a,a+.065),(b-.065,b)):
            g.box(TAG+"浅石侧壁",m["return"],x0,x1,-.296,.119,z,h)
        for z0,z1 in ((z,z+.043),(h-.045,h)):
            g.box(TAG+"浅石侧壁",m["return"],a,b,-.296,.119,z0,z1)
        for x in (a+.075,(a+b)/2-.023,b-.076):
            g.box(TAG+"深灰铝竖梃",m["frame"],x-.026,x+.026,-.241,-.174,z+.040,h-.043)
        for k0 in (z+.066,h-.057, h-(.535,.432,.436)[k]):
            g.box(TAG+"深灰铝横梃及上亮",m["frame"],a+.050,b-.050,-.239,-.169,k0-.026,k0+.026)
        g.box(TAG+"浅石薄窗台",m["stone"],a-.039,b+.039,-.296,.180,z-.058,z+.011)
    g.box(TAG+"北面实见浅石横带",m["stone"],START,STOP,-.026,.346,4.127,5.047)
    g.box(TAG+"窗下石带内退阴缝",m["return"],START,STOP,-.004,.276,4.096,4.127)
    for x,w in CONFIRMED:
        a,b=x-w/2-.012,x+w/2+.012
        for pos, z0,z1,i0,i1 in (
            ("宽窗裙",8.828,11.055,9.055,10.787),
            ("矮窗裙",5.064,6.282,5.454,6.028),
        ):
            g.box(TAG+pos+"浅石底衬",m["stone"],a,b,-.004,.249,z0,z1)
            _rings(g,TAG+pos+"切角浮雕边",m["rim"],m["field"],a+.150,b-.150,i0,i1)


def apply_teach4_north(scene,parent,layers):
    if bpy.data.collections.get(SCOPE):
        raise RuntimeError("Teach4 north proof already applied")
    scene.view_layers[0].update()
    f,_=frame(layers)
    root=root_of(scene)
    chosen=legacy(root,f)
    live={o.name:o for o in root.children}
    aliased=[root,live[FACE],live[LOW_BAND]]
    if any(o.modifiers.get(BOOLD) or o.modifiers.get(BOOLB) for o in aliased) or any(
        o.modifiers.get(MASK) or o.vertex_groups.get(VG) for o,_,_ in chosen.values()
    ):
        raise RuntimeError("Teach4 north stage conflicts with existing masks")
    col=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(col)
    col["依据"]="校方 013 正对北凹，012 从西转角看同一墙。浅横带上两排窗，下为一排深玻璃。"
    col["证据"]="\n".join(REFERENCES)
    col["范围"]="仅 3 处可对应实景的中段旧窗改为 3 排；两端、旧入口、足迹与檐口不改。"
    col["精度"]="原北墙坐标中视觉拟配，不认定整北面窗轴数量，不复原室内或被树遮挡的门。"
    m={
        "stone":bpy.data.materials["校园早期教学楼浅石"],
        "return":bpy.data.materials["浅米灰 · 凹窗裹边"],
        "dark":bpy.data.materials["教2教4 · 窗洞阴影"],
        "frame":bpy.data.materials["教2教4 · 暗灰门框"],
        "rim":_mat("窗裙微凸浅石槽缘",(.445,.477,.439),.79),
        "field":_mat("切角内浅暖灰止口",(.365,.394,.365),.83),
        "glass":tuple(_mat("阴影玻璃 "+str(n),v,.256,.18) for n,v in enumerate(
                      ((.049,.098,.087),(.087,.148,.140),(.107,.182,.186)))),
    }
    g=Meshes(f,col,root)
    for i,k,a,b,z,h in windows():
        g.box(POCKETS,None,a,b,-.461,.298,z,h)
    g.box(BAND_CUT,None,START,STOP,-.125,.486,3.54,4.120)
    new_face(g,m)
    new=g.flush()
    for name,affected,mod_name in ((POCKETS,aliased[:2],BOOLD),(BAND_CUT,aliased[2:],BOOLB)):
        blad=new[name]
        blad.hide_render=True
        blad.display_type="WIRE"
        blad.hide_set(True,view_layer=scene.view_layers[0])
        for ob in affected:
            mod=ob.modifiers.new(mod_name,"BOOLEAN")
            mod.solver="EXACT"
            mod.operation="DIFFERENCE"
            mod.object=blad
    for o,vid,n in chosen.values():
        gr=o.vertex_groups.new(name=VG)
        gr.add(vid,1.0,"REPLACE")
        mod=o.modifiers.new(MASK,"MASK")
        mod.vertex_group=gr.name
        mod.invert_vertex_group=True
    col["罩去的旧独立块"]=sum(n for _,_,n in chosen.values())
    return col
