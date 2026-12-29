"""Flat, editable painted centre dashes on the existing conference-east road."""
import bpy, math
ROAD="residential · w544569995"
MAT="学10西路108 · 旧沥青与黄色虚线（可编辑材质）"
SRC="校方108/6664810 f,b 与独立109/6664809 r：黄虚线、旧沥青与国际会议中心/学10西路参照。尺寸及端点视觉估配，非测绘。"
Y0,Y1=118.0,153.0
START=118.75; DASH=3.6; PERIOD=7.6; WIDTH=.12
# Centreline derives from the two original straight asphalt edges (not a new road).
X0=-100.357; BASEY=114.422
DXDY=(-101.955-X0)/(155.703-BASEY)
HALFWIDTH=2.50
def center(y):return X0+DXDY*(y-BASEY)+HALFWIDTH
def apply(scene):
    o=scene.objects[ROAD]
    assert len(o.data.materials)==1 and o.data.materials[0].name=="旧干沥青"
    asphalt=o.data.materials[0]
    mat=asphalt.copy();mat.name=MAT
    o.data.materials[0]=mat
    mat["依据"]=SRC
    mat["范围"]="仅既有沥青面 Y118–153m 的中轴黄虚线；保留原道宽、原材质纹理、绿带，出入口不加漆。"
    mat["中心线名义宽 m"]=WIDTH;mat["名义单节长度 m"]=DASH;mat["名义节距 m"]=PERIOD
    t=mat.node_tree
    out=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL" and n.is_active_output)
    old=out.inputs["Surface"].links[0].from_socket
    def op(name,mode,a,b):
        n=t.nodes.new("ShaderNodeMath");n.name=name;n.label=name;n.operation=mode
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:t.links.new(v,n.inputs[i])
        return n.outputs[0]
    geo=t.nodes.new("ShaderNodeNewGeometry")
    xyz=t.nodes.new("ShaderNodeSeparateXYZ");t.links.new(geo.outputs["Position"],xyz.inputs[0])
    x,y=xyz.outputs["X"],xyz.outputs["Y"]
    drift=op("旧道路中心线逐米斜率","MULTIPLY",y,DXDY)
    mid=op("实际原路中央","ADD",drift,X0-DXDY*BASEY+HALFWIDTH)
    dist=op("横截面到中心线","SUBTRACT",x,mid)
    absdist=op("中心线横向绝距","ABSOLUTE",dist,0.)
    inwidth=op("名义0.12米油漆宽","LESS_THAN",absdist,WIDTH/2)
    off=op("虚线起点","SUBTRACT",y,START)
    phase=op("虚线重复节距","FLOORED_MODULO",off,PERIOD)
    painted=op("虚线实段","LESS_THAN",phase,DASH)
    lower=op("已核道路南段界","GREATER_THAN",y,Y0)
    upper=op("已核道路北段界","LESS_THAN",y,Y1)
    keep=op("防止油漆越出直路段","MULTIPLY",lower,upper)
    mask=op("油漆最终遮罩","MULTIPLY",op("实段与线宽","MULTIPLY",inwidth,painted),keep)
    # Worn but still legible road paint. No displacement or physical elevation.
    paint=t.nodes.new("ShaderNodeBsdfPrincipled");paint.name="磨旧黄色道路涂料"
    paint.inputs["Base Color"].default_value=(.82,.56,.115,1)
    paint.inputs["Roughness"].default_value=.89
    paint.inputs["Specular IOR Level"].default_value=.12
    mix=t.nodes.new("ShaderNodeMixShader");mix.name="原沥青与平面黄线"
    t.links.new(mask,mix.inputs[0]);t.links.new(old,mix.inputs[1]);t.links.new(paint.outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs["Surface"])
    # Organize the editable road-marking graph without touching the asphalt graph.
    geo.location=(-760,-700);xyz.location=(-560,-700)
    for n in t.nodes:
        if n.type=="MATH" and n.name in ("旧道路中心线逐米斜率","实际原路中央","横截面到中心线","中心线横向绝距","名义0.12米油漆宽","虚线起点","虚线重复节距","虚线实段","已核道路南段界","已核道路北段界","防止油漆越出直路段","实段与线宽","油漆最终遮罩"):
            ix=list(("旧道路中心线逐米斜率","实际原路中央","横截面到中心线","中心线横向绝距","名义0.12米油漆宽","虚线起点","虚线重复节距","虚线实段","已核道路南段界","已核道路北段界","防止油漆越出直路段","实段与线宽","油漆最终遮罩")).index(n.name);n.location=(-340+(ix%5)*180,-700-(ix//5)*180)
    paint.location=(420,-240);mix.location=(690,-80);out.location=(890,-80)
def check(scene):
    o=scene.objects[ROAD];m=o.data.materials[0]
    assert m.name==MAT and m.users==1 and m["依据"]==SRC
    assert len(o.data.vertices)==66 and len(o.data.polygons)==64
    assert all(abs((o.matrix_world@v.co).z-.05244)<.0001 for v in o.data.vertices)
    t=m.node_tree
    n=t.nodes["原沥青与平面黄线"];assert n.inputs[0].links[0].from_node.name=="油漆最终遮罩"
    assert n.inputs[1].is_linked and n.inputs[2].links[0].from_node.name=="磨旧黄色道路涂料"
    assert all(t.nodes[x].operation==op for x,op in [("虚线重复节距","FLOORED_MODULO"),("虚线实段","LESS_THAN"),("名义0.12米油漆宽","LESS_THAN")])
    return dict(road_mesh_vertices=66,road_mesh_faces=64,flat_yellow_paint_shader=True,reference_stations=2,paint_extent_m=Y1-Y0,nominal_dash_length_m=DASH,nominal_period_m=PERIOD,nominal_width_m=WIDTH,no_road_elevation_change=True)
