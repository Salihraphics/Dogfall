"""Geometry checks on f16.blend: manifold/symmetry, gear stowage, pilot clearance, floating parts, ground contact."""
import bpy, bmesh, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shape import *
bpy.ops.wm.open_mainfile(filepath='f16.blend'); S = bpy.context.scene; ok = True
def T(n, c, info=''):
    global ok; ok &= bool(c); print('ok  ' if c else 'FAIL', n, info)
def ev(o): dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); V = np.array([o.matrix_world@v.co for v in m.vertices]); F = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return V, F
S.frame_set(1); A = bpy.data.objects['Airframe']; V, F = ev(A); bv = BVHTree.FromPolygons([Vector(v) for v in V], F)
bm = bmesh.new(); bm.from_mesh(A.data); T('airframe watertight', all(e.is_manifold for e in bm.edges)); bm.free()
d = [bv.find_nearest(Vector((-v[0], v[1], v[2])))[3] for v in V[::7] if not (S0-v[1] > 5.1 and S0-v[1] < 6.4 and v[0] < -.4 or S0-v[1] > 5.1 and S0-v[1] < 6.4 and v[0] > .4)]; T('airframe symmetric', max(d) < .0015, f'{max(d)*1000:.2f} mm')
bad = []
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name not in ('Displays',):
        b = bmesh.new(); b.from_mesh(o.data); n = sum(not e.is_manifold for e in b.edges); 
        if n: bad.append((o.name, n))
        b.free()
T('all parts closed meshes', not bad, bad[:8])
for r in [o for o in bpy.data.objects if o.name.endswith('_R') and o.type == 'MESH']:
    l = bpy.data.objects.get(r.name[:-2]+'_L')
    if l: a, b = ev(r)[0], ev(l)[0]*[-1, 1, 1]; a, b = a[np.lexsort(a.round(3).T)], b[np.lexsort(b.round(3).T)]; e = max(np.abs(a.min(0)-b.min(0)).max(), np.abs(a.max(0)-b.max(0)).max()); (e > .002 or abs(len(a)-len(b)) > 3) and T('pair '+r.name, False, f'{e*1000:.1f} mm {len(a)} {len(b)}')
def ins(p): return bv.ray_cast(p, Vector((.013, .021, 1)).normalized())  # unused helper
low = min(ev(o)[0][:, 2].min() for o in bpy.data.objects if 'Tyre' in o.name); T('wheels on ground', abs(low+1.92) < .004, f'{low:.3f}'); T('nothing below the wheels', min(ev(o)[0][:, 2].min() for o in bpy.data.objects if o.type == 'MESH') > -1.925)
def out(p):  # >0 : distance outside the intake/fuselage envelope
    x, y, s = abs(p[0]), p[2], S0-p[1]
    if y > (IT(s)+IB(s))/2: return x-IW(s)
    A_ = np.linspace(pi/2, pi, 80); P = np.array([duct(s, a, 0)[:2] for a in A_]); c = np.array([0, (IT(s)+IB(s))/2]); q = np.array([x, y]); i = np.argmin(((P-q)**2).sum(1)); return float(np.linalg.norm(q-c)-np.linalg.norm(P[i]-c))
S.frame_set(100)
for g in ('Nose', 'Main'):
    m = (-9, '')
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(g) and 'Door' not in o.name or (g == 'Nose' and o.name.startswith('Landing_')): 
            for v in ev(o)[0][::5]: m = max(m, (out(v), o.name, tuple(np.round((v[0], v[2], S0-v[1]), 2))))
    T(g+' gear stowed inside skin (>25 mm)', m[0] < -.025, m)
S.frame_set(1); G = lambda n: BVHTree.FromPolygons([Vector(v) for v in ev(bpy.data.objects[n])[0]], ev(bpy.data.objects[n])[1])
for a in ('Pilot_Suit', 'Pilot_Helmet', 'Pilot_Boots', 'Pilot_Gloves', 'Pilot_Visor'):
    for b in ('Airframe', 'Canopy_Glass', 'Instrument_Panel', 'Glareshield', 'Ejection_Seat'):
        n = len(G(a).overlap(G(b))); n and T(f'{a} clear of {b}', b == 'Ejection_Seat', f'{n} tris '+str([tuple(round(float(q), 2) for q in ev(bpy.data.objects[a])[0][ev(bpy.data.objects[a])[1][i][0]]) for i, _ in G(a).overlap(G(b))[:60:20]]))
for a, b in (('Ejection_Seat', 'Airframe'), ('Ejection_Seat', 'Canopy_Glass'), ('Instrument_Panel', 'Canopy_Glass'), ('Glareshield', 'Canopy_Glass'), ('HUD_Combiner', 'Canopy_Glass'), ('Stabilator_R', 'Airframe'), ('Rudder', 'Airframe'), ('LE_Flap_R', 'Airframe'), ('Flaperon_R', 'Airframe'), ('Nozzle_Outer_Petals', 'Airframe'), ('Speedbrake_Upper_R', 'Airframe'), ('Speedbrake_Upper_R', 'Stabilator_R')): n = len(G(a).overlap(G(b))); print('    contact', a, b, n)
print('ALL OK' if ok else 'PROBLEMS')

S.frame_set(140); v = ev(bpy.data.objects['Nose_Gear_Door'])[0]; m = v[abs(S0-v[:, 1]-5.9) < .06]; print('door x', m[:, 0].min(), m[:, 0].max(), 'cut', duct(5.9, pi-.42)[0], duct(5.9, pi+.42)[0])
