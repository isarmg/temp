# Image roof edge origin and inner east/north rectangles. Pixel picks from z19 stitched photographs; relative model projection only.
import numpy as np
rows={
 '12718':((365,126),(454,125),(373,392),(461,390),((379,160),(413,194)),((414,160),(445,195)),((415,197),(445,225))),
 '49999':((365,103),(451,101),(369,368),(456,366),((376,135),(408,165)),((409,135),(444,166)),((411,167),(443,200))),
 '41468':((372,145),(460,142),(376,410),(464,405),((380,176),(416,206)),((417,177),(451,209)),((418,211),(451,244))),
}
for k,(nw,ne,sw,se,*regions) in rows.items():
 a=np.array(nw,float);M=np.column_stack((np.array(ne)-a,np.array(sw)-a));p=np.linalg.inv(M)
 print(k,[(np.round((p@(np.array(lo)-a))*[21.01,59.93],2).tolist(),np.round((p@(np.array(hi)-a))*[21.01,59.93],2).tolist())for lo,hi in regions])
