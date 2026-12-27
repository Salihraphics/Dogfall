"""Paints the F-15C atlases: tex/e_{base,normal}_{A,B}.png. A (4096x4096): top view + half bottom view; B (4096x2048): right side, left side."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from eshape import *
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PX = 195; rng = np.random.default_rng(7)
LT, DK, RAD = (134, 141, 146), (92, 101, 111), (84, 90, 97)
U = lambda s: (s+.2)*PX
def font(px): return ImageFont.truetype(next(f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf') if os.path.exists(f)), px)
def finish(im, h, tag):
    a = np.asarray(im, float)/255; H_, W_ = a.shape[:2]
    def noise(n): return np.asarray(Image.fromarray((rng.random((max(H_//n, 2), max(W_//n, 2)))*255).astype('u1')).resize((W_, H_), Image.BICUBIC), float)/255-.5
    a = a*(1+.07*noise(240)+.05*noise(60)+.03*noise(9))[..., None]; st = np.asarray(Image.fromarray((rng.random((H_//5, 24))*255).astype('u1')).resize((W_, H_), Image.BICUBIC), float)/255-.5; a *= (1+.05*st)[..., None]
    hh = np.asarray(h.filter(ImageFilter.GaussianBlur(1.0)), float)/255; soft = np.asarray(h.filter(ImageFilter.GaussianBlur(5)), float)/255; a *= (1-.42*hh-.22*soft)[..., None]
    Image.fromarray((np.clip(a, 0, 1)*255).astype('u1')).save(f'{H}/tex/e_base_{tag}.png'); gy, gx = np.gradient(-hh*2.2); n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('u1')).resize((W_//2, H_//2), Image.LANCZOS).save(f'{H}/tex/e_normal_{tag}.png')
def saw(s0, y0, y1, n, d=.16): return [(s0+(d if i % 2 else 0), y0+(y1-y0)*i/n) for i in range(n+1)]
def hexp(s0, s1, a, b, t=.12): return [(s0, (a+b)/2), (s0+t, a), (s1-t, a), (s1, (a+b)/2), (s1-t, b), (s0+t, b), (s0, (a+b)/2)]
def blob(d, c, rx, ry, seed, col, w=.42):   # soft-edged "Mod Eagle" patches
    r = np.random.default_rng(seed); a = np.linspace(0, 2*np.pi, 72)[:-1]; k = 1+sum(w/(n**.8)*np.cos(n*a+r.uniform(0, 6.28)) for n in (2, 3, 4, 5)); d.polygon([(c[0]+rx*q*np.cos(t), c[1]+ry*q*np.sin(t)) for q, t in zip(k, a)], fill=col)
def roundel(dr, cx, cy, r, base, ink): dr.ellipse([cx-r, cy-r, cx+r, cy+r], outline=ink, width=max(3, r//9)); q = int(r*.55); dr.ellipse([cx-q, cy-q, cx+q, cy+q], fill=ink); dr.ellipse([cx-q*.45, cy-q*.8, cx+q*1.12, cy+q*.8], fill=base); dr.ellipse([cx+q*.35, cy-q*.22, cx+q*.8, cy+q*.22], fill=ink)
INK, PALE = (52, 58, 65), (170, 176, 180)
A = Image.new('RGB', (4096, 4096), LT); d = ImageDraw.Draw(A); hA = Image.new('L', A.size, 0); e = ImageDraw.Draw(hA)
def quad(f, x0, x1, inset, yc, sg, col):   # patch following a wing or tail planform
    X = np.linspace(x0, x1, 14); r = np.random.default_rng(5); n = [.16*np.sin(1.1*i)+.10*np.sin(2.3*i+1)+.9*max(0, 1-i/2)*(f is wf) for i in range(14)]
    d.polygon([(U(f(x)[0]+inset+q), yc+sg*x*PX) for x, q in zip(X, n)]+[(U(f(x)[1]-inset-q), yc+sg*x*PX) for x, q in zip(X[::-1], n)], fill=col)
wf = lambda x: (wle(x), wte(x)); sf = lambda x: (stab(x, x > XN)['le'][2], stab(x, x > XN)['le'][2]+stab(x, x > XN)['c'])
for yc, sgs in ((1360, (1, -1)), (2740, (1,))):
    for sg in sgs:
        quad(wf, 1.9, 5.6, .42, yc, sg, DK); quad(sf, 2.35, 3.95, .30, yc, sg, DK)
        for c, rx, ry, sd in (((8.3, 1.2), 1.1, .30, 3), ((11.4, 1.15), 1.5, .42, 4), ((14.6, .85), 1.0, .40, 9), ((16.6, .8), .7, .32, 12)): blob(d, (U(c[0]), yc+sg*c[1]*PX), rx*PX, ry*PX, sd+(sg > 0), DK)
    blob(d, (U(4.2), yc), 1.9*PX, .75*PX, 21, DK, .10)
d.rectangle([0, 2700, U(5), 2740+190], fill=DK)
d.rectangle([0, 1000, U(2.57), 1700], fill=RAD); d.rectangle([0, 2700, U(2.57), 2950], fill=RAD)
def T(pts, w=2, both=True, v=255):
    for sg in ((1, -1) if both else (1,)): e.line([(U(s), 1360+sg*x*PX) for s, x in pts], fill=v, width=w)
def Bm(pts, w=2, v=255): e.line([(U(s), 2740+x*PX) for s, x in pts], fill=v, width=w)
for L in (T, Bm):
    L([(2.57, 0), (2.57, .65)], 4)
    for u in (.80,): L([(wle(x)+u*wch(x), x) for x in np.linspace(2.02, 5.74, 20)], 4)
    for u in (.05, .30, .55): L([(wle(x)+u*wch(x), x) for x in np.linspace(2.0, 5.74, 20)])
    for x in (3.0, 3.97, 4.9, 5.74): L([(wle(x), x), (wte(x), x)], 3 if x in (3.97, 5.74) else 2)
    L([(sf(x)[0]+.35*(sf(x)[1]-sf(x)[0]), x) for x in (2.1, 2.8)]); L([(sf(x)[0]+.40*(sf(x)[1]-sf(x)[0]), x) for x in (2.95, 3.95)]); L([(sf(3.95)[0], 3.95), (19.4, 3.95)])
    for s in (8.4, 9.7, 11.0, 12.3, 13.6, 14.9, 16.1): L([(s, 0 if L is Bm else .56), (s, 1.93)])
T([(6.6, .95), (6.6, 1.55)], 4); T([(5.8, .82), (17.2, .82)]); T([(7.0, 1.45), (13.8, 1.62), (16.8, 1.42)]); T([(16.9, .15), (16.9, 1.35)], 4); Bm([(9.0, 1.3), (14, 1.3)])
def box(L, s0, s1, x0, x1, w=2): L([(s0, x0), (s1, x0), (s1, x1), (s0, x1), (s0, x0)], w)
for a in ((7.2, 7.55, .95, 1.25), (8.6, 9.3, .95, 1.4), (9.9, 10.7, .95, 1.4), (11.3, 12.1, .7, 1.3), (12.6, 13.3, .3, 1.0), (13.9, 14.6, .3, 1.1), (15.2, 15.9, .45, 1.1)): box(T, *a)
for s, x in ((7.75, 1.18), (8.15, 1.18)): d.rectangle([U(s), 1360+(x-.13)*PX, U(s+.17), 1360+(x+.13)*PX], fill=(40, 44, 49)); d.rectangle([U(s), 1360-(x+.13)*PX, U(s+.17), 1360-(x-.13)*PX], fill=(40, 44, 49))
box(Bm, 6.0, 7.97, -.05, .39, 3); box(Bm, 9.53, 12.64, .035, 1.24, 3); Bm([(11.55, 0), (11.55, 1.24)], 3); box(Bm, 13.4, 16.4, .12, 1.25, 3)
d.rectangle([U(17.0), 1360-1.42*PX, U(18), 1360+1.42*PX], fill=(74, 72, 70)); d.rectangle([U(17.0), 2700, U(18), 2740+1.42*PX], fill=(74, 72, 70))   # bare metal around the engines
roundel(d, int(U(13.55)), int(1360-4.75*PX), 74, DK, PALE); roundel(d, int(U(13.55)), int(1360+4.75*PX), 74, DK, PALE); roundel(d, int(U(13.55)), int(2740+4.75*PX), 74, DK, PALE)
A = A.filter(ImageFilter.GaussianBlur(4)); finish(A, hA, 'A')
# ------------------------------------------------ atlas B
Bi = Image.new('RGB', (4096, 2048), LT); hB = Image.new('L', Bi.size, 0); d = ImageDraw.Draw(Bi); e = ImageDraw.Draw(hB)
for y0, flip in ((640, 1), (1570, 0)):
    V = lambda y: y0-y*PX; P = lambda pts, w=2: e.line([(U(s), V(y)) for s, y in pts], fill=255, width=w); poly = lambda pts, c: d.polygon([(U(s), V(y)) for s, y in pts], fill=c); bx = lambda s0, s1, a, b, w=2: P([(s0, a), (s1, a), (s1, b), (s0, b), (s0, a)], w)
    for c, rx, ry, sd in (((3.9, -.2), 1.9, .75, 31), ((9.6, -.75), 1.5, .30, 32), ((13.0, -.55), 1.2, .36, 33), ((7.6, .75), .8, .16, 34), ((16.0, -.4), .9, .25, 35)): blob(d, (U(c[0]), V(c[1])), rx*PX, ry*PX, sd, DK, .36)
    blob(d, (U(17.55), V(1.45)), .62*PX, 1.0*PX, 36, DK, .26); R_ = (0, 0, 4096, 950) if flip else (0, 950, 4096, 2048); Bi.paste(Bi.crop(R_).filter(ImageFilter.GaussianBlur(4)), R_); d = ImageDraw.Draw(Bi); poly([(-.2, .7), (2.57, .7), (2.57, -1.3), (-.2, -1.3)], RAD)
    P([(2.57, .5), (2.57, -1.1)], 4)
    for s in (3.1, 4.7, 8.6, 10.0, 11.4, 12.8, 14.2, 15.6): P([(s, low(0, s) if s < 5 else -1.07), (s, .42 if s < 6 else .22)])
    P([(3.1, -.45), (6.2, -.45)]); P([(7.6, -.35), (16.4, -.35)]); bx(3.35, 4.1, -.38, -.12); bx(4.9, 5.6, -.40, -.05); bx(8.8, 9.8, -.9, -.5); bx(10.4, 11.2, -.9, -.5); bx(13.0, 13.9, -.85, -.5)
    d.rectangle([U(3.3), V(.02), U(3.95), V(-.07)], fill=(128, 136, 118))   # formation light strip
    for f in (.02, .20, .50, .80, .93): q = fin(f); P([(q['le'][2], q['le'][1]), (q['le'][2]+q['c'], q['le'][1])], 3)
    P([(fin(f)['le'][2]+.70*fin(f)['c'], fin(f)['le'][1]) for f in (.20, .80)], 4); P([(fin(f)['le'][2]+.10*fin(f)['c'], fin(f)['le'][1]) for f in (0, 1)])
    q, q1 = fin(.90), fin(1.06); poly([(q['le'][2], q['le'][1]), (q['le'][2]+q['c'], q['le'][1]), (q1['le'][2]+q1['c'], q1['le'][1]), (q1['le'][2], q1['le'][1])], (168, 32, 38))
    def paste(txt, s, y, hgt, col):
        f = font(int(hgt*PX*1.35)); b = f.getbbox(txt); m = Image.new('L', (b[2]-b[0]+4, b[3]-b[1]+4), 0); ImageDraw.Draw(m).text((2-b[0], 2-b[1]), txt, font=f, fill=255); m = m.transpose(Image.FLIP_LEFT_RIGHT) if flip else m; Bi.paste(Image.new('RGB', m.size, col), (int(U(s)), int(V(y))), m)
    paste('DF', 17.1, 1.85, .42, INK); paste('015', 17.05, 1.12, .24, INK); paste('DOGFALL', 11.7, -.12, .15, INK); paste('F-15C', 3.55, -.52, .13, INK)
    fw, fh = 84, 56; fl = Image.new('RGB', (fw, fh), (200, 16, 30)); fd = ImageDraw.Draw(fl); fd.ellipse([14, 11, 46, 43], fill='white'); fd.ellipse([23, 15, 48, 39], fill=(200, 16, 30)); from math import cos, sin, pi
    fd.polygon([(51+(8 if i % 2 == 0 else 3.2)*cos(pi+i*pi/5), 27+(8 if i % 2 == 0 else 3.2)*sin(pi+i*pi/5)) for i in range(10)], fill='white'); Bi.paste(fl.transpose(Image.FLIP_LEFT_RIGHT) if flip else fl, (int(U(17.85)), int(V(2.52))))
    roundel(d, int(U(8.75)), int(V(-.12)), 40, LT, INK)
finish(Bi, hB, 'B'); print('skins ok')
