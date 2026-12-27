"""Builds the F-22A (python3 f22/build.py). New airframe, canopy, surfaces, doors; cockpit, pilot and gear legs are
re-used from the F-16 file (tex/_lod1.blend) and re-fitted. Writes tex/_f22.blend."""
import sys, os, ast, bpy
H = os.path.dirname(os.path.abspath(__file__)); R_ = os.path.dirname(H); sys.path[:0] = [H, R_]
bpy.ops.wm.open_mainfile(filepath=f'{R_}/tex/_lod1.blend')
import lib; from lib import *; import rshape as K; from rshape import *
lib.S0 = K.S0; from mathutils import Quaternion as Q
SC = bpy.context.scene; C_ = bpy.data.collections; AIR, CTRL, COCK, ENGC, GEAR = [C_[n] for n in ('Airframe', 'Control_Surfaces', 'Cockpit', 'Engine', 'Landing_Gear')]
SC.frame_set(1); O = bpy.data.objects; mt = lambda n: bpy.data.materials[n]
for o in list(O):
    n = o.name
    if n.startswith(('Airframe', 'LE_Flap', 'Flaperon', 'Stabilator', 'Rudder', 'Speedbrake', 'Pitot', 'Radome', 'AoA', 'Antennas', 'Nav_', 'Strobe', 'Refuel', 'Canopy', 'Bay_Str', 'AIM', 'Pylon', 'Rail', 'Inboard', 'Afterburner', 'Fan_Face', 'Gun')) and not n.startswith('Rudder_Pedals') or 'Door' in n: O.remove(o)
root = O['F16_Root']; root.name = 'F22_Root'
M = lambda n, c, r=.5, m=0.: (lambda x: (setattr(x, 'use_nodes', True), [x.node_tree.nodes['Principled BSDF'].inputs[k].__setattr__('default_value', v) for k, v in (('Base Color', (*c, 1)), ('Roughness', r), ('Metallic', m))], x)[-1])(bpy.data.materials.new(n))
def skin(tag):
    m = M(f'KSkin_{tag}', (.4, .4, .4), .46); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    for n, nc in (('base', 0), ('normal', 1)):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{R_}/tex/r_{n}_{tag}.png')
        if nc: t.image.colorspace_settings.name = 'Non-Color'; q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal'])
        else: nt.links.new(t.outputs[0], b.inputs['Base Color'])
    return m
SA, SB = skin('A'), skin('B'); SK = [SA, SB]; BLK, BAY, DGR, FRM, GLS, STEEL, HOT = [mt(n) for n in ('Black_Matte', 'Bay_White', 'Cockpit_Grey', 'Canopy_Frame', 'Canopy_Glass', 'Steel', 'Heat_Metal')]; INT = M('Intake_Dark', (.10, .105, .11), .6); LIPM = M('Lip_Edge', (.13, .14, .15), .5)
# ---------------------------------------------------------------- airframe
ST = [0, .03, .08, .15, .25, .4, .6, .85, 1.15, 1.5, 1.9, 2.2, 2.44]+list(np.linspace(2.55, 5.9, 38))+list(np.linspace(6.2, 8.6, 9))
def fore_ring(s):
    W, yc, d, e = WF(s), YC(s), DF(s), ELOW; xs = W*np.sin(np.linspace(0, 1, 28)*pi/2)**.85
    R = [(x, fore(x, s), s) for x in xs]; lo = [(W*max(sin(a), 0)**(2/e), yc-d*max(cos(a), 0)**(2/e), s) for a in np.linspace(pi/2, 0, 20)[1:]]
    r = R+lo; return r+[(-x, y, z) for x, y, z in r[-2:0:-1]]
