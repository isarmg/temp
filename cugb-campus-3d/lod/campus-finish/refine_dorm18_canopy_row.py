"""B013 south, first complete row of three ordinary balcony bays above porch."""
from __future__ import annotations

import bpy

from refine_dorm18_eave import _shape, dz
from refine_dorm18_south import A_TOP, B_TOP, HEIGHT_LIMIT, MASK as LOW_MASK, OLD, frame, root_of
from refine_dorm18_upper import GROUP as UPPER_GROUP, STOREY, _mesh, bay, floor, local, members

SCOPE = "22h · 学18楼 · 南门挑檐上首排普通阳台透栅"
GROUP = "B013 · 南门挑檐上首排旧腰栏停显"
MODIFIER = "B013 · 挑檐上首排普通阳台高栅"
LEVEL = 2
COLUMNS = (4, 5, 6)
VIEWS=(
    "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_u.jpg",
    "https://www.cugb.edu.cn/pano/qjxy/b/assets/resource/prod/97f3ad3fe8x/60ajkOumea7/69255117/imgs/mobile_b.jpg",
    "https://img.dxsbb.com/upFiles/infoImg/2022082934836825.jpg",
)


def group_vertices(obj, name):
    vg=obj.vertex_groups.get(name)
    if vg is None:
        return set()
    return {v.index for v in obj.data.vertices
            if any(g.group==vg.index and g.weight>.9 for g in v.groups)}


def old_rails(root,f):
    mask={}
    for suffix,offset in (("实体阳台栏杆",.595),("横扶杆",.60)):
        o,=[o for o in bpy.data.collections[OLD].objects if o.name.endswith(" · "+suffix)]
        assert o.parent==root and o.modifiers.get(LOW_MASK) and o.data.shape_keys
        xyz=[local(f,o.matrix_world@v.co) for v in o.data.vertices]
        assert len(xyz)%8==0 and len(o.data.polygons)==len(xyz)*6//8
        p=bay(f,0)[1]-bay(f,0)[0]
        indices=set()
        by={j:0 for j in COLUMNS}
        for i in range(0,len(xyz),8):
            x,d,z=zip(*xyz[i:i+8])
            j=int(((min(x)+max(x))/2-bay(f,0)[0])/p)
            k=round(((min(z)+max(z))/2-.51-offset)/STOREY)
            if j not in by or k!=LEVEL:
                continue
            lo,hi=bay(f,j)
            assert lo+.07 < min(x) < max(x) < hi-.07 and min(z)>HEIGHT_LIMIT
            assert .84 < min(d) < max(d) < .94
            indices.update(range(i,i+8))
            by[j]+=1
        n=round((p-.21)/.164)+1 if suffix=="实体阳台栏杆" else 2
        assert set(by.values())=={n}
        assert not (indices & group_vertices(o,o.modifiers[LOW_MASK].vertex_group))
        assert not (indices & group_vertices(o,UPPER_GROUP))
        mask[o]=indices
    return mask


def apply_dorm18_canopy_row(scene,parent,full):
    scene.view_layers[0].update()
    root=root_of(scene)
    f,_=frame(full)
    assert A_TOP < bay(f,COLUMNS[0])[0] < bay(f,COLUMNS[-1])[1] < B_TOP
    assert bpy.data.collections.get(SCOPE) is None
    masks=old_rails(root,f)
    col=bpy.data.collections.new(SCOPE)
    (parent or scene.collection).children.link(col)
    col["公开影像"]="；".join(VIEWS)
    col["范围"]="南口四方井挑檐上第一普通排中间三跨；不改下方出入口、不扩到其余层或两端。"
    col["实测界限"]="辨认浅灰高栅和下方深银横杆；旧模型层与跨用作比例锚，不代表实测。"
    mats=[bpy.data.materials[n] for n in
            ("学18南 · 灰白高竖钢栅","学18南 · 低段深银横护杆")]
    parts=[part for j in COLUMNS for part in members(f,j,LEVEL)]
    ob=_mesh(col,root,f,"B013 · 挑檐上首排中间三跨 · 独立实栅",parts,mats)
    ob["原层板序"]=LEVEL
    ob["跨号0基准"]=list(COLUMNS)
    ob["公开证据"]="18号楼专设全景雨棚上方及独立门东斜照"
    scene.view_layers[0].update()
    # Anchor upper ends and their crossbar to the next slab in both eave
    # states; this displaced bay starts on the unchanged level-2 datum.
    _shape(ob,root,{i:dz(LEVEL+1) for i,v in enumerate(ob.data.vertices)
                    if (ob.matrix_world@v.co).z>floor(LEVEL)+2.})
    for o,indices in masks.items():
        vg=o.vertex_groups.new(name=GROUP)
        vg.add(sorted(indices),1.,"REPLACE")
        m=o.modifiers.new(MODIFIER,"MASK")
        m.vertex_group=vg.name
        m.invert_vertex_group=True
        m.use_smooth=False
    return col
