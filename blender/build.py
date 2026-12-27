"""Builds the DOGFALL F-16 in Blender (python3 build.py). Writes f16.blend; moving parts are separate, pivoted, animated objects."""
import sys, time
from lib import *
T0 = time.time(); LOD = int(os.environ.get('LOD', '0')); log = lambda *a: print(f'[{time.time()-T0:5.1f}s]', *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene
def coll(n): c = bpy.data.collections.new(n); SC.collection.children.link(c); return c
AIR, CTRL, COCK, ENG, GEAR, STORE, FX = [coll(n) for n in ('Airframe', 'Control_Surfaces', 'Cockpit', 'Engine', 'Landing_Gear', 'Stores', 'FX')]
# ---------------------------------------------------------------- materials
IMG = {}
def img(n, data=False):
    if n not in IMG: IMG[n] = bpy.data.images.load(f'{HERE}/tex/{n}.png'); IMG[n].colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    return IMG[n]
def M(name, col=(.5, .5, .5), rough=.5, metal=0., **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; m.diffuse_color = (*col, 1)
    for q, v in k.items(): b.inputs[q.replace('_', ' ')].default_value = v
    return m
def wear(m, scale=30, amt=.12, bump=.0):  # procedural roughness/colour breakup
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 5; r = nt.nodes.new('ShaderNodeMapRange'); v = b.inputs['Roughness'].default_value; r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = max(v-amt, .05); r.inputs[4].default_value = min(v+amt, 1); nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    if bump: bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .004; nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
def skin(tag):
    m = M(f'Skin_{tag}'); nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = {}
    for n, d in (('base', 0), ('orm', 1), ('normal', 1)): x = nt.nodes.new('ShaderNodeTexImage'); x.image = img(f'{n}_{tag}', bool(d)); t[n] = x
    nt.links.new(t['base'].outputs[0], b.inputs['Base Color']); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t['orm'].outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic']); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .75; nt.links.new(t['normal'].outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal']); return m
SA, SB = skin('A'), skin('B'); GR = M('Panel_Gap', (.028, .031, .034), .85); BAY = wear(M('Bay_White', (.62, .64, .62), .5), 14, .15); BLK = wear(M('Black_Matte', (.016, .017, .019), .8), 160, .06); DGR = wear(M('Cockpit_Grey', (.085, .095, .10), .62), 40); INT = wear(M('Intake_White', (.55, .56, .56), .42), 8)
TI = wear(M('Titanium_Petal', (.17, .155, .145), .42, .95), 22, .16); HOT = wear(M('Heat_Metal', (.12, .085, .07), .5, .9), 18, .18); CER = wear(M('Ceramic_Liner', (.44, .41, .36), .8, .05), 25, .1); STEEL = wear(M('Steel', (.45, .46, .47), .3, 1.), 30, .1); CHR = M('Chrome', (.82, .83, .84), .08, 1.)
WHT = wear(M('Gear_White', (.66, .68, .68), .36, .1), 20, .12); RUB = wear(M('Tyre_Rubber', (.022, .022, .023), .82), 60, .1, .25); FRM = M('Canopy_Frame', (.075, .082, .088), .55, .2); GLS = M('Canopy_Glass', (.70, .715, .72), .015, 0., Transmission_Weight=1., IOR=1.05, Specular_IOR_Level=1.); 
SUIT = wear(M('Flight_Suit', (.15, .165, .095), .9), 45, .08, .55); VEST = wear(M('Harness', (.05, .055, .04), .85), 60, .08, .4); HEL = M('Helmet', (.42, .44, .45), .32); VIS = M('Visor', (.012, .013, .016), .05, .3, Coat_Weight=1.); GLV = wear(M('Glove', (.16, .15, .11), .85), 70, .05, .3); BOOT = M('Boot', (.02, .018, .016), .55)
YEL = M('Handle_Yellow', (.70, .46, .02), .5); REDM = M('Red', (.5, .02, .02), .5); MSL = wear(M('Missile_White', (.60, .62, .62), .48), 15, .1); MSG = wear(M('Missile_Grey', (.33, .35, .36), .5), 15, .1); SEEK = M('Seeker', (.03, .03, .035), .08, .2); CUSH = wear(M('Cushion', (.045, .055, .035), .92), 50, .05, .5)
SCR = M('Screens', (.01, .01, .01), .2); _n = SCR.node_tree; _t = _n.nodes.new('ShaderNodeTexImage'); _t.image = img('screens'); _n.links.new(_t.outputs[0], _n.nodes['Principled BSDF'].inputs['Emission Color']); _n.links.new(_t.outputs[0], _n.nodes['Principled BSDF'].inputs['Base Color']); _n.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.0
def see_through(m, tint):   # let light rays through thin glass so the cockpit is lit
    nt = m.node_tree; p = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1); mx = nt.nodes.new('ShaderNodeMixShader'); lp = nt.nodes.new('ShaderNodeLightPath'); a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MAXIMUM'; nt.links.new(lp.outputs['Is Shadow Ray'], a.inputs[0]); nt.links.new(lp.outputs['Is Diffuse Ray'], a.inputs[1]); nt.links.new(a.outputs[0], mx.inputs[0]); nt.links.new(p.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
see_through(GLS, (.84, .85, .86))
HUDG = M('HUD_Glass', (.75, .95, .85), .0, 0., Transmission_Weight=1., IOR=1.02); LAMP = M('Lamp_Glass', (.8, .85, .9), .05, 0., Emission_Color=(1, 1, 1, 1), Emission_Strength=.3)
def lamp(n, c): return M(n, c, .1, 0., Emission_Color=(*c, 1), Emission_Strength=1.2, Coat_Weight=1.)
LR, LG, LW = lamp('Nav_Red', (.7, .02, .02)), lamp('Nav_Green', (.02, .6, .15)), lamp('Nav_White', (.8, .8, .8))
SK, SKB = [SA, GR], [SB, GR]
# ---------------------------------------------------------------- fuselage loft with real panel grooves
def fuselage(gro=True):
    n1, n2 = (110, 40) if LOD == 0 else (54, 20); st = [0, .02, .05, .09, .14, .2, .28, .38]+list(np.linspace(.5, 13.75, n1))
    hat = [(5.55, 6.15, .10, .20), (6.55, 7.1, .13, .25), (7.55, 8.15, .10, .20), (8.55, 9.15, .14, .26), (9.55, 10.15, .12, .24), (10.55, 11.15, .16, .27), (11.55, 12.15, .14, .26), (1.95, 2.36, .56, .68), (2.7, 3.3, .56, .68), (3.5, 4.0, .56, .67), (12.55, 13.0, .15, .27)] if gro else []
    long = [(.30, 5.5, 13.1), (.045, 6.0, 11.4), (.40, 2.5, 5.35), (.70, 2.5, 4.25)] if gro else []
    ss = [(s, 0, 1) for s in STA] if gro else []
    for a, b, c, d in hat: ss += [(a, c, d), (b, c, d)]
    uu = [(u, a, b) for u, a, b in long]
    for a, b, c, d in hat: uu += [(c, a, b), (d, a, b)]
    merge = lambda L: sorted({round(x[0], 4) for x in L}); gs, gu = merge(ss), merge(uu); S, SKs = grooved(st, gs, .0055); Uu, UK = grooved(sorted({round(i/n2, 4) for i in range(n2+1)}|{.19, .26, .30, .34, .62, .72, .80}), gu, .0021)
    P = np.array([[fus(s, u) for u in Uu] for s in S]); N = -loftnormal(P, False); C = P.copy(); c0 = np.array([0, 0.0, 0]); out = P-np.stack([np.zeros(len(S)), [FY(s) for s in S], S], -1)[:, None]; sgns = np.sign((N*out).sum(-1)); N *= np.where(sgns == 0, 1, sgns)[..., None]; dark = np.zeros(P.shape[:2], bool)
    for i, s in enumerate(S):
        for j, u in enumerate(Uu):
            hit = (SKs[i] >= 0 and any(abs(gs[SKs[i]]-q[0]) < 1e-3 and q[1]-.0015 <= u <= q[2]+.0015 for q in ss)) or (UK[j] >= 0 and any(abs(gu[UK[j]]-q[0]) < 1e-3 and q[1]-.004 <= s <= q[2]+.004 for q in uu))
            if hit: P[i, j] -= N[i, j]*(.004 if s > 1 else .003); dark[i, j] = True
    P[:, 0, 0] = 0; P[:, -1, 0] = 0; n = len(Uu)
    def side(s, u): lo, hi = (.30, .72) if s < 2.5 else (.26, .72); return lo < u < hi if s < 5.35 else (.19 < u < .34 or .62 < u < .80)
    rows = [[tuple(p) for p in r]+[(-p[0], p[1], p[2]) for p in r[-2:0:-1]] for r in P]; dk = np.concatenate([dark, dark[:, -2:0:-1]], 1); V, Fc = grid(rows, True, 'fan', 'fan'); k = dk.shape[1]; fm = []
    for i in range(len(rows)-1): 
        for j in range(k): jj = j if j < n-1 else k-1-j; fm.append(1 if (dk[i, j]+dk[i+1, j]+dk[i, (j+1) % k]+dk[i+1, (j+1) % k]) >= 2 else 2*int(side((S[i]+S[i+1])/2, (Uu[jj]+Uu[jj+1])/2)))
    return add('Fuselage', V, Fc, coll=AIR, fm=fm+[0]*(len(Fc)-len(fm)), mats=SK+[SB])
