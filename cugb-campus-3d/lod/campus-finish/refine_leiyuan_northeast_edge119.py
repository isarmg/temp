"""119: continuous low fence returns and short photographed garden access."""
import bpy,bmesh,math
from mathutils import Vector
from leiyuan_north_walk import Pieces, polygon_solid, mat, paving
COL="磊园东北口119 · 园界与步行入口"
PATH="磊园东北口119 · 连续灰砖小径"
CURB="磊园东北口119 · 浅暖灰石基"
RAILS="磊园东北口119 · 通透木栅双横档"
PICKS="磊园东北口119 · 尖头木栅立条"
SOURCE="校方119/6664799 r：园界低木栅、东北转角与园径开口；原草皮、步道及树坐标估配，非测绘。"
WALK="摇篮路西段 · 园侧步行铺面"
LEFT=76.70;RIGHT=79.10
LINES=(((65.20,112.71),(LEFT,112.92)),
       ((RIGHT,112.96),(83.74,113.03),(83.92,100.40)))

def walk_edge(scene,x):
    ob=scene.objects[WALK]; rows={}
    for v in ob.data.vertices:
        p=ob.matrix_world@v.co
        if 75.8<p.x<80. and .06<p.z<.07 and 113.0<p.y<113.5:
            rows[p.x]=p.y
    a=sorted(rows.items())
    for (xa,ya),(xb,yb) in zip(a,a[1:]):
        if xa<=x<=xb:return ya+(yb-ya)*(x-xa)/(xb-xa)
    raise AssertionError(("old sidewalk edge",x,a))

def obj(c,n,b,m):
    me=bpy.data.meshes.new(n);me.from_pydata(b.v,[],b.f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(m);o["依据"]=SOURCE;return o

def apply(scene):
    col=bpy.data.collections.new(COL);scene.collection.children.link(col);col["来源"]=SOURCE
    lm=walk_edge(scene,LEFT);rm=walk_edge(scene,RIGHT)
    p=[(LEFT,lm),(76.44,111.15),(75.95,109.85),(75.66,108.55),
       (77.86,108.55),(78.18,109.85),(78.72,111.15),(RIGHT,rm)]
    mm=paving();mm.name="磊园东北口119 · 暖灰错缝石砖"
    ob=polygon_solid(col,PATH,p,lambda x,y:.05+.014*min(1,max(0,(y-112.05)/1.20)),-.02,mm)
    ob["依据"]=SOURCE
    curb=Pieces();rails=Pieces();picks=Pieces();n=0
    for line in LINES:
        for a,b in zip(line,line[1:]):
            a,b=Vector(a),Vector(b);d=(b-a).normalized();dist=(b-a).length
            curb.bar(a,b,.13,-.022,.104)
            for z in (.15,.26):rails.bar(a,b,.032,z,z+.032)
            count=max(1,round(dist/.155))
            for i in range(count):
                q=a+(i+.5)/count*(b-a);picks.picket(q,d,.10,.28+(i%3)*.004);n+=1
    obj(col,CURB,curb,mat("磊园东北口119 · 浅灰石沿",(.43,.41,.37)))
    wood=mat("磊园东北口119 · 风化暖棕木",(.29,.20,.12))
    obj(col,PICKS,picks,wood);obj(col,RAILS,rails,wood)
    col["估配立条数"]=n
    bpy.context.view_layer.update()

def check(scene):
    col=scene.collection.children[COL]
    assert {o.name for o in col.objects}=={PATH,CURB,RAILS,PICKS}
    for o in col.objects:
        bm=bmesh.new();bm.from_mesh(o.data)
        try:assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
        finally:bm.free()
    pts=[v.co for v in col.objects[PICKS].data.vertices]
    assert not any(LEFT+.04<v.x<RIGHT-.04 and v.y>112.6 for v in pts)
    for name in ("树干 039","树干 040"):
        ob=scene.objects.get(name)
        if ob:assert ob.matrix_world.translation.y<107.
    return {"continuous_access":True,"added_objects":4,"open_gap_m":RIGHT-LEFT,"bounded_pickets":col["估配立条数"],"existing_walk_unchanged":True}
