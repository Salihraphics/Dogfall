"""Builds the KAAN (python3 kaan/build.py). New airframe, canopy, surfaces, doors; cockpit, pilot, F110 nozzles and gear legs are
re-used from the F-16 file (tex/_lod1.blend) and re-fitted. Writes tex/_kaan.blend."""
import sys, os, ast, bpy
H = os.path.dirname(os.path.abspath(__file__)); R_ = os.path.dirname(H); sys.path[:0] = [H, R_]
bpy.ops.wm.open_mainfile(filepath=f'{R_}/tex/_lod1.blend')
import lib; from lib import *; import kshape as K; from kshape import *
lib.S0 = K.S0; from mathutils import Quaternion as Q
SC = bpy.context.scene; C_ = bpy.data.collections; AIR, CTRL, COCK, ENGC, GEAR = [C_[n] for n in ('Airframe', 'Control_Surfaces', 'Cockpit', 'Engine', 'Landing_Gear')]
SC.frame_set(1); O = bpy.data.objects; mt = lambda n: bpy.data.materials[n]
for o in list(O):
    n = o.name
    if n.startswith(('Airframe', 'LE_Flap', 'Flaperon', 'Stabilator', 'Rudder', 'Speedbrake', 'Pitot', 'Radome', 'AoA', 'Antennas', 'Nav_', 'Strobe', 'Refuel', 'Canopy', 'Bay_Str', 'AIM', 'Pylon', 'Rail', 'Inboard', 'Afterburner', 'Fan_Face', 'Gun')) and not n.startswith('Rudder_Pedals') or 'Door' in n: O.remove(o)
root = O['F16_Root']; root.name = 'KAAN_Root'
M = lambda n, c, r=.5, m=0.: (lambda x: (setattr(x, 'use_nodes', True), [x.node_tree.nodes['Principled BSDF'].inputs[k].__setattr__('default_value', v) for k, v in (('Base Color', (*c, 1)), ('Roughness', r), ('Metallic', m))], x)[-1])(bpy.data.materials.new(n))
def skin(tag):
    m = M(f'KSkin_{tag}', (.4, .4, .4), .46); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    for n, nc in (('base', 0), ('normal', 1)):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{R_}/tex/k_{n}_{tag}.png')
        if nc: t.image.colorspace_settings.name = 'Non-Color'; q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal'])
        else: nt.links.new(t.outputs[0], b.inputs['Base Color'])
    return m
SA, SB = skin('A'), skin('B'); SK = [SA, SB]; BLK, BAY, DGR, FRM, GLS, STEEL, HOT = [mt(n) for n in ('Black_Matte', 'Bay_White', 'Cockpit_Grey', 'Canopy_Frame', 'Canopy_Glass', 'Steel', 'Heat_Metal')]; INT = M('Intake_Dark', (.10, .105, .11), .6); LIPM = M('Lip_Edge', (.13, .14, .15), .5)
# ---------------------------------------------------------------- airframe
ST = [0, .03, .08, .15, .25, .4, .6, .85, 1.15, 1.5, 1.9, 2.3, 2.7, 2.95, 3.1]+list(np.linspace(3.2, 6, 26))+list(np.linspace(6.3, 7.9, 6))
def fore_ring(s):
    W, yc, d = WF(s), YC(s), DF(s); t = np.linspace(0, 1, 26); xs = W*np.sin(t*pi/2)**.85; e = 1.55
    R = [(x, fore(x, s), s) for x in xs]; lo = [(W*sin(a)**(2/e) if a > 0 else 0, yc-d*max(cos(a), 0)**(2/e), s) for a in np.linspace(pi/2, 0, 18)[1:]]
    r = R+lo; return r+[(-x, y, z) for x, y, z in r[-2:0:-1]]
