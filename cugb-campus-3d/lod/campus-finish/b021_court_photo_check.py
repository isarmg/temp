import numpy as np
world=np.array([(51.02,317.353),(96.28,317.651),(62.938,264.197),(110.248,264.48)])
for d,pix,box in [(49999,[(201,31),(582,24),(226,551),(708,548)],[(365,217),(562,217),(562,294),(365,294)]),(12718,[(123,121),(510,114),(239,551),(669,549)],[(331,273),(529,273),(529,394),(331,394)])]:
 A=np.column_stack((world,np.ones(4)));Q=np.linalg.lstsq(A,np.array(pix),rcond=None)[0]
 inv=lambda p:np.linalg.solve(Q[:2].T,np.array(p)-Q[2]);pts=[inv(v) for v in box]
 print(d,'anchor residual (enlarged pixels)',np.round(np.linalg.norm(A@Q-pix,axis=1),2),'conservative DARK core',np.round(pts,2))
