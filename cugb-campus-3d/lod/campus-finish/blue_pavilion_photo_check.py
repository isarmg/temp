"""Two-view approximate pose intersection using old modeled yellow canopy anchors.
Not camera calibration, survey, or independent aerial roof identification.
"""
import math,random,statistics
R=random.Random(660117)
def bearing(face,u):return math.radians(face+math.degrees(math.atan((u-1250)/1250)))
def tan(a):return math.tan(a)
def intersect(a,aa,b,bb):
 da=(math.sin(aa),math.cos(aa));db=(math.sin(bb),math.cos(bb))
 dx=b[0]-a[0];dy=b[1]-a[1];cross=da[0]*db[1]-da[1]*db[0]
 t=(dx*db[1]-dy*db[0])/cross;u=(dx*da[1]-dy*da[0])/cross
 return (a[0]+t*da[0],a[1]+t*da[1]),t,u
def calc(nu,su,blue117,blue118,north117=86.49,north118=300.,camera118=(81.7,67.6)):
 # 117/b visible near-side north/south silver posts at x~525 and ~1395.
 # Use old modeled yellow roof's corresponding west support row.
 a= (63.25,96.1);b=(63.25,85.5)
 cam,tn,ts=intersect(a,bearing(north117,nu)+math.pi,b,bearing(north117,su)+math.pi)
 roof,t1,t2=intersect(cam,bearing(north117,blue117),camera118,bearing(north118,blue118))
 return cam,roof,t1,t2
print("nominal",calc(525,1395,355,2155))
x=[];y=[]
for _ in range(4096):
 cam,roof,t1,t2=calc(525+R.uniform(-30,30),1395+R.uniform(-30,30),355+R.uniform(-55,55),2155+R.uniform(-55,55),86.49+R.uniform(-3,3),300+R.uniform(-3,3),(81.7+R.uniform(-1.8,1.8),67.6+R.uniform(-1.8,1.8)))
 if t1>0 and t2>0 and all(math.isfinite(v)for v in roof):x.append(roof[0]);y.append(roof[1])
for key,vals in (('x',x),('y',y)):
 vals=sorted(vals);print(key,len(vals),[round(vals[int((len(vals)-1)*q)],3) for q in (.05,.5,.95)])
