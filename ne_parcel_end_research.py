"""Research-only public source inspection. Does not alter campus model or identify unconfirmed buildings."""
import math,json,gzip,urllib.request,urllib.parse,pathlib,hashlib,io,base64,re,concurrent.futures as cf
from PIL import Image,ImageDraw
out=pathlib.Path("ne-research");out.mkdir(exist_ok=True)
meta=[]
def fetch(u,timeout=20):
 req=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0","Referer":"https://map.baidu.com/" if "bdimg.com" in u else u.split("/")[0]+"//"+u.split("/")[2]+"/"})
 return urllib.request.urlopen(req,timeout=timeout).read()
def get(k,u):
 try:
  raw=fetch(u);im=Image.open(io.BytesIO(raw));im.load()
  info=(k,u,len(raw),hashlib.sha256(raw).hexdigest(),str(im.size))
  print("SOURCE",*info,sep="\t",flush=True)
  (out/(k+".raw")).write_bytes(raw);return k,im,info
 except Exception as e:print("SOURCE_FAIL",k,u,repr(e),flush=True)
def sheet(name,items,w,h,cols):
 im=Image.new("RGB",(w*cols,(h+22)*math.ceil(len(items)/cols)),"white");d=ImageDraw.Draw(im)
 for i,(k,p,info) in enumerate(items):
  q=p.copy();q.thumbnail((w-2,h));x=i%cols*w;y=i//cols*(h+22);im.paste(q,(x,y));d.text((x+4,y+h+2),k,fill="black")
 path=out/(name+".jpg");im.save(path,quality=85)
 # Small review thumbnail via log, for parent private inspection; originals stay only in expiring research artifact.
 data=base64.b64encode(path.read_bytes()).decode()
 for i in range(0,len(data),2000):print("THUMB",name,i//2000,data[i:i+2000],flush=True)

# Exact archived q130 GIS source. This is not a street-view survey.
with gzip.open("cugb-campus-3d/model/campus-layers.json.gz","rt")as f:j=json.load(f)
for b in j["buildings"]:
 p=b["polygon"][0];xs,ys=zip(*p)
 if max(xs)>410 and min(xs)<540 and max(ys)>295 and min(ys)<355:
  print("GIS",b["key"],b["name"],p,flush=True)
for r in j["road_surfaces"]:
 if r["key"]=="w1562475409":print("EXISTING PARCEL LANE",r,flush=True)
# WGS->GCJ->BD09->BDMC common local inverse estimate. Use nominal survey-independent
# projected origin and WGS inverse Newton of standard UTM formula.
def utm(lon,lat):
 a=6378137;e=.00669437999014;k=.9996;ep=e/(1-e);phi=math.radians(lat);lm=math.radians(lon-117)
 N=a/math.sqrt(1-e*math.sin(phi)**2);T=math.tan(phi)**2;C=ep*math.cos(phi)**2;A=math.cos(phi)*lm
 M=a*((1-e/4-3*e**2/64-5*e**3/256)*phi-(3*e/8+3*e**2/32+45*e**3/1024)*math.sin(2*phi)+(15*e**2/256+45*e**3/1024)*math.sin(4*phi)-35*e**3/3072*math.sin(6*phi))
 x=k*N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep)*A**5/120)+500000
 y=k*(M+N*math.tan(phi)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep)*A**6/720))
 return x-443707.894406,y-4426706.448431
def ll(x,y):
 lon,lat=116.3455,39.9918
 for _ in range(7):
  a,b=utm(lon,lat);lon+=(x-a)/85000;lat+=(y-b)/111000
 return lon,lat
def translat(x,y):
 r=-100+2*x+3*y+.2*y*y+.1*x*y+.2*math.sqrt(abs(x));r+=(20*math.sin(6*x*math.pi)+20*math.sin(2*x*math.pi))*2/3;r+=(20*math.sin(y*math.pi)+40*math.sin(y*math.pi/3))*2/3;r+=(160*math.sin(y*math.pi/12)+320*math.sin(y*math.pi/30))*2/3;return r
def translon(x,y):
 r=300+x+2*y+.1*x*x+.1*x*y+.1*math.sqrt(abs(x));r+=(20*math.sin(6*x*math.pi)+20*math.sin(2*x*math.pi))*2/3;r+=(20*math.sin(x*math.pi)+40*math.sin(x*math.pi/3))*2/3;r+=(150*math.sin(x*math.pi/12)+300*math.sin(x*math.pi/30))*2/3;return r