BODY = add('Airframe', *grid([fore_ring(s) for s in ST], True, 'fan', 'fan'), mats=SK, coll=AIR)
SN = list(np.linspace(4.7, 7.6, 16))+list(np.linspace(8, 17.75, 28)); N = grid([nac(s) for s in SN], True, 'fan', 'fan')
for p in (N, mir(N)): boolean(BODY, add('n', *p, mats=SK), 'UNION')
can = lathe([(.50, 13.2), (.60, 14.2), (.635, 15.6), (.625, 16.8), (.60, 17.72)], 48, cx=ENG, cy=.02)
for p in (can, mir(can)): boolean(BODY, add('n', *p, mats=SK), 'UNION')
boom = grid([[(x0+(x1-x0)*(.5+.5*sgn(cos(a))*abs(cos(a))**.6), -.02+h*sgn(sin(a))*abs(sin(a))**.7, s) for a in np.linspace(0, 2*pi, 25)[:-1]] for s, x0, x1, h in ((14.3, 1.5, 1.8, .05), (15.4, 1.48, 2.04, .20), (16.4, 1.46, 2.08, .28), (17.75, 1.44, 2.0, .25), (18.6, 1.52, 1.98, .17), (19.2, 1.66, 1.95, .05))], True, 'fan', 'fan')
for p in (boom, mir(boom)): boolean(BODY, add('n', *p, mats=SK), 'UNION')
print('union', len(BODY.data.polygons))
# intake tunnels, engine tubes, cockpit well, gear bays
def tun(s): 
    P = nac(s, .045+.0*s) if s < 5.3 else None
    if P: return P
    k = sm(s, 5.3, 7.6); A = np.array(nac(5.3, .045)); c = np.array([ENG, -.10]); ang = np.linspace(0, 2*pi, len(A)+1)[:-1]; a0 = atan2(A[0, 1]-A[:, 1].mean(), A[0, 0]-A[:, 0].mean())
    m = A.mean(0); cc = [(c[0]+.46*cos(a0-q), c[1]+.46*sin(a0-q)) for q in ang]; return [(p[0]*(1-k)+q[0]*k, p[1]*(1-k)+q[1]*k, p[2]*(1-k)-5.3*(1-k)*0+s*k+(s-5.3)*(1-k)) for p, q in zip(A, cc)]
T = grid([[(p[0], p[1], p[2]-.12) for p in nac(4.7, .045)]]+[tun(s) for s in np.linspace(4.72, 5.3, 4)]+[tun(s) for s in np.linspace(5.5, 7.6, 9)], True, 'fan', 'fan')
for p in (T, mir(T)): boolean(BODY, add('t', *p, mats=[INT]))
for sg in (1, -1): boolean(BODY, add('c', *lathe([(.555, 12.3+DS), (.555, 14.2+DS)], 48, cx=sg*ENG, cy=.02), mats=[BLK]))
SS = np.linspace(3.17, 5.72, 34); ol = [(XSL(s)-.004, s) for s in SS]; ol += [(-x, s) for x, s in ol[::-1]]
def prism(o, y0, y1): return grid([[(x, y, s) for x, s in o] for y in (y0, y1)], True, 'fan', 'fan')
boolean(BODY, add('c', *prism(ol, 1.0, 3.), mats=[DGR]))
pit = [(CW_, s) for CW_, s in ((min(XSL(s)-.05, .455), s) for s in np.linspace(3.5, 5.62, 16))]; boolean(BODY, add('c', *prism(pit+[(-x, s) for x, s in pit[::-1]], -.14+CDY, 3.), mats=[DGR]))
YBAY = -.12; rect = lambda x0, x1, s0, s1: [(x0, s0), (x1, s0), (x1, s1), (x0, s1)]
NB = (-.36, .36, 5.42, 7.15); MB = (.035, 1.24, 10.05, 11.93); MA = (.035, 1.24, 11.93, 12.95)
boolean(BODY, add('c', *prism(rect(*NB), -2, -.42), mats=[BAY]))
for sg in (1, -1):
    p = prism(rect(.035, 1.24, 10.05, 12.95), -2, YBAY); boolean(BODY, add('c', *(p if sg > 0 else mir(p)), mats=[BAY]))
