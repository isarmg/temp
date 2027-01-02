import math,numpy as np
from scipy.optimize import least_squares
# X,Y actual root lower; top anchors visible red masonry corner, photo approx.
ring=np.array([[-163.902,296.012],[-163.392,269.202],[-119.442,270.031],[-119.965,297.418],[-127.718,297.275],[-127.478,284.798],[-152.753,284.319],[-152.980,296.220]])
# east2023 wing roof lower edge red-top corners: left tip outside=3 and inside=4; right tip inside=7, outside=0
pts=np.array([[*ring[i],55.68] for i in (3,4,7,0)])
pix=np.array([[307,213],[357,191],[544,130],[616,108]])
# project via camera bearing from north and elevation, no roll initial
def camera(p):
 cx,cy,cz,heading,pitch,f,roll=p
 b,e,rr=np.radians([heading,pitch,roll])
 fw=np.array([math.sin(b)*math.cos(e),math.cos(b)*math.cos(e),math.sin(e)])
 rt=np.array([math.cos(b),-math.sin(b),0])
 up=np.cross(rt,fw); rt,up=rt*math.cos(rr)+up*math.sin(rr),up*math.cos(rr)-rt*math.sin(rr)
 return np.array([cx,cy,cz]),fw,rt,up,f
def proj(p,q):
 c,fw,rt,up,f=camera(p);d=q-c; den=d@fw
 return np.array([512+f*(d@rt)/den,384-f*(d@up)/den]).T
def resid(p):return (proj(p,pts)-pix).ravel()
r=least_squares(resid,[-174,366,2,157,18,500,0],bounds=([-200,330,0,140,0,400,-4],[-145,400,4,175,35,900,4]))
print(r.x,r.cost,proj(r.x,pts))
# back central wall u from east to west: project at heights. invert by fit.
a=ring[5];v=(ring[6]-a)/np.linalg.norm(ring[6]-a)
for target in ([433,208],[510,175],[438,230],[509,203],[430,340],[514,316],[428,445],[513,423],[427,486],[513,463]):
 def rr(q):return proj(r.x,np.array([*(a+v*q[0]),q[1]]))-target
 q=least_squares(rr,[12.5,30],bounds=([0,0],[25.27955,60]))
 print(target,q.x,q.cost)
def utm(lon,lat):
 a=6378137;e=.00669437999014;k=.9996;ep=e/(1-e);phi=np.radians(lat);lm=np.radians(lon-117)
 N=a/np.sqrt(1-e*np.sin(phi)**2);T=np.tan(phi)**2;C=ep*np.cos(phi)**2;A=np.cos(phi)*lm
 M=a*((1-e/4-3*e**2/64-5*e**3/256)*phi-(3*e/8+3*e**2/32+45*e**3/1024)*np.sin(2*phi)+(15*e**2/256+45*e**3/1024)*np.sin(4*phi)-35*e**3/3072*np.sin(6*phi))
 x=k*N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep)*A**5/120)+500000
 y=k*(M+N*np.tan(phi)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep)*A**6/720))
 return np.array([x-443707.894406,y-4426706.448431])
print("UTM",[(p,utm(*p))for p in [(116.33865573,39.99172655),(116.338432,39.99173722),(116.33895105,39.99119333)]])
# bound station to ±3m around independent BDMC estimate, calibrate remaining
q=least_squares(resid,[-167.1,341.9,2,157,18,500,0],bounds=([-170,339,0,140,0,200,-8],[-164,345,4,175,35,900,8]))
print("calibrated",q.x,q.cost,proj(q.x,pts))
for target in ([433,208],[510,175],[438,230],[509,203],[430,340],[514,316],[428,445],[513,423],[427,486],[513,463]):
 def rr(p):return proj(q.x,np.array([*(a+v*p[0]),p[1]]))-target
 rr2=least_squares(rr,[12.5,30],bounds=([0,0],[25.27955,60]))
 print(target,rr2.x,rr2.cost)
# fit projected infinite vertical lines to estimated observed red corners, without forcing equal masonry top measurement
lin=[[(309,215),(291,337),(270,483)],[(358,193),(342,340),(326,491)],[(543,123),(550,333),(557,492)],[(615,109),(637,330),(658,492)]]
def linres(p):
 rr=[]
 for pt,xy in zip(pts,lin):
  l=proj(p,np.array([[pt[0],pt[1],0],[pt[0],pt[1],55.68]]))
  x=l[1]-l[0];x/=np.linalg.norm(x);n=np.array([-x[1],x[0]])
  rr+=list((np.array(xy)-l[0])@n)
 return rr
rr=least_squares(linres,[-167.1,341.9,1.7,157,18,500,0],bounds=([-170,339,0,140,0,200,-8],[-164,345,4,175,35,900,8]))
print("line calibration",rr.x,rr.cost,proj(rr.x,pts))
for target in ([437,200],[507,178],[432,300],[510,280],[429,400],[512,375],[427,480],[513,455]):
 def fun(p):return proj(rr.x,np.array([*(a+v*p[0]),p[1]]))-target
 q=least_squares(fun,[12.5,30],bounds=([0,0],[25.27955,65]))
 print(target,q.x)
lin=[[(329,265),(317,374),(307,480)],[(365,259),(354,369),(348,488)],[(496,220),(503,347),(512,483)],[(552,183),(571,312),(589,449)]]
mid=least_squares(linres,[-186.17,343.24,1.7,145,18,500,0],bounds=([-189,340,0,125,0,200,-8],[-183,346,4,165,35,900,8]))
print("mid line calibration",mid.x,mid.cost,proj(mid.x,pts))
for target in ([436,251],[482,233],[434,330],[483,314],[435,413],[483,393],[434,475],[483,450]):
 def fun2(p):return proj(mid.x,np.array([*(a+v*p[0]),p[1]]))-target
 q=least_squares(fun2,[12.5,30],bounds=([0,0],[25.27955,65]))
 print(target,q.x)
