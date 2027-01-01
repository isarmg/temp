import numpy as np
rng=np.random.default_rng(1601)
P=np.array([1199,1130,1072,997,958]);ks=np.array([0,1,2,11/3,14/3]); picks=np.array([(1000,1640),(1200,1735),(1410,1772),(1610,1790),(1800,1782),(1990,1690),(2200,1600),(2400,1525)])
def fit(V=400,pitch=1.96,offset=-23.39,yn=215.5,h=1.6,P=P,picks=picks,hz=1250):
 E=np.array([(V-1250)/1250,1]);E/=np.linalg.norm(E);N=np.array([-E[1],E[0]])
 q=(P-1250)/1250; A=np.array([[E[0]-t*E[1],N[0]-t*N[1]]for t in q]);X=255.552+offset+ks*pitch;B=np.array([a@np.array([x,yn])for a,x in zip(A,X)]);cam=np.linalg.lstsq(A,B,rcond=None)[0]
 xy=[]
 for x,y in picks:
  k=h/(y-hz);r=(x-1250)*k;d=1250*k;xy.append(cam+np.array([E@np.array([r,d]),N@np.array([r,d])]))
 return cam,np.array(xy)
c,xy=fit();print('nominal',c,xy)
a=[]
for k in range(4096):
 c,xy=fit(V=rng.uniform(350,450),pitch=rng.uniform(1.88,2.04),offset=rng.uniform(-23.64,-23.14),yn=rng.uniform(215.4,215.62),h=rng.uniform(1.45,1.72),P=P+rng.uniform(-4,4,len(P)),picks=picks+rng.uniform(-8,8,picks.shape),hz=rng.uniform(1242,1258));a.append(xy)
print('5/50/95',np.quantile(a,[.05,.5,.95],axis=0))
# Extra constrained sensitivity search: independently check whether any tested
# alternate fit can preserve the actual pre-existing road y>=221.06.
rng=np.random.default_rng(1601);n=0
for k in range(40000):
 v=rng.uniform(350,450);p=rng.uniform(1.88,2.04);o=rng.uniform(-23.64,-23.14);yn=rng.uniform(215.4,215.62);h=rng.uniform(1.45,1.72);pp=P+rng.uniform(-4,4,len(P));picks2=picks+rng.uniform(-8,8,picks.shape);hz=rng.uniform(1242,1258)
 c,q=fit(v,p,o,yn,h,pp,picks2,hz)
 if max(q[:,1])<221.03 and 218.1<q[-1,0]<220.4 and q[0,0]>220.0:n+=1
print('feasible full curve tests',n)
