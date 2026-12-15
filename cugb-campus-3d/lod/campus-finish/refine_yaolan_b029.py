"""Repair just the four Yaolan Road poplars in front of B029.

Apply once after build_integrated.avenue(). Uses its actual batched wood
meshes, original crown points and the B029 frontage, not a new tree layout.
"""
import argparse
from collections import defaultdict
import gzip
import json
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
LOD=HERE.parent if (HERE.parent/"build_east_gate.py").is_file() else HERE.parent/"cugb-campus-3d/lod"
sys.path[:0]=[str(LOD/"campus-finish"),str(LOD),str(LOD.parent)]
from build_blender import collection,mesh
from build_east_gate import Batches
from refine_zhongbei_walk import cross_section,leaves,sprig_nodes

CAMERA="教4楼 · 摇篮路侧与玻璃门罩"
TITLE="教4临街 · 四株杨树的接枝与叶柄"
MASK="yaolan_b029_sprays"
LEGACY="教4临街 · 遮蔽原球簇"
SOURCE="07 · 摇篮路的杨树、林下草带与步道"


def axes(obj,n):
    """Paired rim centres in Batches.tube order; keep actual lean and sway."""
    points=[obj.matrix_world@v.co for v in obj.data.vertices]
    assert len(points)%(2*n)==0
    rims=[sum(points[i:i+n],Vector())/n for i in range(0,len(points),n)]
    return list(zip(rims[::2],rims[1::2]))


def project(p,a,b):
    ab=b-a
    t=max(0.,min(1.,(p-a).dot(ab)/ab.length_squared))
    return t,(p-a-ab*t).length


def find_site(scene,data):
    """Gate by existing road, campus map ID, side and unambiguous crown ownership."""
    root,=[c for c in scene.collection.children_recursive if c.name==SOURCE]
    assert scene.objects[CAMERA].type=="CAMERA"
    lot,=[r for r in data["buildings"] if r["archive_code"]=="B029"]
    assert lot["key"]=="w381398540"
    west,east=min(p[0] for p in lot["polygon"][0]),max(p[0] for p in lot["polygon"][0])
    road=next(r["polygon"][0] for r in data["road_surfaces"] if r["name"]=="摇篮路")
    trunks=axes(root.objects["高大杨树 · 微弯树干"],10)
    branches=axes(root.objects["杨树外伸分枝"],7)
    assert len(branches)==11*len(trunks)==11*root["杨树模型数量"]
    trees={}
    for i,(a,b) in enumerate(trunks):
        if west<a.x<east and 2.37<a.y-cross_section(road,a.x,0)[1]<2.79:
            trees[i]=([(a,b)]+branches[11*i:11*(i+1)],[])
    assert len(trees)==4
    # A 5 m disk around each trunk is disjoint from every other crown.
    for i in trees:
        a=trunks[i][0]
        assert min(math.hypot(a.x-b.x,a.y-b.y) for j,(b,_) in enumerate(trunks) if j!=i)>10
    clouds=[o for o in root.objects if o.name.startswith(("杨树微簇叶片","杨树顶冠新叶"))]
    assert len(clouds)==8
    for ob in sorted(clouds,key=lambda o:o.name):
        scales=ob.data.attributes["cugb_leaf_scale"].data
        for v in ob.data.vertices:
            p=ob.matrix_world@v.co
            if not west-5<p.x<east+5:continue
            for i,(wood,blades) in trees.items():
                a=wood[0][0]
                if math.hypot(p.x-a.x,p.y-a.y)<5:
                    blades.append((ob,v.index,p,scales[v.index].vector.copy()))
    assert all(len(points)==280 for wood,points in trees.values())
    return root,trunks,trees,clouds


def filter_clouds(clouds,trees):
    # The shared source data, scales and prior instancing graphs stay intact.
    # One upstream point-domain modifier filters tagged points only.
    grp=bpy.data.node_groups.new(LEGACY,"GeometryNodeTree")
    grp.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry")
    grp.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    gi=grp.nodes.new("NodeGroupInput"); go=grp.nodes.new("NodeGroupOutput")
    attr=grp.nodes.new("GeometryNodeInputNamedAttribute")
    attr.data_type="BOOLEAN"
    attr.inputs["Name"].default_value=MASK
    drop=grp.nodes.new("GeometryNodeDeleteGeometry");drop.domain="POINT"
    gi.location=(-310,100);attr.location=(-310,-70);go.location=(270,50)
    grp.links.new(gi.outputs["Geometry"],drop.inputs["Geometry"])
    grp.links.new(attr.outputs["Attribute"],drop.inputs["Selection"])
    grp.links.new(drop.outputs["Geometry"],go.inputs["Geometry"])
    tags=defaultdict(set)
    for _,pts in trees.values():
        for ob,index,_,_ in pts:tags[ob].add(index)
    for ob in clouds:
        assert ob.data.users==1 and MASK not in ob.data.attributes and len(ob.modifiers)==1
        attr=ob.data.attributes.new(MASK,"BOOLEAN","POINT")
        for index in tags[ob]:attr.data[index].value=True
        ob.modifiers.new(LEGACY,"NODES").node_group=grp
        ob.modifiers.move(1,0)
        ob.data.update()


