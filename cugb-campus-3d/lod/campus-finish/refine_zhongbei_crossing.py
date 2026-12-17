"""Replace the edited third Zhongbei zebra crossing by the observed transverse bank."""
from mathutils import Vector
import bpy

NAME = "中北路斑马线 · 3"
FLAG = "航影复核 · 横向条带"
BARS, PITCH, BAR = 11, 1.06, .50
EXPECTED_SPAN = (BARS-1)*PITCH + BAR  # 11.1 m; not road width
SOURCE = "Esri Wayback z19 row198502 col431579 (34007,41468); CUGB 场景 081/082"

def _world(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]

def _read(s):
    o=s.objects.get(NAME)
    if o is None or o.type!="MESH":
        raise ValueError("Integrated Zhongbei crossing not found: "+NAME)
    return o

def verify_zhongbei_crossing(s):
    o=_read(s); coords=_world(o)
    assert o.get(FLAG)==SOURCE and len(o.data.polygons)==BARS*7
    ys=[p.y for p in coords]
    # Read at the south bank; remove the small trace of the old skew in plan.
    ax=[p.x for p in coords if abs(p.y-min(ys)) < 1e-4]
    b=[max(ax)-min(ax),min(ys),max(ys)]
    assert abs(b[0]-EXPECTED_SPAN)<1e-4 and abs(b[1]-207.45)<.015 and abs(b[2]-210.55)<.015,b
    assert all(-.05<=p.z<=.09 for p in coords)
    return {"zebra_span_m":round(b[0],3),"bars":BARS,"faces":len(o.data.polygons)}

def apply_zhongbei_crossing(s):
    o=_read(s)
    if o.get(FLAG):return verify_zhongbei_crossing(s)
    if bpy.context.scene != s:
        raise ValueError("Active viewport scene must be the integrated exterior")
    raw=_world(o)
    y0=min(p.y for p in raw);y1=max(p.y for p in raw)
    if abs(y0-207.45)>.015 or abs(y1-210.55)>.015 or len(o.data.polygons)!=7:
        raise ValueError(("Legacy crossing has changed",y0,y1,len(o.data.polygons)))
    old_span=max(p.x for p in raw)-min(p.x for p in raw)
    if not 4.30<=old_span<=4.42:
        raise ValueError(("Unexpected original zebra span",old_span))
    south=[p.x for p in raw if abs(p.y-y0)<1e-4]
    north=[p.x for p in raw if abs(p.y-y1)<1e-4]
    x0,x1=(min(south)+max(south))/2,(min(north)+max(north))/2
    # Remove old paint from the evaluated rays only while sampling the treads.
    prior=o.hide_viewport
    o.hide_viewport=True
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    inv=o.matrix_world.inverted()
    verts=[]; faces=[]
    try:
        for k in range(BARS):
            center=(k-(BARS-1)*.5)*PITCH
            first=len(verts)
            for j in range(8):
                t=j/7; y=y0+t*(y1-y0); cx=x0+t*(x1-x0)+center
                for x in (cx-BAR*.5,cx+BAR*.5):
                    ok,p,n,index,owner,matrix=s.ray_cast(dep,Vector((x,y,.19)),Vector((0,0,-1)),distance=.235)
                    if not ok or p.z>.078 or p.z<-.044 or n.z<.80:
                        raise ValueError(("No flat, flush pavement under corrected crossing",round(x,3),round(y,3),owner.name if owner else None,round(p.z,4)))
                    verts.append(inv @ Vector((x,y,p.z+.004)))
                if j:
                    z=first+2*(j-1)
                    faces.append((z,z+1,z+3,z+2))
    finally:
        o.hide_viewport=prior
        bpy.context.view_layer.update()
    old=o.data
    me=bpy.data.meshes.new(NAME+" · 11条可编辑标线")
    me.from_pydata(verts,[],faces)
    me.update()
    me.materials.append(old.materials[0])
    o.data=me
    o[FLAG]=SOURCE
    o["旧条带横向总宽 m"]=round(old_span,3)
    o["新条带横向总宽 m"]=round(EXPECTED_SPAN,3)
    o["宽度口径"]="仅白漆覆盖宽度，横跨骑行/车行，不代表车行净宽；保持旧位置、纵向长度及两侧无台阶接驳。"
    bpy.context.view_layer.update()
    return verify_zhongbei_crossing(s)

if __name__=="__main__":
    import sys
    args=sys.argv[sys.argv.index("--")+1:]
    s=bpy.context.scene
    print("ZHONGBEI-CROSSING",verify_zhongbei_crossing(s) if args[0]=="verify" else apply_zhongbei_crossing(s),flush=True)
    if args[0]!="verify":
        assert not args[0]==bpy.data.filepath
        bpy.ops.wm.save_as_mainfile(filepath=args[0],compress=True)
