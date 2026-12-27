"""F-15C outer mould line. x right, y up from the wing plane, s = metres aft of the nose tip. 19.43 m long, 13.05 m span.
Stations scaled from a published three-view drawing."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shape import curve, sm
import numpy as np
S0 = 11.3; GROUND = -2.4; ENG, ENY = .75, -.30; DS = 3.95; CDY, CDS = .05, .45
WF = curve([[0,.012],[.15,.075],[.5,.18],[1,.31],[1.7,.46],[2.6,.60],[3.5,.67],[5,.70],[8,.71],[10.6,.70]])
YC = curve([[0,-.52],[1,-.44],[2.6,-.335],[4,-.27],[6,-.21],[8,-.17],[10.6,-.15]])
EF = curve([[0,.012],[.15,.075],[.5,.18],[1,.31],[1.7,.46],[2.6,.60],[3.5,.67],[5,.69],[6.5,.61],[8,.51],[10.6,.46]])
DF = curve([[0,.012],[.15,.075],[.5,.18],[1,.31],[1.7,.46],[2.6,.60],[4,.76],[6,.86],[8,.88],[10.6,.88]])
SH = curve([[5.6,.36],[8,.36],[13.5,.35],[15.5,.29],[17,.18],[17.75,.08]])                 # flat shoulder over the intakes
HH = curve([[2.98,0],[3.15,.08],[3.4,.27],[3.8,.54],[4.3,.79],[4.9,.92],[5.5,.90],[6.2,.78],[7.0,.62],[8,.53],[9.5,.37],[11,.20],[12.5,.07],[14,0]])
HW = curve([[2.98,.12],[3.15,.20],[3.4,.31],[3.8,.42],[4.5,.51],[5.5,.54],[6.5,.52],[7.5,.50],[9,.50],[12,.52],[14,.55]])
def g(t): return 1/(1+abs(t)**4.2)
def hump(x, s): return HH(s)*g(x/HW(s)) if 2.98 < s < 14 else 0.
def ex(s): return 2+1.1*sm(s, 3.2, 6)
def fore(x, s): t = min(abs(x)/WF(s), 1); return YC(s)+EF(s)*max(1-t*t, 0)**.5+hump(x, s)
def low(x, s): e = ex(s); t = min(abs(x)/WF(s), 1); return YC(s)-DF(s)*max(1-t**e, 0)**(1/e)
WN = curve([[5.65,1.50],[7.7,1.70],[9.2,1.90],[10,1.95],[14,1.95],[15.2,1.86],[16.8,1.70],[17.75,1.45]])
WL = curve([[5.65,1.48],[7.7,1.62],[9.5,1.67],[13,1.66],[15,1.56],[16.5,1.42],[17.75,1.25]])
YB = curve([[5.65,-1.07],[13.3,-1.07],[15,-.99],[16.5,-.84],[17.75,-.66]])
XI = curve([[5.65,.80],[6.6,.73],[7.4,.45],[8.4,-.03],[17.75,-.03]])
def full(x, s): return SH(s)-.13*min(abs(x)/WN(s), 1)**8+hump(x, s)
LIP = 5.65
def shear(y, s): return (1-sm(s, LIP, 10.4))*1.42*(.36-y)     # raked lip: top edge forward
def nac(s, inset=0.):
    W, wl, yb, a = WN(s), WL(s), YB(s), XI(s); P = [(a+(W-a)*t, full(a+(W-a)*t, s)) for t in np.linspace(0, 1, 26)**.9]
    c0, c1 = np.array([W, SH(s)-.17]), np.array([wl, yb]); r = .15; d = (c0-c1)/np.linalg.norm(c0-c1); P += [tuple(c0+(c1+d*r-c0)*t) for t in np.linspace(0, 1, 8)]
    p0, p1, p2 = c1+d*r, c1, c1+np.array([-r, 0]); P += [tuple((1-t)**2*p0+2*t*(1-t)*p1+t*t*p2) for t in np.linspace(0, 1, 7)[1:]]; P += [(wl-r+(a+.05-wl+r)*t, yb) for t in np.linspace(0, 1, 10)[1:]]
    y0 = full(a, s); P += [(a, yb+(y0-yb)*t) for t in np.linspace(.04, .94, 8)]; P = np.array(P)
    if inset: c = (P.max(0)+P.min(0))/2; w = P.max(0)-P.min(0); P = c+(P-c)*(1-2*inset/w)
    return [(x, y, s+shear(y, s)) for x, y in P]
# lifting surfaces ---------------------------------------------------------
def tip(x, pts): return float(np.interp(x, *zip(*pts)))
wle = lambda x: 9.37+(x-1.93)*1.037
wte = lambda x: tip(x, [(1.7, 15.17), (3.97, 15.17), (5.74, 15.64), (6.525, 14.50)])
wch = lambda x: wte(x)-wle(x)
def wsec(x): return dict(le=(x, .13-.072*(x-1.93), wle(x)), c=wch(x), t=.055-.005*(x-1.93), camber=.008)
def fin(f): return dict(le=(1.63, .22+2.90*f, 15.70+2.35*f), c=2.98-2.12*f, t=.05-.01*f)
XN = 2.85                                                       # stabilator dogtooth
def stab(x, out=0): le = 16.92+(x-2.9)*1.262 if out else 16.2+(x-2.04)*1.22; te = tip(x, [(2.0, 18.88), (3.95, 19.43), (4.31, 18.86)]); return dict(le=(x, -.20, le), c=te-le, t=.05-.008*(x-2))
XSL = curve([[3.06,.02],[3.14,.13],[3.4,.31],[3.8,.45],[4.4,.545],[5.2,.575],[6.0,.53],[6.6,.42],[7.0,.27],[7.15,.14]])
