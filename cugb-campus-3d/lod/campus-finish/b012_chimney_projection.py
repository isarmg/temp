import numpy as np
# (left attached edge, prominent corner, right attached edge) on same horizontal metal frame
rows=np.array([[[429,189],[528,125],[565,182]],[[418,263],[525,191],[565,250]],[[411,327],[522,254],[565,314]],[[398,401],[519,326],[565,389]],[[385,473],[516,405],[565,477]],[[372,574],[512,493],[565,565]],[[363,677],[508,598],[564,675]],[[344,802],[502,718],[563,803]],[[331,949],[497,860],[564,950]]],float)
def vp(edges):
 lines=[]
 for p,q in edges:
  a=np.cross([*p,1],[*q,1]);lines.append(a/np.linalg.norm(a[:2]))
 _,_,v=np.linalg.svd(lines);return v[-1,:2]/v[-1,2]
U=vp([(a,b) for a,b,c in rows]);V=vp([(b,c) for a,b,c in rows]);Z=vp([(rows[i,k],rows[j,k]) for i,j in [(0,8),(1,7),(2,6)] for k in [0,1,2]])
print('vanishing U,V,Z',U,V,Z)
A=[];b=[]
for x,y in [(U,V),(V,Z),(Z,U)]:
 A.append([*(x+y),-1]);b.append(x@y)
cx,cy,c=np.linalg.solve(A,b);f2=c-cx*cx-cy*cy;print('camera',cx,cy,f2)
if f2>0:
 f=np.sqrt(f2);K=np.array([[f,0,cx],[0,f,cy],[0,0,1]])
 Kinv=np.linalg.inv(K);u,v,z=[Kinv@np.array([*a,1]) for a in [U,V,Z]];u,v,z=[a/np.linalg.norm(a) for a in [u,v,z]]
 # ray intersection with horizontal plane z direction: scale arbitrary cancels
 for row in rows:
  xyz=[]
  for p in row:
   q=Kinv@np.array([*p,1]);xyz.append(q/(z@q))
  print('right_i8_width/left_return_depth',round(np.linalg.norm(xyz[2]-xyz[1])/np.linalg.norm(xyz[0]-xyz[1]),3))
# Manual point sensitivity; random seed fixed. Each accepted calibration gives
# a median right short width / left return depth across the same nine levels.
ratios=[]
rng=np.random.default_rng(3)
for i in range(300):
 rr=rows+rng.normal(0,2,rows.shape)
 u=vp([(a,b) for a,b,c in rr]);v=vp([(b,c) for a,b,c in rr]);z=vp([(rr[i,k],rr[j,k]) for i,j in [(0,8),(1,7),(2,6)] for k in range(3)])
 A=[];rhs=[]
 for a,x in [(u,v),(v,z),(z,u)]:A.append([*(a+x),-1]);rhs.append(a@x)
 try:cx,cy,c=np.linalg.solve(A,rhs)
 except np.linalg.LinAlgError:continue
 f2=c-cx*cx-cy*cy
 if f2<=0:continue
 f=f2**.5;ki=np.linalg.inv(np.array([[f,0,cx],[0,f,cy],[0,0,1]]));zz=ki@np.array([*z,1]);zz/=np.linalg.norm(zz)
 yy=[]
 for row in rr:
  q=[ki@np.array([*p,1]) for p in row];q=[p/(zz@p) for p in q];yy.append(np.linalg.norm(q[2]-q[1])/np.linalg.norm(q[0]-q[1]))
 ratios.append(np.median(yy))
print('sensitivity valid',len(ratios),'q05/50/95',np.percentile(ratios,[5,50,95]))
