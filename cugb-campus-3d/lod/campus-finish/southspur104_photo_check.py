"""Model-space geometry fit for two official independent 098/104 stations."""
import math,random
ANCHORS={"098":(((.71,226.507),(14.223,245.732)),(121.34,31.34),(909.,850.)),
         "104":(((1.183,210.775),(1.271,182.237)),(38.05,128.05),(425.,868.))}
SAMPLES={
"098":(("north square cover",211.34,330,639),("north circular cover",211.34,390,586),("left branch curb",211.34,106,584)),
"104":(("gray right curb",38.05,525,739),("gray right curb near",38.05,560,771),("gray left edge",218.05,575,715),("gray left near edge",218.05,850,865),("middle circular cover",38.05,175,733),("middle grate",38.05,410,679),("lowered curb",128.05,825,708))}
def d(a,u):
 a=math.radians(a)+math.atan((u-500)/500)
 return math.sin(a),math.cos(a)
def solve(p,aa,uu):
 r,s=d(aa[0],uu[0]),d(aa[1],uu[1]);q=(p[0][0]-p[1][0],p[0][1]-p[1][1]);det=r[1]*s[0]-r[0]*s[1]
 z=(-s[1]*q[0]+s[0]*q[1])/det
 return p[0][0]-z*r[0],p[0][1]-z*r[1]
def ground(c,a,u,v,h=1.55):
 a=math.radians(a);f=(math.sin(a),math.cos(a));r=(math.cos(a),-math.sin(a));k=h*500/(v-500)
 return tuple(c[i]+k*(f[i]+(u-500)/500*r[i])for i in (0,1))
def pct(x):
 x=sorted(x);return tuple(round(x[round((len(x)-1)*p)],3)for p in (.05,.5,.95))
if __name__=="__main__":
 rng=random.Random(104023)
 for name,(p,a,u) in ANCHORS.items():
  c=solve(p,a,u);print(name,"nominal",tuple(round(v,3)for v in c)); out={n:[]for n,*_ in SAMPLES[name]};cs=[]
  for n,aa,uu,vv in SAMPLES[name]:print(n,tuple(round(v,3)for v in ground(c,aa,uu,vv)))
  for _ in range(4096):
   q=tuple(tuple(v+rng.uniform(-.25,.25)for v in p0)for p0 in p);offset=rng.uniform(-1.5,1.5);height=rng.uniform(1.45,1.70)
   cc=solve(q,[v+offset for v in a],[v+rng.uniform(-8,8)for v in u]);cs.append(cc)
   for n,aa,uu,vv in SAMPLES[name]:out[n].append(ground(cc,aa+offset,uu+rng.uniform(-7,7),vv+rng.uniform(-5,5),height))
  for n,vals in [("station",cs),*out.items()]:print(n,"x",pct([v[0]for v in vals]),"y",pct([v[1]for v in vals]))