BODY = add('Airframe', *grid([fore_ring(s) for s in ST], True, 'fan', 'fan'), mats=SK, coll=AIR)
SN = list(np.linspace(LIP, 8.6, 22))+list(np.linspace(9, 15.72, 24)); N = grid([nac(s) for s in SN], True, 'fan', 'fan')
for p in (N, mir(N)): boolean(BODY, add('n', *p, mats=SK), 'UNION')
boom = grid([[(x0+(x1-x0)*(.5+.5*sgn(cos(a))*abs(cos(a))**.6), yy+h*sgn(sin(a))*abs(sin(a))**.8, s) for a in np.linspace(0, 2*pi, 25)[:-1]] for s, x0, x1, yy, h in ((13.4, 1.45, 1.85, .02, .05), (14.6, 1.32, 1.98, -.04, .26), (15.9, 1.31, 2.02, -.08, .28), (17.0, 1.32, 2.0, -.08, .18), (17.5, 1.40, 1.9, -.08, .05))], True, 'fan', 'fan')
for p in (boom, mir(boom)): boolean(BODY, add('n', *p, mats=SK), 'UNION')
qd = lambda x0, x1, y0, y1, s: [(x0, y0, s), (x1, y0, s), (x1, y1, s), (x0, y1, s)]
spike = grid([qd(-.10, .10, -.42, .22, 15.2), qd(-.09, .09, -.34, .12, 16.4), qd(-.02, .02, -.17, -.10, 17.75)], True, 'fan', 'fan'); boolean(BODY, add('n', *spike, mats=SK), 'UNION')
print('union', len(BODY.data.polygons))
# intake tunnels, engine tubes, cockpit well, gear bays
SA_, SB_ = 5.1, 9.2
def tun(s):
    if s <= SA_: return nac(s, .045)
    k = sm(s, SA_, SB_); A = np.array(nac(SA_, .045)); m = (A.max(0)+A.min(0))/2; a0 = [atan2((p[1]-m[1])/1.4, (p[0]-m[0])/.8) for p in A]
    return [(p[0]*(1-k)+(ENG+.46*cos(a))*k, p[1]*(1-k)+(-.36+.46*sin(a))*k, s+(p[2]-SA_)*(1-k)) for p, a in zip(A, a0)]
T = grid([[(p[0], p[1], p[2]-.12) for p in nac(LIP, .045)]]+[tun(s) for s in np.linspace(LIP+.02, SA_, 3)]+[tun(s) for s in np.linspace(5.4, SB_, 12)], True, 'fan', 'fan')
for p in (T, mir(T)): boolean(BODY, add('t', *p, mats=[INT]))
CER = M('Nozzle_Ceramic_2D', (.34, .31, .27), .7); NX0, NX1 = .115, 1.225
for sg in (1, -1): p = grid([qd(NX0, NX1, -.42, .16, s) for s in (14.1, 15.9)], True, 'fan', 'fan'); boolean(BODY, add('c', *(p if sg > 0 else mir(p)), mats=[CER]))
SS = np.linspace(2.60, 5.60, 40); ol = [(XSL(s)-.004, s) for s in SS]; ol += [(-x, s) for x, s in ol[::-1]]
def prism(o, y0, y1): return grid([[(x, y, s) for x, s in o] for y in (y0, y1)], True, 'fan', 'fan')
boolean(BODY, add('c', *prism(ol, .50, 3.), mats=[DGR]))
pit = [(CW_, s) for CW_, s in ((min(XSL(s)-.05, .455), s) for s in np.linspace(2.92, 5.02, 16))]; boolean(BODY, add('c', *prism(pit+[(-x, s) for x, s in pit[::-1]], -.14+CDY, 3.), mats=[DGR]))
YBAY = .05; rect = lambda x0, x1, s0, s1: [(x0, s0), (x1, s0), (x1, s1), (x0, s1)]
NB = (-.33, .33, 5.12, 6.80); MB = (.035, 1.10, 9.39, 11.27); MA = (.035, 1.10, 11.27, 12.29)
boolean(BODY, add('c', *prism(rect(*NB), -2, -.42), mats=[BAY]))
for sg in (1, -1):
    p = prism(rect(.035, 1.10, 9.39, 12.29), -2, YBAY); boolean(BODY, add('c', *(p if sg > 0 else mir(p)), mats=[BAY]))
bm = bmesh.new(); bm.from_mesh(BODY.data); print('airframe', len(bm.faces), 'vol', round(bm.calc_volume(), 1), 'open edges', sum(not e.is_manifold for e in bm.edges)); assert bm.calc_volume() > 30; bm.free()
def both(name, part, mats, hinge, col, **k):
    V, Fc = part[:2]; o = []
    for sg, sf in ((1, '_R'), (-1, '_L')): p = (V, Fc) if sg > 0 else mir((V, Fc)); o.append(add(name+sf, *p, mats=mats, origin=(sg*hinge[0], hinge[1], hinge[2]), coll=col, **k))
    return o