bm = bmesh.new(); bm.from_mesh(BODY.data); print('airframe', len(bm.faces), 'vol', round(bm.calc_volume(), 1), 'open edges', sum(not e.is_manifold for e in bm.edges)); assert bm.calc_volume() > 35; bm.free()
def both(name, part, mats, hinge, col, **k):
    V, Fc = part[:2]; o = []
    for sg, sf in ((1, '_R'), (-1, '_L')): p = (V, Fc) if sg > 0 else mir((V, Fc)); o.append(add(name+sf, *p, mats=mats, origin=(sg*hinge[0], hinge[1], hinge[2]), coll=col, **k))
    return o
UL, UF = .10, .80; XR, XL0, XF0, XF1, XA1, XE = 1.95, 2.62, 2.40, 4.42, 6.20, 6.66
F = lambda *a, **k: foil(*a, **k)[:2]
both('Wing', join(F(wsec(XR), wsec(XF0-.01), m=2, n=22), F(wsec(XF0-.02), wsec(XL0-.008), m=1, n=16, u1=UF-.002), F(wsec(XL0-.02), wsec(XA1+.01), m=10, n=14, u0=UL+.002, u1=UF-.002), F(wsec(XA1), wsec(XE), m=2, n=14, u0=UL+.002), F(wsec(XE-.004), wsec(XT), m=1, n=16)), SK, (0, 0, 0), AIR)
both('LE_Flap', F(wsec(XL0), wsec(XE-.012), m=8, n=8, u1=UL), SK, (XL0, 0, wle(XL0)+UL*wch(XL0)), CTRL)
both('Flaperon', F(wsec(XF0+.002), wsec(XF1-.006), m=6, n=8, u0=UF, u1=1), SK, (XF0, 0, wle(XF0)+UF*wch(XF0)), CTRL)
both('Aileron', F(wsec(XF1+.006), wsec(XA1-.004), m=5, n=8, u0=UF, u1=1), SK, (XF1, 0, wle(XF1)+UF*wch(XF1)), CTRL)
fu = np.array([2.40, -1.12, 0]); fu = tuple(fu/np.linalg.norm(fu)); RU, R0, R1 = .70, .14, .90
both('Fin', join(F(fin(-.12), fin(R0), m=3, n=20, up=fu), F(fin(R0-.004), fin(R1+.004), m=7, n=16, u1=RU-.003, up=fu), F(fin(R1), fin(1), m=2, n=18, up=fu)), SK, (0, 0, 0), AIR)
h = fin(R0); both('Rudder', F(fin(R0+.004), fin(R1-.004), m=6, n=8, u0=RU, u1=1, up=fu), SK, (h['le'][0], h['le'][1], h['le'][2]+RU*h['c']), CTRL)
both('Stabilator', join(F(stab(0), stab(1), m=8, n=20), cyl((2.0, -.02, 17.95), .06, .16, 'x', 16)), SK, (2.0, -.02, 17.95), CTRL)
# ---------------------------------------------------------------- canopy, sensors, lights
def glass(s0, s1, n, off=0., m=36):
    R = []
    for s in np.linspace(s0, s1, n):
        w = XSL(s); t = np.linspace(-1, 1, 401); xs = t*w; ys = np.array([fore(x, s) for x in xs]); L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]); q = np.linspace(0, L[-1], m); R.append([(float(np.interp(a, L, xs)), float(np.interp(a, L, ys))+off, s) for a in q])
    return R
def shell(o, t=.012):
    i = [[(x*(1-t/max(abs(r[0][0]), .1)), y-t, s) for x, y, s in r] for r in o]; ns, na = len(o), len(o[0]); V = [p for r in o for p in r]+[p for r in i for p in r]; k = ns*na; F_ = []
    for a in range(ns-1):
        for b in range(na-1): q = a*na+b; F_ += [(q, q+1, q+na+1, q+na), (k+q, k+q+na, k+q+na+1, k+q+1)]
    E = list(range(na))+[a*na+na-1 for a in range(1, ns)]+[(ns-1)*na+b for b in range(na-2, -1, -1)]+[a*na for a in range(ns-2, 0, -1)]; return V, F_+[(a, b, b+k, a+k) for a, b in zip(E, E[1:]+E[:1])]
