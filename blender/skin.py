"""Paints the 4096 px PBR atlases (base colour, roughness/metal, normal). A = top + bottom planform, B = right + left side."""
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from shape import *
N = 4096; K = 250; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex'); os.makedirs(OUT, exist_ok=True)
X = lambda s: (s+.6)*K
TOP = lambda x: 1225+x*K
BOT = lambda x: 2466+abs(x)*K
RGT = lambda y: 830-y*K
LFT = lambda y: 2120-y*K
F = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z)
rng = np.random.default_rng(3)
def fbm(oct=6, s0=220, ax=1.):
    o = np.zeros((N//2, N//2), np.float32); amp = 1
    for i in range(oct): s = s0/2**i/2; f = gaussian_filter(rng.standard_normal((N//2, N//2)).astype(np.float32), (s, s*ax), mode='wrap'); o += amp*f/f.std(); amp *= .62
    o /= o.std(); return np.asarray(Image.fromarray(o).resize((N, N), Image.BICUBIC))
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
LITE, DARK, BELLY, RAD = '#878f95', '#5b6369', '#98a0a5', '#6d757b'
class Sheet:
    def __init__(s, base): s.c = Image.new('RGB', (N, N), base); s.d = ImageDraw.Draw(s.c); s.h = Image.new('L', (N, N), 128); s.hd = ImageDraw.Draw(s.h); s.g = Image.new('L', (N, N), 0); s.gd = ImageDraw.Draw(s.g); s.r = Image.new('L', (N, N), 0); s.rd = ImageDraw.Draw(s.r); s.m = Image.new('L', (N, N), 0); s.md = ImageDraw.Draw(s.m)
    def line(s, p, w=2, dep=70, riv=True, a=150):
        s.hd.line(p, fill=128-dep, width=w); s.gd.line(p, fill=a, width=w)
        if riv:
            (x0, y0), (x1, y1) = p[0], p[-1]; L = np.hypot(x1-x0, y1-y0); n = int(L/11)
            if n < 2: return
            ux, uy = (x1-x0)/L, (y1-y0)/L
            for k in range(1, n):
                for sd in (-6, 6): s.screw(x0+ux*k*11-uy*sd, y0+uy*k*11+ux*sd)
    def screw(s, x, y, r=1.4): s.hd.ellipse((x-r, y-r, x+r, y+r), fill=100); s.gd.ellipse((x-r, y-r, x+r, y+r), fill=52)
    def hatch(s, x, y, w, h, rad=7, big=False):
        s.hd.rounded_rectangle((x, y, x+w, y+h), rad, outline=64, width=2); s.gd.rounded_rectangle((x, y, x+w, y+h), rad, outline=135, width=2); q = 6; st = 14
        for i in range(int((w-2*q)//st)+1):
            for yy in (y+q, y+h-q): s.screw(x+q+i*st, yy)
        for i in range(1, int((h-2*q)//st)+1):
            for xx in (x+q, x+w-q): s.screw(xx, y+q+i*st)
        if big: s.hd.rounded_rectangle((x+w/2-9, y+h/2-4, x+w/2+9, y+h/2+4), 3, fill=90)
    def louver(s, x, y, w, h, n):
        for i in range(n): yy = y+h*i/n; s.hd.rectangle((x, yy, x+w, yy+h/n*.5), fill=60); s.gd.rectangle((x, yy, x+w, yy+h/n*.42), fill=190)
    def text(s, x, y, t, z, col, flip=False, rot=0):
        f = F(z); b = f.getbbox(t); im = Image.new('L', (b[2]+4, b[3]+4)); ImageDraw.Draw(im).text((2, 2), t, font=f, fill=255)
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if rot: im = im.rotate(rot, expand=True)
        s.c.paste(Image.new('RGB', im.size, col), (int(x), int(y)), im)
def smooth_poly(sh, pts, col, bl=10):
    m = Image.new('L', (N, N), 0); ImageDraw.Draw(m).polygon(pts, fill=255); m = m.filter(ImageFilter.GaussianBlur(bl)); sh.c.paste(Image.new('RGB', (N, N), rgb(col)), (0, 0), m); sh.d = ImageDraw.Draw(sh.c)
def roundel(sh, x, y, r):
    im = Image.new('RGBA', (r*8, r*8)); d = ImageDraw.Draw(im); R = r*4
    for f, c in ((1, '#b3202c'), (.68, '#e6e4df'), (.37, '#b3202c')): d.ellipse((R-R*f, R-R*f, R+R*f-1, R+R*f-1), fill=c)
    im = im.resize((r*2, r*2), Image.LANCZOS); sh.c.paste(im, (int(x-r), int(y-r)), im)
def flag(sh, x, y, w, flip):
    h = int(w*2/3); q = 4; im = Image.new('RGB', (w*q, h*q), '#b81f2d'); d = ImageDraw.Draw(im); G = h*q  # Turkish flag law proportions, hoist on the leading side
    cx = .5*G; d.ellipse((cx-.25*G, .25*G, cx+.25*G, .75*G), fill='#ecebe6'); cx2 = cx+.0625*G; d.ellipse((cx2-.2*G, .3*G, cx2+.2*G, .7*G), fill='#b81f2d'); sx = cx2-.2*G+.3333*G+.125*G; 
    d.polygon([(sx+(.125 if i % 2 == 0 else .0478)*G*cos(pi+i*pi/5), .5*G+(.125 if i % 2 == 0 else .0478)*G*sin(pi+i*pi/5)) for i in range(10)], fill='#ecebe6')
    im = im.resize((w, h), Image.LANCZOS); im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im; sh.c.paste(im, (int(x), int(y)))
STA = [1.75, 2.5, 5.35, 6.35, 7.35, 8.35, 9.35, 10.35, 11.35, 12.35, 13.1]   # frames that are real grooves in the hero mesh
def finish(sh, tag, soot, heat, streak_dir=1):
    c = np.asarray(sh.c).astype(np.float32)/255; g = np.asarray(sh.g).astype(np.float32)/255; h = np.asarray(sh.h).astype(np.float32)-128
    n1, n2, n3 = fbm(5, 300), fbm(5, 60, 3.), fbm(4, 8)
    st = np.clip(gaussian_filter1d(np.roll((g > .3).astype(np.float32)*(rng.random((N, 1)) > .55), 22, 1), 34, axis=1), 0, 1); st = gaussian_filter(st, (1.2, 4))
    dirt = np.clip(gaussian_filter(g, 7)*1.5+st*1.1, 0, 1)*np.clip(.55+.3*n1, .1, 1)
    c = c*(1+.030*n1+.022*n2+.012*n3)[..., None]; c = c*(1-.30*dirt[..., None])
    fade = np.clip((n1+n2*.6-1.0)*.10, 0, .10)[..., None]; c = c*(1-fade)+fade*np.array([.66, .68, .68])       # sun-bleached primer patches
    c = c*(1-soot[..., None]*np.array([.62, .66, .70])); c = c*(1-heat[..., None])+heat[..., None]*np.array([.33, .29, .27])*(1+.15*n2[..., None])
    c = c*(1-.80*g[..., None]**1.1)
    scr = np.asarray(sh.r).astype(np.float32)/255
    rough = np.clip(.60+.045*n1+.05*n2+.02*n3+.12*dirt+.12*soot-.10*heat+.18*scr, .32, .95); metal = np.clip(.22+.05*n2+.5*heat-.1*soot+.6*np.asarray(sh.m)/255., 0, 1)
    H = gaussian_filter(h, .6)/70*1.0+n3*.010+n2*.02; dx = np.gradient(H, axis=1); dy = np.gradient(H, axis=0); nn = np.stack([-dx*1.6, dy*1.6, np.ones_like(H)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    S = lambda a, n: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(f'{OUT}/{n}_{tag}.png')
    S(c, 'base'); S(np.stack([np.ones_like(rough), rough, metal], -1), 'orm'); S(nn*.5+.5, 'normal')
def planform():
    sh = Sheet(rgb(LITE)); sh.d.rectangle((0, 2458, N, N), fill=rgb(BELLY)); T = TOP
    P = [(X(3.0), T(0)), (X(4.2), T(.42)), (X(5.6), T(1.05)), (X(6.9), T(1.05)), (X(8.7), T(2.35)), (X(9.6), T(4.0)), (X(9.85), T(5)), (X(11.2), T(5)), (X(11.25), T(1.35)), (X(13.2), T(.95)), (X(15), T(.8)), (X(15), T(0))]
    smooth_poly(sh, P+[(x, 2450-y) for x, y in reversed(P)], DARK, 12); sh.d.rectangle((0, 0, X(1.75), 2450), fill=rgb(RAD)); sh.d.rectangle((0, 2458, X(1.75), N), fill=rgb(RAD))
    for view in ('T+', 'T-', 'B'):
        Y = (lambda x: TOP(x)) if view == 'T+' else (lambda x: TOP(-x)) if view == 'T-' else BOT; L = lambda s0, x0, s1, x1, **k: sh.line([(X(s0), Y(x0)), (X(s1), Y(x1))], **k)
        if view != 'T-':
            for s in STA: sh.gd.line([(X(s), Y(-1.2 if view == 'T+' else 0)), (X(s), Y(1.2))], fill=120, width=2)
        for s in STA:
            for x in np.arange(.06, .92, .045): sh.screw(X(s)-7, Y(x)); sh.screw(X(s)+7, Y(x))
        for x in (1.95, 2.75, 4.1): L(wle(x)+U_LEF*wch(x), x, wle(x)+(U_FL if x < X_F1 else 1)*wch(x), x)
        for k in (.30, .48, .64): L(wle(1.4)+k*wch(1.4), 1.4, wle(4.55)+k*wch(4.55), 4.55, dep=45, a=110)
        for x, k, w, h in ((1.55, .34, 60, 40), (1.6, .54, 80, 34), (2.15, .36, 52, 46), (2.3, .52, 70, 36), (3.0, .35, 46, 40), (3.1, .52, 44, 44), (3.75, .36, 40, 36), (3.85, .66, 34, 40), (4.25, .5, 34, 30)): y = Y(x); sh.hatch(X(wle(x)+k*wch(x)), y if view != 'T-' else y-h, w, h)
        for s, x, w, h in ((5.6, .12, 60, 44), (6.6, .16, 90, 50), (7.55, .12, 70, 40), (8.6, .18, 100, 54), (9.6, .14, 70, 60), (10.55, .2, 80, 44), (11.55, .3, 90, 50), (12.5, .28, 60, 46), (6.6, .85, 70, 36), (7.7, .86, 90, 34), (9.6, .87, 80, 34)):
            if view != 'B' and x < .6: continue
            y = Y(x); sh.hatch(X(s), y if view != 'T-' else y-h, w, h, big=w > 85)
        sh.louver(X(9.22), Y(.10) if view != 'T-' else Y(.10)-40, 30, 40, 5)
        for x in (1.6, 2.2, 2.75): L(12.05+(x-1.02)*SW+.12, x, 14.55, x, dep=35, a=90, riv=False)
        L(12.55, 1.15, 13.95, 2.9, dep=40, a=100); L(13.6, 1.15, 14.3, 2.9, dep=40, a=100)
        # walkway boundary, no-step
        if view != 'B':
            for a, b in (((6.95, 1.18), (10.4, 1.18)), ((10.4, 1.18), (10.4, .9))): sh.d.line([(X(a[0]), Y(a[1])), (X(b[0]), Y(b[1]))], fill=(48, 53, 58), width=3)
    for s in (1, -1): sh.text(X(10.5), TOP(s*2.1)-10, 'NO STEP', 13, (40, 44, 48), True); sh.text(X(13.4), TOP(s*2.0)-10, 'NO STEP', 13, (40, 44, 48), True)
    r = 105; [roundel(sh, X(9.55), TOP(s*2.95), r) for s in (1, -1)]; roundel(sh, X(9.55), BOT(2.95), r)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); s = xx/K-.6; x = np.where(yy < 2454, np.abs(yy-1225)/K, (yy-2466)/K); bump = lambda v, a, b: np.clip((v-a)/(b-a), 0, 1)
    gun = .75*np.exp(-((x-.74-.05*(s-5.6))/.055)**2)*np.exp(-np.clip(s-5.62, 0, 9)/.6)*bump(s, 5.6, 5.85)*(yy < 1225); soot = .42*bump(s, 12.3, 13.7)*np.clip((1.02-x)/.25, 0, 1)+gun+.25*np.exp(-((x-.35)/.25)**2)*bump(s, 9, 13)*(yy > 2454); heat = .42*bump(s, 13.2, 13.75)*np.clip((.95-x)/.25, 0, 1); finish(sh, 'A', soot, heat)
def side():
    sh = Sheet(rgb(LITE))
    for Y, fl in ((RGT, True), (LFT, False)):
        P = [(X(2.9), Y(.40)), (X(5), Y(.20)), (X(7), Y(.17)), (X(9.5), Y(.20)), (X(12), Y(.26)), (X(15), Y(.30)), (X(15), Y(1.18)), (X(10.4), Y(1.05)), (X(7), Y(1.5)), (X(2.9), Y(1.2))]; smooth_poly(sh, P, DARK, 10)
        smooth_poly(sh, [(X(1.7), Y(-.30)), (X(4.4), Y(-.24)), (X(5.35), Y(-.09)), (X(15), Y(-.06)), (X(15), Y(-1.8)), (X(1.7), Y(-1.8))], BELLY, 8)
        sh.d.rectangle((0, Y(3.3), X(1.75), Y(-1.8)), fill=rgb(RAD)); L = lambda s0, y0, s1, y1, **k: sh.line([(X(s0), Y(y0)), (X(s1), Y(y1))], **k)
        for s in STA:
            sh.gd.line([(X(s), Y(.9)), (X(s), Y(-1.2))], fill=120, width=2)
            for y in np.arange(-1.05, .8, .045): sh.screw(X(s)-7, Y(y)); sh.screw(X(s)+7, Y(y))
        L(4.6, -.80, 11.2, -.74, dep=45, a=110); L(2.5, .22, 5.3, .22, dep=45, a=110); L(2.5, -.24, 5.35, -.24, dep=45, a=110)
        for s, y, w, h in ((1.95, .10, 80, 50), (3.52, -.02, 60, 40), (4.0, .0, 60, 60), (3.3, .19, 50, 20), (4.55, -.02, 44, 36), (5.7, -.84, 70, 34), (6.7, -.84, 90, 34), (9.6, -.55, 70, 44), (10.6, -.5, 80, 44), (11.6, -.45, 60, 40), (12.6, -.35, 60, 44)): sh.hatch(X(s), Y(y), w, h, big=w >= 90)
        sh.louver(X(8.15), Y(-.88), 44, 30, 5); sh.louver(X(6.2), Y(.41), 26, 36, 5)
        # fin
        for y in (1.12, 1.55, 2.05, 2.5, 2.93): L(10.15+(y-.74)*1.038+.1, y, 13.45, y, dep=45, a=110)
        sl = 2.47/2.38; [L(10.15+.42*0+k*2.4+(1.12-.74)*sl, 1.12, 10.15+k*1.0+(3.05-.74)*sl, 3.05, dep=45, a=110) for k in (.28, .62)]
        for s, y, w, h in ((11.55, 1.45, 60, 40), (12.1, 1.9, 50, 40), (12.75, 1.45, 44, 44), (12.7, 2.36, 40, 32), (12.2, .96, 90, 34), (13.2, .96, 70, 34)): sh.hatch(X(s), Y(y), w, h)
        sh.d.rectangle((X(11.5), Y(3.3), X(14.6), Y(2.945)), fill=(52, 57, 62))   # fin cap
        [q.paste(v, (int(X(12.60)), int(Y(2.89)), int(X(12.60))+134, int(Y(2.89))+93)) for q, v in ((sh.g, 0), (sh.h, 128))]; flag(sh, X(12.62), Y(2.87), 124, fl); sh.text(X(11.86), Y(1.43), 'DF-001', 44, (38, 42, 46), fl); sh.text(X(12.02), Y(1.22), 'HvKK', 24, (38, 42, 46), fl)
        sh.text(X(2.62), Y(.085), 'DOGFALL', 40, (44, 49, 54), fl); roundel(sh, X(6.9), Y(-.74), 0+44) if False else None
        # stencils
        q = X(3.7); sh.d.polygon([(X(4.62), Y(-.90)), (X(4.80), Y(-.80)), (X(4.80), Y(-1.0))], outline=(170, 40, 40), width=3); sh.text(X(4.82), Y(-.81), 'DANGER', 12, (165, 40, 40), fl); sh.text(X(4.82), Y(-.87), 'INTAKE', 12, (165, 40, 40), fl)
        sh.text(q, Y(.30), 'RESCUE', 14, (205, 170, 40), fl); a = X(3.7)-8 if not fl else q+66; dd = -26 if not fl else 26; sh.d.polygon([(a, Y(.30)), (a, Y(.30)+16), (a+dd, Y(.30)+8)], fill=(205, 170, 40)); sh.text(X(13.25), Y(-.1), 'HOT', 13, (165, 40, 40), fl)
        for s, y in ((2.2, -.1), (7.2, .42), (8.4, .42), (10.2, .4), (6.4, -.95), (8.0, .35)): sh.text(X(s), Y(y), 'NO PUSH', 10, (60, 65, 70), fl)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); s = xx/K-.6; y = np.where(yy < 1290, (830-yy)/K, (2120-yy)/K); bump = lambda v, a, b: np.clip((v-a)/(b-a), 0, 1)
    edge = np.clip((.80-np.abs(y))/.15, 0, 1); soot = .42*bump(s, 12.3, 13.7)*edge; heat = .42*bump(s, 13.2, 13.75)*edge; finish(sh, 'B', soot, heat)
def screens():
    C = Image.new('RGB', (1024, 1024), (4, 7, 6)); d = ImageDraw.Draw(C); G = (90, 235, 130); f = F(20); f2 = F(15)
    d.ellipse((60, 60, 452, 452), outline=G, width=3); d.ellipse((158, 158, 354, 354), outline=(60, 150, 90), width=2)  # HSD (0..512)
    for a in range(0, 360, 30): d.line((256+180*sin(radians(a)), 256-180*cos(radians(a)), 256+196*sin(radians(a)), 256-196*cos(radians(a))), fill=G, width=3); 
    d.polygon([(256, 238), (246, 272), (256, 264), (266, 272)], fill=(230, 230, 230)); d.line((256, 238, 330, 120, 410, 170), fill=(230, 230, 230), width=3); d.text((20, 20), 'HSD', font=f, fill=G); d.text((420, 20), 'DCPL', font=f2, fill=G); d.text((20, 470), 'FCR  SMS  HSD', font=f, fill=G)
    for x in range(560, 1000, 110): d.line((x, 60, x, 450), fill=(40, 110, 66), width=1)                                  # FCR
    for y in range(80, 450, 90): d.line((550, y, 985, y), fill=(40, 110, 66), width=1)
    d.line((690, 60, 690, 450), fill=G, width=2); d.line((850, 60, 850, 450), fill=G, width=2); [d.rectangle((x, y, x+14, y+14), fill=(240, 240, 160)) for x, y in ((740, 150), (806, 214), (640, 300))]; d.text((530, 20), 'CRM  RWS  NORM', font=f, fill=G); d.text((530, 470), 'FCR  TGP  WPN', font=f, fill=G)
    def dial(cx, cy, r, ang, n=10):
        d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(9, 10, 11), outline=(120, 124, 126), width=4)
        for i in range(n*2): a = 2*pi*i/(n*2); q = .80 if i % 2 == 0 else .88; d.line((cx+r*q*sin(a), cy-r*q*cos(a), cx+r*.95*sin(a), cy-r*.95*cos(a)), fill=(225, 225, 220), width=3)
        d.line((cx, cy, cx+r*.72*sin(ang), cy-r*.72*cos(ang)), fill=(240, 240, 235), width=5)
    for i, a in enumerate((.8, 2.2, 4.1, 5.2)): dial(128+256*i, 640, 108, a)
    d.ellipse((20, 788, 236, 1004), fill=(70, 120, 170), outline=(130, 130, 130), width=4); d.chord((22, 790, 234, 1002), 0, 180, fill=(96, 66, 40)); d.line((30, 896, 226, 896), fill=(255, 255, 255), width=4); d.line((78, 896, 116, 896, 128, 908, 140, 896, 178, 896), fill=(250, 200, 40), width=6)
    d.rectangle((270, 790, 740, 1000), fill=(6, 14, 8)); [d.text((286, 800+i*38), t, font=F(26), fill=G) for i, t in enumerate(('UHF  305.00  STPT 1', 'VHF  1       18:42', 'M  34   C  6400', 'TACAN    T  72X', 'ALT 25000  MAN'))]
    d.rectangle((760, 790, 1004, 1000), fill=(20, 21, 22)); [d.rectangle((772+(i % 4)*58, 802+(i//4)*48, 816+(i % 4)*58, 836+(i//4)*48), fill=c) for i, c in enumerate(['#3a2a10', '#10301a', '#401414', '#2b2b2b']*4)]
    C.save(f'{OUT}/screens.png')
if __name__ == '__main__': {'A': planform, 'B': side, 'S': screens}[sys.argv[1]]()