def bd(lon,lat):
 a=6378245.;ee=.00669342162296594323;dlat=translat(lon-105,lat-35);dlon=translon(lon-105,lat-35);m=1-ee*math.sin(lat/180*math.pi)**2;sm=math.sqrt(m)
 lat+=dlat*180/((a*(1-ee))/(m*sm)*math.pi);lon+=dlon*180/(a/sm*math.cos(lat/180*math.pi)*math.pi)
 z=math.hypot(lon,lat)+.00002*math.sin(lat*math.pi*3000/180);t=math.atan2(lat,lon)+.000003*math.cos(lon*math.pi*3000/180)
 lon=z*math.cos(t)+.0065;lat=z*math.sin(t)+.006
 c=[.00220636496208,111320.7020209128,51751.86112841131,3796837.749470245,992013.7397791013,-1221952.21711287,1340652.697009075,-620943.6990984312,144416.9293806241,37.5]
 return int(c[0]+c[1]*lon),int(sum(c[i+2]*(lat/c[9])**i for i in range(7)))
points=[(x,y)for x in (426,445,465,485,505)for y in (355,367,379)]
def station(p):
 x,y=bd(*ll(*p));u=f"https://mapsv0.bdimg.com/?qt=qsdata&x={x}&y={y}"
 try:
  q=json.loads(fetch(u));print("STATION",p,(x,y),json.dumps(q,ensure_ascii=False),flush=True);return p,q.get("content",{})
 except Exception as e:print("STATION_FAIL",p,u,repr(e),flush=True);return p,{}
with cf.ThreadPoolExecutor(max_workers=6)as ex:rows=list(ex.map(station,points))
uniq={}
for p,q in rows:
 if q.get("id"):uniq.setdefault(q["id"],(p,q))
print("STATIONS_UNIQUE",json.dumps(uniq,ensure_ascii=False),flush=True)
# target unknown rooms east of existing verified strip, only south-facing views.
imgs=[]
for i,(id,(p,q)) in enumerate(uniq.items()):
 if i>=8:break
 heading=round(math.degrees(math.atan2(451-p[0],330-p[1]))%360)
 for h in (heading,180):
  if abs(h-heading)<1 and h!=heading:continue
  if h==180 and abs(h-heading)<25 and h!=heading:continue
  u=f"https://mapsv0.bdimg.com/?qt=pr3d&fovy=65&quality=90&panoid={id}&heading={h}&pitch=4&width=1024&height=768"
  imgs.append((f"P{i:02}-{id[:22]}-{h}",u))
# Exact same current & two historical far east tiles; avoid reusing N1 x431583.
sat=[]
for v in (12718,49999,34007):
 for x in (431584,431585):
  u=f"https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/{v}/19/198500/{x}"
  sat.append((f"SAT-{v}-{x}",u))
# Other new official public evidence pages, no photographs reproduced in repo.
pages=["https://jjb.cugb.edu.cn/c/2022-05-31/756686.shtml","https://hqjt.cugb.edu.cn/hqfb/jtxw/index_6.shtml","https://hqjt.cugb.edu.cn/hqfb/jtxw/index_7.shtml","https://hqjt.cugb.edu.cn/hqfb/jtxw/index_8.shtml","https://hqjt.cugb.edu.cn/hqfb/jtxw/index_9.shtml"]
news=[]
for u in pages:
 try:
  raw=fetch(u);html=raw.decode("utf-8","ignore")
  print("PAGE",u,len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
  if "/index_" in u:
   for link,txt in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',html,re.S | re.I):
    if "清明节前安全大检查" in txt and len(news)<2:
     url=urllib.parse.urljoin(u,link)
     if url not in news:news.append(url)
  else:news.append(u)
 except Exception as e:print("PAGE_FAIL",u,repr(e),flush=True)
official=[]
for u in news:
 try:
  raw=fetch(u);html=raw.decode("utf-8","ignore")
  print("NEWS",u,len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
  for link in re.findall(r'<img[^>]+src=["\']([^"\']+)["\']',html,re.I):
   if "/upload/resources/image/" in link or "/u/cms/" in link:
    url=urllib.parse.urljoin(u,link)
    if url not in [v for k,v in official] and len(official)<12:official.append((f"NEWS-{len(official):02}",url))
 except Exception as e:print("NEWS_FAIL",u,repr(e),flush=True)
def dl(a):return get(*a)
with cf.ThreadPoolExecutor(max_workers=8)as ex:satt=[r for r in ex.map(dl,sat)if r]
with cf.ThreadPoolExecutor(max_workers=8)as ex:street=[r for r in ex.map(dl,imgs)if r]
with cf.ThreadPoolExecutor(max_workers=6)as ex:off=[r for r in ex.map(dl,official)if r]
for name,rows,w,h,col in [("satellite",satt,256,256,2),("street",street,480,360,2),("official",off,400,300,2)]:
 for i in range(0,len(rows),6):sheet(name+str(i//6),rows[i:i+6],w,h,col)
meta=[r[2]for r in satt+street+off];(out/"evidence.tsv").write_text("\n".join("\t".join(map(str,z))for z in meta)+"\n")
print("NE_RESEARCH_COMPLETE",len(satt),len(street),len(off),flush=True)
