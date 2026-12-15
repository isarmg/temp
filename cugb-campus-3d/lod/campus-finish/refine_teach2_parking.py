"""Only the observed parking apron next to Teaching Building 2."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_east_gate import noise_mat

COL="教2楼东侧停车场 · 已核实可见硬地"
NAME="教2楼东侧停车场 · 浅灰面层"
RING=((459.0,195.8),(478.5,194.4),(503.8,194.7),(507.9,197.5),
      (507.2,224.6),(504.9,226.7),(460.2,226.7),(457.9,223.8))
TOP,BASE=-.013,-.038
REPORT="https://www.cugb.edu.cn/xynews/52393.jhtml"
PHOTO="https://www.cugb.edu.cn/u/cms/www/202609/30201152mokj.jpg"
AERIAL="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/19/198502/431585"

def parking_ring_contains(x,y):
    return all((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])>=-1e-8
               for a,b in zip(RING,RING[1:]+RING[:1]))

def apply_teach2_parking(scene,parent=None):
    assert bpy.data.collections.get(COL) is None
    c=bpy.data.collections.new(COL)
    (parent or scene.collection).children.link(c)
    c["来源"]="\n".join((REPORT,PHOTO,AERIAL))
    c["范围"]="仅教二楼以东可辨现状停车硬地；不是黄色七块。尺寸为航影拟合。"
    c["未建"]="不推测完整红线、泊位数、闸门、车辆或车位标线。"
    mat=noise_mat("教2东停车面 · 暖灰细骨料","a6a6a1","b8b9b4",.90,12,125,.0009)
    n=len(RING)
    vs=[(x,y,z) for z in (BASE,TOP) for x,y in RING]
    fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    m=bpy.data.meshes.new(NAME);m.from_pydata(vs,[],fs);m.update()
    o=bpy.data.objects.new(NAME,m);c.objects.link(o);m.materials.append(mat)
    o["地物用途"]="停车场"
    return c

def check_teach2_parking(scene):
    view=scene.view_layers[0];view.update();dg=view.depsgraph
    lot=scene.objects[NAME];assert not lot.hide_render and len(lot.data.polygons)==len(RING)+2
    ids={o.get("档案编号") for o in scene.objects}
    assert set(f"B{i:03}" for i in range(96,104))<=ids
    assert {"B007","B008","B009","B032"}<=ids
    terrain=scene.objects["OSM 校园地表"]
    mesh=terrain.data
    bvh=BVHTree.FromPolygons([terrain.matrix_world@v.co for v in mesh.vertices],
                             [tuple(p.vertices) for p in mesh.polygons])
    down=Vector((0,0,-1));count=0
    for x in range(457,510):
        for y in range(194,228):
            if not parking_ring_contains(x+.3,y+.3):continue
            pt=Vector((x+.3,y+.3,1.2))
            if x%3==0 and y%3==0:
                ok,p,n,_,ob,_=scene.ray_cast(dg,pt,down,distance=1.6)
                assert ok and ob==lot and abs(p.z-TOP)<.0001 and n.z>.99,(x,y,ob,p)
            ground=bvh.ray_cast(pt,down,1.6)[0]
            assert ground and BASE+.002<ground.z<TOP-.001,(x,y,ground)
            count+=1
    assert count>1300
    return {"editable_surfaces":1,"ground_and_surface_probes":count,"preserved_yellow_buildings":7}
