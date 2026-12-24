"""Reproduce 098 horizontal bearing intersection and model-space sensitivities."""
import math,random,statistics
CORNERS=((.71,226.507),(14.223,245.732))
ANGLES=(121.34,31.34)
PIX=(909.,850.)
def direction(a,u):
    t=math.radians(a)+math.atan((u-500)/500)
    return math.sin(t),math.cos(t)
def solve(p,a,u):
    r,s=direction(a[0],u[0]),direction(a[1],u[1])
    d=(p[0][0]-p[1][0],p[0][1]-p[1][1]);det=r[1]*s[0]-r[0]*s[1]
    z=(-s[1]*d[0]+s[0]*d[1])/det
    return p[0][0]-z*r[0],p[0][1]-z*r[1]
def plane(c,a,u,v,h=1.55):
    a=math.radians(a);f=(math.sin(a),math.cos(a));r=(math.cos(a),-math.sin(a));q=(u-500)/500;k=h*500/(v-500)
    return tuple(c[i]+k*(f[i]+q*r[i])for i in (0,1))
SAMPLES=(("north grass west",31.34,0,676),("north grass center",31.34,470,608),("north grass east",31.34,700,581),
("wide inlay left south",301.34,0,779),("wide inlay right south",301.34,0,838),("wide inlay left north",301.34,800,625),
("wide inlay right north",301.34,826,642),("narrow inlay west north",31.34,350,681),("narrow inlay east north",31.34,390,677),
("narrow inlay west south",121.34,920,756),("narrow inlay east south",121.34,980,749),
("west metal cover first corner",301.34,328,669),("west metal cover far corner",301.34,417,654),
("west metal cover other corner",301.34,438,679),("east metal cover center",31.34,780,609))
def pct(x):
    x=sorted(x);return tuple(round(x[round((len(x)-1)*p)],3)for p in (.05,.5,.95))
if __name__=='__main__':
    c=solve(CORNERS,ANGLES,PIX);print('Nominal station',c)
    for name,a,u,v in SAMPLES:print(name,tuple(round(x,3)for x in plane(c,a,u,v)))
    rng=random.Random(98243);cs=[];points={n:[]for n,*_ in SAMPLES}
    for _ in range(4096):
        p=tuple(tuple(v+rng.uniform(-.25,.25)for v in q)for q in CORNERS);offset=rng.uniform(-1.5,1.5)
        cc=solve(p,[a+offset for a in ANGLES],[u+rng.uniform(-8,8)for u in PIX]);cs.append(cc)
        h=rng.uniform(1.45,1.70)
        for n,a,u,v in SAMPLES:points[n].append(plane(cc,a+offset,u+rng.uniform(-7,7),v+rng.uniform(-5,5),h))
    for n,p in [("Station",cs),*points.items()]:print(n,"x","/".join(map(str,pct([v[0]for v in p]))),"y","/".join(map(str,pct([v[1]for v in p]))))
