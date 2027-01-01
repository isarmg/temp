import numpy as np
# Homography from model-normalized upper east rectangular face corners.
# order SE top, NE top, SE waist, NE waist (photo pick uncertainty ~3px).
T=np.array([(0,40.688),(29.90,40.688),(0,12.897),(29.90,12.897)])
V=[
("6/238",[(319,274),(444,224),(296,492),(443,477)],[(342,270),(349,266),(357,262),(366,259),(374,256),(383,253),(394,249),(402,245),(412,243)],[(433,255),(431,283),(430,310),(428,338),(426,365),(425,393),(423,420),(422,451)]),
("7/230",[(350,251),(465,183),(330,478),(454,449)],[(366,247),(373,242),(382,239),(391,232),(399,228),(408,222),(416,217),(423,213),(431,210)],[(453,215),(452,244),(451,274),(449,305),(448,335),(446,366),(445,398),(444,428)])
]
def H(p,q):
 A=[];b=[]
 for (x,y),(u,v) in zip(p,q):
  A.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]);b.extend([u,v])
 h=np.r_[np.linalg.solve(A,b),1].reshape(3,3)
 return h
for tag,anchors,ribs,windows in V:
 m=H(anchors,T);p=lambda x: (lambda a: a[:2]/a[2])(m@np.array((*x,1.)))
 print(tag,'ribs',np.round([p(x) for x in ribs],2),'windows',np.round([p(x) for x in windows],2))
