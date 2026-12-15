"""The photographed five silver north B011 door banks, not new openings or signage."""
import bpy
from mathutils import Vector
from build_east_gate import Batches
from refine_teach13_entry_steps import NORTH,find,placements

MARK="B011北大堂五组银框"
GLASS=NORTH.glass
FRAME=NORTH.jamb
# from the west end of the north OSM edge, approximated by 072/f+l face rays
CENTERS=(11.25,15.66,19.71,23.75,27.36)
WIDTHS=(3.12,3.10,3.08,3.12,2.80)
SURROUND=(8.63,29.68)
HEAD=3.740
DOOR_RAIL=3.208
TRANSOM_RAIL=3.469


def get_material(name,c,r,m):
    mtl=bpy.data.materials.new(name)
    mtl.use_nodes=True
    mtl.diffuse_color=(*c,1)
    p=mtl.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value=(*c,1)
    p["Metallic"].default_value=m
    p["Roughness"].default_value=r
    return mtl


def regroup(o,b):
    """Use original mesh objects/parent/collection but new editable polygon data."""
    inv=o.matrix_world.inverted()
    vertices=[];faces=[];materials=[];indices=[]
    for (_,mat),(v,f) in b.registry.items():
        a=len(vertices)
        vertices.extend(inv@Vector(p) for p in v)
        faces.extend(tuple(a+j for j in q) for q in f)
        if mat not in materials:materials.append(mat)
        indices.extend([materials.index(mat)]*len(f))
    m=bpy.data.meshes.new(o.name+" · 五组银框")
    m.from_pydata(vertices,[],faces);m.update()
    for mat in materials:m.materials.append(mat)
    for p,i in zip(m.polygons,indices):p.material_index=i
    o.data=m
    o[MARK]=True


def apply_teach13_north_glazing(scene,parent,layers):
    root,=[o for o in scene.objects if o.get("档案编号")=="B011"]
    assert root["地图ID"]=="w244249221"
    assert not root.get(MARK)
    bpy.context.view_layer.update()
    glass=find(root,GLASS); frame=find(root,FRAME)
    s,edge,_=placements(layers)[0]
    assert s==NORTH
    z0=NORTH.top
    for item in (glass,frame):
        coords=[item.matrix_world@v.co for v in item.data.vertices]
        assert abs(min(p.z for p in coords)-z0)<.0002, "apply revised stairs first"
    assert abs(max((glass.matrix_world@v.co).z for v in glass.data.vertices)-HEAD)<.0002
    glass_group=Batches(None);frame_group=Batches(None)
    chrome=get_material("教13北门 · 实景银灰不锈钢",(.58,.645,.66),.32,.71)
    inner=get_material("教13北门 · 银框内深槽",(.075,.091,.10),.58,.19)
    obsidian=get_material("教13北门 · 柱间深灰抛石",(.057,.065,.063),.36,.10)
    glass_tones=[get_material("教13北门 · 分格玻璃 "+str(i),c,.235,.23)
                 for i,c in enumerate(((.132,.230,.251),(.161,.229,.226),(.088,.15,.18),(.158,.250,.267)))]
    def box(builder,mat,name,a,b,low,high,d0,d1):
        edge.box(builder,name,mat,(a+b)/2,(d0+d1)/2,(low+high)/2,b-a,d1-d0,high-low)
    v=0.10 # old glazing face had max d=.207; new glass sits at .192
    stops=[SURROUND[0]]
    for c,w in zip(CENTERS,WIDTHS):stops.extend((c-w/2,c+w/2))
    stops.append(SURROUND[1])
    for i in range(0,len(stops)-1,2):
        l,r=stops[i:i+2]
        if r-l>.025:
            box(glass_group,obsidian,"pillar",l,r,z0,HEAD,.103,.176)
            for h in (z0+.71,z0+1.44):
                box(glass_group,inner,"pier horizontal seam",l+.004,r-.004,h,h+.008,.175,.179)
    for i,(c,w) in enumerate(zip(CENTERS,WIDTHS)):
        a,b=c-w/2,c+w/2
        sidelight=.167*w
        p,q=a+sidelight,b-sidelight
        # Bottom three areas: double hinged leaf on the inside, a slim sidelight either side.
        for j,(l,r) in enumerate(((a,p),(p,c),(c,q),(q,b))):
            box(glass_group,glass_tones[(i+j+1)%4],"lower clear pane",l+.038,r-.038,z0+.075,
                DOOR_RAIL-.042,.132,.192)
        # At the upper level, the central top-light reads as one wide frame, not four doors.
        for row,(low,high) in enumerate(((DOOR_RAIL,TRANSOM_RAIL),(TRANSOM_RAIL,HEAD))):
            for j,(l,r) in enumerate(((a,p),(p,q),(q,b))):
                box(glass_group,glass_tones[(i+j+row)%4],"upper clear pane",l+.026,r-.026,
                    low+.032,high-.036,.134,.193)
        for x,wid in ((a+.031,.062),(p,.058),(q,.058),(b-.031,.062)):
            box(frame_group,chrome,"silver outer/sidelight vertical",x-wid/2,x+wid/2,z0,HEAD,.145,.259)
        box(frame_group,chrome,"centre door jamb",c-.028,c+.028,z0,DOOR_RAIL,.147,.265)
        for z,wid in ((z0+.037,.074),(DOOR_RAIL,.071),(TRANSOM_RAIL,.048),(HEAD-.033,.066)):
            box(frame_group,chrome,"silver horizontal",a,b,z-wid/2,z+wid/2,.144,.258)
        # Visible mirrored handle pairs: low-depth hardware, not writing.
        for x in (c-.155,c+.155):
            for z in (z0+.78,z0+1.12):
                edge.tube(frame_group,"pull stand-off",chrome,(x,.241,z),(x,.315,z),.012,.012,10)
            edge.tube(frame_group,"vertical door pull",chrome,(x,.315,z0+.78),(x,.315,z0+1.12),.015,.015,12)
    regroup(glass,glass_group);regroup(frame,frame_group)
    root[MARK]="072/f+l、073/r 核五组；仅重做北大堂银框、门扇和气窗，不复制标牌。"
    return {"banks":len(CENTERS),"door_leaves":2*len(CENTERS),"threshold_m":z0,"head_m":HEAD}
