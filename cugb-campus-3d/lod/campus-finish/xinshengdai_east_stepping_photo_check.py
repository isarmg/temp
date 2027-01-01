"""Photo bearings to the previously aerial-registered eastern straight branch.
Original cube images 2500x2500; no precise site survey inferred."""
from northroad098_photo_check import solve,direction,CORNERS,ANGLES,PIX
C=solve(CORNERS,ANGLES,PIX)
Y=254.23
PICKS=((301.34,((2220,2230),(2265,2275),(2304,2314),(2346,2355),(2394,2404),(2446,2456))),
       (31.34,((45,56),(89,99),(119,128),(154,168),(202,219),(252,267),(300,317),(347,359),(392,402),(434,447),(479,487),(514,525))))
def x_at_y(a,p):
 d=direction(a,p/2.5)
 return C[0]+(Y-C[1])*d[0]/d[1]
print('camera',C,'target existing aerial centre y',Y)
for a,ps in PICKS:
 for p,q in ps:
  x0,x1=x_at_y(a,p),x_at_y(a,q)
  print(a,p,q,round(x0,3),round(x1,3),round(x1-x0,3))
