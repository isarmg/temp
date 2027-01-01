import numpy as np
def homography(p):
 A=[];b=[]
 for (x,y),(u,v) in zip([(0,0),(1,0),(1,1),(0,1)],p):
  A.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]);b.extend([u,v])
 return np.r_[np.linalg.solve(A,b),1].reshape(3,3)
def world(H,p,L):
 a=np.linalg.solve(H,[*p,1]);a=a[:2]/a[2];return (round(a[0]*L,2),round((1-a[1])*9.3,2))
north=[(210,270),(949,329),(948,448),(204,418)]
east=[(27,244),(408,215),(404,421),(27,430)]
for name,p,L in [('2021 North',north,50.887),('2023 North',[(408,215),(816,306),(816,403),(404,421)],50.887),('2023 Cut',east,24.62)]:
 H=homography(p);print(name)
 for f in [420,559,660,750]:
  h=np.linalg.inv([[f,0,512],[0,f,384],[0,0,1]])@H;print(f,round(np.linalg.norm(h[:,1])/np.linalg.norm(h[:,0])*L,2))
 if name=='2021 North':
  # screen pixels from crop: convert enlarged back
  groups=[(101,128,100,135),(145,329,110,154),(340,535,125,168),(545,742,145,191),(755,946,159,207),(970,1140,180,220),(1150,1234,190,231),(1248,1344,207,241),(1350,1448,215,252),(1465,1567,230,262)]
  for a,b,c,d in groups:
   print(world(H,(160+a/2,245+c/2),L),world(H,(160+b/2,245+d/2),L))
 if name=='2023 Cut':
  # unobstructed left-to-right window bands; full extent occluded by pole, leave its area unmodeled unless multi-station verifies
  for a,b,c,d in [(231,389,140,188),(408,535,131,184),(590,632,115,176),(645,773,110,162)]:
   print(world(H,(15+a/2,200+c/2),L),world(H,(15+b/2,200+d/2),L))