def spray(parent,index,bark,greens,centre):
    """An editable local sprig. Every petiole begins on a shoot, not in midair."""
    rng=random.Random(290178+index)
    batch=Batches(None)
    vs=[];fs=[];slots=[]
    for j in range(7):
        az=j*2.39996+rng.uniform(-.24,.24)
        r=rng.uniform(.193,.362)
        tip=Vector((r*math.cos(az),r*math.sin(az),rng.uniform(-.155,.182)))
        batch.tube("twig",bark,(0,0,0),tip,.0055,.0019,4)
        for n in range(6):
            p=tip*((n+.8)/6)
            theta=az+(-1 if n%2 else 1)*rng.uniform(.35,1.81)
            along=Vector((math.cos(theta),math.sin(theta),rng.uniform(-.64,.79)))
            across=Vector((-along.y,along.x,rng.uniform(-.48,.48))).normalized()
            base=p+along*rng.uniform(.018,.042)
            batch.tube("twig",bark,p,base,.00145,.0011,4)
            length=rng.uniform(.11,.194); breadth=length*rng.uniform(.27,.43)
            off=len(vs)
            for u,v,z in ((0,0,0),(.20,-.93,.025),(.51,-.81,-.02),(1,0,-.20),
                          (.51,.81,-.02),(.20,.93,.025),(.36,0,.112)):
                vs.append(tuple(base+along*(u*length)+across*(v*breadth)+Vector((0,0,z*length))))
            fs.extend((off+i,off+(i+1)%6,off+6) for i in range(6))
            slots.extend([rng.choice((index,index,0,1,2,3))]*6)
    sticks,polys=batch.registry[("twig",bark)]
    fs.extend(tuple(v+len(vs) for v in poly) for poly in polys)
    slots.extend([4]*len(polys))
    o=mesh(f"教4 · 杨树叶梢母版 {index+1}",vs+sticks,fs,parent,greens+[bark])
    for poly,slot in zip(o.data.polygons,slots):
        poly.material_index=slot
        poly.use_smooth=slot==4 and len(poly.vertices)==4
    o.location=centre
    o.hide_render=True
    o.hide_set(True)
    o["结构"]="局部原点即接枝点。七根小枝各承六根叶柄，叶片基点与叶柄末端重合。"
    return o


def attach(group,index,wood,blades,bark):
    """Small leaders share a fork; attach every terminal stem to its exact source point."""
    q=Batches(group)
    name=f"教4 · 杨树{index} · "
    a,b=wood[0]
    # The trunk tends +0.15 m in y, but the old branch bases used constant y.
    # Bridge to the measured mesh axes; don't translate or re-seed any tree.
    for x,y in wood[1:]:
        tip=x.lerp(y,.045)
        trunk_point=a.lerp(b,project(tip,a,b)[0])
        q.tube(name+"枝基接榫",bark,trunk_point,tip,.043,.026,6)
    buckets=defaultdict(list)
    for _,_,p,r in blades:
        # Group adjacent insertions along the same piece of real wood.
        dist,j,t=min((d,j,t) for j,(x,y) in enumerate(wood) for t,d in [project(p,x,y)])
        x,y=wood[j]
        lateral=(y-x).cross(p-x)
        side=(lateral.z if j else lateral.x)>0
        buckets[j,int(t*3.99),side].append((p,t))
    rng=random.Random(290100+index)
    for (j,_,_),subset in sorted(buckets.items()):
        x,y=wood[j]
        mean=sum((p for p,t in subset),Vector())/len(subset)
        t=sum(z for p,z in subset)/len(subset)
        base=x.lerp(y,max(.012,t-min(.22,.22/(x-y).length)))
        joint=base.lerp(mean,.775)
        use_fork=(joint-base).length>.14 and len(subset)>1
        if use_fork:
            q.tube(name+"二级分叉",bark,base,joint,.022+.0008*min(12,len(subset)),.014,6)
        for p,_ in subset:
            stem=base.lerp(joint,.69+.30*rng.random()) if use_fork else base
            axis=p-stem
            assert axis.length>.004
            kink=stem.lerp(p,.52)+min(.12,.14*axis.length)*Vector(
                (rng.uniform(-.64,.64),rng.uniform(-.64,.64),rng.uniform(-.9,.44)))
            # Longer projecting shoots need a substantial base to read at street scale.
            k=min(1.,axis.length)
            q.tube(name+"枝尖",bark,stem,kink,.012+.010*k,.009+.006*k,6)
            q.tube(name+"枝尖",bark,kink,p,.009+.006*k,.006+.004*k,6)
    for o in q.flush():
        for face in o.data.polygons:
            face.use_smooth=len(face.vertices)==4


