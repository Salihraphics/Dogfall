import bpy, bmesh, numpy as np, os
from mathutils import Vector, Matrix
from shape import *
HERE = os.path.dirname(os.path.abspath(__file__))
B = lambda p: (p[0], S0-p[2], p[1])          # (x, y_up, s) -> Blender (X right, Y forward, Z up)
def add(name, V, Fc, mat=0, origin=None, coll=None, closed=True, smooth=32, fm=None, mats=None):
    me = bpy.data.meshes.new(name); me.from_pydata([B(v) for v in V], [], [tuple(f) for f in Fc]); bm = bmesh.new(); bm.from_mesh(me)
    if fm is not None:
        bm.faces.ensure_lookup_table()
        for f, m in zip(bm.faces, fm): f.material_index = m
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    if closed: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o)
    for m in (mats or ([mat] if mat else [])): me.materials.append(m)
    shade(o, smooth)
    if origin is not None: set_origin(o, origin)
    return o
def set_origin(o, p): q = Vector(B(p)); o.data.transform(Matrix.Translation(o.matrix_world.translation-q)); o.location = q; bpy.context.view_layer.update()
def shade(o, ang=32):
    o.data.polygons.foreach_set('use_smooth', [True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=radians(ang))
def grid(rows, closed=True, cap0=None, cap1=None, off=0):
    """rows[m][n] -> verts, quads. caps: 'strip' (airfoil), 'fan', None"""
    m, n = len(rows), len(rows[0]); V = [p for r in rows for p in r]; Fc = []
    for i in range(m-1):
        for j in range(n if closed else n-1): a, b = i*n+j, i*n+(j+1) % n; Fc.append((a, b, b+n, a+n))
    for i, c in ((0, cap0), (m-1, cap1)):
        o = i*n
        if c == 'strip':
            a, b = 0, n-1
            while b-a >= 3: Fc.append((o+a, o+a+1, o+b-1, o+b)); a += 1; b -= 1
            if b-a == 2: Fc.append((o+a, o+a+1, o+b))
        elif c == 'fan': k = len(V); V.append(tuple(np.mean(rows[i], 0))); Fc += [(o+j, o+(j+1) % n, k) for j in range(n)]
    return V, Fc
def join(*parts):
    V, Fc = [], []
    for v, f in parts: k = len(V); V += list(v); Fc += [tuple(i+k for i in q) for q in f]
    return V, Fc
def mir(p): return [(-v[0], v[1], v[2]) for v in p[0]], [tuple(reversed(f)) for f in p[1]]
def xf(p, fn): return [fn(v) for v in p[0]], p[1]
def move(p, x=0, y=0, s=0): return xf(p, lambda v: (v[0]+x, v[1]+y, v[2]+s))
def rot(p, axis, a, c=(0, 0, 0)):
    R = np.array(Matrix.Rotation(a, 3, Vector(axis))); c = np.array(c); return xf(p, lambda v: tuple(R@(np.array(v)-c)+c))
def ring(r, n, z, cx=0, cy=0, ph=0): return [(cx+r*sin(2*pi*j/n+ph), cy+r*cos(2*pi*j/n+ph), z) for j in range(n)]
def lathe(prof, n=32, cap0='fan', cap1='fan', cx=0, cy=0, s=0): return grid([ring(max(r, .0004), n, s+z, cx, cy) for r, z in prof], True, cap0, cap1)
def torus_lathe(prof, n=32): return grid([[(r*sin(2*pi*j/n), r*cos(2*pi*j/n), z) for r, z in prof] for j in range(n+0)]+[[(0+prof[k][0]*0, prof[k][0], prof[k][1]) for k in range(len(prof))]], True)
def box(cx, cy, cs, w, h, d, bev=.004, taper=1.):
    """chamfered box"""
    b = min(bev, w/3, h/3, d/3); rows = []
    for z, k in ((-d/2, b), (-d/2+b, 0), (d/2-b, 0), (d/2, b)):
        X, Y = w/2-k, h/2-k; c = b; t = taper if z > 0 else 1; rows.append([(cx+x*t, cy+y*t, cs+z) for x, y in ((X-c, Y), (X, Y-c), (X, -Y+c), (X-c, -Y), (-X+c, -Y), (-X, -Y+c), (-X, Y-c), (-X+c, Y))])
    return grid(rows, True, 'fan', 'fan')
def tube(pts, r, n=10, cap=True, flat=1.):
    pts = [np.array(p, float) for p in pts]; R = r if hasattr(r, '__len__') else [r]*len(pts); rows = []; up = None
    for i, p in enumerate(pts):
        t = pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]; t /= np.linalg.norm(t)
        if up is None: up = np.array([0, 1, 0]) if abs(t[1]) < .8 else np.array([0, 0, 1.])
        a = np.cross(up, t); a /= np.linalg.norm(a); b = np.cross(t, a); up = b; rows.append([tuple(p+R[i]*(sin(2*pi*j/n)*a+cos(2*pi*j/n)*b*flat)) for j in range(n)])
    return grid(rows, True, 'fan' if cap else None, 'fan' if cap else None)
