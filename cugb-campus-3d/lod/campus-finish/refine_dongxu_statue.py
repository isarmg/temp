"""Model the visible stonework and coat silhouette, not a scanned portrait."""
import math
import bpy
from mathutils import Vector
from build_blender import collection
from build_east_gate import Batches,noise_mat

SOURCE="https://www.cugb.edu.cn/xynews/43236.jhtml"
PANO="https://www.cugb.edu.cn/pano/qjxy/b/"
COL="冬旭广场 · 毛泽东像外观和正面步级"
LEGACY="冬旭广场毛泽东像（剪影示意）"
VIEW=("冬旭广场 · 雕像服装轮廓与基座",(493.1,8.5,3.42),(475.25,11.87,4.28),36)

def object_bounds(o):
    q=[o.matrix_world@Vector(v) for v in o.bound_box]
    return tuple((min(v[i] for v in q),max(v[i] for v in q)) for i in range(3))

def loft(g,key,mat,x,y,rows,kind="",n=36):
    # z, then centre displacement along E/N, then the E/N semiaxes.
    v=[]
    for j,(z,a,b,R,S) in enumerate(rows):
        for i in range(n):
            t=math.tau*i/n; c,s=math.cos(t),math.sin(t)
            xx=R*c; yy=S*s; zz=z
            if kind=="coat":
                fac=max(0,1-(z-4.23)/3.31)
                zz+=max(0,s)*.36*fac+max(0,-s)*.08*fac
                xx+=.045*math.sin(5*t+z*.6)*fac
            if kind=="face":
                if c>0:
                    def profile(d,w):return math.exp(-(d/w)**2)
                    xx+=c**16*.160*profile(z-8.12,.075)
                    eyes=profile(abs(yy)-.12,.067)
                    xx+=c**3*eyes*(-.090*profile(z-8.188,.043)+.048*profile(z-8.248,.032))
                    xx+=c**8*(.035*profile(z-8.02,.031)-.032*profile(z-7.985-.028*abs(yy),.019))
                    xx+=.040*c**3*profile(abs(yy)-.17,.063)*profile(z-8.085,.045)
                hairline=8.295-.15*max(0,-c)-.05*abs(s)
                crest=.018*math.sin(11*t+.42*math.cos(8*t))
                zz+=crest*min(1,max(0,(z-hairline)/.072))*.55
                xx+=crest*c*min(1,max(0,(z-hairline)/.064))
                yy+=crest*s*min(1,max(0,(z-hairline)/.064))
                # Subtle head turn towards the southern side of the campus entry.
                cos,sn=.978148,-.207912
                xx,yy=xx*cos-yy*sn,xx*sn+yy*cos
            v.append((x+a+xx,y+b+yy,zz))
    f=[tuple(reversed(range(n)))]
    for j in range(len(rows)-1):
        f.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n))
    f.append(tuple(range(len(v)-n,len(v))))
    g.surf(key,mat,v,f)