from skin import STA
BODY = fuselage(); log('fuselage', len(BODY.data.polygons))
# intake duct: outer skin, rounded lip and S-shaped tunnel in one closed surface
def intake():
    n = 72 if LOD == 0 else 36; ang = sorted({round(2*pi*j/n, 5) for j in range(n)}|{.80, 1.93, round(2*pi-.80, 5), round(2*pi-1.93, 5)}); n = len(ang); rows = []; fm = []
    out = [12.35, 12.1, 11.7, 11.2, 10.6, 10, 9.5, 9, 8.5, 8, 7.5, 7, 6.5, 6, 5.6, 5.3, 5.06, 5.054, 5.046, 5.04, 4.8, 4.62, 4.5, 4.42]
    for s in out: rows.append([duct(s, a, -.004 if s in (5.054, 5.046) else 0) for a in ang]); fm.append(1 if s in (5.054, 5.046, 5.06) else 0)
    for t in np.linspace(0, pi, 7)[1:-1]: rows.append([duct(LIP+.022*(1-sin(t)), a, -.017*(1-cos(t))) for a in ang]); fm.append(0)
    def tun(s, a):
        k = sm(s, 5.2, 6.7); w = (IW(4.4)-.034)*(1-k)+.44*k; t = (IT(4.4)-.034)*(1-k)+(-.02)*k; q = sm(s, 4.42, 5.42); b = (IB(4.4)+.034)*(1-q)-.785*q; q = sm(s, 6.5, 7.3); b = b*(1-q)-.66*q
        e = 2/(2.8-.8*k); ca, sa = cos(a), sin(a); return (w*sgn(sa)*abs(sa)**e, (t+b)/2+(t-b)/2*sgn(ca)*abs(ca)**e, s+rake(s, ca)*(1-sm(s, 4.5, 5.4)))
    for s in (4.42, 4.47): rows.append([tun(s, a) for a in ang]); fm.append(2)
    hole = [[tuple(np.array(p)*[1.0012, 1, 1]) for p in (tun(s, a) for a in ang)] for s in (4.4695, 4.55, 4.68, 4.85, 5.1, 5.4, 5.8, 6.2, 6.6, 7.0, 7.3)]
    V, Fc = grid(rows, True, 'fan', 'fan'); sd = lambda j: .80 < min(ang[j]+.001, 2*pi-ang[j]-.001) < 1.93; f2 = [3 if fm[i] == 0 and sd(j) else fm[i] for i in range(len(rows)-1) for j in range(n)]; f2 += [0]*n+[2]*n; return add('duct', V, Fc, fm=f2, mats=SK+[INT, SB]), add('tunnel', *grid(hole, True, 'fan', 'fan'), mats=[INT])
def union(o, *a, solver='MANIFOLD'):
    for c in a: boolean(o, c, 'UNION', solver)
    return o
nd = 1 if LOD == 0 else 0
def wing_fixed():
    f = lambda x: (x-1.02)/(WT-1.02); gx = [f(x) for x in (1.95, 2.75, 4.1)] if nd else []; lx = lambda q: wsec(1.02+(WT-1.02)*q); d = dict(a=wsec(1.02), b=wsec(WT))
    root = foil(wsec(.70), wsec(X_L0-.004), m=6, n=26, **{}); 
    a = foil(wsec(X_L0-.02), wsec(X_F1+.010), m=12, n=18, u0=U_LEF+.0035, u1=U_FL-.0035, gx=[(x-X_L0+.02)/(X_F1-X_L0+.030) for x in (1.95, 2.75)] if nd else [], gu=(.32, .52) if nd else [])
    b = foil(wsec(X_F1+.002), wsec(WT), m=6, n=18, u0=U_LEF+.0035, u1=1, gx=[(4.1-X_F1-.002)/(WT-X_F1-.002)] if nd else [], gu=(.32, .52) if nd else []); return [root, a, b]
def rail():
    pr = [(0, .012), (.10, .035), (.28, .052), (.5, .058), (2.1, .058), (2.45, .05), (2.6, .03), (2.66, .008)]; rows = []
    for z, r in pr:
        rows.append([(WT+.012+.62*r*sgn(cos(a))*abs(cos(a))**.6, WY+1.05*r*sgn(sin(a))*abs(sin(a))**.6, 8.62+z) for a in np.linspace(0, 2*pi, 25)[:-1]])
    return grid(rows, True, 'fan', 'fan')
def parts_right():
    P = [add(f'w{i}', V, Fc, fm=fm, mats=SK) for i, (V, Fc, fm) in enumerate(wing_fixed())]; P.append(add('rail', *rail(), mats=SK))
    V, Fc, fm = foil(dict(le=(.40, -.55, 10.30), c=1.62, t=.045), dict(le=(.74, -1.30, 11.02), c=.80, t=.035), m=5, n=14, up=(.91, .41, 0), gx=(.12,) if nd else ()); P.append(add('vent', V, Fc, fm=fm, mats=SKB)); return P
R = parts_right(); L = []
for o in R:
    q = bpy.data.objects.new(o.name+'L', o.data.copy()); SC.collection.objects.link(q); q.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); q.data.flip_normals(); L.append(q)
SL = 2.47/2.38; FIN = lambda y: dict(le=(0, y, 10.15+(y-.74)*SL), c=3.25+(y-.74)*(1.2-3.25)/2.38, t=.054-.016*(y-.74)/2.38)
def fin():
    up = (1, 0, 0); g = lambda a, b, ys: [(y-a)/(b-a) for y in ys] if nd else []; q = []
    f0 = FIN(.60); f0['add'] = .10; fm_ = FIN(.98); fm_['add'] = .012; q.append(foil(f0, fm_, m=6, n=24, up=up)); fa = FIN(.97); fa['add'] = .013; fb = FIN(1.115); fb['add'] = .0; q.append(foil(fa, fb, m=3, n=24, up=up))
    q.append(foil(FIN(1.10), FIN(2.935), m=10, n=20, u1=U_FL, up=up, gx=g(1.10, 2.935, (1.55, 2.05, 2.5)), gu=(.28, .58) if nd else ())); q.append(foil(FIN(2.925), FIN(3.14), m=3, n=20, up=up))
    q.append(foil(dict(le=(0, .66, 8.0), c=5.9, t=.024), dict(le=(0, 1.10, 10.42), c=3.12, t=.02), m=5, n=24, up=up)); P = [add(f'f{i}', V, Fc, fm=fm, mats=SKB) for i, (V, Fc, fm) in enumerate(q)]
    rows = [[(w*sin(a), y+h*cos(a), s) for a in np.linspace(0, 2*pi, 33)[:-1]] for s, w, h, y in ((11.0, .01, .01, .80), (11.3, .055, .065, .80), (11.8, .10, .13, .81), (12.7, .145, .185, .825), (13.6, .158, .20, .825), (14.0, .155, .19, .82), (14.006, .149, .184, .82), (14.016, .149, .184, .82), (14.022, .154, .189, .82), (14.24, .138, .168, .815), (14.31, .11, .135, .815), (14.33, .07, .085, .815))]; g = grid(rows, True, 'fan', 'fan'); P.append(add('chute', *g, fm=[1 if 4 <= (j if j < 16 else 31-j) else 0 for _ in range(len(rows)-1) for j in range(32)]+[1]*64, mats=[SA, SB])); return P
DUCT, TUN = intake(); union(BODY, DUCT); boolean(BODY, TUN); log('intake'); union(BODY, *R[:4], *L[:4]); union(BODY, R[4], L[4]); log('wings'); union(BODY, *fin()); log('union', len(BODY.data.polygons))
# ---------------------------------------------------------------- cut-outs
def strip_prism(outline, y0, y1): n = len(outline); return grid([[(x, y, s) for x, s in outline] for y in (y0, y1)], True, 'fan', 'fan')
cs = np.linspace(3.02, 5.02, 22); ol = [(CW(s)-.035, s) for s in cs]; ol = ol+[(-x, s) for x, s in reversed(ol)]
boolean(BODY, add('c', *strip_prism(ol, -.14, 1.6), mats=[DGR]), solver='MANIFOLD')
boolean(BODY, add('c', *lathe([(.555, 12.3), (.555, 14.2)], 64, cy=.02), mats=[BLK]), solver='MANIFOLD')
def warp(a0, a1, n):   # sample the super-ellipse evenly near the keel
    if a0 < pi < a1: return [pi+(a1-pi)*sgn(float(t))*abs(t)**1.5 for t in np.linspace(-1, 1, n)]
    return [a0+(a1-a0)*(1-(1-t)**1.7) for t in np.linspace(0, 1, n)]
def patch(s0, s1, a0, a1, off0, off1, ns=12, na=12, inset=0.):
    S = np.linspace(s0+inset, s1-inset, ns); A = warp(a0, a1, na); g = lambda o: [[duct(s, a, o)[:2]+(s,) for a in A] for s in S]; o, i = g(off0), g(off1); V = [p for r in o for p in r]+[p for r in i for p in r]; k = ns*na; F_ = []
    for a in range(ns-1):
        for b in range(na-1): q = a*na+b; F_ += [(q, q+1, q+na+1, q+na), (k+q, k+q+na, k+q+na+1, k+q+1)]
    E = [i for i in range(na)]+[a*na+na-1 for a in range(1, ns)]+[(ns-1)*na+b for b in range(na-2, -1, -1)]+[a*na for a in range(ns-2, 0, -1)]
    for a, b in zip(E, E[1:]+E[:1]): F_.append((a, b, b+k, a+k))
    return V, F_
def bay_cut(s0, s1, a0, a1, ytop, ns=14, na=15, xr=None):
    S = np.linspace(s0, s1, ns); A = warp(a0, a1, na); lo = [[(duct(s, a, 0)[0], duct(s, a, 0)[1]-.09, s) for a in A] for s in S]; V = [p for r in lo for p in r]+[(duct(s, a, 0)[0] if xr is None else min(max(duct(s, a, 0)[0], xr[0]), xr[1]), ytop, s) for s in S for a in A]; k = ns*na; F_ = patch(s0, s1, a0, a1, 0, -.1, ns, na)[1]; return V, F_
NB = (5.22, 6.62, pi-.42, pi+.42); MB = (7.62, 9.02, 1.93, pi-.006); MA = (9.026, 9.62, 1.93, pi-.006)
boolean(BODY, add('c', *bay_cut(*NB, -.86), mats=[BAY]), solver='MANIFOLD')
for sg in (1, -1):
    p = bay_cut(MB[0], MA[1], MB[2], MB[3], -.56, xr=(.012, .675)); boolean(BODY, add('c', *(p if sg > 0 else mir(p)), mats=[BAY]), solver='MANIFOLD')
    boolean(BODY, add('c', *box(sg*1.05, .02, 14.10, .70, .56, 1.2), mats=[BLK]), solver='MANIFOLD')
