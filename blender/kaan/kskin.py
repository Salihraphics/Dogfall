"""Paints the KAAN atlases: tex/k_{base,normal}_{A,B}.png. A (4096x4096): top view + half bottom view; B (4096x2048): right side, left side."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from kshape import *
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PX = 195; rng = np.random.default_rng(7)
LT, MD, DK, RAD = (128, 135, 142), (98, 105, 112), (66, 71, 77), (150, 156, 161)
U = lambda s: (s+.2)*PX
def font(px): return ImageFont.truetype(next(f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf') if os.path.exists(f)), px)
def finish(im, h, tag):
    a = np.asarray(im, float)/255; H_, W_ = a.shape[:2]
    def noise(n): return np.asarray(Image.fromarray((rng.random((max(H_//n, 2), max(W_//n, 2)))*255).astype('u1')).resize((W_, H_), Image.BICUBIC), float)/255-.5
    a = a*(1+.07*noise(240)+.05*noise(60)+.03*noise(9))[..., None]; st = np.asarray(Image.fromarray((rng.random((H_//5, 24))*255).astype('u1')).resize((W_, H_), Image.BICUBIC), float)/255-.5; a *= (1+.05*st)[..., None]
    hh = np.asarray(h.filter(ImageFilter.GaussianBlur(1.0)), float)/255; soft = np.asarray(h.filter(ImageFilter.GaussianBlur(5)), float)/255; a *= (1-.42*hh-.22*soft)[..., None]
    Image.fromarray((np.clip(a, 0, 1)*255).astype('u1')).save(f'{H}/tex/k_base_{tag}.png'); gy, gx = np.gradient(-hh*2.2); n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('u1')).resize((W_//2, H_//2), Image.LANCZOS).save(f'{H}/tex/k_normal_{tag}.png')
def saw(s0, y0, y1, n, d=.16): return [(s0+(d if i % 2 else 0), y0+(y1-y0)*i/n) for i in range(n+1)]
def hexp(s0, s1, a, b, t=.12): return [(s0, (a+b)/2), (s0+t, a), (s1-t, a), (s1, (a+b)/2), (s1-t, b), (s0+t, b), (s0, (a+b)/2)]
# ------------------------------------------------ atlas A
A = Image.new('RGB', (4096, 4096), LT); d = ImageDraw.Draw(A); hA = Image.new('L', A.size, 0); e = ImageDraw.Draw(hA)
d.rectangle([0, 2700, 4096, 4096], fill=DK)
def T(pts, w=2, both=True, v=255):
    for sg in ((1, -1) if both else (1,)): e.line([(U(s), 1360+sg*x*PX) for s, x in pts], fill=v, width=w)
def Bm(pts, w=2, v=255): e.line([(U(s), 2740+x*PX) for s, x in pts], fill=v, width=w)
d.polygon([(0, 700), (U(1.75), 700)]+[(U(s), 1360+x*PX) for s, x in saw(1.75, -.9, .9, 6)]+[(U(1.75), 2000), (0, 2000)], fill=RAD); d.polygon([(0, 2700), (U(1.75), 2700)]+[(U(s), 2740+x*PX) for s, x in saw(1.75, 0, .9, 3)]+[(0, 2740+190)], fill=RAD)
d.polygon([(U(wle(x)), 2740+x*PX) for x in (2.2, 6.7)]+[(U(wle(x)+wch(x)), 2740+x*PX) for x in (6.7, 2.2)], fill=MD); d.polygon([(U(stab(f)['le'][2]), 2740+stab(f)['le'][0]*PX) for f in (0, 1)]+[(U(stab(f)['le'][2]+stab(f)['c']), 2740+stab(f)['le'][0]*PX) for f in (1, 0)], fill=MD)
for L in (T, Bm):
    L([(s, abs(x)) for s, x in saw(1.75, 0, .9, 3)])
    for u in (.10, .80): L([(wle(x)+u*wch(x), x) for x in (2.3, 6.68)], 3)
    for u in (.34, .58): L([(wle(x)+u*wch(x), x) for x in (2.3, 6.5)])
    for x in (3.2, 4.42, 5.4): L([(wle(x), x), (wle(x)+wch(x), x)])
    L([(stab(f)['le'][2]+.3*stab(f)['c'], stab(f)['le'][0]) for f in (0, 1)])
    for s in (8.6, 10.3, 12.4, 14.2, 15.8): L([(s+(.12 if i % 2 else 0), x) for i, x in enumerate(np.linspace(0 if L is Bm else .5, 2.2, 7))])
for a in ((6.6, 7.3, .95, 1.35), (7.7, 8.5, 1.05, 1.5), (9.0, 9.9, .85, 1.3), (10.7, 11.6, .9, 1.45), (12.8, 13.7, .5, 1.0), (13.0, 13.9, 1.3, 1.8)): T(hexp(*a))
T(hexp(2.15, 2.9, -.22, .22), both=False); T([(6.2, .75), (17.6, .78)]); T([(6.2, 1.6), (9.6, 1.85), (16.6, 1.75)]); T([(17.2, .1), (17.2, 1.4)], 3)
for s0, s1, x0, x1 in ((7.35, 9.95, .02, 1.05), (13.1, 14.1, .1, 1.1)): Bm(hexp(s0, s1, x0, x1, .2), 3)
Bm([(5.42, 0), (5.42, .36), (7.15, .36), (7.15, 0)], 3); Bm([(10.05, .035), (10.05, 1.24), (12.95, 1.24), (12.95, .035)], 3); Bm([(11.93, 0), (11.93, 1.24)], 3)
rw = np.random.default_rng(3)
for _ in range(900):   # fastener rows and hatch dots
    s = rw.uniform(2, 17.5); x = rw.uniform(-2, 2); d.point((U(s), 1360+x*PX), fill=(88, 94, 100))
def roundel(dr, cx, cy, r, base): dr.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(196, 202, 206), width=max(3, r//9)); q = int(r*.55); dr.ellipse([cx-q, cy-q, cx+q, cy+q], fill=(196, 202, 206)); dr.ellipse([cx-q*.45, cy-q*.8, cx+q*1.12, cy+q*.8], fill=base); dr.ellipse([cx+q*.35, cy-q*.22, cx+q*.8, cy+q*.22], fill=(196, 202, 206))
roundel(d, int(U(14.0)), int(1360-5.25*PX), 74, LT); roundel(d, int(U(14.0)), int(1360+5.25*PX), 74, LT); roundel(d, int(U(14.0)), int(2740+5.2*PX), 74, MD)
finish(A, hA, 'A')
# ------------------------------------------------ atlas B
Bi = Image.new('RGB', (4096, 2048), LT); hB = Image.new('L', Bi.size, 0); d = ImageDraw.Draw(Bi); e = ImageDraw.Draw(hB)
for y0, flip in ((640, 1), (1570, 0)):
    V = lambda y: y0-y*PX; P = lambda pts, **k: e.line([(U(s), V(y)) for s, y in pts], fill=255, width=k.get('w', 2)); poly = lambda pts, c: d.polygon([(U(s), V(y)) for s, y in pts], fill=c)
    poly([(0, .15), (4, .19), (9.7, -.0), (20.4, -.03), (20.4, -1.35), (0, -1.35)], DK); poly([(-.2, 1.2), (1.75, 1.2)]+saw(1.75, .9, -.9, 6)+[(1.75, -1.2), (-.2, -1.2)], RAD)
    r = np.random.default_rng(11)   # digital fade between the light top and dark flank, as on the prototype
    for i, y in enumerate(np.arange(-.80, .02, .055)):
        for _ in range(9): s = r.normal(10.3+.9*y, .95); l = r.uniform(.10, .42); poly([(s, y), (s+l, y), (s+l-.03, y+.03), (s-.03, y+.03)], LT)
    for s in (2.9, 6.6, 8.2, 9.9, 11.6, 13.2, 14.9, 16.4): P([(s, YC(s)-.02), (s+.07, -.3), (s, -.5), (s+.07, -1.0)])
    P([(s, YC(s)-.42) for s in np.linspace(5.9, 16.6, 12)]); P(saw(1.75, .9, -.9, 6), w=3)
    for a in ((6.9, 7.8, -.72, -.36), (8.5, 9.6, -.78, -.44), (12.0, 12.9, -.70, -.36), (2.35, 2.75, -.30, -.08), (3.3, 3.8, -.40, -.12)): P(hexp(*a))
    for a in ((6.5, 7.2, .62, .85), (7.5, 8.2, .55, .78)): P(hexp(*a, .08))
    for f in (.14, .52, .90): q = fin(f); P([(q['le'][2], q['le'][1]), (q['le'][2]+q['c'], q['le'][1])])
    for u in (.12, .70): P([(fin(f)['le'][2]+u*fin(f)['c'], fin(f)['le'][1]) for f in (.0, 1)], w=3)
    q = fin(.90); q1 = fin(1.05); poly([(q['le'][2], q['le'][1]), (q['le'][2]+q['c'], q['le'][1]), (q1['le'][2]+q1['c'], q1['le'][1]), (q1['le'][2], q1['le'][1])], MD)
    def paste(txt, s, y, hgt, col):
        f = font(int(hgt*PX*1.35)); b = f.getbbox(txt); m = Image.new('L', (b[2]-b[0]+4, b[3]-b[1]+4), 0); ImageDraw.Draw(m).text((2-b[0], 2-b[1]), txt, font=f, fill=255); m = m.transpose(Image.FLIP_LEFT_RIGHT) if flip else m; Bi.paste(Image.new('RGB', m.size, col), (int(U(s)), int(V(y))), m)
    paste('KAAN', 6.55, 1.24, .32, (28, 31, 35)); paste('DOGFALL', 13.6, -.22, .17, (150, 156, 161)); paste('TF', 16.75, 1.30, .20, (60, 66, 72))
    fw, fh = 126, 84; fl = Image.new('RGB', (fw, fh), (200, 16, 30)); fd = ImageDraw.Draw(fl); fd.ellipse([22, 18, 70, 66], fill='white'); fd.ellipse([35, 23, 73, 61], fill=(200, 16, 30)); from math import cos, sin, pi
    fd.polygon([(76+(12 if i % 2 == 0 else 4.7)*cos(pi+i*pi/5), 42+(12 if i % 2 == 0 else 4.7)*sin(pi+i*pi/5)) for i in range(10)], fill='white'); fl = fl if True else fl; Bi.paste(fl, (int(U(17.35)), int(V(2.30))))
    roundel(d, int(U(6.35)), int(V(-.38)), 44, DK)
finish(Bi, hB, 'B'); print('skins ok')
