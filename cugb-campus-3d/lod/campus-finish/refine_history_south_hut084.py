"""Evidence-limited exterior of the independent low building south of B065."""
import bpy
import math
from mathutils import Vector

COL = "校史馆南侧 · 084 实景独立单层房"
TAG = "pano_084_south_hut"
PREFIX = "校史馆南房084 · "
X0,X1,Y0,Y1 = 141.8,152.2,143.7,150.4

def mat(name,rgb):
    m=bpy.data.materials.get(PREFIX+name) or bpy.data.materials.new(PREFIX+name)
    m.diffuse_color=(*rgb,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*rgb,1)
    bs.inputs["Roughness"].default_value=.83
    return m

def mesh(c,name,v,f,m):
    data=bpy.data.meshes.new(PREFIX+name); data.from_pydata(v,[],f); data.update()
    o=bpy.data.objects.new(PREFIX+name,data); c.objects.link(o); data.materials.append(m)
    o[TAG]=True; o["source"]="CUGB official pano 084/f; 085/r,086/r context"
    return o

def box(c,name,b,m):
    x0,x1,y0,y1,z0,z1=b
    v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
       (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    return mesh(c,name,v,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m)

def beam(c,name,a,b,r,m):
    a,b=Vector(a),Vector(b); axis=b-a
    q=axis.to_track_quat("Z","Y"); length=axis.length
    v=[tuple(a+q@Vector((r*math.cos(i*math.tau/8),r*math.sin(i*math.tau/8),z))) for z in (0,length) for i in range(8)]
    f=[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
    return mesh(c,name,v,f,m)

def apply(scene):
    if bpy.data.collections.get(COL): return
    c=bpy.data.collections.new(COL); scene.collection.children.link(c)
    wall=mat("米白墙",(.72,.70,.63)); base=mat("暖灰脚",(.46,.44,.39))
    red=mat("暗红金属屋面",(.29,.06,.055)); glass=mat("暗玻璃",(.10,.13,.14))
    frame=mat("深灰窗框",(.22,.22,.20)); metal=mat("银灰栏杆",(.47,.48,.47))
    paving=mat("浅灰入口铺面",(.55,.53,.48))
    box(c,"墙体",(X0,X1,Y0,Y1,.12,3.03),wall)
    box(c,"低灰勒脚",(X0-.03,X1+.03,Y0-.03,Y1+.03,.12,.35),base)
    box(c,"檐底白封边",(X0-.19,X1+.19,Y0-.21,Y1+.21,3.02,3.16),wall)
    a,b=X0-.25,X1+.25; d,e=Y0-.27,Y1+.27; mid=(d+e)/2
    v=[(a,d,3.16),(b,d,3.16),(b,mid,3.53),(a,mid,3.53),(b,e,3.16),(a,e,3.16)]
    mesh(c,"浅双坡红顶",v,[(0,1,2,3),(3,2,4,5),(0,3,5),(1,4,2)],red)
    box(c,"北侧可见踏台",(142.14,149.1,Y1,Y1+.68,.06,.39),paving)
    for i in range(3):
        z=.06+.11*(3-i); y=Y1+.68+.26*i
        box(c,f"门前三级台阶{i+1}",(143.1,144.91,y,y+.26,.06,z),paving)
    # North door seen left side of photograph, with three flanking visible windows.
    def north(name,xlo,xhi,zlo,zhi):
        box(c,name+"退槽外框",(xlo-.06,xhi+.06,Y1+.009,Y1+.055,zlo-.05,zhi+.05),frame)
        box(c,name+"玻璃",(xlo,xhi,Y1+.056,Y1+.076,zlo,zhi),glass)
    north("北门",143.18,144.82,.4,2.42)
    north("北窗1",145.35,146.15,1.65,2.33)
    north("北窗2",147.07,147.68,1.79,2.31)
    north("北窗3",148.45,149.24,1.61,2.35)
    box(c,"北门中央竖梃",(143.97,144.03,Y1+.077,Y1+.104,.4,2.42),frame)
    # West road front: large dark opening and a narrower one; lower portion clear.
    for i,(lo,hi) in enumerate([(144.96,146.68),(148.66,149.51)],1):
        box(c,f"街向窗{i}框",(X0-.064,X0-.007,lo-.05,hi+.05,1.25,2.34),frame)
        box(c,f"街向窗{i}玻璃",(X0-.08,X0-.065,lo,hi,1.3,2.29),glass)
        mid=(lo+hi)/2
        box(c,f"街向窗{i}中梃",(X0-.094,X0-.081,mid-.022,mid+.022,1.3,2.29),frame)
    # Entrance rail follows descending stair. No blind facade or interior details.
    for x in (143.12,144.89):
        for j in range(4):
            y=Y1+.28+j*.36
            h=1.23-max(j-1,0)*.11
            beam(c,f"北门栏杆立柱{x:.2f}-{j}",(x,y,.39-max(j-1,0)*.11),(x,y,h),.021,metal)
        beam(c,f"北门栏杆上扶手{x:.2f}",(x,Y1+.28,1.23),(x,Y1+.64,1.23),.028,metal)
        beam(c,f"北门栏杆斜扶手{x:.2f}",(x,Y1+.64,1.23),(x,Y1+1.36,1.01),.028,metal)
    c["measured_geometry"]=False
    c["location_note"]="Position estimated from B065 south edge, east-side path and existing bulletin board; official pano image confirms external form, no survey."
    c["limits"]="No rear annex, unseen openings, use, or interior inferred."

def check(scene):
    c=bpy.data.collections.get(COL)
    assert c and scene.collection.all_objects.get(PREFIX+"墙体"), "084 hut missing"
    objs=list(c.objects)
    assert len(objs)==35, len(objs)
    assert all(o.type=="MESH" and o.get(TAG) and len(o.data.polygons)>0 for o in objs)
    assert X0>136.85 and X1<161.9 and Y1+1.46<159.427 and Y0>139.86
    return {"objects":len(objs),"extent_m":[X1-X0,Y1-Y0,3.53],"unmeasured":True,"source":"084/f + 085/r and 086/r"}
