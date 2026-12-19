"""Refit the visible divided approach of Chengfu Road west of Xueyuan Road."""
from math import ceil
from statistics import fmean

import bmesh
import bpy
from mathutils import Vector

ROAD = "成府路"
SOUTH = "成府路.001"
REV = {ROAD:"成府路北半幅航影校准", SOUTH:"成府路南半幅航影校准"}
RAW = "航影校准前网格"
# X coordinates and median-per-station Y picks in the existing EPSG:32650
# local frame, rounded computationally to millimeters, not survey precision.
# Each pair is [north median face, north curb toe]. Sources in the audit.
PICKS = (
    (460.576, 367.119, 377.838),
    (466.074, 367.306, 378.254),
    (471.571, 367.380, 378.442),
    (477.067, 367.340, 378.516),
    (482.562, 367.528, 378.475),
)
SOUTH_PICKS = (
    (460.576, 351.723, 365.408),
    (466.074, 351.683, 365.596),
    (471.571, 351.643, 365.556),
    (477.067, 351.830, 365.743),
    (482.562, 351.790, 365.931),
)
BEGIN, END = 423.0, 508.0
FIRST, LAST = PICKS[0][0], PICKS[-1][0]
SOURCE = "Esri World Imagery z19 row198499–198500 x431584–431585；相对影像尺度，非现场测量"


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t*t*(3.0-2.0*t)


def original_faces(road, mesh):
    m = road.matrix_world
    v = [m @ a.co for a in mesh.vertices]
    return [tuple(v[i] for i in p.vertices) for p in mesh.polygons]


def limits(faces, x):
    yy = []
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            if a.x <= x < b.x or b.x <= x < a.x:
                yy.append(a.y + (x-a.x)*(b.y-a.y)/(b.x-a.x))
    if not yy:
        raise ValueError(f"{ROAD}: no pavement at model X={x:.4f}")
    return min(yy), max(yy)


def linear_fit(picks, i):
    mx = fmean(p[0] for p in picks)
    my = fmean(p[i] for p in picks)
    slope = sum((p[0]-mx)*(p[i]-my) for p in picks) / sum((p[0]-mx)**2 for p in picks)
    return mx, my, slope


FIT = {key:tuple(linear_fit(picks,i) for i in (1,2))
       for key,picks in ((ROAD,PICKS),(SOUTH,SOUTH_PICKS))}


def profile(faces, x, key):
    old = limits(faces, x)
    w = smooth((x-BEGIN)/(FIRST-BEGIN))*smooth((END-x)/(END-LAST))
    xx = min(LAST, max(FIRST, x))
    return tuple(a+(y+s*(xx-t)-a)*w for a, (t, y, s) in zip(old, FIT[key]))


def stations():
    pts = (BEGIN, FIRST, LAST, END)
    return [a+(b-a)*k/ceil(b-a) for a,b in zip(pts,pts[1:])
            for k in range(ceil(b-a))] + [END]


def apply_chengfu_north_approach(scene):
    north, south = scene.objects.get(ROAD), scene.objects.get(SOUTH)
    if north is None or south is None:
        raise ValueError("North and south template strips must both exist")
    if any(road.get(RAW) for road in (north,south)):
        if not all(bpy.data.meshes.get(road.get(RAW,"")) for road in (north,south)):
            raise ValueError("Prior revision or missing audit source mesh")
        return north,south
    source={road.name:original_faces(road,road.data) for road in (north,south)}
    for x in stations():
        lo,hi=limits(source[ROAD],x)
        so,si=limits(source[SOUTH],x)
        if not (so < si < lo < hi) or not all(7.95 < w < 8.10 for w in (hi-lo,si-so)):
            raise ValueError(f"Unexpected template geometry at {x:g}")
    fitted=tuple(fit_road(road,source[road.name]) for road in (north,south))
    for road,mesh in zip((north,south),fitted):
        road.data.use_fake_user=True
        road[RAW]=road.data.name
        road.data=mesh
        road["航影来源"]=SOURCE
        road["局部取样范围 X[m]"]=(FIRST,LAST)
        road["模型接线范围 X[m]"]=(BEGIN,END)
        road["车行铺面说明"]="外侧人行道路缘至中分隔带；包含实见的同面边带，不推断各车道宽度"
    return north,south


def fit_road(road,f):
    mesh=road.data
    if not mesh.materials or road.hide_render:
        raise ValueError("Road template material/visibility does not match the baseline")
    transform = road.matrix_world
    inverse = transform.inverted()
    temp = bmesh.new()
    try:
        temp.from_mesh(mesh)
        for x in stations():
            # Split all original triangles at exact constant-world-X planes;
            # the in-place vertex map keeps welded connectivity and old edges.
            pt = inverse @ Vector((x,0,0))
            norm = transform.to_3x3().transposed() @ Vector((1,0,0))
            bmesh.ops.bisect_plane(
                temp, geom=list(temp.verts)+list(temp.edges)+list(temp.faces),
                dist=0.00001, plane_co=pt, plane_no=norm,
            )
        for v in temp.verts:
            p = transform @ v.co
            if BEGIN+.0001 < p.x < END-.0001:
                a,b = limits(f,p.x)
                lo,hi = profile(f,p.x,road.name)
                frac=(p.y-a)/(b-a)
                if not -.001 < frac < 1.001:
                    raise ValueError("Road had a disconnected or nonmonotonic span")
                p.y=lo+(hi-lo)*frac
                v.co=inverse @ p
        fitted=bpy.data.meshes.new(REV[road.name])
        for material in mesh.materials:
            fitted.materials.append(material)
        temp.normal_update()
        temp.to_mesh(fitted)
        if fitted.validate(verbose=False):
            raise ValueError("Invalid fitted road mesh")
        fitted.update()
    finally:
        temp.free()
    return fitted
