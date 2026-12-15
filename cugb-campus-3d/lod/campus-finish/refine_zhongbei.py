"""Public-pano interpretation of Zhongbei Road markings and edge furniture."""
import math
from build_blender import collection
from build_east_gate import Batches, noise_mat

REF_IDS=[6664833,6664835,6664836,6664837]


def refine_zhongbei(scene,parent,data):
    c=collection("09 · 中北路标线和慢行过街（全景参考）",parent)
    c["参考全景"]="https://www.cugb.edu.cn/pano/qjxy/b/"
    c["对应机位"]="、".join(map(str,REF_IDS))
    c["建模口径"]="照片确认中心黄白双线、斑马线、彩色收边、橡胶减速带；以原路面走向为限，长度和具体位置为静态视觉复原。"
    m={k:noise_mat(n,a,b,rough,10,140,.0014) for k,n,a,b,rough in [
        ("white","中北路旧交通白漆","a6aaa2","eeeede",.69),
        ("yellow","中北路双黄交通漆","b08b2b","f5c84c",.66),
        ("blue","过街收边蓝色漆","3987ab","62b8d3",.64),
        ("black","橡胶减速带暗块","333632","53564d",.82),
        ("rail","慢行分隔钢管","adb8b7","d9ded4",.61)]}
    road=next(r for r in data["road_surfaces"] if r["name"]=="中北路")["polygon"][0]
    q=Batches(c)
    def measure(y):
        hits=[x+(b-x)*(y-a)/(d-a) for (x,a),(b,d) in zip(road,road[1:]+road[:1])
             if (a<=y<d) or (d<=y<a)]
        if len(hits)<2:return None
        x0,x1=min(hits),max(hits)
        return ((x0+x1)/2,(x1-x0)/2)
    def line(y0,y1,off,w,z,mat,name):
        a=measure(y0);b=measure(y1)
        if not a or not b or min(a[1],b[1])<abs(off)+w/2:return
        x0=a[0]+off;x1=b[0]+off
        q.surf(name,m[mat],[(x0-w/2,y0,z),(x0+w/2,y0,z),(x1+w/2,y1,z),(x1-w/2,y1,z)],[(0,1,2,3)])
    crossing=[120.7,193.2,209.0]
    for start,end in [(137.,185.6),(197.7,204.6),(213.5,234.8)]:
        steps=round((end-start)/1.6)
        for i in range(steps):
            a=start+(end-start)*i/steps;b=start+(end-start)*(i+1)/steps
            for d in (-1,1):
                line(a,b,d*.105,.117,.067,"yellow","断口清楚的两道黄线")
                line(a,b,d*.29,.107,.068,"white","中心线两侧白色收边")
    for n,y in enumerate(crossing):
        w=measure(y)
        if not w:continue
        nbar=max(4,int((2*w[1]-.38)/.66))
        for i in range(nbar):
            x=(i-(nbar-1)/2)*.66
            line(y-1.55,y+1.55,x,.35,.072,"white","中北路斑马线 · "+str(n+1))
            if n:
                mat=("blue","yellow","white")[i%3]
                line(y-1.82,y-1.57,x,.63,.073,mat,"全景可见蓝黄白小格收边")
        if n:
            for i in range(nbar*2):
                off=(i-(nbar*2-1)/2)*.325
                p=measure(y+3.5)
                if not p or abs(off)+.15>p[1]-.08:continue
                q.box("橡胶减速带 · 黄黑分块",m["yellow" if i%2==0 else "black"],
                      p[0]+off,y+3.55,.082,.31,.39,.044,-.019)
    for start,end in [(143,183),(217,232)]:
        for y in range(start,end):
            a,b=measure(y),measure(y+1)
            if not a or not b:continue
            x=a[0]+a[1]-.20;xx=b[0]+b[1]-.20
            q.between("慢行低护栏 · 边线",m["rail"],(x,y,.48),(xx,y+1,.48),.035,.046)
            q.between("慢行低护栏 · 下边",m["rail"],(x,y,.17),(xx,y+1,.17),.031,.037)
            q.box("慢行低护栏 · 立柱",m["rail"],x,y,.274,.047,.045,.50)
            q.box("护栏蓝漆底段",m["blue"],x+.003,y,.21,.049,.046,.13)
    q.flush()
    scene["中北路参考源"]="校方全景 6664833/35/36/37；保留 OSM 车道几何，标线按视角还原。"
    return c
