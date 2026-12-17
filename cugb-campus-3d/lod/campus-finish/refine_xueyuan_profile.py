"""Rebuild only the divided municipal carriageways east of the campus."""
import bpy
from mathutils import Vector

COL = "46 · 学院路 · 分向车行面与中隔带"
# y, western outside/inside, eastern inside/outside. Approx. orthophoto
# picks, rounded to 0.5 m; no surveyed boundaries or lane count assumed.
P = (
  (-96, 537.0, 550.0, 558.0, 572.0),
  (-80, 537.0, 549.5, 557.0, 571.0),
  (-40, 536.0, 548.0, 556.0, 570.0),
  (0,   534.5, 546.5, 555.0, 568.0),
  (40,  533.5, 545.0, 553.5, 567.0),
  (80,  532.5, 543.5, 552.0, 566.0),
  (120, 531.0, 542.0, 550.5, 565.0),
  (160, 529.5, 541.0, 549.0, 563.5),
  (200, 528.5, 539.5, 548.0, 562.0),
  (260, 526.5, 538.0, 546.5, 560.0),
  (320, 525.0, 536.5, 545.0, 558.0),
  (345, 524.5, 535.5, 544.0, 557.0),
)

def apply_xueyuan_profile(scene,parent):
    old=scene.objects.get("学院路.002")
    wide=scene.objects.get("学院路 · 干燥沥青")
    if not old or not wide or bpy.data.collections.get(COL):
        raise ValueError("Expected untouched east-gate model")
    assert len(old.data.vertices)==72
    assert all(p[1]<p[2]<p[3]<p[4] for p in P)
    existing=old.data.materials[0]
    # The 109 m presentation slab must not be visible in a view layer.
    old.hide_render=True; old.hide_viewport=True
    wide.hide_render=True; wide.hide_viewport=True
    c=bpy.data.collections.new(COL);parent.children.link(c)
    mat=bpy.data.materials.new("学院路 · 中央植被低带")
    mat.use_nodes=True
    color=(.17,.177,.11,1)
    mat.diffuse_color=color
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=color
    shader.inputs['Roughness'].default_value=.93
    spec=(("靠校园侧主车行面",1,2,.065,existing),("中央绿化分隔带",2,3,.104,mat),
          ("远校园侧主车行面",3,4,.065,existing))
    for label,l,r,z,surface in spec:
        title="学院路实景断面 · "+label
        verts=[(p[k],p[0],z) for p in P for k in (l,r)]
        faces=[(i,i+1,i+3,i+2) for i in range(0,len(verts)-2,2)]
        m=bpy.data.meshes.new(title);m.from_pydata(verts,[],faces);m.update()
        o=bpy.data.objects.new(title,m);c.objects.link(o);m.materials.append(surface)
        o["证据"]="Esri World Imagery z19：校东有分向车道及实体隔带；手工读数约±2 m，非实测。"
        o["范围"]="校段正射可比区间。学校侧辅路、校门、坡道、护栏与树保持原状。"
    bpy.context.view_layer.update()

def verify_xueyuan_profile(scene):
    names=["靠校园侧主车行面","中央绿化分隔带","远校园侧主车行面"]
    objects=[scene.objects["学院路实景断面 · "+n] for n in names]
    assert scene.objects["学院路.002"].hide_render
    assert scene.objects["学院路 · 干燥沥青"].hide_render
    for i,(a,b) in enumerate(zip(P,P[1:])):
        y=(a[0]+b[0])/2
        for j,obj in enumerate(objects):
            x=(a[1+j]+a[2+j]+b[1+j]+b[2+j])/4
            hit=scene.ray_cast(bpy.context.evaluated_depsgraph_get(), (x,y,12),(0,0,-1),distance=12)
            if not hit[0] or hit[4].name!=obj.name:
                raise AssertionError((i,j,hit[4].name if hit[0] else 'no-hit',x,y))
    return (len(objects), 3*(len(P)-1))

if __name__=="__main__":
    import sys
    a=sys.argv[sys.argv.index("--")+1:]
    s=bpy.context.scene
    if a[0]=="verify": print("road verified",verify_xueyuan_profile(s),flush=True)
    else:
        apply_xueyuan_profile(s,s.collection)
        print("road verified",verify_xueyuan_profile(s),flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=a[0],compress=True)