log('cuts', len(BODY.data.polygons))
# perfect symmetry: keep the right half, mirror it
def symmetrise(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); g = bm.verts[:]+bm.edges[:]+bm.faces[:]; bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-4); g = bm.verts[:]+bm.edges[:]+bm.faces[:]; bmesh.ops.mirror(bm, geom=g, axis='X', merge_dist=1.5e-4); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    ng = [f for f in bm.faces if len(f.verts) > 4]; bmesh.ops.triangulate(bm, faces=ng, quad_method='BEAUTY', ngon_method='BEAUTY'); bmesh.ops.join_triangles(bm, faces=[f for f in bm.faces if len(f.verts) == 3], angle_face_threshold=.02, angle_shape_threshold=.7, cmp_materials=True); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nm = sum(1 for e in bm.edges if not e.is_manifold); bm.to_mesh(o.data); bm.free(); return nm
nm = symmetrise(BODY); log('symmetrised, non-manifold edges:', nm, 'polys', len(BODY.data.polygons))
# port gun trough (M61A1, left side only, as on the real aircraft)
gx, gy = -fus(5.75, .40)[0], fus(5.75, .40)[1]; boolean(BODY, add('c', *tube([(gx-.03, gy, 5.30), (gx+.015, gy, 5.95), (gx+.10, gy, 6.2)], [.05, .042, .03], 16, flat=1.), mats=[BLK]), solver='MANIFOLD'); add('Gun_Barrels', *join(*[tube([(gx+.006+.016*cos(a), gy+.016*sin(a), 5.62), (gx+.03+.016*cos(a), gy+.016*sin(a), 6.05)], .006, 8) for a in np.arange(6)*pi/3]), mat=STEEL, coll=AIR)
def check(o):
    bm = bmesh.new(); bm.from_mesh(o.data); n = sum(not e.is_manifold for e in bm.edges); v = bm.calc_volume(signed=True); f = len(bm.faces); bm.free(); return f, round(v, 2), n
ck = check(BODY); log('airframe faces/volume/non-manifold', ck); assert ck[0] > 5000 and ck[1] > 15 and ck[2] == 0, 'airframe damaged'
BODY.name = 'Airframe'; BODY.data.name = 'Airframe'
# ---------------------------------------------------------------- control surfaces
def both(name, part, mats, hinge, col, **k):
    V, Fc = part[:2]; fm = part[2] if len(part) > 2 else None; o = []
    for sg, sf in ((1, '_R'), (-1, '_L')): p = (V, Fc) if sg > 0 else mir((V, Fc)); o.append(add(name+sf, *p, mats=mats, fm=fm, origin=(sg*hinge[0], hinge[1], hinge[2]), coll=col, **k))
    return o
lef = foil(wsec(X_L0+.004), wsec(WT-.03), m=12, n=10, u1=U_LEF, gx=(.34, .68) if nd else ()); LEF = both('LE_Flap', lef, SK, (X_L0, WY, wle(X_L0)+U_LEF*wch(X_L0)), CTRL)
fl = foil(wsec(X_F0+.004), wsec(X_F1-.006), m=10, n=10, u0=U_FL+.0015, u1=1, gx=(.5,) if nd else ()); FLP = both('Flaperon', fl, SK, (X_F0, WY, wle(X_F0)+U_FL*wch(X_F0)), CTRL)
an = tan(radians(-10)); st = foil(dict(le=(1.118, -.003, 12.12), c=2.45, t=.052), dict(le=(2.98, -.33, 12.05+1.96*SW), c=1.05, t=.034), m=9, n=22, gx=(.28, .62) if nd else (), gu=(.35,) if nd else ()); pin = cyl((1.10, 0, 13.42), .050, .10, 'x', 20); STB = both('Stabilator', join(st[:2], pin)+(st[2]+[0]*len(pin[1]),), SK, (1.11, 0, 13.42), CTRL)
rd = foil(FIN(1.125), FIN(2.918), m=8, n=8, u0=U_FL+.003, u1=1, up=(1, 0, 0), gx=[(y-1.125)/(2.918-1.125) for y in (1.55, 2.05, 2.5)] if nd else ()); f1 = FIN(1.122); RUD = add('Rudder', *rd[:2], fm=rd[2], mats=SKB, origin=(0, 1.122, f1['le'][2]+U_FL*f1['c']), coll=CTRL)
def sbrake(up):  # clamshell: continues the shelf loft to a thin trailing edge
    us = np.linspace(0, .5, 200) if up > 0 else np.linspace(.5, 1, 200); pr = np.array([fus(13.5, u)[:2] for u in us]); pr = pr[np.argsort(pr[:, 0])]; Yx = lambda x: float(np.interp(x, pr[:, 0], pr[:, 1])); rows = []
    for z, k in ((13.512, 1.), (13.7, .93), (13.9, .80), (14.1, .60), (14.3, .36), (14.42, .20)):
        w0, w1 = .708, 1.062-.05*sm(z, 13.9, 14.42); xs = np.linspace(w0, w1, 10); rows.append([(x, .02+up*max((up*(Yx(x)-.02))*k, .012), z) for x in xs]+[(x, .02+up*.004, z) for x in xs[::-1]])
    return grid(rows, True, 'strip', 'strip')
SBU, SBD = both('Speedbrake_Upper', sbrake(1), [SA], (.9, .06, 13.512), CTRL), both('Speedbrake_Lower', sbrake(-1), [SA], (.9, -.02, 13.512), CTRL)
log('control surfaces')
# ---------------------------------------------------------------- probes, lights, antennas
add('Pitot_Boom', *lathe([(.003, -.80), (.008, -.79), (.009, -.45), (.015, -.43), (.016, -.15), (.0255, .0), (.0255, .004)], 20, cy=-.10), mat=STEEL, coll=AIR)
sp = []
for a in np.arange(6)*pi/3+pi/6:  # radome lightning diverters, laid on the skin
    c = []
    for s in np.linspace(.35, 1.65, 14): e = FW(s)+.0015; c.append((e*sin(a), FY(s)+(FT(s) if cos(a) > 0 else FB(s))*cos(a)*(e/FW(s)), s))
    sp.append(tube(c, .0032, 6))
add('Radome_Strips', *join(*sp), mat=STEEL, coll=AIR)
pr = [];
for sg in (1, -1): x, y, s = fus(1.95, .52); pr.append(tube([(sg*(x-.01), y, s), (sg*(x+.05), y, s-.01), (sg*(x+.13), y, s-.06)], [.022, .014, .006], 12)); pr.append(cyl((sg*x, y, s), .034, .012, 'x', 24))
add('AoA_Probes', *join(*pr), mat=STEEL, coll=AIR)
blade = lambda s, y, h, c, d=1: foil(dict(le=(0, y, s), c=c, t=.08), dict(le=(0, y+d*h, s+.10), c=c*.62, t=.07), m=3, n=8, up=(1, 0, 0))[:2]
ant = [blade(6.12, FY(6.2)+FT(6.2)-.012, .17, .24), blade(7.15, IB(7.2)+.012, .16, .24, -1)]; ant += [blade(2.02, -.40-.05, .09, .16, -1)]
for k in range(4): ant.append(cyl((-.045+.03*k, fus(3.0-.0, .06)[1]-.004+0, 2.42+0*k), .001, .001, 'y', 6)) if False else None
ant += [foil(dict(le=(-.075+.05*k, top_at(2.30, .05)-.01, 2.24), c=.075, t=.1), dict(le=(-.075+.05*k, top_at(2.30, .05)+.055, 2.27), c=.05, t=.1), m=2, n=6, up=(1, 0, 0))[:2] for k in range(4)]
add('Antennas', *join(*ant), mat=FRM, coll=AIR)
def dome(c, r, nrm): 
    p = lathe([(r*cos(t), r*.55*sin(t)) for t in np.linspace(0, pi/2, 7)], 20); q = Vector((0, 0, 1)).rotation_difference(Vector(nrm)); return xf(p, lambda v: tuple(q@Vector(v)+Vector(c)))
for sg, m, n in ((-1, LR, 'L'), (1, LG, 'R')):
    d = duct(4.95, pi/2+.12); add(f'Nav_Intake_{n}', *dome((sg*(d[0]-.003), d[1], d[2]), .032, (sg, 0, 0)), mat=m, coll=AIR); add(f'Nav_Wing_{n}', *dome((sg*(WT+.046), WY, 9.35), .022, (sg, 0, 0)), mat=m, coll=AIR) if False else None
    add(f'Nav_Tip_{n}', *dome((sg*(WT-.12), WY+.026, wle(WT-.12)+.45*wch(WT-.12)), .024, (0, 1, 0)), mat=m, coll=AIR)
add('Nav_Tail', *dome((0, .815, 14.327), .035, (0, 0, 1)), mat=LW, coll=AIR); add('Strobe', *dome((0, 3.14, FIN(3.14)['le'][2]+.6), .03, (0, 1, 0)), mat=LW, coll=AIR)
rc = []; yy = lambda s, x: top_at(s, x); add('Refuel_Door', *grid([[(x, yy(s, abs(x))+.0035, s) for x in np.linspace(-.15, .15, 9)]+[(x, yy(s, abs(x))-.004, s) for x in np.linspace(.15, -.15, 9)] for s in np.linspace(7.58, 8.12, 8)], True, 'strip', 'strip'), mats=[SA], coll=AIR)
# ---------------------------------------------------------------- canopy
def shell(s0, s1, ns, na, t=.010):
    S = np.linspace(s0, s1, ns); 
    if s0 < 2.6: S = s0+(s1-s0)*np.linspace(0, 1, ns)**1.5
    A = np.linspace(-pi/2, pi/2, na); A = A+.10*np.sin(2*A)*0; o = [[canopy(s, a) for a in A] for s in S]; P = np.array(o); N = loftnormal(P, False); out = P-np.array([0, .6, 0])*np.array([1, 1, 0])-np.array([0, 0, 1])*P[..., 2:3]; N *= np.sign((N*out).sum(-1))[..., None]; N[..., 1] = np.maximum(N[..., 1], 0); I = P-N*t; V = [tuple(p) for r in P for p in r]+[tuple(p) for r in I for p in r]; k = ns*na; F_ = []
    for a in range(ns-1):
        for b in range(na-1): q = a*na+b; F_ += [(q, q+1, q+na+1, q+na), (k+q, k+q+na, k+q+na+1, k+q+1)]
    E = list(range(na))+[a*na+na-1 for a in range(1, ns)]+[(ns-1)*na+b for b in range(na-2, -1, -1)]+[a*na for a in range(ns-2, 0, -1)]
    return V, F_+[(a, b, b+k, a+k) for a, b in zip(E, E[1:]+E[:1])]
