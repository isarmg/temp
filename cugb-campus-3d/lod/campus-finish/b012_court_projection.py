"""Reproducible photo-to-local-axis check; nominal perspective, no surveying claim."""
import math
TH=math.radians(32.6)
H=1.65
# Relative camera location estimated from existing right stair toe.
U,V=.9,17.78
def p(x,y,face="f"):
    t=TH-(math.pi/2 if face=="l" else 0)
    r=H*(x-1250)/(y-1250);f=H*1250/(y-1250)
    return U+r*math.cos(t)+f*math.sin(t),V+r*math.sin(t)-f*math.cos(t)
if __name__=="__main__":
    for face,pts in (("f",((400,2000),(445,1490),(2080,1550),(1085,1383))),
                     ("l",((1000,1495),(1700,1420),(150,1800),(350,1350)))):
        for xy in pts:print(face,xy,tuple(round(v,3) for v in p(*xy,face)))
