import numpy as np
W=np.array([(146.659,326.792),(226.974,326.988),(147.631,280.255),(227.915,282.005)])
for d,px,items in [(49999,[(176,39),(878,14),(182,419),(880,399)],[(280,282),(280,318),(279,355),(283,391)]),(12718,[(146,137),(834,110),(174,532),(847,507)],[(240,378),(242,419),(245,458),(245,487)])]:
 P=np.linalg.lstsq(np.c_[W,np.ones(4)],np.array(px),rcond=None)[0];inv=lambda p:np.linalg.solve(P[:2].T,np.array(p)-P[2])
 print(d,'max enlarged-pixel residual',round(max(np.linalg.norm(np.c_[W,np.ones(4)]@P-px,axis=1)),3),'centers',np.round([inv(p) for p in items],2))