HNG = (0, .70, 5.02); add('Canopy_Glass', *shell(2.535, 4.955, 44, 41), mat=GLS, coll=COCK, origin=HNG, smooth=60); add('Canopy_Aft_Glass', *shell(5.045, 5.93, 14, 41), mat=GLS, coll=COCK, smooth=60)
def arch(s, w, t0, t1, n=40): A = np.linspace(-pi/2, pi/2, n+1); return grid([[canopy(s-w/2, a, t0), canopy(s+w/2, a, t0), canopy(s+w/2, a, t1), canopy(s-w/2, a, t1)] for a in A], True, 'fan', 'fan')
def sill(s0, s1, n=60):
    S = s0+(s1-s0)*np.linspace(0, 1, n)**1.6; path = [(CW(s), s) for s in S[::-1]]+[(-CW(s), s) for s in S]; rows = []
    for i, (x, s) in enumerate(path):
        a, b = path[max(i-1, 0)], path[min(i+1, len(path)-1)]; tx, ts = b[0]-a[0], b[1]-a[1]; l = sqrt(tx*tx+ts*ts); nx, ns = -ts/l, tx/l; 
        if nx*x+ns*(s-4.2) < 0: nx, ns = -nx, -ns
        r = []
        for o, dy in ((-.016, .020), (.004, .020), (.026, .006), (.026, -.012), (-.016, -.012)): X_, S_ = x+nx*o, s+ns*o; r.append((X_, top_at(max(S_, .1), abs(X_))+dy, S_))
        rows.append(r)
    return grid(rows, True, 'fan', 'fan')
add('Canopy_Sill', *sill(2.53, 5.94), mat=FRM, coll=COCK); add('Canopy_Bow', *arch(4.952, .050, -.022, .004), mat=FRM, coll=COCK, origin=HNG); add('Canopy_Aft_Bow', *arch(5.03, .050, -.022, .004), mat=FRM, coll=COCK)
add('Canopy_Tail_Bow', *arch(5.915, .04, -.012, .004), mat=FRM, coll=COCK)
# rear deck equipment under the fixed glass
rk = []; [rk.append(box(sg*.13, top_at(5.35, .1)+.045, 5.38, .20, .14, .34, .015)) for sg in (1, -1)]; rk.append(box(0, top_at(5.75, 0)+.0, 5.70, .20, .07, .16, .01)); rk += [tube(spline([(.05*k, top_at(5.2, 0)+.0, 5.08), (.05*k, top_at(5.2, 0)+.09, 5.14), (.07*k, top_at(5.2, 0)+.07, 5.24)]), .009, 8) for k in (-1, 1)]; add('Aft_Deck', *join(*rk), mat=BLK, coll=COCK)
# ---------------------------------------------------------------- cockpit interior
fl_ = -.14; cw = lambda s: CW(s)-.040
con = []; det = []; red = []
for sg in (1, -1):
    ss_ = np.linspace(3.62, 4.72, 12); con.append(grid([[(sg*(.245), fl_+.002, s), (sg*.245, .245, s), (sg*.262, .262, s), (sg*(cw(s)-.004), .262, s), (sg*(cw(s)-.004), fl_+.002, s)] for s in ss_], True, 'fan', 'fan'))
    for i, s in enumerate(np.arange(3.70, 4.66, .118)):   # switch panels on each console
        w = cw(s)-.035-.268; cx = sg*(.268+w/2); con.append(box(cx, .2655, s+.05, w, .010, .106, .003))
        for a in range(3):
            for b in range(2):
                p = (cx+(a-1)*w*.30, .275, s+.025+.05*b); h = (i*7+a*3+b) % 4
                if h == 0: det.append(cyl(p, .009, .014, 'y', 14, .007))
                elif h == 1: det.append(tube([p, (p[0], p[1]+.020, p[2]+.006)], [.003, .0042], 8))
                elif h == 2: det.append(box(p[0], p[1]-.002, p[2], .018, .006, .012, .002))
                else: (red if (i+a) % 5 == 0 else det).append(box(p[0], p[1]-.001, p[2], .014, .008, .014, .002))
# instrument panel
PS = 3.50; tilt = -radians(12); W_ = cw(PS)-.012
pan = [grid([[(sg*x, y, s) for sg, x in ((1, w), (-1, w))]+[] for y, w, s in ((0, 0, 0),)]) if False else box(0, .355, PS, 2*W_, .45, .035, .008)]; pan.append(box(0, .10, PS+.09, .178, .42, .20, .012))
gs_ = []; 
for s, h in ((3.08, .515), (3.2, .60), (3.35, .655), (3.5, .672), (3.62, .660), (3.66, .635)): w = cw(s)-.008; gs_.append([(x, h-.085*(abs(x)/w)**2.6-(0 if h > 0 else 0), s) for x in np.linspace(-w, w, 21)]+[(x, h-.045-.06*(abs(x)/w)**2.6, s) for x in np.linspace(w, -w, 21)])
add('Glareshield', *grid(gs_, True, 'strip', 'strip'), mat=BLK, coll=COCK, smooth=45)
face = PS+.0175; mfd = []; quad = []; quv = []
def screen(cx, cy, s, w, h, uv):
    quad.append(([(cx-w/2, cy-h/2, s), (cx+w/2, cy-h/2, s), (cx+w/2, cy+h/2, s), (cx-w/2, cy+h/2, s)], [(0, 1, 2, 3)])); u0, v0, u1, v1 = uv; quv.extend([(u0, 1-v1), (u1, 1-v1), (u1, 1-v0), (u0, 1-v0)])
for sg, uv in ((-1, (.5, 0, 1, .5)), (1, (0, 0, .5, .5))):
    c = sg*.215; mfd.append(box(c, .345, face+.010, .176, .176, .022, .006)); screen(c, .345, face+.0222, .120, .120, uv)
    for k in range(5):
        for d in (-1, 1): mfd.append(box(c+(k-2)*.026, .345+d*.075, face+.024, .015, .010, .007, .002)); mfd.append(box(c+d*.075, .345+(k-2)*.026, face+.024, .010, .015, .007, .002))
for i, (x, y) in enumerate(((-.045, .20), (.045, .20), (-.045, .115), (.045, .115))): mfd.append(lathe([(.041, 0), (.041, .012), (.036, .014), (.036, .006)], 28, 'fan', 'fan', x, y, PS+.19)); screen(x, y, PS+.1975, .062, .062, (.02+.25*i, .52, .23+.25*i, .73))
mfd.append(box(0, .315, PS+.105, .17, .115, .19, .008)); screen(0, .292, PS+.2008, .058, .058, (.02, .77, .23, .98)); screen(0, .350, PS+.2008, .150, .040, (.26, .77, .725, .98)); mfd.append(box(0, .46, PS+.09, .165, .125, .15, .01)); screen(0, .455, PS+.1658, .14, .09, (.742, .77, .98, .98))
for sg in (1, -1): screen(sg*.335, .47, face+.0008, .05, .05, (.02+.25*(sg > 0), .52, .23+.25*(sg > 0), .73)); screen(sg*.215, .20, face+.0008, .11, .055, (.742, .77, .98, .98))
add('Instrument_Panel', *join(*pan, *con), mat=DGR, coll=COCK); add('MFD_Bezels', *join(*mfd), mat=BLK, coll=COCK); add('Switches', *join(*det), mat=M('Switch', (.33, .34, .33), .45), coll=COCK); add('Switches_Red', *join(*red), mat=REDM, coll=COCK)
o = add('Displays', *join(*quad), mat=SCR, coll=COCK, closed=False); uvl = o.data.uv_layers.new(name='UVMap'); ref = {tuple(round(c, 4) for c in B(p)): quv[i] for i, p in enumerate([p for q in quad for p in q[0]])}
for lp in o.data.loops: uvl.data[lp.index].uv = ref[tuple(round(c, 4) for c in o.data.vertices[lp.vertex_index].co)]
# HUD: projector, side posts, combiner plates
hy = .672; hs = 3.40; add('HUD_Projector', *join(box(0, hy+.012, hs, .17, .06, .26, .012), cyl((0, hy+.048, hs-.03), .055, .012, 'y', 32), *[tube([(sg*.092, hy, hs+.06), (sg*.094, hy+.11, hs-.005), (sg*.092, hy+.19, hs-.055)], .006, 8) for sg in (1, -1)]), mat=BLK, coll=COCK)
def plate(y0, y1, s0, s1, w0, w1, t=.004): return [(sx*w, y, s+d) for d in (0, t) for y, s, w in ((y0, s0, w0), (y1, s1, w1)) for sx in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (2, 3, 7, 6), (0, 4, 5, 1)]
add('HUD_Combiner', *plate(hy+.055, hy+.20, hs+.03, hs-.06, .088, .088), mat=HUDG, coll=COCK)
# stick + throttle + pedals
add('Side_Stick', *join(cyl((.325, .275, 3.93), .032, .02, 'y', 24, .026), tube(spline([(.325, .28, 3.93), (.326, .33, 3.925), (.322, .37, 3.915), (.320, .405, 3.905)]), [.016]*8+[.019]*8+[.021]*8+[.017], 14), cyl((.320, .412, 3.905), .010, .012, 'y', 12)), mat=BLK, coll=COCK); add('Throttle', *join(box(-.325, .275, 3.88, .05, .014, .22, .004), tube([(-.325, .28, 3.90), (-.325, .345, 3.885)], .010, 10), cyl((-.325, .365, 3.88), .026, .085, 'x', 20, bev=.006)), mat=BLK, coll=COCK)
add('Rudder_Pedals', *join(*[box(sg*.155, -.02, 3.245, .09, .13, .016, .005) for sg in (1, -1)], *[tube([(sg*.155, -.07, 3.235), (sg*.155, -.135, 3.20)], .010, 8) for sg in (1, -1)]), mat=STEEL, coll=COCK)
# ACES II style seat, reclined 22 deg
RA = radians(22); PV = (0, .10, 4.42); lean = lambda p: rot(p, (1, 0, 0), RA, PV) if False else xf(p, lambda v: (v[0], PV[1]+(v[1]-PV[1])*cos(RA)-(v[2]-PV[2])*sin(RA), PV[2]+(v[1]-PV[1])*sin(RA)+(v[2]-PV[2])*cos(RA)))
seat = [box(0, -.06, 4.19, .44, .14, .46, .012), lean(box(0, .50, 4.475, .42, .82, .055, .012)), lean(box(0, .90, 4.45, .30, .20, .13, .025)), *[lean(box(sg*.185, .52, 4.54, .055, .92, .09, .008)) for sg in (1, -1)], *[box(sg*.214, .06, 4.22, .018, .19, .44, .006) for sg in (1, -1)], *[lean(box(sg*.205, .50, 4.42, .020, .62, .12, .008)) for sg in (1, -1)], lean(box(0, .985, 4.52, .34, .045, .12, .01))]
add('Ejection_Seat', *join(*seat), mat=DGR, coll=COCK)
def cushion(w, h, d, c, k=3): 
    rows = []
    for t in np.linspace(-1, 1, 13): f = (1-abs(t)**6)**.35 if abs(t) < 1 else .25; f = max(f, .55); rows.append([(c[0]+w/2*f*sgn(cos(a))*abs(cos(a))**.35, c[1]+h/2*max(f, .4)*sgn(sin(a))*abs(sin(a))**.6*(1+.10*cos(t*k*pi)), c[2]+d/2*t) for a in np.linspace(0, 2*pi, 29)[:-1]])
    return grid(rows, True, 'fan', 'fan')
