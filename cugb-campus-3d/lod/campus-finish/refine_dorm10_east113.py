"""B015 east end, visible four-storey facade from CUGB panorama 113/r + 114/f."""
import bpy, math
from mathutils import Vector
COL="B015 学10东端113 · 四层阳台墙"
P="B015 东端113 · "
TAG="pano_b015_east113"
A=Vector((33.645,135.823,0)); B=Vector((33.333,146.77,0))
T=(B-A).normalized(); N=Vector((T.y,-T.x,0)); L=(B-A).length
ROOT="B015 · 学10楼 · w244249226"

def mat(n,rgb):
    m=bpy.data.materials.get(P+n) or bpy.data.materials.new(P+n)
    m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=.79
    return m

def point(u,d,z):
    return tuple(A+T*u+N*d+Vector((0,0,z)))

def group(c,n,boxes,m):
    v=[];f=[]
    for u0,u1,d0,d1,z0,z1 in boxes:
        if not (u1>u0 and d1>d0 and z1>z0):raise ValueError(n)
        q=len(v)
        v.extend(point(u,d,z) for u,d,z in [(u0,d0,z0),(u1,d0,z0),(u1,d1,z0),(u0,d1,z0),(u0,d0,z1),(u1,d0,z1),(u1,d1,z1),(u0,d1,z1)])
        f.extend(tuple(q+i for i in ids) for ids in [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    mesh=bpy.data.meshes.new(P+n);mesh.from_pydata(v,[],f);mesh.update()
    o=bpy.data.objects.new(P+n,mesh);c.objects.link(o);mesh.materials.append(m)
    o[TAG]=True;o["source"]="official CUGB panorama 113/r and 114/f";return o

def apply(scene):
    if bpy.data.collections.get(COL):return
    root=scene.collection.all_objects.get(ROOT)
    if not root:raise RuntimeError("retained B015 root missing")
    c=bpy.data.collections.new(COL);scene.collection.children.link(c)
    wall=mat("暖粉砖",(.56,.31,.24)); stone=mat("浅灰框梁",(.67,.68,.67));base=mat("蓝灰基座",(.27,.32,.35))
    dark=mat("暗窗槽",(.11,.13,.13));glass=mat("灰青玻璃",(.18,.25,.27));al=mat("浅灰铝框",(.65,.67,.66));metal=mat("外机米白",(.73,.72,.67))
    group(c,"四层暖砖墙",[(.04,L-.04,.015,.065,.04,14.55)],wall)
    group(c,"全宽石勒脚",[(.05,L-.05,.07,.14,.04,1.27)],base)
    group(c,"框架与层梁",[(0,.55,.074,.25,.04,14.54),(L-.55,L,.074,.25,.04,14.54),(3.73,4.11,.074,.25,1.2,14.43),(6.84,7.22,.074,.25,1.2,14.43)]+[(.06,L-.06,.068,.27,z,z+.34) for z in (3.56,7.07,10.58)]+[(0,L,.06,.37,14.12,14.71),(0,L,.06,.46,14.71,15.18)],stone)
    # Two visible vertical window axes; centre dark doorway/balcony openings.
    slots=[]; glazing=[];frames=[];protection=[];ac=[];acface=[];rails=[];slabs=[]; balconywindows=[]
    for i,z in enumerate((1.43,4.91,8.42,11.93)):
        for u in (1.90,8.23):
            slots.append((u-.72,u+.72,.073,.101,z,z+1.71))
            glazing.append((u-.65,u+.65,.103,.135,z+.065,z+1.64))
            for a in (u-.67,u-.022,u+.62):frames.append((a,a+.05,.136,.18,z+.045,z+1.66))
            for h in (z+.045,z+1.18,z+1.61):frames.append((u-.67,u+.67,.136,.18,h,h+.05))
            # Photo shows lower bars and slightly projecting support, not open interior.
            for j in range(5):protection.append((u-.53+j*.265,u-.50+j*.265,.25,.29,z+.07,z+.84))
            protection.append((u-.58,u+.58,.25,.30,z+.81,z+.87))
            s=u+.82 if u<4 else u-.82
            ac.append((s-.36,s+.36,.19,.57,z+.72,z+1.34))
            acface.append((s-.25,s+.25,.572,.584,z+.81,z+1.25))
        # Dark surfaces, not fabricated rooms.
        cz=.20 if i==0 else z-.93
        slots.append((4.13,6.83,.075,.14,cz,cz+2.56))
        balconywindows.append((4.2,6.74,.142,.175,cz+.1,cz+2.42))
        if i:
            level=z-.93
            slabs += [(3.93,7.02,.11,1.47,level-.29,level),
                      (3.98,6.97,.14,1.4,level,level+.09)]
            rails += [(4.01,6.94,1.30,1.44,level+.09,level+.57),
                      (4.01,6.94,1.30,1.44,level+.83,level+.98),
                      (4.01,4.19,.12,1.44,level+.09,level+.57),
                      (6.76,6.94,.12,1.44,level+.09,level+.57),
                      (4.01,4.19,.12,1.44,level+.83,level+.98),
                      (6.76,6.94,.12,1.44,level+.83,level+.98)]
            for u in (4.03,4.96,5.91,6.73):rails.append((u,u+.17,1.29,1.46,level+.07,level+1.08))
    group(c,"两侧窄窗与中央开口暗底",slots,dark)
    group(c,"两列四层灰青窗",glazing,glass)
    group(c,"铝框分格",frames,al)
    group(c,"可见窗下固定栏",protection,al)
    group(c,"中央退暗门扇",balconywindows,glass)
    group(c,"三层突出阳台板",slabs,stone)
    group(c,"三层阳台实见镂空前栏",rails,stone)
    group(c,"外机外壳",ac,metal)
    group(c,"外机通风面",acface,dark)
    group(c,"首层入口宽阶",[(3.98,7.08,.12,1.52,.04,.35),(3.98,7.08,1.52,1.82,.04,.24),(3.98,7.08,1.82,2.12,.04,.13)],base)
    c["evidence"]="113/r direct four levels; 114/f opposite corner confirms plaque and projecting balconies"
    c["limits"]="Original mesh retained; only east short side exterior; no interior, no concealed wiring or rear windows. Dimensions estimated from existing footprint."
def check(scene):
    c=bpy.data.collections.get(COL)
    assert c and scene.collection.all_objects.get(ROOT)
    assert len(c.objects)==13,len(c.objects)
    assert all(o.type=="MESH" and o.get(TAG) and len(o.data.polygons)>0 for o in c.objects)
    return {"objects":len(c.objects),"wall_length_m":round(L,3),"visible_balconies":3,"visible_levels":4,"estimated":True}
