"""B024 south lawn's photographed low pickets, separate from road railing."""
from math import floor
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL = "学9南侧 · 草地低栅与石边"
WEST, EAST = 62., 97.
PITCH = .182
N = floor((EAST-WEST)/PITCH)
PHOTO = "校方全景 113/6664805/b、115/6664803/b,r、119/6664799/l"
CURB_BOTTOM, CURB_TOP = -.022, .085
RAILS = ((.171,.203),(.274,.306))


def edge(x):
    """Dual-view ratio of wall to white rail, on the existing model coordinate system."""
    return 125.7466 + .02494*(x-WEST)


def coord(x, y, z):
    return x,edge(x)+y,z


class Faces:
    def __init__(self):
        self.vertices, self.faces = [], []

    def add(self, vertices, faces):
        k=len(self.vertices)
        self.vertices.extend(vertices)
        self.faces.extend(tuple(k+i for i in f) for f in faces)

    def prism(self, lo, hi, y0, y1, z0, z1):
        q=((lo,y0),(hi,y0),(hi,y1),(lo,y1))
        self.add([coord(x,y,z) for z in (z0,z1) for x,y in q],
                 ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

    def picket(self, x, top):
        half=.036
        section=((x-half,CURB_TOP-.002),(x+half,CURB_TOP-.002),(x+half,top-.025),
                 (x,top),(x-half,top-.025))
        vertices=[coord(a,y,z) for y in (-.023,.011) for a,z in section]
        sides=[(j,j+5,(j+1)%5+5,(j+1)%5) for j in range(5)]
        self.add(vertices, (tuple(range(5)),tuple(range(9,4,-1)),*sides))

    def mesh_object(self, coll, label, material):
        name=COL+" · "+label
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.vertices,[],self.faces)
        me.update()
        assert not me.validate(verbose=False)
        me.materials.append(material)
        o=bpy.data.objects.new(name,me)
        coll.objects.link(o)
        o["实景依据"]=PHOTO
        o["模型范围"]="已证直段的一部分；非测绘，不估封端或失去视野的缺口。"
        return o


def mat(name,rgb):
    name=COL+" · "+name
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1.)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*rgb,1.)
    bs.inputs["Roughness"].default_value=.82
    return m


def apply_dorm9_lawn_edge(scene):
    current=bpy.data.collections.get(COL)
    if current is not None:
        assert len(current.objects)==4
        return
    coll=bpy.data.collections.new(COL)
    scene.collection.children.link(coll)
    stone=mat("浅灰石边",(.32,.306,.268))
    picket=mat("深色栅条",(.064,.073,.042))
    support=mat("深色横档",(.057,.065,.037))
    a=Faces()
    a.prism(WEST,EAST,-.091,.091,CURB_BOTTOM,CURB_TOP)
    a.mesh_object(coll,"石边",stone)
    t=Faces()
    for j in range(N):
        x=WEST+(j+.5)*(EAST-WEST)/N
        t.picket(x,(.378,.370,.383,.375)[j%4])
    t.mesh_object(coll,"低栅条",picket)
    for i,(a,b) in enumerate(RAILS):
        f=Faces(); f.prism(WEST,EAST,.009,.045,a,b)
        f.mesh_object(coll,("下横档","上横档")[i],support)


def check_dorm9_lawn_edge(scene):
    coll=bpy.data.collections[COL]
    assert len(coll.objects)==4
    o={ob.name.rsplit(" · ",1)[1]:ob for ob in coll.objects}
    def bvh(ob):
        d=ob.data
        assert ob.type=="MESH" and ob.visible_get() and ob["实景依据"]==PHOTO
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in d.vertices],[p.vertices[:] for p in d.polygons])
    curb,pickets,a,b = (bvh(o[k]) for k in ("石边","低栅条","下横档","上横档"))
    assert len(o["低栅条"].data.vertices)==10*N
    step=(EAST-WEST)/N
    def down(tree,x,offset):
        return tree.ray_cast(Vector(coord(x,offset,.7)),Vector((0,0,-1)),1.)[0]
    count=0
    for j in range(N):
        x=WEST+(j+.5)*step
        assert abs(down(curb,x,0).z-CURB_TOP)<1e-5
        assert .365<down(pickets,x,0).z<.386
        assert down(pickets,x+.47*step,0) is None
        for t in (a,b):
            assert down(t,x,.029) is not None
        count+=5
    for x in (WEST-.10,EAST+.10):
        for t in (curb,pickets,a,b):
            assert down(t,x,0) is None
            count+=1
    assert len(bpy.data.scenes)==22
    return {"meshes":4,"pickets":N,"checks":count,"partial_length_m":EAST-WEST}


if __name__=="__main__":
    scene=bpy.context.scene
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if args==["verify"]:
        print("B024 lawn edge",check_dorm9_lawn_edge(scene))
    elif len(args)==2 and args[0]=="apply":
        apply_dorm9_lawn_edge(scene)
        bpy.context.view_layer.update()
        print("B024 lawn edge",check_dorm9_lawn_edge(scene))
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[1]).resolve()),compress=True)
    else:
        raise SystemExit("Use -- verify or -- apply OUTPUT.blend")
