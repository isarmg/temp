import numpy as np
L=49.260
bearing=269.430 # wall westward u
N=bearing+90 # north bearing359.43
def uvdir(yaw,off,x):
 a=np.radians(yaw+off+np.degrees(np.arctan((x-1250)/1250))-bearing)
 # u dot = cos angle, v=north (toward clockwise)
 return np.array([np.cos(a),np.sin(a)])
def pose(yaw,e,w):
 d0=uvdir(yaw,*e);d1=uvdir(yaw,*w)
 # C + t0*d0=(0,0), C+t1*d1=(L,0)
 t0,t1=np.linalg.solve(np.vstack([d0,-d1]).T,[-L,0])
 return -t0*d0
def project(C,yaw,off,x,d=0):
 r=uvdir(yaw,off,x)
 return C[0]+(d-C[1])*r[0]/r[1]
for yaw in [207.5,208.5,209.5,210.5]:
 for site,e,w,points in [
 (100,(-90,1550),(90,115),[(-90,1747),(-90,2415),(-90,2450),(0,1278)]),
 (101,(-90,1060),(0,2245),[(-90,1074),(-90,1148),(-90,1150),(-90,1453)])]:
  C=pose(yaw,e,w)
  print(site,yaw,C.round(3),[(round(project(C,yaw,*x),3)) for x in points])