UL, UF = .085, .78; XR, XL0, XF0, XF1, XA1, XE = 1.62, 2.75, 2.10, 4.52, 5.92, 6.62
F = lambda *a, **k: foil(*a, **k)[:2]
both('Wing', join(F(wsec(XR), wsec(XF0-.01), m=2, n=22), F(wsec(XF0-.02), wsec(XL0-.008), m=2, n=18, u1=UF-.002), F(wsec(XL0-.02), wsec(XA1+.01), m=10, n=16, u0=UL+.002, u1=UF-.002), F(wsec(XA1), wsec(XE), m=3, n=16, u0=UL+.002), F(wsec(XE-.004), wsec(XT), m=1, n=16)), SK, (0, 0, 0), AIR)
hy = lambda x: wsec(x)['le'][1]
both('LE_Flap', F(wsec(XL0), wsec(XE-.012), m=8, n=8, u1=UL), SK, (XL0, hy(XL0), wle(XL0)+UL*wch(XL0)), CTRL)
both('Flaperon', F(wsec(XF0+.002), wsec(XF1-.006), m=6, n=8, u0=UF, u1=1), SK, (XF0, hy(XF0), wle(XF0)+UF*wch(XF0)), CTRL)
both('Aileron', F(wsec(XF1+.01), wsec(XA1-.004), m=5, n=8, u0=UF, u1=1), SK, (XF1, hy(XF1), wle(XF1)+UF*wch(XF1)), CTRL)
fu = np.array([2.55, -1.49, 0]); fu = tuple(fu/np.linalg.norm(fu)); RU, R0, R1 = .62, .12, .97
both('Fin', join(F(fin(-.14), fin(R0), m=3, n=20, up=fu), F(fin(R0-.004), fin(R1+.004), m=8, n=16, u1=RU-.003, up=fu), F(fin(R1), fin(1), m=1, n=18, up=fu)), SK, (0, 0, 0), AIR)
h = fin(R0); both('Rudder', F(fin(R0+.004), fin(R1-.004), m=6, n=8, u0=RU, u1=1, up=fu), SK, (h['le'][0], h['le'][1], h['le'][2]+RU*h['c']), CTRL)
both('Stabilator', join(F(stab(2.05), stab(2.83), m=3, n=20), F(stab(2.83), stab(3.05), m=1, n=20), F(stab(3.05), stab(4.40), m=6, n=20), F(stab(4.40), stab(4.44), m=1, n=20), cyl((2.0, -.06, 17.0), .07, .2, 'x', 16)), SK, (2.0, -.06, 17.0), CTRL)
# two-dimensional vectoring nozzles: upper and lower flaps with sawtooth trailing edges, fixed side walls
NZ = M('Nozzle_Flap_Metal', (.20, .185, .17), .42, .75); XC, HX = (NX0+NX1)/2, (NX1-NX0)/2-.006
def flap(yo0, yo1, yi0, yi1):
    X = np.linspace(-1, 1, 21); S = np.linspace(0, 1, 9); en = lambda u: 16.86-.40*abs(u); s0 = 15.66
    row = lambda u, a, b: [(XC+u*HX, a+(b-a)*t**1.25, s0+(en(u)-s0)*t) for t in S]; return grid([row(u, yo0, yo1)+row(u, yi0, yi1)[::-1] for u in X], True, 'fan', 'fan')
both('Vector_U', flap(.275, .0, .165, -.025), [NZ], (XC, .20, 15.70), ENGC); both('Vector_D', flap(-.535, -.265, -.425, -.24)[::1], [NZ], (XC, -.46, 15.70), ENGC)
for o in O:
    if o.name.startswith('Vector_D'): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
side = lambda x0, x1: grid([qd(x0, x1, -.545, .285, 15.6), qd(x0, x1, -.40, .13, 16.3), qd(x0+.01, x1-.01, -.24, -.03, 16.55)], True, 'fan', 'fan')
for nm, a, b in (('Nozzle_Side_O', NX1, NX1+.085), ('Nozzle_Side_I', NX0-.06, NX0)): both(nm, side(a, b), [NZ], (0, 0, 0), ENGC)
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
add('Canopy_Glass', *shell(glass(2.61, 5.59, 54, .002)), mat=GLS, coll=COCK, smooth=60)
def arch(s, w, off=.006, lean=0): A, B_ = glass(s-w/2, s-w/2+1e-4, 2, off)[0], glass(s+w/2, s+w/2+1e-4, 2, off)[0]; return grid([[a, b, (b[0]*.95, b[1]-.03, b[2]), (a[0]*.95, a[1]-.03, a[2])] for a, b in zip(A, B_)], True, 'fan', 'fan')

