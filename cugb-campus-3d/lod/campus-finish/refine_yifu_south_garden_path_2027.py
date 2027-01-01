"""Photographed main garden footpath linking Yifu east forecourt and Dongxu diagonal road."""
import bpy,bmesh,hashlib,math
from mathutils import Vector
COL='逸夫南园 · 冬旭连续灰石主步道 2027'
NAME='逸夫南园 · 灰石主步道与深灰贴面边'
OLD='B017 · 衔接步道'
ROAD='东门斜路 · 连续车步共享灰面'
ALLOWED=('OSM 校园地表','B017 · 树下草地','门后两侧绿地',OLD,ROAD,'东门斜路 · 东门转折临坡短灰压边','东门斜路 · 东门转折可见一段旧黄')
P=((492.,73.8),(487.,70.),(482.5,67.),(478.7,63.8),(474.,60.5),(469.4,58.),(468.1,53.),(467.,48.),(466.3,43.),(465.7,39.),(464.3,33.),(463.9,31.7))
TOP=.0465;BOTTOM=-.027;WIDTH=2.40;BAND=.12

def sig(o):
    return hashlib.sha256(repr((tuple(tuple(r) for r in o.matrix_world),tuple(tuple(v.co) for v in o.data.vertices),tuple((tuple(p.vertices),p.material_index) for p in o.data.polygons),tuple(m.name for m in o.data.materials),o.hide_render,o.hide_viewport)).encode()).hexdigest()

def stations():
    ps=list(map(Vector,P));out=[]
    for i,(a,b) in enumerate(zip(ps,ps[1:])):
        A=ps[max(0,i-1)];B=ps[min(len(ps)-1,i+2)];L=(b-a).length
        m=(b-A).normalized()*L;n=(B-a).normalized()*L;count=max(3,math.ceil(L/.33))
        for j in range(count):
            t=j/count;t2=t*t;t3=t2*t
            p=a*(2*t3-3*t2+1)+b*(-2*t3+3*t2)+m*(t3-2*t2+t)+n*(t3-t2)
            out.append(p)
    out.append(ps[-1]);rows=[]
    for i,p in enumerate(out):
        t=(out[min(i+1,len(out)-1)]-out[max(0,i-1)]).normalized();n=Vector((-t.y,t.x));rows.append((p,n))
    return rows

def ray(scene,dg,p):
    ok,q,_,_,o,_=scene.ray_cast(dg,Vector((*p,.64)),Vector((0,0,-1)),distance=.9);return o,q.z if ok else None

def samples(rows):
    for i,(p,n) in enumerate(rows):
        if i%5 and i!=len(rows)-1:continue
        for k in (-1.11,0,1.11):yield p+n*k

def apply_yifu_south_garden_path_2027(scene,layers):
    old=scene.objects[OLD];road=scene.objects[ROAD];assert not bpy.data.collections.get(COL);dg=bpy.context.evaluated_depsgraph_get();rows=stations();count=0
    for p in samples(rows):
        o,z=ray(scene,dg,p);assert o and o.name in ALLOWED,(tuple(p),o.name if o else None,z);assert -.025<z<.075;count+=1
    # Two existing paved endpoints; the new pavement is a fraction below both so the old surfaces remain visible.
    for p,n,expected in ((*rows[0],old),(*rows[-1],road)):
        for d in (-.96,0,.96):
            h,z=ray(scene,dg,p+n*d);assert h==expected,(tuple(p),d,h.name if h else None,z)
    nrows=len(rows);offset=(-WIDTH/2,-WIDTH/2+BAND,WIDTH/2-BAND,WIDTH/2)
    v=[(*tuple(p+n*t),z) for z in (BOTTOM,TOP) for p,n in rows for t in offset];faces=[];mat=[];N=nrows*4
    for i in range(nrows-1):
        a=4*i;b=a+4
        for j in range(3):
            faces.append((a+j,b+j,b+j+1,a+j+1));mat.append(0)
            faces.append((N+a+j,N+a+j+1,N+b+j+1,N+b+j));mat.append(1 if j!=1 else 0)
        faces.extend(((a,N+a,N+b,b),(a+3,b+3,N+b+3,N+a+3)));mat.extend((1,1))
    for j in range(3):
        faces.append((j,j+1,N+j+1,N+j));mat.append(0)
        a=N-4+j;faces.append((a,N+a,N+a+1,a+1));mat.append(0)
    me=bpy.data.meshes.new(NAME);me.from_pydata(v,[],faces);me.update();me.materials.append(old.data.materials[0]);me.materials.append(scene.objects['B017 · 步道压边'].data.materials[0])
    for f,m in zip(me.polygons,mat):f.material_index=m
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update()
    c=bpy.data.collections.new(COL);scene.collection.children.link(c);o=bpy.data.objects.new(NAME,me);c.objects.link(o);c['两端原铺面签名']=str((sig(old),sig(road)));c['原地表采样']=count;c['定位']='027/f、028/f/l/b、029/b校方连续路径；原沙盘标点经既有七锚仿射近似；航片树遮，曲线是视觉拟合非测绘。';c['范围']='只补两原铺面间实际已见主步道，不延伸028窄支径、灯、树或无证园地。'
    return c

def check_yifu_south_garden_path_2027(scene,layers):
    c=bpy.data.collections[COL];o=c.objects[NAME];old=scene.objects[OLD];road=scene.objects[ROAD];assert len(c.objects)==1 and c['两端原铺面签名']==str((sig(old),sig(road)));bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.free()
    rows=stations();dg=bpy.context.evaluated_depsgraph_get();n=0;end=0;outside=0
    for p in samples(rows):
        h,z=ray(scene,dg,p);assert h in (o,old,road) and .045<z<.07,(tuple(p),h.name if h else None,z);n+=1
    for p,v,expected in ((*rows[0],old),(*rows[-1],road)):
        for d in (-.96,0,.96):
            h,z=ray(scene,dg,p+v*d);assert h==expected;end+=1
    for i in range(15,len(rows)-15,18):
        p,v=rows[i]
        for k in (-1.43,1.43):
            h,z=ray(scene,dg,p+v*k);assert h!=o;outside+=1
    length=sum((a[0]-b[0]).length for a,b in zip(rows,rows[1:]))
    return {'new_closed_path_meshes':1,'nominal_path_width_m':WIDTH,'route_length_m':round(length,2),'actual_path_samples':n,'two_existing_paved_seam_controls':end,'outside_controls':outside,'original_court_and_road_unchanged':True}
