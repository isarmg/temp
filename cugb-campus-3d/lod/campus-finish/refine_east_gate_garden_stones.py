"""Two photo-observed ornamental limestone forms in the east entrance south island."""
import math
import random
import bpy
import bmesh
from mathutils import Vector
from build_east_gate import noise_mat

SCOPE="东门内南绿岛 · 两组观赏石"
GROUND="校门内绿岛 · 2"
WIDE="东门南绿岛 · 宽孔蚀观赏石"
UPRIGHT="东门南绿岛 · 近门沟纹立石"
CENTRES=((484.8,-8.85),(503.8,-8.25))
SOURCE="校方学院路全景 060/b、061/b 与 061/r 同两组石、草缘、树干；位置和尺度为原绿岛内视觉估配。"

def ground(scene,x,y):
    ob=scene.objects[GROUND];inv=ob.matrix_world.inverted()
    hit,p,_,_=ob.ray_cast(inv@Vector((x,y,1.)),inv.to_3x3()@Vector((0,0,-1)),distance=2.)
    assert hit,(x,y)
    return (ob.matrix_world@p).z

def meshobj(name,verts,faces,col,mat=None):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(name,me);col.objects.link(ob)
    if mat:me.materials.append(mat)
    return ob

def rock(name,scene,col,mat,x,y,wx,wy,height,seed):
    rng=random.Random(seed);N=48
    z0=ground(scene,x,y)-.045
    # Distorted rings give a broken, rounded, asymmetrical limestone silhouette.
    levels=((0,.65),(.09,.87),(.22,1.),(.40,.96),(.57,.83),(.72,.69),(.87,.48),(.96,.23))
    phase=[rng.uniform(0,math.tau) for i in range(4)]
    vs=[];fs=[]
    for j,(zz,r) in enumerate(levels):
        for i in range(N):
            a=math.tau*i/N
            ridge=1+.12*math.sin(3*a+phase[0])+.11*math.cos(5*a+phase[1]+zz*1.3)+.05*math.sin(9*a+phase[2]-zz)
            z=zz+(.025*math.cos(7*a+phase[3]+j*.48)+rng.uniform(-.018,.018))*min(zz/.15,1.)
            xshift=.11*wx*(zz-.3)*math.sin(phase[2])+wx*.055*math.sin(3*zz)
            yshift=.07*wy*math.cos(5*zz+phase[1])
            vs.append((x+xshift+wx*.5*r*ridge*math.cos(a),y+yshift+wy*.5*r*ridge*math.sin(a),z0+z*height))
    fs.append(tuple(reversed(range(N))))
    for j in range(len(levels)-1):
        for i in range(N):
            k=(i+1)%N
            # Irregular triangles are actual surfaces, not material-only rock lumps.
            p,q,a,b=j*N+i,j*N+k,(j+1)*N+i,(j+1)*N+k
            fs.extend(((p,q,b),(p,b,a)) if (i+j)%2 else ((p,q,a),(q,b,a)))
    tip=len(vs);vs.append((x+wx*.045,y-wy*.035,z0+height))
    fs.extend(((len(levels)-1)*N+i,(len(levels)-1)*N+(i+1)%N,tip) for i in range(N))
    ob=meshobj(name,vs,fs,col,mat)
    ob["实景依据"]=SOURCE
    ob["尺寸状态"]="仅据照片比例估配；不搬迁已有树、石缘或道路；不假定原岩性。"
    return ob,z0

def cutter(name,col,x,y,z,r,rz,depth,seed):
    # Irregular through-tunnel, slightly tapered, avoids cylindrical artificial appearance.
    rng=random.Random(seed);N=20;phase=rng.uniform(0,math.tau)
    rr=[1+.17*math.sin(3*math.tau*i/N+phase)+rng.uniform(-.06,.06) for i in range(N)]
    verts=[]
    for j,(yy,scale,dx,dz) in enumerate(((y-depth/2,1.10,-.035,.02),(y-.12,1.,0.,0.),(y+.18,.82,.023,-.02),(y+depth/2,1.08,.05,-.01))):
        for i in range(N):
            a=math.tau*i/N
            verts.append((x+dx+r*rr[i]*scale*math.cos(a),yy,z+dz+rz*rr[i]*scale*math.sin(a)))
    faces=[tuple(reversed(range(N)))]
    for j in range(3):
        faces.extend((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for i in range(N))
    faces.append(tuple(3*N+i for i in range(N)))
    return meshobj(name,verts,faces,col)

def apply_east_gate_garden_stones(scene,parent):
    if bpy.data.collections.get(SCOPE):return check_east_gate_garden_stones(scene)
    c=bpy.data.collections.new(SCOPE);parent.children.link(c);c["证据"]=SOURCE
    pale=noise_mat("东门观赏石 · 自然浅灰风化表面","777c79","c0c0ae",.96,4.9,125,.016)
    grey=noise_mat("东门观赏石 · 沟纹灰石","666e69","a1a39a",.96,6.5,145,.013)
    wide,z=rock(WIDE,scene,c,pale,*CENTRES[0],2.42,1.19,1.12,812)
    for i,(dx,dz,rx,rz) in enumerate(((-.69,.49,.17,.19),(-.16,.65,.19,.15),(.48,.47,.20,.21))):
        cut=cutter("临时孔蚀穿透体",c,CENTRES[0][0]+dx,CENTRES[0][1],z+dz,rx,rz,3.,239+i)
        mod=wide.modifiers.new("真实不规则穿孔","BOOLEAN");mod.operation="DIFFERENCE";mod.solver="EXACT";mod.object=cut
        bpy.context.view_layer.objects.active=wide
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut,do_unlink=True)
    rock(UPRIGHT,scene,c,grey,*CENTRES[1],1.31,.93,1.40,719)
    bpy.context.view_layer.update()
    return {"editable_rocks":2,"through_holes":3}

def check_east_gate_garden_stones(scene):
    c=bpy.data.collections[SCOPE]
    assert set(o.name for o in c.objects)=={WIDE,UPRIGHT}
    for name,(x,y) in zip((WIDE,UPRIGHT),CENTRES):
        ob=scene.objects[name];bm=bmesh.new();bm.from_mesh(ob.data)
        assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
        bm.free()
        z=ground(scene,x,y)
        assert min(v.co.z for v in ob.data.vertices)<z and max(v.co.z for v in ob.data.vertices)>z+.8
    wide=scene.objects[WIDE]
    x,y=CENTRES[0];z=ground(scene,x,y)-.045
    for dx,dz in ((-.69,.49),(-.16,.65),(.48,.47)):
        h,_,_,_=wide.ray_cast(Vector((x+dx,y+2.,z+dz)),Vector((0,-1,0)),distance=4.)
        assert not h,(dx,dz,"穿孔实际应开通")
    return {"editable_rocks":2,"closed_manifold_rocks":2,"real_clear_through_holes":3,"on_original_south_lawn":2}