bk = xf(cushion(.36, .06, .62, (0, 0, 0)), lambda v: (v[0], .46-v[2], 4.428-v[1])); add('Seat_Cushions', *join(cushion(.39, .07, .42, (0, .040, 4.18)), lean(bk), lean(xf(cushion(.24, .05, .16, (0, 0, 0), 1), lambda v: (v[0], .90-v[2], 4.375-v[1])))), mat=CUSH, coll=COCK)
add('Ejection_Handle', *tube(spline([(-.035, .07, 3.955), (-.035, .12, 3.945), (0, .135, 3.94), (.035, .12, 3.945), (.035, .07, 3.955)]), .008, 10), mat=YEL, coll=COCK)
log('cockpit')
# ---------------------------------------------------------------- pilot: limbs fused by voxel remesh into one garment
def fuse(name, parts, mat, vox=.0085, sm_=6):
    o = add(name, *join(*parts), mat=mat, coll=COCK); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.use_smooth_shade = True; c = o.modifiers.new('s', 'CORRECTIVE_SMOOTH' if False else 'SMOOTH'); c.factor = .5; c.iterations = sm_; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; me.materials.clear(); me.materials.append(mat); shade(o, 80); return o
def ell(c, r, n=20): return grid([[(c[0]+r[0]*sin(t)*sin(a), c[1]+r[1]*cos(t), c[2]+r[2]*sin(t)*cos(a)) for a in np.linspace(0, 2*pi, n+1)[:-1]] for t in np.linspace(.12, pi-.12, 14)], True, 'fan', 'fan')
def torso():
    rows = []
    for y, s, w, d in ((.075, 4.20, .15, .13), (.13, 4.215, .172, .135), (.22, 4.245, .165, .120), (.32, 4.275, .160, .115), (.42, 4.31, .176, .122), (.52, 4.345, .190, .125), (.60, 4.375, .185, .112), (.66, 4.40, .150, .090), (.70, 4.415, .085, .070), (.76, 4.42, .058, .060)): rows.append([(w*sgn(cos(a))*abs(cos(a))**.8, y-.25*d*sin(a)*.6, s+d*sin(a)) for a in np.linspace(0, 2*pi, 33)[:-1]])
    return grid(rows, True, 'fan', 'fan')
fold = lambda P, r: tube(spline(P, 7), [np.interp(i, np.linspace(0, 7*(len(P)-1), len(r)), r)*(1+.028*sin(i*2.6)) for i in range(7*(len(P)-1)+1)], 18)
suit = [torso()]
for sg in (1, -1):
    suit.append(fold([(sg*.085, .125, 4.18), (sg*.135, .20, 4.00), (sg*.178, .285, 3.78)], [.088, .080, .066, .060])); suit.append(fold([(sg*.178, .285, 3.79), (sg*.177, .25, 3.72), (sg*.170, .13, 3.61), (sg*.160, -.02, 3.47)], [.060, .063, .060, .056, .043]))
    suit.append(ell((sg*.185, .625, 4.385), (.062, .062, .068)))
suit.append(fold([(.19, .625, 4.385), (.262, .52, 4.32), (.285, .435, 4.235)], [.054, .049, .043])); suit.append(fold([(.285, .435, 4.235), (.305, .415, 4.14), (.318, .398, 4.00)], [.044, .042, .032]))
suit.append(fold([(-.19, .625, 4.385), (-.262, .51, 4.32), (-.285, .425, 4.225)], [.054, .049, .043])); suit.append(fold([(-.285, .425, 4.225), (-.31, .405, 4.12), (-.322, .392, 3.97)], [.044, .042, .032]))
PSU = fuse('Pilot_Suit', suit, SUIT, .0075)
from mathutils import noise
NV = [v.normal.copy() for v in PSU.data.vertices]
for v, nv in zip(PSU.data.vertices, NV):   # cloth folds, stronger around joints
    p = v.co; q = Vector((p.x*9, p.y*17, p.z*26)); f = 1-abs(noise.noise(q))*2.2; g2 = noise.noise(q*2.3); v.co = p+nv*(.0042*f+.0016*g2-.002)
shade(PSU, 80)
gl = []
for sg, s0, y0 in ((1, 3.985, .398), (-1, 3.955, .392)):
    x = sg*.320; gl.append(tube([(x, y0, s0+.02), (x, y0, s0-.02), (x, y0-.004, s0-.05)], [.032, .036, .036], 14)); 
    for k in range(4): gl.append(tube(spline([(x+sg*.014, y0+.022-.017*k, s0-.055), (x+sg*.034, y0+.020-.017*k, s0-.085), (x+sg*.010, y0+.018-.017*k, s0-.108), (x-sg*.018, y0+.018-.017*k, s0-.090)], 5), .0095, 9))
    gl.append(tube(spline([(x-sg*.024, y0+.018, s0-.03), (x-sg*.034, y0+.026, s0-.065), (x-sg*.016, y0+.036, s0-.088)], 5), .0105, 9))
fuse('Pilot_Gloves', gl, GLV, .0042, 3)
fuse('Pilot_Boots', [p for sg in (1, -1) for p in (tube(spline([(sg*.162, .02, 3.495), (sg*.159, -.045, 3.455), (sg*.157, -.075, 3.42)]), .048, 16), xf(ell((0, 0, 0), (.046, .042, .135)), lambda v, sg=sg: (v[0]+sg*.155, v[1]*(1 if v[1] > 0 else .6)-.082-.18*(v[2]+.02), v[2]+3.40)))], BOOT, .006, 4)
HC = (0, .895, 4.375); hel = []
for t in np.linspace(.10, pi*.70, 20): hel.append([(HC[0]+.126*sin(t)*sin(a), HC[1]+.142*cos(t), HC[2]+.153*sin(t)*cos(a)+.006) for a in np.linspace(0, 2*pi, 41)[:-1]])
for d, y in ((.94, -.108), (.86, -.108), (.86, -.06)): hel.append([(HC[0]+.110*d*sin(a), HC[1]+y, HC[2]+.130*d*cos(a)+.006) for a in np.linspace(0, 2*pi, 41)[:-1]])
add('Pilot_Helmet', *join(grid(hel, True, 'fan', 'fan'), *[cyl((sg*.121, .875, 4.385), .040, .022, 'x', 24, bev=.006) for sg in (1, -1)], box(0, 1.012, 4.262, .06, .018, .055, .006)), mat=HEL, coll=COCK, smooth=50)
vz = [[(HC[0]+(.1315+.004*(1-f*f))*sin(t)*sin(pi+1.30*f), HC[1]+.147*cos(t), HC[2]+(.159+.004*(1-f*f))*sin(t)*cos(pi+1.30*f)+.003) for f in np.linspace(-1, 1, 41) for t in [.80+.42*abs(f)**3+q*(.86-.50*abs(f)**3)]] for q in np.linspace(0, 1, 16)]; vi = [[tuple(np.array(HC)+(np.array(p)-np.array(HC))*.955) for p in r] for r in vz]
def solid(o, i):
    ns, na = len(o), len(o[0]); V = [p for r in o for p in r]+[p for r in i for p in r]; k = ns*na; F_ = []
    for a in range(ns-1):
        for b in range(na-1): q = a*na+b; F_ += [(q, q+1, q+na+1, q+na), (k+q, k+q+na, k+q+na+1, k+q+1)]
    E = list(range(na))+[a*na+na-1 for a in range(1, ns)]+[(ns-1)*na+b for b in range(na-2, -1, -1)]+[a*na for a in range(ns-2, 0, -1)]; return V, F_+[(a, b, b+k, a+k) for a, b in zip(E, E[1:]+E[:1])]
add('Pilot_Visor', *solid(vz, vi), mat=VIS, coll=COCK, smooth=60)
mask = grid([[(w*cos(a), .826+oy+h*sin(a), s) for a in np.linspace(0, 2*pi, 21)[:-1]] for s, w, h, oy in ((4.265, .060, .058, .004), (4.235, .058, .056, .0), (4.205, .046, .046, -.004), (4.182, .030, .032, -.008), (4.172, .016, .018, -.010))], True, 'fan', 'fan'); hose = tube(spline([(0, .795, 4.195), (.03, .74, 4.195), (.075, .64, 4.205), (.12, .52, 4.20), (.17, .36, 4.19), (.225, .27, 4.24)], 14), [.0155+.0025*(i % 2) for i in range(71)], 12); add('Pilot_Mask', *join(mask, hose), mat=BLK, coll=COCK, smooth=50)
def strap(P, w=.021, t=.0045):
    P = spline(P, 8); rows = []
    for i, p in enumerate(P): rows.append([(p[0]-w, p[1], p[2]), (p[0]+w, p[1], p[2]), (p[0]+w, p[1]-.3*t, p[2]-t), (p[0]-w, p[1]-.3*t, p[2]-t)])
    return grid(rows, True, 'fan', 'fan')