add('Canopy_Glass', *shell(glass(3.19, 5.71, 40, .002)), mat=GLS, coll=COCK, smooth=60)
def arch(s, w, off=.006, lean=0): A, B_ = glass(s-w/2, s-w/2+1e-4, 2, off)[0], glass(s+w/2, s+w/2+1e-4, 2, off)[0]; return grid([[a, b, (b[0]*.95, b[1]-.03, b[2]), (a[0]*.95, a[1]-.03, a[2])] for a, b in zip(A, B_)], True, 'fan', 'fan')
add('Canopy_Bow', *join(arch(4.06, .055), arch(5.70, .07)), mat=FRM, coll=COCK, smooth=45)
path = [(XSL(s), s) for s in np.linspace(5.71, 3.18, 60)]+[(-XSL(s), s) for s in np.linspace(3.18, 5.71, 60)]
add('Canopy_Sill', *tube([(x, fore(x, s)+.004, s) for x, s in path], .021, 8, flat=.55), mat=FRM, coll=COCK)
gem = lambda c, r, hh: grid([[(c[0]+r*k*cos(a), c[1]+y, c[2]+r*1.3*k*sin(a)) for a in np.arange(6)*pi/3+pi/6] for k, y in ((1.15, .06), (1, 0), (.72, -hh*.8), (.45, -hh))], True, 'fan', 'fan')
GOLD = M('EO_Window', (.55, .36, .10), .12, .7); add('EO_Belly', *gem((0, YC(3.95)-DF(3.95)+.02, 3.95), .24, .17), mat=GOLD, coll=AIR, smooth=10)
add('EO_Nose', *move(xf(ell_ := grid([[(.10*sin(t)*cos(a), .10*cos(t), .13*sin(t)*sin(a)) for a in np.linspace(0, 2*pi, 17)[:-1]] for t in np.linspace(.1, pi-.1, 10)], True, 'fan', 'fan'), lambda v: v), 0, fore(0, 2.82)+.0, 2.82), mat=GOLD, coll=AIR)
def dome(c, r): return move(grid([[(r*sin(t)*cos(a), r*.5*cos(t), 1.6*r*sin(t)*sin(a)) for a in np.linspace(0, 2*pi, 13)[:-1]] for t in np.linspace(.1, pi-.1, 7)], True, 'fan', 'fan'), *c)
for sg, n, m in ((1, 'R', 'Nav_Green'), (-1, 'L', 'Nav_Red')): add(f'Nav_Tip_{n}', *dome((sg*6.62, .02, wle(6.62)+.35), .04), mat=mt(m), coll=AIR); add(f'Nav_Tail_{n}', *dome((sg*1.80, 0, 19.2), .035), mat=mt('Nav_White'), coll=AIR)
add('Lip_Edges', *join(*[p if sg > 0 else mir(p) for sg in (1, -1) for p in (tube([(x, y, s-.004) for x, y, s in (lambda q: q+q[:1])(nac(4.7, .02))], .022, 6),)]), mat=LIPM, coll=AIR)
# ---------------------------------------------------------------- re-fitted F-16 parts. World shift: (x, y, s) -> Blender (x, -ds, y)
dS0 = K.S0-9.0
def shift(o, dx, dy, ds): o.location += Vector((dx, dS0-ds, dy))
for o in list(COCK.objects):
    if not o.name.startswith('Canopy'): shift(o, 0, CDY, CDS)
for o in list(ENGC.objects):
    c = o.copy(); c.data = o.data.copy(); ENGC.objects.link(c); c.name = o.name+'_2'; c.parent = o.parent; shift(o, ENG, 0, DS); shift(c, -ENG, 0, DS)
