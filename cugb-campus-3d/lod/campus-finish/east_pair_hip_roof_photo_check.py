import numpy as np
from math import hypot
spec={
'B059':[(58.333,260.257),(113.132,261.928),(113.828,239.402),(98.926,238.946),(98.699,246.395),(58.794,245.18)],
'B064':[(62.099,202.533),(116.9,203.427),(116.525,226.628),(102.564,226.398),(102.717,217.062),(86.938,216.801),(61.868,216.387)]}
# each image planar registration from roof outline anchors (not a height measurement)
images={
('B059',12718):([(126,136),(568,125),(577,311),(462,312),(131,251)],[(190,188),(511,184),(518,255)]),
('B059',41468):([(139,137),(565,126),(574,320),(463,322),(145,258)],[(183,206),(506,194),(517,259)]),
('B064',12718):([(139,585),(581,574),(574,386),(466,386),(137,475)],[(197,526),(523,520),(524,437)]),
('B064',41468):([(136,595),(580,582),(575,389),(462,390),(137,478)],[(192,540),(518,529),(520,445)])}
for (code,d),(pix,ridge) in images.items():
 pts=np.array([spec[code][i] for i in (0,1,2,3,-1)]);A=np.column_stack((pts,np.ones(5)));Q=np.linalg.lstsq(A,np.array(pix),rcond=None)[0]
 inv=lambda p:np.linalg.solve(Q[:2].T,np.array(p)-Q[2])
 print(code,d,'residual 2x-pixels',np.round(np.linalg.norm(A@Q-pix,axis=1),1),'ridge picks',np.round([inv(q) for q in ridge],2).tolist())
for code,poly in spec.items():
 P=np.array(poly);t=(P[1]-P[0])/np.linalg.norm(P[1]-P[0]);n=np.array([t[1],-t[0]]) if code=='B059' else np.array([-t[1],t[0]])
 L=np.linalg.norm(P[1]-P[0]);D=(P[-1]-P[0])@n;W=(P[2]-P[3])@t;Y=(P[2]-P[1])@n
 # same roof skeleton approximate, actual 2026 elevation no survey.
 coords=[P[0]+D/2*t+D/2*n,P[1]-W/2*t+D/2*n,P[2]-W/2*t-W/2*n]
 print(code,'main L,D wing width,depth',L,D,W,Y,'nominal crest',np.round(coords,2).tolist())