front = lambda x, y, s: (x, y, s); hr = []
for sg in (1, -1): hr.append(strap([(sg*.10, .695, 4.375), (sg*.105, .655, 4.292), (sg*.10, .56, 4.222), (sg*.085, .42, 4.180), (sg*.05, .28, 4.128)]))
hr.append(tube(spline([(-.165, .165, 4.16), (-.09, .21, 4.105), (0, .222, 4.095), (.09, .21, 4.105), (.165, .165, 4.16)], 8), .016, 10, flat=.45)); hr.append(box(0, .222, 4.080, .05, .045, .016, .006)); hr.append(xf(ell((0, 0, 0), (.150, .135, .040)), lambda v: (v[0], v[1]+.50, v[2]+4.238+.30*v[1]))); hr += [box(sg*.085, .455, 4.176, .07, .085, .035, .010) for sg in (1, -1)]
add('Pilot_Harness', *join(*hr), mat=VEST, coll=COCK, smooth=50); log('pilot')
# ---------------------------------------------------------------- engine
EC = .02
def petals(n, prof, w, t, gap=.94, ph=0., seg=4, tip=.0):
    P = []
    for k in range(n):
        a0 = 2*pi*(k+ph)/n; rows = []
        for i, (z, r) in enumerate(prof):
            ha = pi/n*gap*w(i/(len(prof)-1)); o = [(a, r-.010*(a/ha)**2*0) for a in np.linspace(-ha, ha, seg+1)]; rows.append([(q*sin(a0+a), EC+q*cos(a0+a), z) for a, q in o]+[((q-t)*sin(a0+a), EC+(q-t)*cos(a0+a), z) for a, q in reversed(o)])
        P.append(grid(rows, True, 'strip', 'strip'))
    return join(*P)
NP = 15; Z0 = 13.80
def nozzle(openk):
    R1 = lambda t: .575-.012*t-(.128-.10*openk)*t**1.55; z = lambda t: Z0+.93*t
    outer = petals(NP, [(z(t), R1(t)) for t in np.linspace(0, 1, 11)], lambda f: 1-.22*max(0, f-.88)/.12, .010, .86); seals = petals(NP, [(z(t), R1(t)-.0125) for t in np.linspace(.0, .93, 10)], lambda f: 1., .008, .36, .5)
    ribs = petals(NP, [(z(t), R1(t)+.009) for t in np.linspace(.04, .62, 7)], lambda f: 1-.5*f, .0095, .09); R2 = lambda t: .395+.0*t+(.020+.10*openk)*t+.02*(1-t)**2
    inner = petals(NP, [(Z0+.18+.70*t, min(R2(t), R1((.18+.70*t)/.93)-.030)) for t in np.linspace(0, 1, 9)], lambda f: 1., .008, .93, .25); iseal = petals(NP, [(Z0+.18+.68*t, min(R2(t), R1((.18+.70*t)/.93)-.030)+.010) for t in np.linspace(0, 1, 9)], lambda f: 1., .006, .5, .75)
    conv = petals(NP, [(Z0-.32+.49*t, .505-.100*t**1.4) for t in np.linspace(0, 1, 8)], lambda f: 1., .008, .97, .25); return [outer, seals, ribs, inner, iseal, conv]
nc, no = nozzle(0.), nozzle(1.)
def noz(name, i, mat):
    o = add(name, *nc[i], mat=mat, coll=ENG, smooth=40, origin=(0, EC, Z0)); o.shape_key_add(name='Closed'); k = o.shape_key_add(name='Open'); src = [Vector(B(v)) for v in no[i][0]]; base = [Vector(B(v)) for v in nc[i][0]]; from mathutils.kdtree import KDTree; kd = KDTree(len(base)); [kd.insert(v, j) for j, v in enumerate(base)]; kd.balance()
    for j, v in enumerate(o.data.vertices): _, h, _ = kd.find(v.co+o.location); k.data[j].co = src[h]-o.location
    return o
NZ = [noz('Nozzle_Outer_Petals', 0, TI), noz('Nozzle_Seals', 1, HOT), noz('Nozzle_Ribs', 2, STEEL), noz('Nozzle_Inner_Petals', 3, CER), noz('Nozzle_Inner_Seals', 4, HOT), noz('Nozzle_Convergent', 5, HOT)]
add('Nozzle_Collar', *lathe([(.540, 13.66), (.548, 13.62), (.590, 13.758), (.594, 13.775), (.590, 13.80), (.579, 13.83), (.560, 13.83), (.555, 13.78), (.540, 13.66)], 90, None, None, cy=EC), mat=TI, coll=ENG); add('Nozzle_Collar_Bolts', *join(*[cyl((.594*sin(a), EC+.594*cos(a), 13.787), .006, .010, 's', 6) for a in np.arange(60)*2*pi/60]), mat=STEEL, coll=ENG)
lin = [];  
for i in range(29): z = 12.36+i*.04; lin.append((.520-(.010 if i % 4 == 0 else 0), z))
lin2 = [(r+.010, z) for r, z in reversed(lin)]; add('AB_Liner', *grid([ring(r, 72, z, 0, EC) for r, z in lin+lin2+lin[:1]], True), mat=CER, coll=ENG, smooth=25)
fh = [grid([ring(r+dr, 60, z+dz, 0, EC) for dr, dz in ((0, 0), (.018, .045), (.012, .048), (0, .014), (-.012, .048), (-.018, .045), (0, 0))], True) for r, z in ((.14, 12.95), (.27, 12.95), (.40, 12.95))]; fh += [tube([(.05*sin(a), EC+.05*cos(a), 12.93), (.505*sin(a), EC+.505*cos(a), 12.93)], .010, 8, flat=1.6) for a in np.arange(12)*2*pi/12]; add('Flameholder', *join(*fh), mat=HOT, coll=ENG)
bl = [];  
for k in range(40): a = 2*pi*k/40; bl.append(grid([[tuple(np.array([r*sin(a), EC+r*cos(a), 12.52])+u*np.array([cos(a)*.045*(1 if j < 3 else 1), -sin(a)*.045, .05+0*r])+np.array([0, 0, (.004 if j < 3 else -.004)])) for j, u in enumerate((-1, 0, 1, 1, 0, -1))] for r in (.16, .33, .505)], True, 'strip', 'strip'))
add('Turbine', *join(*bl, lathe([(.18, 12.44), (.18, 12.56), (.15, 12.66), (.09, 12.84), (.02, 12.94)], 40, cy=EC), lathe([(.515, 12.42), (.515, 12.44)], 60, cy=EC)), mat=HOT, coll=ENG)
FC = lathe([(.41, 7.12), (.41, 7.14)], 48, cy=-.34); fb = []
for k in range(24): a = 2*pi*k/24; fb.append(grid([[(r*sin(a+d*.9)+0, -.34+r*cos(a+d*.9), 7.06+dz) for d, dz in ((-.09, 0), (.09, .05), (.09, .056), (-.09, .006))] for r in (.10, .25, .315)], True, 'strip', 'strip'))
add('Fan_Face', *join(*fb, lathe([(.004, 6.90), (.05, 6.95), (.10, 7.04), (.105, 7.12)], 32, cy=-.34)), mat=STEEL, coll=ENG); log('engine')
# ---------------------------------------------------------------- landing gear (modelled down, pivots at the real trunnions)
def tyre(r, w, rim):   # lathe around x
    h = w/2; k = r-rim; P = [(rim, -h*.72), (rim+k*.12, -h*.86), (rim+k*.40, -h), (rim+k*.68, -h*.96), (rim+k*.88, -h*.80), (rim+k*.965, -h*.62)]
    for g in (-.36, 0., .36): P += [(r-.0015, h*g-.012), (r, h*g-.0085), (r-.008, h*g-.0055), (r-.008, h*g+.0055), (r, h*g+.0085), (r-.0015, h*g+.012)]
    Q = [(rim+k*.965, h*.62), (rim+k*.88, h*.80), (rim+k*.68, h*.96), (rim+k*.40, h), (rim+k*.12, h*.86), (rim, h*.72)]; P += Q; n = 64
    return grid([[(z, a_*cos(2*pi*j/n), a_*sin(2*pi*j/n)) for a_, z in P] for j in range(n)]+[[(z, a_, 0) for a_, z in P]], True)
def rim_(r, w, nh, out=1):
    h = w/2; n = 64; P = [(r*1.0, -h*.70), (r*1.06, -h*.80), (r*1.02, -h*.84), (r*.90, -h*.66), (r*.86, -h*.30), (r*.40, -h*.22), (r*.36, -h*.60), (r*.20, -h*.64), (.018, -h*.64), (.018, h*.40), (r*.24, h*.40), (r*.30, h*.10), (r*.86, h*.02), (r*.90, h*.66), (r*1.02, h*.84), (r*1.06, h*.80), (r*1.0, h*.70)]
    p = grid([[(z, a_*cos(2*pi*j/n), a_*sin(2*pi*j/n)) for a_, z in P] for j in range(n)]+[[(z, a_, 0) for a_, z in P]], True); b = [cyl((-h*.27, r*.47*cos(a), r*.47*sin(a)), .0065, .012, 'x', 6) for a in np.arange(nh)*2*pi/nh]; holes = [(r*.655*cos(a), r*.655*sin(a)) for a in (np.arange(nh)+.5)*2*pi/nh]; return p, b, holes
def wheel(name, r, w, rim, nh, c, sg):
    fx = lambda p: move(p if sg >= 0 else mir(p), *c); fl2 = lambda p: xf(p, lambda v: (-v[0], v[1], v[2]))   # detailed face outboard
    t = add(name+'_Tyre', *fx(tyre(r, w, rim)), mat=RUB, coll=GEAR, origin=c, smooth=28); p, b, holes = rim_(rim, w, nh); q = add(name+'_Rim', *fx(fl2(p)), mat=WHT, coll=GEAR, smooth=30)
    for y, z in holes: boolean(q, add('c', *cyl((c[0], c[1]+y, c[2]+z), rim*.115, w*1.5, 'x', 16), mats=[WHT]), solver='MANIFOLD')
    shade(q, 30); set_origin(q, c); bo = add(name+'_Hub', *fx(fl2(join(*b, lathe_x([(.0, -.085*w/.2), (rim*.20, -.080*w/.2), (rim*.24, -.060*w/.2), (rim*.24, -.050*w/.2)], 24)))), mat=STEEL, coll=GEAR, origin=c); return [t, q, bo]
