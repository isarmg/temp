import numpy as np
pts=np.array([[437.642,341.434],[488.496,343.258],[506.817,326.796],[507.428,309.976],[459.494,308.24],[458.905,324.572],[438.281,323.836]])
# Screen picks from 2x enlarged 2-by-2 tiles. The enlarging is not higher image resolution.
for date,px,roof in [
 (12718,[(396,608),(860,595),(1002,726),(1008,872),(570,886),(570,759),(397,763)],[(746,681),(780,681),(780,750),(746,750)]),
 (49999,[(406,595),(858,578),(1006,727),(1009,858),(580,872),(575,744),(407,746)],[(751,655),(783,655),(783,730),(751,730)])]:
 q=np.array(px);A=np.column_stack((pts,np.ones(len(pts))));P=np.linalg.lstsq(A,q,rcond=None)[0]
 inv=lambda p:np.linalg.solve(P[:2].T,np.array(p)-P[2])
 corners=np.array([inv(p) for p in roof])
 print(date,'pixel residual max',round(max(np.linalg.norm(A@P-q,axis=1)),2),'world corners',np.round(corners,2).tolist(),'center',np.round(corners.mean(0),2).tolist(),'approx dims',round(np.linalg.norm(corners[1]-corners[0]),2),round(np.linalg.norm(corners[2]-corners[1]),2))
