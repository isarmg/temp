import numpy as np,math,json
NE=np.array((33.689,321.976));NW=np.array((-101.435,319.780));H=2.32
Map={i:np.array(v,float) for i,v in {4: (1295261605, 483806324), 5: (1295259713, 483806259), 6: (1295257120, 483806144), 7: (1295255299, 483806048), 8: (1295253544, 483805948), 9: (1295251767, 483805844), 10: (1295250021, 483805743), 11: (1295248264, 483805592), 12: (1295245559, 483805259), 13: (1295243578, 483805088), 14: (1295240688, 483804887), 15: (1295238756, 483804788), 16: (1295236151, 483804678), 17: (1295234245, 483804609)}.items()}
V=[('NW',13,175,65,(779,23)),('NW',14,175,65,(412,19)),('NE',4,210,65,(488,112)),('NE',5,190,65,(489,67)),('NE',5,210,65,(307,39)),('NE',7,175,65,(151,58)),('NW',13,175,75,(738,85)),('NW',14,150,75,(634,67)),('NW',15,145,75,(515,129)),('NW',16,130,48,(459,98)),('NW',17,115,48,(553,178))]
def ray(h,fovy,p,pitch=13,fscale=1):
 F=np.array((math.sin(math.radians(h)),math.cos(math.radians(h))));R=np.array((F[1],-F[0]));P=math.radians(pitch);f=fscale*384/math.tan(math.radians(fovy/2))
 x=(p[0]-512)/f;q=(384-p[1])/f
 return F*(math.cos(P)-q*math.sin(P))+R*x,math.sin(P)+q*math.cos(P)
def fit(V,pitch=13,yaw=0,fscale=1):
 A=[];B=[]
 for tag,i,h,fovy,p in V:
  d,z=ray(h+yaw,fovy,p,pitch,fscale);n=np.array((-d[1],d[0]));n/=np.linalg.norm(n)
  dx,dy=(Map[i]-Map[4])/100
  target=NE if tag=='NE' else NW
  A.append([*n,n[0]*dx+n[1]*dy,-n[0]*dy+n[1]*dx]);B.append(n@target)
 sol=np.linalg.lstsq(A,B,rcond=None)[0]
 return sol,np.linalg.norm(np.asarray(A)@sol-B)
def details(sol,V,pitch=13,yaw=0,fscale=1):
 c=sol[:2];a,b=sol[2:];M=np.array(((a,-b),(b,a)))
 print('cam0',c,'scale',math.hypot(a,b),'rotation',math.degrees(math.atan2(b,a)))
 for tag,i,h,fovy,p in V:
  d,z=ray(h+yaw,fovy,p,pitch,fscale);cam=c+M@(Map[i]-Map[4])/100;target=NE if tag=='NE' else NW;k=(target-cam)@d/(d@d)
  print(tag,i,h,'cam',np.round(cam,2),'estimated height',round(H+k*z,2),'horizontal closure',round(np.linalg.norm(cam+k*d-target),2))

t=(NW-NE)/np.linalg.norm(NW-NE);n=np.array((t[1],-t[0]))
POINTS=[
(8,175,65,"red1 east",(479,277)),(8,175,65,"red1 east",(475,507)),(8,175,65,"red1 west",(755,281)),(8,175,65,"red1 west",(774,512)),
(9,175,65,"red1 east",(258,280)),(9,175,65,"red1 west",(536,281)),(9,175,65,"red1 east",(234,508)),(9,175,65,"red1 west",(535,512)),
(10,175,65,"red2 east",(793,279)),(10,175,65,"red2 east",(796,509)),(11,175,65,"red2 east",(557,289)),(11,175,65,"red2 west",(841,298)),(11,175,65,"red2 east",(555,524)),(11,175,65,"red2 west",(863,535)),
(12,175,65,"red2 east",(193,275)),(12,175,65,"red2 west",(485,275)),(12,175,65,"red2 east",(155,515)),(12,175,65,"red2 west",(470,524)),
(13,175,65,"red2 west",(216,268)),(13,175,65,"red2 west",(177,513)),
(13,175,65,"west red start",(688,24)),(13,175,65,"west red start",(727,520)),(14,175,65,"west red start",(336,20)),(14,175,65,"west red start",(301,518)),

(4,210,65,"east red end",(568,144)),(5,190,65,"east red end",(603,87)),(5,210,65,"east red end",(425,84)),(7,175,65,"east red end",(270,57)),
(7,175,65,"east red end lower",(224,480)),(6,190,65,"east red end lower",(300,477)),
(5,210,65,"red1 east",(720,400)),(5,210,65,"red1 west",(827,430)),
(6,190,65,"red1 east",(750,328)),(6,190,65,"red1 west",(952,343)),
(7,175,65,"red1 east",(708,296)),(7,175,65,"red1 west",(986,291)),
(7,175,65,"red1 east lower",(723,487)),(7,175,65,"red1 west lower",(1003,495)),
(13,175,75,"west red start",(648,83)),(14,150,75,"west red start",(555,91)),(15,145,75,"west red start",(438,155)),(16,130,48,"west red start",(395,135)),(17,115,48,"west red start",(512,204)),
]
for pch,yaw,fs in [(13,0,1),(14,1,1.0),(12,-1,1),(16,2.25,1.02)]:
 s,res=fit(V,pch,yaw,fs);M=np.array(((s[2],-s[3]),(s[3],s[2])))
 print("FIT",pch,yaw,fs,"err",res);details(s,V,pch,yaw,fs)
 for i,h,fovy,name,p in POINTS:
  cam=s[:2]+M@(Map[i]-Map[4])/100;d,z=ray(h+yaw,fovy,p,pch,fs)
  k=((NE-cam)@n)/(d@n);q=cam+d*k;u=(q-NE)@t
  print(i,h,name,p,round(u,2),round(H+k*z,2))
