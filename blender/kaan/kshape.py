"""KAAN outer mould line. x right, y up from the wing plane, s = metres aft of the nose tip. 20.3 m long, 13.4 m span.
Proportions measured on published front/side/top photographs of the prototypes."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shape import curve, sm, prof
from math import sqrt, radians, tan
import numpy as np
S0 = 11.6                                   # model origin (CG)
GROUND = -2.2; ENG = .74; DS = 3.95         # engine half spacing, aft shift of the F110 parts taken from the F-16
CDY, CDS = .46, .50                         # cockpit shift
WF = curve([[0,.012],[.15,.065],[.5,.19],[1,.345],[2,.60],[3,.79],[4,.92],[5,1.0],[6.5,1.05],[8,1.0]])   # forebody chine
WN = curve([[4.7,1.84],[6,1.93],[8,2.08],[9.7,2.26],[12,2.28],[14.5,2.22],[16.4,2.12],[17.75,2.02]])      # shoulder over the intakes
YC = curve([[0,.10],[2,.15],[4.5,.19],[6,.16],[9.7,.03],[12,.0],[18,.0]])
EF = curve([[0,.012],[.15,.06],[.5,.165],[1,.29],[2,.50],[3.1,.64],[4.5,.56],[6,.50],[8,.52],[11,.60],[14,.58],[16,.47],[17.75,.30]])
DF = curve([[0,.012],[.15,.065],[.5,.19],[1,.35],[2,.66],[3,.90],[4,1.04],[5.2,1.12],[8,1.1]])
HH = curve([[2.95,0],[3.15,.08],[3.5,.42],[4.0,.78],[4.5,.95],[5.0,.985],[5.8,.93],[7,.76],[8.5,.53],[10,.33],[11.5,.17],[13.5,.05],[15,0]])  # canopy + spine
HW = curve([[2.95,.10],[3.15,.17],[3.5,.31],[4.0,.42],[4.6,.475],[5.8,.49],[7,.54],[9,.66],[11,.82],[14,1.0]])
def g(t): return 1/(1+abs(t)**4.2)
def hump(x, s): return HH(s)*g(x/HW(s)) if 2.95 < s < 15 else 0.
def up(x, W, s, e=1.5): t = min(abs(x)/W, 1.); return YC(s)+EF(s)*max(1-t**e, 0)**(1/e if s < 4 else 1/e+(1-1/e)*sm(s, 4, 6))
def fore(x, s): return up(x, WF(s), s)+hump(x, s)
def full(x, s):  # upper skin with the intake shoulders; ev. blended to the forebody ahead of the lips
    return up(x, WN(max(s, 4.7)), s, 1.35)+hump(x, s)
def top(x, s): return max(fore(x, s) if abs(x) < WF(s) else -9, full(x, s) if s > 6.2 else -9)
YB = curve([[4.7,-.93],[6.5,-.965],[9,-.98],[13,-.97],[15,-.86],[16.5,-.66],[17.75,-.50]])
WL = curve([[4.7,1.60],[6.5,1.66],[9,1.70],[12,1.68],[14,1.62],[16,1.50],[17.75,1.36]])
XI = curve([[4.7,.985],[5.4,.96],[6.3,.70],[7.2,-.03],[17.75,-.03]]); XB = curve([[4.7,.64],[5.4,.62],[6.3,.40],[7.2,-.03],[17.75,-.03]])
def shear(x, y, s): k = 1-sm(s, 4.7, 7.6); return k*(.70*(.35-y)/1.28+.24*(x-.98)/.86)
def nac(s, inset=0.):
    """right-hand nacelle section, clockwise from the inner top corner"""
    W, wl, yb, a, b = WN(s), WL(s), YB(s), XI(s), XB(s); P = [(a+(W-a)*t, full(a+(W-a)*t, s)) for t in np.linspace(0, 1, 26)**.9]
    c0, c1 = np.array([W, YC(s)-.035]), np.array([wl, yb]); r = .16; d = (c0-c1)/np.linalg.norm(c0-c1); P += [tuple(c0+(c1+d*r-c0)*t) for t in np.linspace(0, 1, 8)]
    p0, p1, p2 = c1+d*r, c1, c1+np.array([-r, 0]); P += [tuple((1-t)**2*p0+2*t*(1-t)*p1+t*t*p2) for t in np.linspace(0, 1, 7)[1:]]; P += [(wl-r+(b+.05-wl+r)*t, yb) for t in np.linspace(0, 1, 10)[1:]]
    y0 = full(a, s); P += [(b+(a-b)*t, yb+(y0-yb)*t) for t in np.linspace(.04, .94, 8)]
    P = np.array(P)
    if inset: c = P.mean(0); w = P.max(0)-P.min(0); P = c+(P-c)*(1-2*inset/w)
    return [(x, y, s+shear(x, y, s)) for x, y in P]
# lifting surfaces ---------------------------------------------------------
SWP = .90; WLE0, WC0, WCT, XT = 7.7, 9.3, 1.40, 6.70
wle = lambda x: WLE0+x*SWP
wch = lambda x: WC0+(WCT-WC0)*x/XT
def wsec(x): return dict(le=(x, 0., wle(x)), c=wch(x), t=.046-.008*x/XT, camber=.005)
def fin(f): return dict(le=(1.36+1.12*f, .52+2.40*f, 14.95+2.37*f), c=3.25+(1.72-3.25)*f, t=.046-.01*f)
def stab(f): return dict(le=(2.02+2.55*f, -.02-.0*f, 16.45+2.45*f), c=3.05+(1.40-3.05)*f, t=.05-.012*f)
XSL = curve([[3.16,.02],[3.24,.13],[3.45,.29],[3.8,.41],[4.3,.485],[5.0,.52],[5.72,.505]])   # canopy sill half width