def spline(P, k=8):
    P = [np.array(p, float) for p in P]; Q = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o = []
    for i in range(1, len(Q)-2):
        for j in range(k): t = j/k; o.append(.5*((2*Q[i])+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
    return o+[P[-1]]
def bolts(centers, r, h, axis='s', n=6): return join(*[cyl(c, r, h, axis, n) for c in centers])
def cyl(c, r, h, axis='s', n=20, r2=None, bev=0):
    r2 = r if r2 is None else r2; pr = [(r-bev, -h/2), (r, -h/2+bev), (r2, h/2-bev), (r2-bev, h/2)] if bev else [(r, -h/2), (r2, h/2)]
    p = lathe(pr, n)
    if axis == 'x': p = xf(p, lambda v: (v[2], v[1], -v[0]))
    if axis == 'y': p = xf(p, lambda v: (v[0], v[2], -v[1]))
    return move(p, *c)
def boolean(o, cutter, op='DIFFERENCE', solver='MANIFOLD', keep=False):
    m = o.modifiers.new('b', 'BOOLEAN'); m.object = cutter; m.operation = op; m.solver = solver
    m.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.remove(m); old = o.data; o.data = me; bpy.data.meshes.remove(old)
    if not keep: bpy.data.objects.remove(cutter)
    return o
def grooved(params, grooves, w=.0045):
    """insert groove triplets in a sorted parameter list; returns params, groove id per entry"""
    P = [p for p in params if all(abs(p-g) > w*2.6 for g in grooves) or p in (params[0], params[-1])]; out = [(p, -1) for p in P]
    for k, g in enumerate(grooves): out += [(g-w, -2), (g-w*.45, k), (g+w*.45, k), (g+w, -2)]
    out.sort(); return [o[0] for o in out], [o[1] for o in out]
def foil(a, b, m=10, n=20, u0=0., u1=1., up=(0, 1, 0), gx=(), gu=(), sections=None, dep=.0035, te=.0022, cap0='strip', cap1='strip', gmat=1):
    """lifting surface between section a and b (dicts) or sections(f). gx/gu: groove positions along span (0..1) / chord"""
    sec = sections or (lambda f: {k: (tuple(a[k][i]+(b[k][i]-a[k][i])*f for i in range(3)) if k == 'le' else a.get(k, 0)+(b.get(k, 0)-a.get(k, 0))*f) for k in ('le', 'c', 't', 'camber', 'add')})
    fs, fk = grooved([i/m for i in range(m+1)], list(gx), .0045/max(abs((b or {'le': (4.6, 0, 0)})['le'][0]-(a or {'le': (1.2, 0, 0)})['le'][0])+abs((b or {'le': (0, 0, 0)})['le'][1]-(a or {'le': (0, 0, 0)})['le'][1]), .5))
    us, uk = grooved([u0+(u1-u0)*(1-cos(pi*j/n))/2 if u0 == 0 else u0+(u1-u0)*j/n for j in range(n+1)], list(gu), .0018); rows = []; gr = set()
    U = np.array(up, float)
    for i, f in enumerate(fs):
        q = sec(f); c = q['c']; P = []
        for sg, seq in ((1, range(len(us)-1, -1, -1)), (-1, range(1 if u0 == 0 else 0, len(us)))):
            for j in seq:
                u = us[j]; y = sg*(prof(u)*q['t']*c+te*min(u*6, 1)+q.get('add', 0)*sqrt(max(prof(u)*2, 0))*min(1, u*30))+q.get('camber', 0)*4*u*(1-u)*c
                if fk[i] >= 0 or uk[j] >= 0: y -= sg*min(dep, abs(y)*.4)
                P.append(tuple(np.array(q['le'])+U*y+np.array([0, 0, u*c])))
        rows.append(P)
    V, Fc = grid(rows, True, cap0, cap1); nn = len(rows[0]); seq = [uk[j] for j in range(len(us)-1, -1, -1)]+[uk[j] for j in range(1 if u0 == 0 else 0, len(us))]; fm = []
    for i in range(len(rows)-1):
        for j in range(nn): fm.append(gmat if (fk[i] >= 0 or fk[i+1] >= 0 or seq[j] >= 0 or seq[(j+1) % nn] >= 0) else 0)
    fm += [0]*(len(Fc)-len(fm)); return V, Fc, fm
