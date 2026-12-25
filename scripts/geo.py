"""キーホルダーの形(ツリー・ロゴマーク・飾り)と造形パス。単位は cm"""
import math, numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity as A
S=.9
def tree():
    a=Polygon([(-3,-2.8),(3,-2.8),(1.55,-.5),(-1.55,-.5)])
    b=Polygon([(-2.35,-.5),(2.35,-.5),(1.0,1.3),(-1.0,1.3)])
    c=Polygon([(-1.75,1.3),(1.75,1.3),(0,3.5)])
    t=box(-.65,-3.6,.65,-2.7)
    e=.02
    p=unary_union([a.buffer(e),b.buffer(e),c.buffer(e),t])
    p=p.buffer(-.16).buffer(.32).buffer(-.16)
    p=p.union(Point(0,3.45).buffer(.58,32)).buffer(.1).buffer(-.1).difference(Point(0,3.5).buffer(.29,32))
    return A.scale(p,S,S,origin=(0,0))
def logo_white(R=1.07,pad=.12):
    f=lambda x,y:((x-300)/204.5*R,-(y-450)/204.5*R); k=R/204.5
    C=Point(0,0).buffer(R,96); half=box(-2*R,-2*R,0,2*R)
    up=Point(0,R/2).buffer(R/2,64); lo=Point(0,-R/2).buffer(R/2,64)
    w=C.buffer(-.045,96).intersection(half.union(up).difference(lo))
    def rr(x0,y0,x1,y1,r):
        (a,b),(c,d)=f(x0,y1),f(x1,y0); return box(a+r*k,b+r*k,c-r*k,d-r*k).buffer(r*k) if r else box(a,b,c,d)
    zero=rr(264,286,327,383,12).difference(rr(277,299,314,371,0))
    st=lambda *p:LineString([f(*q) for q in p]).buffer(6.5*k)
    one=unary_union([st((278,515),(300,515)),rr(298,509,310,603,0),st((278,600),(328,600),(328,568))])
    ring=Point(0,0).buffer(R+pad,96).difference(C)
    return unary_union([w.difference(zero),one,ring])
def white():
    g=[A.translate(logo_white(),0,-1.2)]
    star=Polygon([((.52 if i%2==0 else .23)*math.sin(i*math.pi/5),2.05+(.52 if i%2==0 else .23)*math.cos(i*math.pi/5)) for i in range(10)])
    g.append(star.buffer(.02))
    for x,y,r in[(2.25,-2.42,.2),(1.72,-.12,.19),(1.17,1.62,.17)]:
        for s in(-1,1): g.append(Point(s*x,y).buffer(r,24))
    return A.scale(unary_union(g),S,S,origin=(0,0))
def polys(g): return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>1e-5]
def perims(P,w,n=2):
    out=[]
    for i in range(n):
        for p in polys(P.buffer(-w*(i+.5))):
            for r in [p.exterior,*p.interiors]: out.append(list(r.coords))
    return out
def infill(P,w,n=2,up=True,ang=0):
    Q=A.rotate(P.buffer(-w*(n-.35)),-ang,origin=(0,0)); out=[]
    x0,y0,x1,y1=Q.bounds; ys=np.arange(y0+w/2,y1,w)
    for i,y in enumerate(ys if up else ys[::-1]):
        L=Q.intersection(LineString([(x0-1,y),(x1+1,y)]))
        segs=sorted([list(l.coords) for l in getattr(L,'geoms',[L]) if l.geom_type=='LineString' and l.length>.01])
        if i%2: segs=[s[::-1] for s in segs[::-1]]
        out+=segs
    c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang))
    return [[(x*c-y*s,x*s+y*c) for x,y in l] for l in out]