def lathe_x(P, n=24): return xf(lathe(P, n), lambda v: (v[2], v[1], -v[0]))
def emp(name, p, parent=None):
    e = bpy.data.objects.new(name, None); e.empty_display_size = .15; GEAR.objects.link(e); e.location = B(p); bpy.context.view_layer.update()
    if parent: par(e, parent)
    return e
def par(o, p): bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o.matrix_world = mw; bpy.context.view_layer.update()
GY = -1.92; vt = lambda a, b, f: tuple(np.array(a)+(np.array(b)-np.array(a))*f)
def strut(a, b, r, split=.55, rp=.72): m = vt(a, b, split); return tube([a, m], r, 24), tube([vt(a, b, split-.02), b], r*rp, 24), [tube([vt(a, b, f-.012), vt(a, b, f+.012)], r*1.16, 24) for f in (.03, split-.02)]
def scissor(m0, m1, back, w=.03):  # torque links between the outer cylinder and the piston
    k = tuple((np.array(m0)+np.array(m1))/2+np.array(back)); o = []
    for a in (m0, m1): 
        for sg in (1, -1): o.append(tube([(a[0]+sg*w, a[1], a[2]), (k[0]+sg*w*.4, k[1], k[2])], [.012, .009], 8))
        o.append(cyl(a, .011, w*2.6, 'x', 12))
    o.append(cyl(k, .010, w*1.6, 'x', 12)); return o
# --- nose gear: retracts aft, wheel turns 90 deg to lie flat
NT = (0, -.93, 5.40); NW = (0, GY+.23, 5.50); nl = emp('Nose_Gear', NT); nst = emp('Nose_Steer', vt(NT, NW, .55), nl)
fork_top = vt(NT, NW, .80); oc, pi_, col = strut(NT, vt(NT, NW, .74), .052, .70); o1 = [oc, *col, cyl(NT, .040, .30, 'x', 24, bev=.006), tube([(.10, -.93, 5.40), (.03, -1.14, 5.43)], .016, 10), tube([(-.10, -.93, 5.40), (-.03, -1.14, 5.43)], .016, 10), tube([vt(NT, NW, .42), (0, -.91, 5.90)], .021, 14), cyl((0, -.91, 5.90), .026, .16, 'x', 16)]
wh = []; o2 = [tube([fork_top, vt(NT, NW, .72)], .046, 20)]
for sg in (1, -1): o2.append(tube(spline([(0, fork_top[1]+.03, fork_top[2]), (sg*.075, fork_top[1]+.015, fork_top[2]), (sg*.100, fork_top[1]-.05, fork_top[2]+.003), (sg*.100, NW[1], NW[2])], 6), [.030]*6+[.027]*6+[.024]*7, 14)); o2.append(cyl((sg*.100, NW[1], NW[2]), .036, .024, 'x', 20, bev=.004))
o2.append(cyl(NW, .017, .23, 'x', 16)); o2 += scissor(vt(NT, NW, .50), vt(NT, NW, .72), (0, 0, -.13), .024)
a = add('Nose_Strut', *join(*o1), mat=WHT, coll=GEAR); par(a, nl); a = add('Nose_Piston', *pi_, mat=CHR, coll=GEAR); par(a, nl); a = add('Nose_Fork', *join(*o2), mat=WHT, coll=GEAR); par(a, nst)
lt = add('Landing_Lights', *join(*[lathe([(.052, 0), (.050, -.010), (.030, -.016), (.001, -.018)], 24, cx=sg*.095, cy=-1.215, s=5.375) for sg in (1, -1)]), mat=LAMP, coll=GEAR); par(lt, nl); lh = add('Landing_Light_Housings', *join(*[lathe([(.055, 0), (.057, .004), (.050, .040), (.022, .060)], 24, cx=sg*.095, cy=-1.215, s=5.376) for sg in (1, -1)], tube([(-.095, -1.215, 5.42), (.095, -1.215, 5.42)], .012, 10)), mat=WHT, coll=GEAR); par(lh, nl)
hs2 = add('Nose_Hydraulics', *join(tube(spline([(.055, -.94, 5.42), (.062, -1.07, 5.455), (.058, -1.22, 5.47), (.06, -1.36, 5.49)], 8), .006, 8), tube(spline([(-.055, -.94, 5.42), (-.060, -1.10, 5.46), (-.045, -1.27, 5.47)], 8), .005, 8)), mat=BLK, coll=GEAR); par(hs2, nl)
NWH = wheel('Nose_Wheel', .23, .145, .125, 8, NW, 0); [par(w, nst) for w in NWH]
# --- main gear
MG = {}
for sg, sf in ((1, 'R'), (-1, 'L')):
    X_ = lambda x, y, s: (sg*x, y, s); TR = X_(.44, -.68, 9.32); AX = X_(1.035, GY+.345, 9.50); WC = X_(1.18, GY+.345, 9.50); lg = emp(f'Main_Gear_{sf}', TR); ax = emp(f'Main_Axle_{sf}', AX, lg)
    oc, pi_, col = strut(TR, AX, .062, .60, .70); q1 = [oc, *col, tube([X_(.44, -.68, 9.10), X_(.44, -.68, 9.56)], .046, 24), tube([X_(.44, -.68, 9.12), vt(TR, AX, .46)], .026, 14), tube([X_(.44, -.68, 9.54), vt(TR, AX, .40)], .022, 14)]; k0, k1 = vt(TR, AX, .52), vt(TR, AX, .90); q1 += scissor(tuple(np.array(k0)+[0, 0, .05]), tuple(np.array(k1)+[0, 0, .05]), (sg*.05, .05, .13), .022)
    a = add(f'Main_Strut_{sf}', *join(*q1), mat=WHT, coll=GEAR); par(a, lg); a = add(f'Main_Piston_{sf}', *pi_, mat=CHR, coll=GEAR); par(a, lg)
    q2 = [cyl(X_(1.10, AX[1], 9.50), .034, .24, 'x', 20), cyl(AX, .066, .085, 'x', 24, bev=.008), cyl(X_(1.095, AX[1], 9.50), .112, .022, 'x', 36, bev=.004)]; q2 += [cyl(X_(1.078, AX[1]+.082*cos(t), 9.50+.082*sin(t)), .020, .030, 'x', 14, bev=.003) for t in np.arange(6)*pi/3]; a = add(f'Main_Axle_Brake_{sf}', *join(*q2), mat=STEEL, coll=GEAR); par(a, ax)
    a = add(f'Main_Hydraulics_{sf}', *join(tube(spline([tuple(np.array(vt(TR, AX, f))+np.array([sg*-.03, -.045, -.05-.015*sin(f*9)])) for f in (.06, .3, .55, .8, .97)], 8), .0065, 8), tube(spline([tuple(np.array(vt(TR, AX, f))+np.array([sg*.035, .04, -.055])) for f in (.05, .3, .6, .9)], 8), .005, 8)), mat=BLK, coll=GEAR); par(a, lg)
    W3 = wheel(f'Main_Wheel_{sf}', .345, .22, .185, 10, WC, sg); [par(w, ax) for w in W3]; MG[sf] = (lg, ax, TR, AX, WC, sg)
# doors: exact offsets of the belly skin
def door(name, s0, s1, a0, a1, hinge, sg=1, na=15):
    V, Fc = patch(s0, s1, a0, a1, 0, -.022, 14, na, .006); V2, F2 = patch(s0+.05, s1-.05, a0+(a1-a0)*.10, a0+(a1-a0)*.86, -.0215, -.034, 8, 8, 0); p = join((V, Fc), (V2, F2)); p = p if sg > 0 else mir(p); return add(name, *p, mats=[SA], coll=GEAR, origin=(sg*hinge[0], hinge[1], hinge[2]))
g_ = .004; d0 = duct(5.9, NB[2]+g_); DN = door('Nose_Gear_Door', NB[0], NB[1], NB[2]+g_, NB[3]-g_, (d0[0], d0[1], 5.9)); DM = {}
for sg, sf in ((1, 'R'), (-1, 'L')): h = duct(8.3, MB[2]+.008); k = duct(9.3, MA[3]-.0015); DM[sf] = (door(f'Main_Gear_Door_{sf}', MB[0], MB[1], MB[2]+.008, MB[3]-.0015, (h[0], h[1], 8.3), sg), door(f'Main_Gear_Aft_Door_{sf}', MA[0], MA[1], MA[2]+.008, MA[3]-.0015, (k[0], k[1], 9.3), sg))
bd = []  # bay structure: ribs and lines
for sg in (1, -1): bd += [box(sg*.40, -.575, s, .60, .035, .022, .004) for s in (7.95, 8.35, 8.75)]; bd.append(tube([(sg*.10, -.60, 7.66), (sg*.10, -.60, 9.58)], .010, 8)); bd.append(tube([(sg*.14, -.60, 7.66), (sg*.14, -.60, 9.58)], .007, 8))
bd += [box(0, -.872, s, .50, .026, .018, .004) for s in (5.75, 6.1, 6.45)]; add('Bay_Structure', *join(*bd), mat=BAY, coll=GEAR); log('gear')
# ---------------------------------------------------------------- stores
def fins(z, r, h, c, sw, cy=0, cx=0, n=4, ph=pi/4, t=.05): 
    o = []
    for k in range(n): a = ph+k*2*pi/n; V, Fc, _ = foil(dict(le=(r-.004, 0, 0), c=c, t=t), dict(le=(r+h, 0, sw), c=max(c-sw, .05), t=t), m=2, n=8, te=.0008); o.append(xf((V, Fc), lambda v, a=a: (cx+v[0]*cos(a)-v[1]*sin(a), cy+v[0]*sin(a)+v[1]*cos(a), z+v[2])))
    return o
