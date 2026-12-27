"""Parametric F-16 surfaces. Working frame: x right, y up, s = metres aft of the nose tip. CG at s=9."""
import numpy as np
from math import pi, sin, cos, tan, radians, sqrt, atan2
S0 = 9.0
def curve(keys):
    x = np.array([k[0] for k in keys], float); y = np.array([k[1] for k in keys], float); d = np.diff(y)/np.diff(x); n = len(x); m = np.zeros(n)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n-1): m[i] = 0 if d[i-1]*d[i] <= 0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    def f(s):
        s = min(max(s, x[0]), x[-1]); i = min(int(np.searchsorted(x, s, 'right')-1), n-2); h = x[i+1]-x[i]; t = (s-x[i])/h
        return (2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*h*m[i]+(3*t*t-2*t**3)*y[i+1]+(t**3-t*t)*h*m[i+1]
    return f
def sm(x, a, b): t = min(max((x-a)/(b-a), 0), 1); return t*t*(3-2*t)
sgn = lambda v: (v > 0)-(v < 0)
# fuselage half width / height above / below reference line / reference line
FW = curve([[0,.026],[.12,.062],[.35,.128],[.7,.212],[1.4,.345],[2.2,.455],[3,.53],[4,.58],[5,.61],[6.2,.66],[7.5,.76],[9,.84],[10.5,.84],[12,.76],[13,.665],[13.75,.605]])
FT = curve([[0,.026],[.12,.060],[.35,.122],[.7,.205],[1.4,.33],[2.2,.42],[2.9,.47],[4,.51],[5,.63],[5.7,.80],[6.6,.84],[8,.80],[10,.76],[12,.72],[13,.655],[13.75,.605]])
FB = curve([[0,.026],[.12,.062],[.35,.128],[.7,.214],[1.4,.35],[2.2,.45],[3,.49],[4.2,.50],[4.9,.52],[5.8,.62],[7,.72],[9,.82],[11,.80],[12.5,.71],[13.75,.605]])
FY = curve([[0,-.10],[1,-.07],[2.5,-.02],[4,0],[13.75,.02]])
_CH = curve([[3.7,0],[4.3,.05],[5,.20],[5.8,.42],[6.5,.55],[7.3,.55],[9,.44],[10.8,.40],[11.6,.38]])
def CH(s):  # chine -> LERX -> tail shelf with a constant 1.10 m half span aft of s=12
    return _CH(s) if s < 11.2 else _CH(s)*(1-sm(s,11.2,12.1))+(1.10-FW(s))*sm(s,11.2,12.1)
CT = curve([[3.7,.02],[5,.04],[6.5,.075],[8,.11],[10.5,.12],[12,.115],[13.75,.10]])
def fus(s, u):
    """u: 0 top .. .5 waist .. 1 bottom (right half)"""
    c = CH(s); a = pi*(u+(.115*sin(2*pi*u)*sm(s,3.4,4.6) if c > 0 else 0)); ca, sa = cos(a), sin(a); e = 2+.5*sm(s,3,7)
    x = FW(s)*abs(sa)**(2/e); y = (FT(s) if ca > 0 else FB(s))*sgn(ca)*abs(ca)**(2/e)
    if c > 0: x += c/(1+(abs(y-.02)/CT(s))**1.7)
    if u in (0, 1): x = 0
    return (x, FY(s)+y, s)
def top_at(s, x):
    """height of the upper fuselage skin at lateral position x"""
    lo, hi = 0., .5
    for _ in range(40):
        m = (lo+hi)/2
        if fus(s, m)[0] < x: lo = m
        else: hi = m
    return fus(s, lo)[1]
# belly duct
IW = curve([[4.3,.66],[4.8,.69],[6,.71],[7,.74],[9.2,.74],[10.5,.62],[12.4,.42]])
IT = curve([[4.3,-.655],[5.2,-.60],[6.2,-.42],[12.4,-.3]])
IB = curve([[4.3,-1.03],[4.9,-1.085],[6,-1.13],[8,-1.12],[9.4,-1.05],[11,-.88],[12.4,-.66]])
LIP = 4.36
def rake(s, ca): return .17*max(0, -ca)*sm(5.3-s, 0, .8)
def duct(s, a, off=0.):  # a: 0 top, pi bottom, clockwise to +x
    e = 2/2.8; w = IW(s)+off; t, b = IT(s)+off, IB(s)-off; ca, sa = cos(a), sin(a)
    return (w*sgn(sa)*abs(sa)**e, (t+b)/2+(t-b)/2*sgn(ca)*abs(ca)**e, s+rake(s, ca))
# lifting surfaces
SW = tan(radians(40)); WX, WT, WLE, WTE, WY = .95, 4.62, 6.72, 10.98, .02
wle = lambda x: WLE+(x-WX)*SW
wch = lambda x: WTE-wle(x)
U_LEF, U_FL, X_F0, X_F1, X_L0 = .125, .785, 1.36, 3.55, 1.36
def prof(u): return 5*(.2969*sqrt(u)-.126*u-.3516*u*u+.2843*u**3-.1015*u**4)
def wsec(x):
    t = .040+.006*(1-sm(x, .9, 4.6)); fil = .030*(1-sm(x, .95, 1.75))  # root fillet
    return dict(le=(x, WY, wle(x)), c=wch(x), t=t, add=fil, camber=.008)
# canopy
CW = curve([[2.52,.012],[2.62,.10],[2.8,.215],[3.2,.365],[3.9,.455],[4.6,.450],[5.2,.385],[5.95,.24]])
CHH = curve([[2.52,.43],[2.7,.52],[3.0,.72],[3.4,.955],[3.85,1.125],[4.35,1.205],[4.9,1.175],[5.5,1.03],[6.0,.872]])
def canopy(s, a, off=0.):  # a -pi/2..pi/2
    w = CW(s)+off; b = top_at(s, max(CW(s), .001))-.004; h = max(CHH(s)-b, .004)+off; k = .88
    return (w*sgn(sin(a))*abs(sin(a))**k, b+h*max(cos(a), 0)**k, s)
def loftnormal(P, closed):
    dj = (np.roll(P, -1, 1)-np.roll(P, 1, 1)) if closed else np.gradient(P, axis=1); di = np.gradient(P, axis=0); n = np.cross(di, dj); l = np.linalg.norm(n, axis=-1, keepdims=True); return n/np.maximum(l, 1e-9)