def apply_dongxu_statue(scene):
    old=bpy.data.collections[LEGACY]
    base=next(o for o in old.objects if o.name.startswith("中轴雕像 ·"))
    (x0,x1),(y0,y1),_=object_bounds(base)
    x=(x0+x1)/2;y=(y0+y1)/2
    assert abs(x-474.9)<.001 and len(old.objects)==10
    dst=collection(COL,old)
    dst["依据"]=PANO+"；060/6664858 f 与 031/6664887 b 的可见正面及斜向侧面；"+SOURCE
    dst["精度"]="双手背后、长衣前摆、深色勒脚及短阶为轮廓近似。头部是石雕特征概括，不是扫描肖像。遮挡背面、铭文字样、尺寸留作估设。"
    old["显示"]="历史剪影留作比较，除赭红座主体外隐藏；本轮实景近似在子集合。"
    for o in old.objects:
        if o!=base:o.hide_render=o.hide_viewport=True
    for name in ("基座压顶","基座底座台阶"):
        o=scene.objects.get(name)
        if o:o.hide_render=o.hide_viewport=True
    g=Batches(dst)
    stone=noise_mat("冬旭雕像 · 淡暖色雕石","c0c2bc","e9e7da",.65,13,255,.0017)
    darker=noise_mat("冬旭雕像 · 背阴刻缝","86857f","aaa798",.82,11,240,.002)
    grey=noise_mat("冬旭台阶 · 细灰花岗石","686966","a2a29a",.79,17,220,.004)
    coal=noise_mat("冬旭陵座 · 深灰石勒脚","373938","555650",.77,12,230,.003)
    red=noise_mat("冬旭雕像 · 赭红台面微差","815847","a37560",.78,15,240,.0025)
    joint=noise_mat("冬旭雕像 · 暖赭接缝","ada294","bcb0a0",.87,13,200,.002)
    g.box("冬旭台基 · 灰石平台",grey,x+.56,y,.381,7.62,9.2,.638)
    g.box("冬旭台基 · 深色薄勒脚",coal,x,y,.776,x1-x0+.12,y1-y0+.12,.152)
    g.box("冬旭台基 · 红石平盖",red,x,y,3.017,x1-x0+.08,y1-y0+.08,.134)
    g.box("冬旭台基 · 白石像座",stone,x,y,3.211,2.44,2.44,.27)
    # Model beds touch the existing z=.183 stone path. Four top elevations.
    inner=x+4.255
    for i in range(4):
        east=x+6.04-.455*i
        h=.183+(.700-.183)*(i+1)/4
        g.box("冬旭台基 · 东向四级接地石阶",grey,(inner+east)/2,y,(h+.13)/2,east-inner,3.30,h-.13)
        g.box("冬旭台基 · 石阶暗细沿",coal,east-.018,y,h-.036,.028,3.34,.034)
    # Thin flush courses imitate the photo's pale joints, not a guessed plaque.
    for k in range(1,4):
        z=.84+(3.00-.84)*k/4
        g.box("冬旭台基 · 赭红横缝",joint,x1+.003,y,z,.012,y1-y0,.012)
        for dy in (y0-.003,y1+.003):
            g.box("冬旭台基 · 赭红横缝",joint,x,dy,z,x1-x0,.012,.012)
    for k in range(1,6):
        yy=y0+(y1-y0)*k/6
        g.box("冬旭台基 · 赭红竖缝",joint,x1+.004,yy,1.921,.012,.012,2.158)
        for dy in (y0-.003,y1+.003):
            xx=x0+(x1-x0)*k/6
            g.box("冬旭台基 · 赭红竖缝",joint,xx,dy,1.921,.012,.012,2.158)
    for sid,shift in ((-1,.19),(1,-.13)):
        yy=sid*.344
        loft(g,"冬旭雕像 · 石雕裤管轮廓",stone,x,y,[
            (3.324,shift,yy,.26,.245),(3.62,shift,yy,.29,.27),
            (4.24,shift*.75,yy,.285,.284),(4.73,0,yy,.32,.28),(5.25,-.03,yy,.34,.285)])
        g.ellipsoid("冬旭雕像 · 石雕鞋型",stone,x+shift+.13,y+yy,3.43,.40,.255,.125,20,12)
    loft(g,"冬旭雕像 · 大衣主轮廓",stone,x,y,[
        (4.34,-.04,.03,.50,.63),(4.65,-.06,.013,.55,.72),(5.28,-.09,.01,.57,.72),
        (5.65,-.10,.01,.56,.75),(6.23,-.07,.016,.52,.76),(6.81,-.04,0,.50,.79),
        (7.17,-.015,0,.52,.83),(7.40,.008,0,.44,.76),(7.57,.02,0,.32,.50),
        (7.68,.03,0,.245,.27)],"coat",48)
    for side in (-1,1):
        loft(g,"冬旭雕像 · 双臂收在身后",stone,x,y,[
            (5.62,-.33,side*.57,.14,.14),(5.98,-.40,side*.70,.20,.20),
            (6.36,-.34,side*.81,.24,.235),(6.78,-.17,side*.81,.25,.246),
            (7.14,-.08,side*.74,.253,.239),(7.40,-.08,side*.61,.20,.20)],n=26)
    # Thick asymmetric sheet front-left, matching the direction of the
    # wind-lifted hem visible in both views. No moulded/textured photo copying.
    sheet=[(.49,-.09,6.32),(.60,-.42,6.14),(.75,-.75,5.86),
           (.86,-1.02,5.55),(.89,-1.23,5.37),(.63,-1.13,5.05),
           (.49,-.90,5.10),(.36,-.73,5.25),(.25,-.50,5.54),
           (.40,-.23,6.02)]
    vv=[(x+a,y+b,z) for a,b,z in sheet]
    center=(x+.69,y-.70,5.66)
    g.surf("冬旭雕像 · 翻起衣摆",stone,vv+[center],[(len(vv),i,(i+1)%len(vv)) for i in range(len(vv))])
    for sign in (-1,1):
        g.tube("冬旭雕像 · 衣领浅刻",darker,(x+.43,y+sign*.06,7.40),
               (x+.39,y+sign*.33,7.53),.013,.011,7)
    loft(g,"冬旭雕像 · 面东头部概括",stone,x,y,[
        (7.60,.02,0,.234,.225),(7.79,.04,0,.30,.24),(7.91,.096,0,.314,.275),
        (7.95,.096,0,.321,.284),(7.985,.092,0,.324,.292),(8.020,.074,0,.327,.30),
        (8.058,.065,0,.335,.309),(8.10,.054,0,.342,.317),(8.132,.046,0,.349,.320),
        (8.160,.038,0,.357,.330),(8.188,.028,0,.353,.328),(8.218,.017,0,.347,.333),
        (8.248,.012,0,.354,.336),(8.29,.007,0,.365,.34),(8.33,.003,0,.357,.33),(8.36,-.002,0,.340,.315),
        (8.435,-.021,0,.28,.24),(8.47,-.037,0,.12,.095)],"face",72)
    for side in (-1,1):
        g.ellipsoid("冬旭雕像 · 耳廓概括",stone,x-.094,y+side*.313,8.075,.116,.074,.139,16,12)
    for o in g.flush():
        if "翻起衣摆" in o.name:
            s=o.modifiers.new("雕石衣摆厚度","SOLIDIFY");s.thickness=.067
        if o.name.startswith("冬旭雕像"):
            for p in o.data.polygons:p.use_smooth=True
    return dst
