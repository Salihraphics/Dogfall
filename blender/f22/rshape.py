"""F-22A outer mould line. x right, y up from the wing plane, s = metres aft of the nose tip. 18.92 m long, 13.56 m span.
Stations scaled from a published three-view drawing."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shape import curve, sm
import numpy as np
S0 = 11.0; GROUND = -2.0; ENG = .68; CDY, CDS = -.02, -.10
WF = curve([[0,.012],[.15,.09],[.5,.21],[1,.36],[2.3,.61],[3.5,.82],[4.72,.91],[6,.94],[8.6,.90]])      # chine half width
YC = curve([[0,-.36],[1.25,-.24],[2.7,-.13],[4.7,.04],[5.6,.08],[8.6,.08]])
EF = curve([[0,.012],[.15,.07],[.5,.18],[1.25,.36],[2,.51],[2.65,.60],[3.5,.60],[4.7,.50],[6,.46],[8.6,.40]])
DF = curve([[0,.012],[.15,.07],[.5,.18],[1.25,.45],[2.75,.73],[4.6,1.02],[6,1.13],[8.6,1.12]])
CH = curve([[4.7,.10],[12,.08],[15.7,.02]]); TP = curve([[4.7,.24],[6.5,.42],[8.2,.52],[13,.52],[14.5,.42],[15.72,.26]])   # chine height, top bulge
HH = curve([[2.48,0],[2.7,.06],[3.1,.31],[3.6,.57],[4.1,.71],[4.5,.74],[5.0,.70],[5.6,.57],[6.3,.42],[7,.25],[8.2,.06],[9.2,0]])
HW = curve([[2.48,.12],[2.7,.20],[3.1,.34],[3.6,.43],[4.2,.48],[5,.49],[5.6,.50],[6.5,.56],[7.5,.68],[9,.85]])
def g(t): return 1/(1+abs(t)**4.2)
def hump(x, s): return HH(s)*g(x/HW(s)) if 2.48 < s < 9.2 else 0.
def fore(x, s): t = min(abs(x)/WF(s), 1); return YC(s)+EF(s)*max(1-t**1.7, 0)**(1/1.7)+hump(x, s)
ELOW = 1.5
WN = curve([[4.72,1.86],[8.5,2.18],[9.5,2.2],[12,2.1],[13.5,1.95],[14.6,1.62],[15.72,1.33]])
WL = curve([[4.72,1.18],[12,1.22],[14,1.30],[15.72,1.30]])
YB = curve([[4.72,-1.0],[6,-1.06],[11.2,-1.07],[12.5,-.98],[14.9,-.68],[15.72,-.54]])
XI = curve([[4.72,.93],[5.6,.90],[6.6,.58],[7.6,-.03],[15.72,-.03]]); XB = curve([[4.72,.50],[5.6,.49],[6.6,.30],[7.6,-.03],[15.72,-.03]])
LIP = 4.72
def full(x, s): return CH(s)+TP(s)*max(1-min(abs(x)/WN(s), 1)**3.2, 0)+hump(x, s)
def shear(x, y, s): return (1-sm(s, LIP, 8.4))*(1.15*(.12-y)+.92*(x-.92))
def nac(s, inset=0.):
    W, wl, yb, a, b = WN(s), WL(s), YB(s), XI(s), XB(s); P = [(a+(W-a)*t, full(a+(W-a)*t, s)) for t in np.linspace(0, 1, 28)**.85]
    c0, c1 = np.array([W, CH(s)-.03]), np.array([wl, yb]); r = .12; d = (c0-c1)/np.linalg.norm(c0-c1); P += [tuple(c0+(c1+d*r-c0)*t) for t in np.linspace(0, 1, 8)]
    p0, p1, p2 = c1+d*r, c1, c1+np.array([-r, 0]); P += [tuple((1-t)**2*p0+2*t*(1-t)*p1+t*t*p2) for t in np.linspace(0, 1, 6)[1:]]; P += [(wl-r+(b+.04-wl+r)*t, yb) for t in np.linspace(0, 1, 10)[1:]]
    y0 = full(a, s); P += [(b+(a-b)*t, yb+(y0-yb)*t) for t in np.linspace(.04, .94, 8)]; P = np.array(P)
    if inset: c = (P.max(0)+P.min(0))/2; w = P.max(0)-P.min(0); P = c+(P-c)*(1-2*inset/w)
    return [(x, y, s+shear(x, y, s)) for x, y in P]
# lifting surfaces ---------------------------------------------------------
def pl(x, pts): return float(np.interp(x, *zip(*pts)))
XT = 6.78; wle = lambda x: 8.48+(x-2.21)*.902
wte = lambda x: pl(x, [(1.6, 15.96), (5.95, 14.54), (XT, 13.78)])
wch = lambda x: wte(x)-wle(x)
def wsec(x): return dict(le=(x, .07-.078*(x-2.21), wle(x)), c=wch(x), t=.048-.003*(x-1.6), camber=.004)
def fin(f): return dict(le=(1.52+1.49*f, .42+2.55*f, 13.1+1.33*f), c=4.10-2.79*f, t=.045-.008*f)
def stab(x): le = 15.92+(x-2)*-.10 if x < 3.05 else 15.815+(x-3.05)*.975; te = pl(x, [(1.9, 18.07), (2.83, 18.92), (4.44, 18.40)]); return dict(le=(x, -.06-.02*(x-2), le), c=te-le, t=.05-.008*(x-2))
XSL = curve([[2.54,.02],[2.62,.12],[2.9,.28],[3.3,.41],[3.9,.50],[4.5,.525],[5.0,.47],[5.4,.32],[5.62,.14]])
