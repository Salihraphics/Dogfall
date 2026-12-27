"""Paints the F-22A atlases: tex/r_{base,normal}_{A,B}.png. A (4096x4096): top view + half bottom view; B (4096x2048): right side, left side."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from rshape import *
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PX = 195; rng = np.random.default_rng(7)
LT, DK, RAD, EDG = (124, 129, 133), (80, 86, 93), (106, 111, 115), (150, 154, 156)
U = lambda s: (s+.2)*PX
def font(px): return ImageFont.truetype(next(f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf') if os.path.exists(f)), px)
def finish(im, h, tag):
    a = np.asarray(im, float)/255; H_, W_ = a.shape[:2]
    def noise(n): return np.asarray(Image.fromarray((rng.random((max(H_//n, 2), max(W_//n, 2)))*255).astype('u1')).resize((W_, H_), Image.BICUBIC), float)/255-.5
    a = a*(1+.07*noise(240)+.05*noise(60)+.03*noise(9))[..., None]; st = np.asarray(Image.fromarray((rng.random((H_//5, 24))*255).astype('u1')).resize((W_, H_), Image.BICUBIC), float)/255-.5; a *= (1+.05*st)[..., None]
    hh = np.asarray(h.filter(ImageFilter.GaussianBlur(1.0)), float)/255; soft = np.asarray(h.filter(ImageFilter.GaussianBlur(5)), float)/255; a *= (1-.42*hh-.22*soft)[..., None]
    Image.fromarray((np.clip(a, 0, 1)*255).astype('u1')).save(f'{H}/tex/r_base_{tag}.png'); gy, gx = np.gradient(-hh*2.2); n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('u1')).resize((W_//2, H_//2), Image.LANCZOS).save(f'{H}/tex/r_normal_{tag}.png')
def saw(s0, y0, y1, n, d=.16): return [(s0+(d if i % 2 else 0), y0+(y1-y0)*i/n) for i in range(n+1)]
def hexp(s0, s1, a, b, t=.12): return [(s0, (a+b)/2), (s0+t, a), (s1-t, a), (s1, (a+b)/2), (s1-t, b), (s0+t, b), (s0, (a+b)/2)]
def blob(d, c, rx, ry, seed, col, w=.42):   # soft-edged "Mod Eagle" patches
    r = np.random.default_rng(seed); a = np.linspace(0, 2*np.pi, 72)[:-1]; k = 1+sum(w/(n**.8)*np.cos(n*a+r.uniform(0, 6.28)) for n in (2, 3, 4, 5)); d.polygon([(c[0]+rx*q*np.cos(t), c[1]+ry*q*np.sin(t)) for q, t in zip(k, a)], fill=col)
def roundel(dr, cx, cy, r, base, ink): dr.ellipse([cx-r, cy-r, cx+r, cy+r], outline=ink, width=max(3, r//9)); q = int(r*.55); dr.ellipse([cx-q, cy-q, cx+q, cy+q], fill=ink); dr.ellipse([cx-q*.45, cy-q*.8, cx+q*1.12, cy+q*.8], fill=base); dr.ellipse([cx+q*.35, cy-q*.22, cx+q*.8, cy+q*.22], fill=ink)
INK, PALE = (44, 48, 54), (168, 173, 176)
A = Image.new('RGB', (4096, 4096), LT); d = ImageDraw.Draw(A); hA = Image.new('L', A.size, 0); e = ImageDraw.Draw(hA)
wf = lambda x: (wle(x), wte(x)); sf = lambda x: (stab(x)['le'][2], stab(x)['le'][2]+stab(x)['c'])
def quad(f, x0, x1, inset, yc, sg, col, wav=1):
    X = np.linspace(x0, x1, 16); n = [wav*(.14*np.sin(1.1*i)+.09*np.sin(2.3*i+1)) for i in range(16)]
    d.polygon([(U(f(x)[0]+inset+q), yc+sg*x*PX) for x, q in zip(X, n)]+[(U(f(x)[1]-inset-q), yc+sg*x*PX) for x, q in zip(X[::-1], n[::-1])], fill=col)
SGS = ((1360, (1, -1)), (2740, (1,)))
for yc, sgs in SGS:
    for sg in sgs:
        quad(wf, 1.8, 5.75, .55, yc, sg, DK); quad(sf, 2.4, 4.0, .42, yc, sg, DK)
        for c, rx, ry, sd in (((6.6, 1.2), .8, .32, 3), ((9.4, .9), 1.5, .5, 4), ((12.6, .6), 1.2, .42, 9)): blob(d, (U(c[0]), yc+sg*c[1]*PX), rx*PX, ry*PX, sd+(sg > 0), DK)
    blob(d, (U(3.6), yc), 1.7*PX, .7*PX, 21, DK, .10)
d.rectangle([0, 2700, 4096, 4096], fill=DK); A.paste(A.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(A)
for yc, sgs in SGS:   # lighter radar-absorbent edge bands
    for sg in sgs:
        P_ = lambda pts, c: d.polygon([(U(s), yc+sg*x*PX) for s, x in pts], fill=c)
        for f, X, w in ((wf, (2.21, XT), .20), (sf, (3.05, 4.44), .16)): P_([(f(x)[0]-.05, x) for x in X]+[(f(x)[0]+w, x) for x in X[::-1]], EDG)
        P_([(wte(x)+.05, x) for x in (2, 5.95, XT)]+[(wte(x)-.16, x) for x in (XT, 5.95, 2)], EDG); P_([(sf(x)[1]+.05, x) for x in (2, 2.83, 4.44)]+[(sf(x)[1]-.14, x) for x in (4.44, 2.83, 2)], EDG); P_([(4.7, .88), (5.62, 1.9), (8.5, 2.25), (8.5, 2.08), (5.75, 1.74), (4.95, .88)], EDG)
        P_([(0, 0), (0, .9), (1.45, .9), (1.6, .45), (1.45, .25), (1.6, 0)], RAD)
def T(pts, w=2, both=True, v=255):
    for sg in ((1, -1) if both else (1,)): e.line([(U(s), 1360+sg*x*PX) for s, x in pts], fill=v, width=w)
def Bm(pts, w=2, v=255): e.line([(U(s), 2740+x*PX) for s, x in pts], fill=v, width=w)
zz = lambda s, x0, x1, n, a=.10: [(s+(a if i % 2 else 0), x) for i, x in enumerate(np.linspace(x0, x1, n))]
for L in (T, Bm):
    L([(1.6, 0), (1.45, .25), (1.6, .45), (1.45, .9)], 3)
    L([(wle(x)+.78*wch(x), x) for x in np.linspace(2.1, 5.92, 20)], 4); L([(wle(x)+.085*wch(x), x) for x in np.linspace(2.75, 6.62, 20)], 3)
    for u in (.32, .56): L([(wle(x)+u*wch(x), x) for x in np.linspace(2.2, 5.9, 20)])
    for x in (4.52, 5.92): L([(wle(x)+.78*wch(x), x), (wte(x), x)], 4)
    for x in (3.4, 5.0): L([(wle(x), x), (wte(x), x)])
    L([(sf(x)[0]+.42*(sf(x)[1]-sf(x)[0]), x) for x in (2.1, 3.05, 4.2)])
    for s in (7.0, 8.7, 10.4, 12.0, 13.6): L(zz(s, 0 if L is Bm else .6, 2.0, 8))
T([(5.9, .62), (14.8, .62)]); T([(6.4, 1.45), (9, 1.62), (13.2, 1.62)]); T(zz(14.9, .05, 1.3, 9, .16), 4); T(zz(15.2, .05, 1.3, 9, .16), 3)
def box(L, s0, s1, x0, x1, w=2, k=.10): m = (x0+x1)/2; L([(s0, m), (s0+k, x0), (s1-k, x0), (s1, m), (s1-k, x1), (s0+k, x1), (s0, m)], w)
def fill(s0, s1, x0, x1, c, k=.10):
    m = (x0+x1)/2
    for sg in (1, -1): d.polygon([(U(s), 1360+sg*x*PX) for s, x in ((s0, m), (s0+k, x0), (s1-k, x0), (s1, m), (s1-k, x1), (s0+k, x1))], fill=c)
for a in ((6.6, 7.35, .30, .62), (9.5, 10.3, .28, .62), (10.6, 11.1, .75, 1.05), (12.9, 13.5, .30, .62), (8.3, 11.6, 1.42, 1.80)): box(T, *a)
fill(6.7, 7.28, .34, .58, (38, 41, 45)); fill(5.55, 5.95, .82, 1.02, (38, 41, 45)); fill(9.6, 10.2, .32, .58, (62, 66, 70))
box(Bm, 5.12, 6.80, -.05, .33, 3, .0); box(Bm, 9.39, 12.29, .035, 1.10, 3, .12); Bm([(11.27, 0), (11.27, 1.10)], 3); box(Bm, 6.95, 9.3, .02, .58, 3, .14); box(Bm, 6.95, 9.3, .60, 1.12, 3, .14); box(Bm, 12.7, 14.8, .1, 1.1, 3, .2)
roundel(d, int(U(12.55)), int(1360-5.0*PX), 70, DK, PALE); roundel(d, int(U(12.55)), int(1360+5.0*PX), 70, DK, PALE); roundel(d, int(U(12.55)), int(2740+5.0*PX), 70, DK, PALE)
finish(A, hA, 'A')
# ------------------------------------------------ atlas B
Bi = Image.new('RGB', (4096, 2048), LT); hB = Image.new('L', Bi.size, 0); d = ImageDraw.Draw(Bi); e = ImageDraw.Draw(hB)
for y0, flip in ((640, 1), (1570, 0)):
    V = lambda y: y0-y*PX; P = lambda pts, w=2: e.line([(U(s), V(y)) for s, y in pts], fill=255, width=w); poly = lambda pts, c: d.polygon([(U(s), V(y)) for s, y in pts], fill=c)
    ch = lambda s: YC(s) if s < 5 else .05
    poly([(s, ch(s)-.02) for s in np.linspace(0, 19.5, 40)]+[(19.5, -1.5), (0, -1.5)], DK); blob(d, (U(3.6), V(.45)), 1.75*PX, .75*PX, 22, DK, .08); blob(d, (U(15.35), V(1.75)), .85*PX, .95*PX, 36, DK, .26)
    R_ = (0, 0, 4096, 950) if flip else (0, 950, 4096, 2048); Bi.paste(Bi.crop(R_).filter(ImageFilter.GaussianBlur(5)), R_); d = ImageDraw.Draw(Bi)
    poly([(0, .8), (1.45, .8), (1.6, .2), (1.45, -.2), (1.6, -.6), (1.45, -1.2), (0, -1.2)], RAD); P([(1.45, .8), (1.6, .2), (1.45, -.2), (1.6, -.6), (1.45, -1.2)], 3)
    f = [fin(q) for q in (.05, 1)]
    poly([(q['le'][2]-.05, q['le'][1]) for q in f]+[(q['le'][2]+.17, q['le'][1]) for q in f[::-1]], EDG); poly([(q['le'][2]+q['c']+.05, q['le'][1]) for q in f]+[(q['le'][2]+q['c']-.15, q['le'][1]) for q in f[::-1]], EDG); q, q1 = fin(.94), fin(1.03); poly([(q['le'][2], q['le'][1]), (q['le'][2]+q['c'], q['le'][1]), (q1['le'][2]+q1['c'], q1['le'][1]), (q1['le'][2], q1['le'][1])], EDG)
    for s in (2.6, 4.2, 6.6, 8.1, 9.6, 11.1, 12.6, 14.1): P([(s, ch(s)-.03), (s+.09, -.35), (s, -.6), (s+.09, -1.05)])
    hexa = lambda s0, s1, a, b, w=2, k=.10: P([(s0, (a+b)/2), (s0+k, a), (s1-k, a), (s1, (a+b)/2), (s1-k, b), (s0+k, b), (s0, (a+b)/2)], w)
    hexa(7.0, 10.5, -.72, -.22, 3, .16); hexa(2.9, 3.6, -.45, -.2); hexa(11.7, 12.3, -.6, -.3); hexa(13.0, 13.8, -.55, -.25); hexa(5.9, 6.3, .30, .42, 2, .05)
    P([(fin(t)['le'][2]+.62*fin(t)['c'], fin(t)['le'][1]) for t in (.12, .97)], 4); q = fin(.12); P([(q['le'][2]+.62*q['c'], q['le'][1]), (q['le'][2]+q['c'], q['le'][1])], 3); hexa(14.55, 14.72, 1.95, 2.65, 2, .03)
    def paste(txt, s, y, hgt, col):
        f = font(int(hgt*PX*1.35)); b = f.getbbox(txt); m = Image.new('L', (b[2]-b[0]+4, b[3]-b[1]+4), 0); ImageDraw.Draw(m).text((2-b[0], 2-b[1]), txt, font=f, fill=255); m = m.transpose(Image.FLIP_LEFT_RIGHT) if flip else m; Bi.paste(Image.new('RGB', m.size, col), (int(U(s)), int(V(y))), m)
    paste('DF', 14.72, 1.72, .42, INK); paste('022', 14.78, 1.08, .22, INK); paste('DOGFALL', 10.9, -.22, .15, PALE); paste('F-22A', 3.9, -.22, .12, PALE)
    fw, fh = 84, 56; fl = Image.new('RGB', (fw, fh), (200, 16, 30)); fd = ImageDraw.Draw(fl); fd.ellipse([14, 11, 46, 43], fill='white'); fd.ellipse([23, 15, 48, 39], fill=(200, 16, 30)); from math import cos, sin, pi
    fd.polygon([(51+(8 if i % 2 == 0 else 3.2)*cos(pi+i*pi/5), 27+(8 if i % 2 == 0 else 3.2)*sin(pi+i*pi/5)) for i in range(10)], fill='white'); Bi.paste(fl.transpose(Image.FLIP_LEFT_RIGHT) if flip else fl, (int(U(14.95)), int(V(2.45))))
    roundel(d, int(U(6.75)), int(V(-.45)), 40, DK, PALE)
finish(Bi, hB, 'B'); print('skins ok')