path = [(XSL(s), s) for s in np.linspace(5.60, 2.60, 80)]+[(-XSL(s), s) for s in np.linspace(2.60, 5.60, 80)]
add('Canopy_Sill', *tube([(x, fore(x, s)+.004, s) for x, s in path], .026, 8, flat=.55), mat=FRM, coll=COCK)
def dome(c, r): return move(grid([[(r*sin(t)*cos(a), r*.5*cos(t), 1.6*r*sin(t)*sin(a)) for a in np.linspace(0, 2*pi, 13)[:-1]] for t in np.linspace(.1, pi-.1, 7)], True, 'fan', 'fan'), *c)
for sg, n, m in ((1, 'R', 'Nav_Green'), (-1, 'L', 'Nav_Red')): add(f'Nav_Tip_{n}', *dome((sg*6.70, hy(6.7), wle(6.7)+.35), .04), mat=mt(m), coll=AIR); add(f'Nav_Tail_{n}', *dome((sg*1.65, -.08, 17.50), .035), mat=mt('Nav_White'), coll=AIR)
add('Lip_Edges', *join(*[p if sg > 0 else mir(p) for sg in (1, -1) for p in (tube([(x, y, s-.004) for x, y, s in (lambda q: q+q[:1])(nac(LIP, .02))], .022, 6),)]), mat=LIPM, coll=AIR)
# ---------------------------------------------------------------- re-fitted F-16 parts. World shift: (x, y, s) -> Blender (x, -ds, y)
dS0 = K.S0-9.0
def shift(o, dx, dy, ds): o.location += Vector((dx, dS0-ds, dy))
for o in list(COCK.objects):
    if not o.name.startswith('Canopy'): shift(o, 0, CDY, CDS)
for o in list(ENGC.objects):
    if not o.name.startswith(('Vector_', 'Nozzle_Side')): O.remove(o)
nl = O['Nose_Gear']; nl.location = B((0, -.71, 5.43)); nl.scale = (1.303,)*3
for sg, sf in ((1, 'R'), (-1, 'L')): e = O['Main_Gear_'+sf]; e.location = B((sg*.60, -.326, 11.60)); e.scale = (1.35,)*3
def key(o, f, r=None): o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = r or (1, 0, 0, 0); o.keyframe_insert('rotation_quaternion', frame=f)
ay = Vector((0, -1, 0))
def door(name, x0, x1, s0, s1, hx, a):
    y = lambda x, s: YC(s)-DF(s)*max(1-min(abs(x)/WF(s), 1)**ELOW, 0)**(1/ELOW) if s1 < 8 else YB(s); S = np.linspace(s0+.008, s1-.008, 6); X = np.linspace(x0+.006, x1-.006, 7); r = [[(x, y(x, s)-.003, s) for x in X]+[(x, y(x, s)+.03, s) for x in X[::-1]] for s in S]
    o = add(name, *grid(r, True, 'fan', 'fan'), mats=SK, coll=GEAR, origin=(hx, y(hx, (s0+s1)/2), (s0+s1)/2)); q = Q(ay, radians(a)); key(o, 1, q); key(o, 98, q); key(o, 124)
door('Nose_Gear_Door_R', 0, .33, *NB[2:], .33, 84); door('Nose_Gear_Door_L', -.33, 0, *NB[2:], -.33, -84)
door('Main_Gear_Door_R', *MB, 1.10, 84); door('Main_Gear_Door_L', -MB[1], -MB[0], *MB[2:], -1.10, -84); door('Main_Gear_Aft_Door_R', *MA, .04, -80); door('Main_Gear_Aft_Door_L', -MA[1], -MA[0], *MA[2:], -.04, 80)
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
        n = p.normal; cs_ = K.S0-(mw@p.center).y; spine = o is BODY and False; A_ = abs(n.z) > (.80 if o is BODY and n.z < 0 else .62) and not fn; p.material_index = ia if A_ else ib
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
NEW = ('Airframe', 'Wing', 'Vector', 'Nozzle_Side', 'Flaperon', 'Aileron', 'Fin', 'Rudder_R', 'Rudder_L', 'Stabilator', 'Canopy', 'EO_', 'Lip_', 'Nav_')
for o in O:
    if o.name.startswith(NEW) or 'Door' in o.name: o['keep'] = 1
SC.frame_set(1); bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{R_}/tex/_f22.blend', compress=True); print('saved', sum(len(o.data.polygons) for o in O if o.type == 'MESH'))