nl = O['Nose_Gear']; nl.location = B((0, -.72, 5.72)); nl.scale = (1.49,)*3
for sg, sf in ((1, 'R'), (-1, 'L')): e = O['Main_Gear_'+sf]; e.location = B((sg*.60, -.526, 12.26)); e.scale = (1.35,)*3
def key(o, f, r=None): o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = r or (1, 0, 0, 0); o.keyframe_insert('rotation_quaternion', frame=f)
ay = Vector((0, -1, 0))
def door(name, x0, x1, s0, s1, hx, a):
    y = lambda s: YB(s); S = np.linspace(s0+.008, s1-.008, 6); r = [[(x0+.006, y(s)-.002, s), (x1-.006, y(s)-.002, s), (x1-.006, y(s)+.03, s), (x0+.006, y(s)+.03, s)] for s in S]
    o = add(name, *grid(r, True, 'fan', 'fan'), mats=SK, coll=GEAR, origin=(hx, y((s0+s1)/2), (s0+s1)/2)); q = Q(ay, radians(a)); key(o, 1, q); key(o, 98, q); key(o, 124)
door('Nose_Gear_Door_R', 0, .36, *NB[2:], .36, 84); door('Nose_Gear_Door_L', -.36, 0, *NB[2:], -.36, -84)
door('Main_Gear_Door_R', *MB, 1.24, 84); door('Main_Gear_Door_L', -MB[1], -MB[0], *MB[2:], -1.24, -84); door('Main_Gear_Aft_Door_R', *MA, .04, -80); door('Main_Gear_Aft_Door_L', -MA[1], -MA[0], *MA[2:], -.04, 80)
# ---------------------------------------------------------------- atlas mapping: A = plan views, B = side views (see kskin.py)
PX = 195
bpy.context.view_layer.update()
for o in list(O):
    if o.type != 'MESH' or not o.data.materials: continue
    me = o.data; nm = [m.name for m in me.materials]
    if 'KSkin_A' not in nm: continue
    ia, ib = nm.index('KSkin_A'), nm.index('KSkin_B'); uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); mw = o.matrix_world; fn = o.name.startswith(('Fin', 'Rudder'))
    for p in me.polygons:
        if p.material_index not in (ia, ib): continue
        n = p.normal; cs_ = K.S0-(mw@p.center).y; spine = o is BODY and 5.8 < cs_ < 9 and (mw@p.center).z > .72; A_ = abs(n.z) > (.93 if spine else .62) and not fn; p.material_index = ia if A_ else ib
        for li in p.loop_indices:
            v = mw@me.vertices[me.loops[li].vertex_index].co; x, y, s = v.x, v.z, K.S0-v.y; r = (1360+x*PX if n.z > 0 else 2740+abs(x)*PX) if A_ else (640-y*PX if n.x > 0 else 1570-y*PX); uv.data[li].uv = ((s+.2)*PX/4096, 1-r/(4096 if A_ else 2048))
shade(BODY, 30); wn = BODY.modifiers.new('WN', 'WEIGHTED_NORMAL'); wn.keep_sharp = True; wn.weight = 60
for o in O:
    if o.parent is None and o is not root: o.parent = root
for sfr, g in ((1, 'down'), (124, 'up')):
    SC.frame_set(sfr); P = {}
    for o in O:
        if o.type == 'MESH' and o.name.startswith(('Nose_', 'Main_')) and 'Door' not in o.name:
            V = np.array([o.matrix_world@v.co for v in o.data.vertices]); k = o.name[:4]; a = P.setdefault(k, [np.full(3, 9e9), np.full(3, -9e9)]); a[0] = np.minimum(a[0], V.min(0)); a[1] = np.maximum(a[1], V.max(0))
    for k, (a, b) in P.items(): print(g, k, 'x', a[0].round(2), b[0].round(2), 'y', a[2].round(3), b[2].round(2), 's', (K.S0-b[1]).round(2), (K.S0-a[1]).round(2))
NEW = ('Airframe', 'Wing', 'LE_Flap', 'Flaperon', 'Aileron', 'Fin', 'Rudder_R', 'Rudder_L', 'Stabilator', 'Canopy', 'EO_', 'Lip_', 'Nav_')
for o in O:
    if o.name.startswith(NEW) or 'Door' in o.name: o['keep'] = 1
SC.frame_set(1); bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{R_}/tex/_kaan.blend', compress=True); print('saved', sum(len(o.data.polygons) for o in O if o.type == 'MESH'))