ogv = lambda r, L: [(max(r*sqrt(max(0, 1-(1-t)**2))**1.15, .002), L*t) for t in np.linspace(0, 1, 14)]
for sg, sf in ((1, 'R'), (-1, 'L')):
    cx, cy, z0 = sg*(WT+.150), WY, 7.60; g = [p for p in ogv(.089, .52)]
    add(f'AIM120_{sf}', *join(lathe(g+[(.089, .70), (.0875, .703), (.0875, .708), (.089, .711), (.089, 1.55), (.0875, 1.553), (.0875, 1.558), (.089, 1.561), (.089, 3.46), (.078, 3.58), (.066, 3.58), (.06, 3.50)], 36, cx=cx, cy=cy, s=z0), *fins(z0+1.78, .089, .165, .40, .33, cy, cx), *fins(z0+3.20, .086, .19, .33, .13, cy, cx), *[box(sg*(WT+.052), cy, z0+q, .030, .05, .10, .004) for q in (1.35, 2.75)]), mat=MSL, coll=STORE)
    px = 3.88; ps = wle(px); zt = lambda x: WY-prof(.45)*.04*wch(x); V, Fc, _ = foil(dict(le=(sg*px, WY-.0, ps+.10), c=1.35, t=.055), dict(le=(sg*px, WY-.25, ps+.02), c=1.35, t=.055), m=3, n=14, up=(1, 0, 0)); py = add(f'Pylon_{sf}', V, Fc, mats=[SB], coll=STORE); boolean(py, BODY, 'DIFFERENCE', 'MANIFOLD', keep=True); [py.data.materials.pop() for _ in range(len(py.data.materials)-1)]; shade(py)
    add(f'Rail_{sf}', *grid([[(sg*px+.040*k*sgn(cos(a))*abs(cos(a))**.5, WY-.283+.038*k*sgn(sin(a))*abs(sin(a))**.5, 8.65+z) for a in np.linspace(0, 2*pi, 21)[:-1]] for z, k in ((0, .3), (.06, .75), (.18, 1), (2.15, 1), (2.32, .7), (2.36, .4))], True, 'fan', 'fan'), mats=[MSG], coll=STORE)
    my = WY-.283-.038-.0635-.018; mz = 8.10; add(f'AIM9_{sf}', *join(lathe([(.0635*sqrt(1-(1-t)**2)*.62+.0*t, .05*t) for t in np.linspace(.02, 1, 8)][:1]+[(.040, .036), (.050, .07), (.0635, .17), (.0635, .62), (.062, .622), (.062, .627), (.0635, .629), (.0635, 2.90), (.052, 2.94), (.045, 2.94)], 32, cx=sg*px, cy=my, s=mz), *fins(mz+.36, .0635, .13, .24, .17, my, sg*px), *fins(mz+2.32, .0635, .235, .56, .20, my, sg*px), *[box(sg*px, my+.075, mz+q, .03, .030, .08, .003) for q in (.95, 2.1)]), mat=MSG, coll=STORE)
    add(f'AIM9_Seeker_{sf}', *lathe([(.002, -.004), (.020, .002), (.034, .018), (.0405, .037)], 28, cx=sg*px, cy=my, s=mz), mat=SEEK, coll=STORE)
    # inboard weapon pylon
    V, Fc, _ = foil(dict(le=(sg*1.98, WY, 8.05), c=2.35, t=.055), dict(le=(sg*1.98, WY-.36, 8.25), c=1.95, t=.06), m=4, n=18, up=(1, 0, 0)); py = add(f'Inboard_Pylon_{sf}', V, Fc, mats=[SB], coll=STORE); boolean(py, BODY, 'DIFFERENCE', 'MANIFOLD', keep=True); [py.data.materials.pop() for _ in range(len(py.data.materials)-1)]; shade(py)
log('stores')
# ---------------------------------------------------------------- afterburner (emissive volume with shock diamonds)
def flame():
    prof_ = [(.40, 0), (.40, .3), (.36, .9), (.29, 1.8), (.19, 2.9), (.08, 3.9), (.02, 4.3)]; o = add('Afterburner', *lathe(prof_, 40, cy=EC, s=13.0), coll=FX, origin=(0, EC, 13.0)); m = bpy.data.materials.new('Afterburner_Volume'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = lambda t, **k: (lambda x: ([setattr(x, a, b) for a, b in k.items()], x)[1])(nt.nodes.new(t)); lk = nt.links.new
    tc, sx = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'); lk(tc.outputs['Object'], sx.inputs[0]); ma = lambda op, a, b=None, c=None: (lambda n: ([lk(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, b, c)) if v is not None], n.outputs[0])[1])(N('ShaderNodeMath', operation=op))
    z = ma('MULTIPLY', sx.outputs[1], -1.); r = ma('SQRT', ma('ADD', ma('MULTIPLY', sx.outputs[0], sx.outputs[0]), ma('MULTIPLY', sx.outputs[2], sx.outputs[2]))); t = ma('DIVIDE', z, 4.3); R_ = ma('ADD', ma('MULTIPLY', ma('SUBTRACT', 1., ma('POWER', ma('MAXIMUM', t, 0.), 1.3)), .40), .01); q = ma('DIVIDE', r, R_); core = ma('MAXIMUM', ma('SUBTRACT', 1., ma('MULTIPLY', q, q)), 0.); fall = ma('POWER', ma('MAXIMUM', ma('SUBTRACT', 1., t), 0.), 2.0)
    sh = ma('POWER', ma('ABSOLUTE', ma('SINE', ma('MULTIPLY', ma('SUBTRACT', z, 1.75), 5.2))), 6.); dia = ma('MULTIPLY', ma('MULTIPLY', sh, ma('GREATER_THAN', z, 1.6)), ma('MAXIMUM', ma('SUBTRACT', 1., ma('MULTIPLY', q, 2.4)), 0.)); s = ma('MULTIPLY', ma('ADD', ma('MULTIPLY', core, .9), ma('MULTIPLY', dia, 5.)), ma('MULTIPLY', fall, 7.))
    cr = N('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .0; e[0].color = (1., .48, .20, 1); e[1].position = 1.; e[1].color = (.75, .18, .05, 1); x = e.new(.36); x.color = (.62, .55, 1., 1); x = e.new(.62); x.color = (.95, .42, .22, 1); lk(t, cr.inputs[0]); em = N('ShaderNodeEmission'); lk(cr.outputs[0], em.inputs[0]); lk(s, em.inputs[1]); out = N('ShaderNodeOutputMaterial'); lk(em.outputs[0], out.inputs['Volume']); o.data.materials.clear(); o.data.materials.append(m); o.hide_render = True; o.hide_viewport = False; return o
FLM = flame()
# ---------------------------------------------------------------- atlas UVs + skin material split
def atlas(o):
    me = o.data; names = [m.name for m in me.materials]
    if not any(n.startswith('Skin') for n in names): return
    for m in (SA, SB, GR):
        if m.name not in names: me.materials.append(m); names.append(m.name)
    ia, ib = names.index('Skin_A'), names.index('Skin_B'); uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); mw = o.matrix_world; gi = names.index('Panel_Gap')
    for p in me.polygons:
        n = p.normal; f = p.material_index in (ia, ib); top = p.material_index == ia if f else abs(n.z) > .5
        for li in p.loop_indices:
            v = mw@me.vertices[me.loops[li].vertex_index].co; x, y, s = v.x, v.z, S0-v.y; r = (1225+x*250 if n.z > 0 else 2466+abs(x)*250) if top else (830-y*250 if n.x > 0 else 2120-y*250); uv.data[li].uv = ((s+.6)*250/4096, 1-r/4096)
bpy.context.view_layer.update()
for o in list(bpy.data.objects):
    if o.type == 'MESH': atlas(o)
shade(BODY, 30); wn = BODY.modifiers.new('WeightedNormal', 'WEIGHTED_NORMAL'); wn.keep_sharp = True; wn.weight = 60
# ---------------------------------------------------------------- rig: root, animation (1 gear down .. 100 gear up)
root = bpy.data.objects.new('F16_Root', None); SC.collection.objects.link(root); root.empty_display_size = 2
for o in list(bpy.data.objects):
    if o.parent is None and o is not root: o.parent = root
SC.frame_start, SC.frame_end = 1, 140; SC.render.fps = 30
def key(o, f, rot_=None): o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = rot_ or (1, 0, 0, 0); o.keyframe_insert('rotation_quaternion', frame=f)
bv = lambda p: Vector((p[0], -p[2], p[1]))  # direction (x,y,s) -> Blender
from mathutils import Quaternion as Q
key(nl, 25); key(nl, 95, Q(bv((1, 0, 0)), radians(-96) if False else 0)); nd1, nd2 = bv(np.array(NW)-np.array(NT)).normalized(), bv((0, -.03, 1)).normalized(); key(nl, 95, nd1.rotation_difference(nd2)); key(nst, 25); key(nst, 80, Q(nd1, radians(90)))
for sf, (lg, ax, TR, AX, WC, sg) in MG.items():
    d1 = bv(np.array(AX)-np.array(TR)).normalized(); d2 = bv((-sg*.09, -.10, -1.)).normalized(); q = d1.rotation_difference(d2); key(lg, 25); n = 8
    for k in range(1, n+1): key(lg, 25+70*k/n, Q().slerp(q, sm(k/n, 0, 1)))
    want = Q(bv((0, 0, 1)), 0); axl = bv((sg, 0, 0)); tgt = bv((0, 1, 0)); cur = q@axl; r2 = cur.rotation_difference(tgt); loc = q.inverted()@r2@q; key(ax, 25)
    for k in range(1, n+1): key(ax, 25+70*k/n, Q().slerp(loc, sm(k/n, .1, .95)))
ay = bv((0, 0, 1))
for o, a, f0, f1 in ((DN, 98, 100, 122), (DM['R'][0], 86, 100, 124), (DM['L'][0], -86, 100, 124), (DM['R'][1], -78, 100, 124), (DM['L'][1], 78, 100, 124)): key(o, f0, Q(ay, radians(a))); key(o, f1); key(o, 1, Q(ay, radians(a)))
for ob, a in ((LEF[0], 0),): pass
log('objects', len([o for o in bpy.data.objects if o.type == 'MESH']), 'polys', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'))
if __name__ == '__main__':
    for o in list(bpy.data.objects):
        if o.name.startswith('_'): bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/f16.blend' if LOD == 0 else f'{HERE}/tex/_lod{LOD}.blend', compress=True, relative_remap=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True); log('saved')