def thin_leaf(index):
    """Preserve the original green palette, but let thin leaf blades transmit light."""
    mat=bpy.data.materials[f"杨树 · 碎叶{index}"].copy()
    mat.name=f"教4 · 透光杨叶 {index+1}"
    graph=mat.node_tree
    bs=graph.nodes.get("Principled BSDF")
    through=graph.nodes.new("ShaderNodeBsdfTranslucent")
    graph.links.new(bs.inputs["Base Color"].links[0].from_socket,through.inputs["Color"])
    blend=graph.nodes.new("ShaderNodeMixShader")
    blend.inputs[0].default_value=.30
    graph.links.new(bs.outputs[0],blend.inputs[1])
    graph.links.new(through.outputs[0],blend.inputs[2])
    graph.links.new(blend.outputs[0],graph.nodes.get("Material Output").inputs["Surface"])
    bs.inputs["Specular IOR Level"].default_value=.24
    return mat


def refine_yaolan_b029(scene,parent,data):
    """Use after avenue() and studio(); no keyframes, lights, new trees or camera."""
    if any(c.name==TITLE for c in scene.collection.children_recursive):
        raise ValueError("B029 poplars already refined; do not apply twice.")
    root,trunks,trees,clouds=find_site(scene,data)
    sub=collection(TITLE,root)
    sub["范围"]="教4楼 B029 南侧，摇篮路北缘。保留树干、主枝、树池和原叶簇中心；其余杨树不动。"
    sub["示意边界"]="杨树位置来自原程序布置。枝、叶柄和叶片均为理想化形态，非实测。"
    sub["恢复原貌"]="隐藏此集合，同时禁用上层八个叶点物体的「"+LEGACY+"」修改器。"
    bark=root.objects["杨树外伸分枝"].data.materials[0]
    greens=[thin_leaf(i) for i in range(4)]
    filter_clouds(clouds,trees)
    for index,(tree_id,(wood,blades)) in enumerate(sorted(trees.items()),1):
        group=collection(f"教4 · 杨树{index} · 路北接枝",sub)
        group["原树数组索引"]=tree_id
        attach(group,index,wood,blades,bark)
        proto=spray(group,index-1,bark,greens,wood[0][0].lerp(wood[0][1],.5))
        stems=[(p,max(.62,min(1.38,3.72*math.sqrt(r.x*r.y)))) for ob,i,p,r in blades]
        leaves(group,sprig_nodes(proto),stems,f"教4 · 杨树{index} · 挂接叶梢",random.Random(290700+index))
    bpy.context.view_layer.update()
    return sub

def render(scene,out,label,width=1260,samples=16):
    """Review the existing fixed B029 camera; never write preview settings to the .blend."""
    from refine_zhongbei_walk import preview_filter
    scene.camera=scene.objects[CAMERA]
    scene.render.engine="CYCLES"
    scene.cycles.samples=samples
    scene.cycles.seed=607
    scene.cycles.use_animated_seed=False
    scene.cycles.use_denoising=False
    scene.render.film_transparent=False
    scene.render.use_stamp=False
    scene.render.use_stamp_filename=False
    scene.render.resolution_x=width
    scene.render.resolution_y=round(width/1.5)
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="JPEG"
    scene.render.image_settings.quality=96
    preview_filter(scene)
    target=out/f"teaching4-poplar-{label}.jpg"
    scene.render.filepath=str(target.resolve())
    bpy.ops.render.render(write_still=True,scene=scene.name)
    assert not any(k in target.read_bytes() for k in (b"/workspace/",b"/home/",b"/tmp/"))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--layers",type=Path,default=LOD/"conference-east/scope-layers.json.gz")
    p.add_argument("--preview",choices=("before","after"))
    p.add_argument("--width",type=int,default=1260)
    p.add_argument("--samples",type=int,default=16)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    a.out.mkdir(parents=True,exist_ok=True)
    scene=next(s for s in bpy.data.scenes if s.name.startswith("主场景"))
    bpy.context.window.scene=scene
    existing=any(c.name==TITLE for c in scene.collection.children_recursive)
    if a.preview=="before":
        assert not existing
    elif not existing:
        target=(a.out/"teaching4-avenue.blend").resolve()
        if target==Path(bpy.data.filepath).resolve():raise ValueError("Use a separate output directory")
        parent=next(c for c in scene.collection.children if c.name.startswith("LOD ·"))
        with gzip.open(a.layers,"rt") as fp:
            refine_yaolan_b029(scene,parent,json.load(fp))
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    if a.preview:
        render(scene,a.out,a.preview,a.width,a.samples)


if __name__=="__main__":
    main()

