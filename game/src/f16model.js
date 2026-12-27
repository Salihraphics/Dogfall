// Procedural F-16C. Nose toward -Z, up +Y, metres, origin at the centre of gravity (9.0 m behind the nose tip).
import * as THREE from 'three';
const S0 = 9.0, PI = Math.PI;
const cl = (x, a, b) => Math.min(b, Math.max(a, x));
const sm = (x, a, b) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
// monotone cubic through (s, value) keys
function curve(keys) {
  const n = keys.length, x = keys.map(k => k[0]), y = keys.map(k => k[1]), d = [], m = [];
  for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (x[i + 1] - x[i]));
  for (let i = 0; i < n; i++) m.push(i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]));
  return s => {
    if (s <= x[0]) return y[0]; if (s >= x[n - 1]) return y[n - 1];
    let i = 0; while (s > x[i + 1]) i++; const h = x[i + 1] - x[i], t = (s - x[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * y[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}
function gridGeo(rows, closed, flip) { // rows: array of arrays of [x,y,z]
  const m = rows[0].length, pos = [], idx = []; rows.forEach(r => r.forEach(p => pos.push(...p)));
  for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < m - (closed ? 0 : 1); j++) {
    const a = i * m + j, b = i * m + (j + 1) % m, c = a + m, d = b + m; flip ? idx.push(a, c, b, b, c, d) : idx.push(a, b, c, b, d, c);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
// ---- fuselage
const FW = curve([[0, .012], [.25, .1], [.7, .21], [1.4, .345], [2.2, .455], [3, .53], [4, .58], [5, .61], [6.2, .66], [7.5, .76], [9, .84], [10.5, .84], [12, .76], [13, .67], [13.75, .6]]);
const FT = curve([[0, .012], [.25, .1], [.7, .21], [1.4, .33], [2.2, .42], [2.9, .47], [4, .5], [5, .62], [5.7, .80], [6.6, .84], [8, .80], [10, .76], [12, .72], [13.75, .62]]);
const FB = curve([[0, .012], [.25, .1], [.7, .21], [1.4, .35], [2.2, .46], [3, .52], [4.2, .54], [6, .62], [9, .84], [11, .82], [12.5, .72], [13.75, .6]]);
const FY = curve([[0, -.10], [1, -.07], [2.5, -.02], [4, 0], [13.75, .02]]);
const CH = curve([[3.7, 0], [4.3, .05], [5, .2], [5.8, .42], [6.5, .56], [7.3, .56], [9, .46], [10.8, .42], [12, .46], [13.4, .44], [13.9, .40]]); // chine / LERX / tail shelf
const CT = curve([[3.7, .02], [5, .035], [6.5, .07], [8, .11], [10.5, .12], [12, .10], [13.9, .06]]);
function fuselage() {
  const rows = [], N = 34, st = []; for (let i = 0; i <= 90; i++) { const u = i / 90; st.push(13.75 * (u < .25 ? .16 * Math.pow(u / .25, 1.7) : .16 + .84 * (u - .25) / .75)); }
  for (const s of st) {
    const w = FW(s), t = FT(s), b = FB(s), y0 = FY(s), c = CH(s), ct = CT(s), e = 2 + .5 * sm(s, 3, 7), half = [];
    for (let i = 0; i <= N; i++) { // top (0) -> bottom (PI), denser at the waist
      const u = i / N, a = PI * (u + .115 * Math.sin(2 * PI * u) * (c > 0 ? 1 : .0) * sm(s, 3.4, 4.6)), ca = Math.cos(a), sa = Math.sin(a);
      let x = w * Math.pow(Math.abs(sa), 2 / e), y = (ca > 0 ? t : b) * Math.sign(ca) * Math.pow(Math.abs(ca), 2 / e);
      if (c > 0) { const d = Math.abs(y - .02) / ct; x += c / (1 + Math.pow(d, 1.7)); }
      half.push([x, y0 + y, s - S0]);
    }
    const ring = half.slice(); for (let i = N - 1; i > 0; i--) ring.push([-half[i][0], half[i][1], half[i][2]]); rows.push(ring);
  }
  return gridGeo(rows, true, true);
}
// ---- intake + belly duct
const IW = curve([[4.45, .66], [4.8, .70], [6, .70], [8, .66], [10, .60], [12, .5]]);
const IT = curve([[4.45, -.50], [6, -.45], [12, -.3]]), IB = curve([[4.45, -1.02], [4.9, -1.08], [6, -1.13], [8, -1.10], [9.8, -.98], [11.2, -.86], [12.3, -.68]]);
function duct(inner) {
  const rows = [], N = 40, st = inner ? [4.36, 4.5, 4.8, 5.4, 6.2, 7.2] : [4.36, 4.40, 4.5, 4.7, 5, 5.5, 6, 6.6, 7.3, 8, 8.8, 9.6, 10.4, 11.2, 11.8, 12.3];
  for (const s of st) {
    const k = inner ? 1 - .06 * sm(s, 4.36, 4.6) - .35 * sm(s, 5, 7.2) : 1 - .025 * sm(4.5 - s, 0, .14), w = IW(Math.max(s, 4.45)) * k - (inner ? .02 : 0), t = IT(s), b = IB(Math.max(s, 4.45)), cy = (t + b) / 2, h = (t - b) / 2 * k, r = [];
    for (let j = 0; j < N; j++) { const a = j / N * 2 * PI, e = 2 / 2.7, ca = Math.cos(a), sa = Math.sin(a); const x = w * Math.sign(sa) * Math.pow(Math.abs(sa), e), y = cy + h * Math.sign(ca) * Math.pow(Math.abs(ca), e); r.push([x, y, s - S0 + (inner || s < 5 ? (ca > 0 ? .0 : .16) * (ca < 0 ? Math.min(1, -ca * 1.5) : 0) * sm(5.2 - s, 0, .8) : 0)]); }
    rows.push(r);
  }
  return gridGeo(rows, true, !inner);
}
// ---- lifting surfaces. root/tip: {le:[x,y,z], c: chord, t: thickness ratio}
function foil(root, tip, { n = 14, m = 10, camber = .0, up = [0, 1, 0], u0 = 0, u1 = 1, cap = true, capRoot = false } = {}) {
  const rows = [], U = new THREE.Vector3(...up);
  const prof = u => (0.2969 * Math.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u * u * u - .1036 * u ** 4) * 5 * .5 * 1.6; // sharpish
  for (let i = 0; i <= m; i++) {
    const f = i / m, L = root.le.map((v, k) => v + (tip.le[k] - v) * f), c = root.c + (tip.c - root.c) * f, th = root.t + (tip.t - root.t) * f, r = [], P = [];
    for (let j = 0; j <= n; j++) { const v = 1 - Math.cos(j / n * PI / 2); P.push(u0 + (u1 - u0) * (j / n < .999 ? (1 - Math.cos(j / n * PI)) / 2 : 1)); }
    const p = (u, sg) => { const y = (prof(u) * th * sg + camber * 4 * u * (1 - u)) * c; return [L[0] + U.x * y, L[1] + U.y * y, L[2] + u * c + U.z * y]; };
    for (let j = n; j >= 0; j--) r.push(p(P[j], 1)); for (let j = (u0 > 0 ? 0 : 1); j <= n; j++) r.push(p(P[j], -1)); rows.push(r);
  }
  const g = gridGeo(rows, true, false);
  const caps = [], doCap = (r, fl) => { const k = r.length, q = []; for (let a = 0, b = k - 1; a < b - 1; a++, b--) { q.push(fl ? [r[a], r[a + 1], r[b]] : [r[a], r[b], r[a + 1]], fl ? [r[a + 1], r[b - 1], r[b]] : [r[a + 1], r[b], r[b - 1]]); } caps.push(...q); };
  if (cap) doCap(rows[m], false); if (capRoot) doCap(rows[0], true);
  return caps.length ? [g, triGeo(caps)] : [g];
}
function triGeo(t) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(t.flat(2), 3)); g.computeVertexNormals(); return g; }
const mirror = g => { const h = g.clone(); h.scale(-1, 1, 1); if (h.index) { const a = h.index.array; for (let i = 0; i < a.length; i += 3) { const t = a[i]; a[i] = a[i + 1]; a[i + 1] = t; } } else { const p = h.attributes.position; for (let i = 0; i < p.count; i += 3) { const v = [p.getX(i), p.getY(i), p.getZ(i)]; p.setXYZ(i, p.getX(i + 1), p.getY(i + 1), p.getZ(i + 1)); p.setXYZ(i + 1, ...v); } } h.computeVertexNormals(); return h; };
const lathe = (pts, n = 20) => { const g = new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), n); g.rotateX(PI / 2); return g; }; // y(profile) -> +Z
const cyl = (r, l, n = 12, r2 = r) => new THREE.CylinderGeometry(r, r2, l, n);
const at = (g, x, y, z, rx = 0, ry = 0, rz = 0) => { if (rx) g.rotateX(rx); if (ry) g.rotateY(ry); if (rz) g.rotateZ(rz); g.translate(x, y, z); return g; };
// ---- merge with atlas uv. views: top |x| 0..5 -> v .., bottom, side
const ATL = 2048, PX = 124;
export const uvTop = (x, z) => [(z + S0 + .6) * PX / ATL, (4 + Math.abs(x) * PX) / ATL], uvBot = (x, z) => [(z + S0 + .6) * PX / ATL, (624 + Math.abs(x) * PX) / ATL], uvSide = (y, z) => [(z + S0 + .6) * PX / ATL, (1700 - y * PX) / ATL];
function merge(list, skin) {
  const P = [], N = [], U = [], a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  for (let g of list.flat()) {
    if (g.index) g = g.toNonIndexed(); const p = g.attributes.position, n = g.attributes.normal;
    for (let i = 0; i < p.count; i += 3) {
      a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1); c.fromBufferAttribute(p, i + 2); const f = b.clone().sub(a).cross(c.clone().sub(a)); if (f.lengthSq() < 1e-14) continue; f.normalize();
      const v = Math.abs(f.y) > .5 ? (f.y > 0 ? 0 : 1) : 2;
      for (let k = 0; k < 3; k++) { const x = p.getX(i + k), y = p.getY(i + k), z = p.getZ(i + k); P.push(x, y, z); N.push(n.getX(i + k), n.getY(i + k), n.getZ(i + k)); if (skin) U.push(...(v === 0 ? uvTop(x, z) : v === 1 ? uvBot(x, z) : uvSide(y, z))); }
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); if (skin) g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); return g;
}
// key planform numbers (m)
const W = { xr: .95, xt: 4.62, ler: 6.72, sweep: Math.tan(40 * PI / 180), te: 10.98, y: .02 };
const wle = x => W.ler + (x - W.xr) * W.sweep, wch = x => W.te - wle(x);
const T = { xr: 1.02, xt: 2.98, le: 12.05, c: 2.55, tipc: 1.05 };
export function buildGeometry() {
  const G = {};
  const wing = [], sp = (x, t) => ({ le: [x, W.y, wle(x) - S0], c: wch(x), t });
  // main wing box: full chord inboard/outboard of flaperon, cut at 78% chord where the flaperon lives
  const fx0 = 1.25, fx1 = 3.55, cut = .78;
  wing.push(...foil(sp(.55, .045), sp(fx0, .043), { m: 4, camber: .008, cap: false }), ...foil(sp(fx0, .043), sp(fx1, .04), { m: 10, camber: .008, u1: cut, cap: false }), ...foil(sp(fx1, .04), sp(W.xt, .04), { m: 6, camber: .008 }));
  // wing-tip rail
  wing.push(at(new THREE.BoxGeometry(.075, .11, 2.35), W.xt + .03, W.y, 10.0 - S0 + .1));
  const body = [fuselage(), duct(false)];
  // vertical tail, dorsal fillet, base box with brake-chute housing
  const up = [1, 0, 0];
  body.push(...foil({ le: [0, .74, 10.15 - S0], c: 3.25, t: .055 }, { le: [0, 3.12, 12.62 - S0], c: 1.2, t: .035 }, { up, m: 8, u1: .79, cap: true }));
  body.push(...foil({ le: [0, .72, 8.3 - S0], c: 5.6, t: .02 }, { le: [0, 1.12, 10.35 - S0], c: 3.4, t: .035 }, { up, m: 4 }));
  { const rows = []; for (const [s, w, h, y] of [[11.0, .03, .03, .82], [11.6, .13, .16, .84], [12.6, .19, .24, .86], [13.7, .2, .25, .84], [14.35, .19, .22, .82], [14.5, .13, .15, .82]]) { const r = []; for (let j = 0; j < 20; j++) { const a = j / 20 * 2 * PI; r.push([w * Math.sin(a), y + h * Math.cos(a), s - S0]); } rows.push(r); } body.push(gridGeo(rows, true, true), triGeo(rows[5].map((p, i) => [p, rows[5][(i + 1) % 20], [0, .82, 14.5 - S0]].reverse()))); }
  // ventral fins
  const vf = foil({ le: [.42, -.62, 10.35 - S0], c: 1.5, t: .035 }, { le: [.72, -1.30, 10.95 - S0], c: .82, t: .03 }, { up: [.91, .40, 0], m: 3, n: 8 }); 
  const wingR = wing.map(g => g), wingL = wing.map(mirror); body.push(...wingR, ...wingL, ...vf, ...vf.map(mirror));
  // fuselage closing plate + gun port, antennas
  body.push(at(new THREE.BoxGeometry(.03, .16, .26), 0, .98 - .13, 5.98 - S0 + .4), at(new THREE.BoxGeometry(.02, .15, .22), 0, -1.17, 7.4 - S0));
  G.body = merge(body, true);
  const fl = foil({ le: [fx0 + .01, W.y, wle(fx0) - S0], c: wch(fx0), t: .043 }, { le: [fx1 - .01, W.y, wle(fx1) - S0], c: wch(fx1), t: .04 }, { u0: cut + .004, u1: 1, n: 6, m: 6, camber: .008, capRoot: true });
  G.flapR = merge(fl, true); G.flapL = merge(fl.map(mirror), true); G.flapPivot = [[fx0, W.y, wle(fx0) + cut * wch(fx0) - S0], [fx1, W.y, wle(fx1) + cut * wch(fx1) - S0]];
  const an = -10 * PI / 180, ht = foil({ le: [T.xr, 0, T.le - S0], c: T.c, t: .05 }, { le: [T.xt, (T.xt - T.xr) * Math.tan(an), T.le + (T.xt - T.xr) * W.sweep - S0], c: T.tipc, t: .035 }, { m: 8, capRoot: true });
  G.stabR = merge(ht, true); G.stabL = merge(ht.map(mirror), true); G.stabPivot = [T.xr, 0, 13.45 - S0];
  G.rudder = merge(foil({ le: [0, 1.12, 10.544 - S0], c: 2.9, t: .055 }, { le: [0, 2.92, 12.413 - S0], c: 1.35, t: .035 }, { up, u0: .795, u1: 1, m: 5, n: 6, capRoot: true }), true); G.rudderPivot = [[0, 1.12, 10.544 + .79 * 2.9 - S0], [0, 2.92, 12.413 + .79 * 1.35 - S0]];
  // split speedbrakes on the shelf ends (upper/lower)
  const sb = s => { const g = new THREE.BoxGeometry(.46, .035, .95, 1, 1, 1); g.translate(.93, s * .055, 13.72 - S0); return g; };
  G.sbU = merge([sb(1), mirror(sb(1))], true); G.sbD = merge([sb(-1), mirror(sb(-1))], true); G.sbPivot = [0, .02, 13.25 - S0];
  // canopy
  const cr = [], cw = curve([[2.55, .02], [2.75, .20], [3.2, .37], [3.9, .455], [4.6, .45], [5.2, .38], [5.9, .25]]), ch = curve([[2.55, .43], [2.8, .60], [3.2, .86], [3.75, 1.10], [4.3, 1.21], [4.9, 1.18], [5.5, 1.02], [5.95, .86]]), cb = s => FT(s) * .58;
  for (let i = 0; i <= 30; i++) { const s = 2.56 + 3.38 * i / 30, r = []; for (let j = 0; j <= 24; j++) { const a = -PI / 2 + PI * j / 24, w = cw(s), b = cb(s), h = Math.max(ch(s) - b, .01); r.push([w * Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), .85), b + h * Math.pow(Math.cos(a), .85), s - S0]); } cr.push(r); }
  G.canopy = merge([gridGeo(cr, false, true)]);
  const frame = (s, r = .022) => { const pts = []; for (let j = 0; j <= 24; j++) { const a = -PI / 2 + PI * j / 24, w = cw(s), b = cb(s), h = ch(s) - b; pts.push(new THREE.Vector3(w * 1.005 * Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), .85), b + h * 1.005 * Math.pow(Math.cos(a), .85), s - S0)); } return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, r, 5); };
  G.frame = merge([frame(4.98, .04), frame(5.6, .02)]);
  // nozzle: 24 petals
  const noz = []; { const rows = []; for (const [s, r] of [[13.6, .60], [13.8, .605], [13.95, .575]]) { const q = []; for (let j = 0; j < 48; j++) { const a = j / 48 * 2 * PI; q.push([r * Math.sin(a), .02 + r * Math.cos(a), s - S0]); } rows.push(q); } noz.push(gridGeo(rows, true, true)); }
  G.nozRing = merge(noz);
  const pet = []; for (let k = 0; k < 24; k++) { const a0 = (k + .06) / 24 * 2 * PI, a1 = (k + .94) / 24 * 2 * PI, rows = []; for (const [z, r, t] of [[0, .575, 0], [.22, .565, .012], [.5, .52, .012], [.85, .44, 0]]) { const q = []; for (let j = 0; j <= 3; j++) { const a = a0 + (a1 - a0) * j / 3, rr = r + t * Math.sin(j / 3 * PI); q.push([rr * Math.sin(a), rr * Math.cos(a), z]); } rows.push(q); } pet.push(gridGeo(rows, false, true)); }
  G.petals = merge(pet);
  G.nozIn = merge([lathe([[.50, .1], [.45, .5], [.415, .85]], 40), lathe([[.50, .1], [.48, -.6], [.46, -1.5], [0, -1.5]], 40)]);
  G.ductIn = merge([duct(true)]);
  // cockpit
  const seat = at(new THREE.BoxGeometry(.44, .16, .5), 0, .33, 4.25 - S0), back = at(new THREE.BoxGeometry(.42, .85, .14), 0, .68, 4.72 - S0, -.42), head = at(new THREE.BoxGeometry(.26, .22, .16), 0, .98, 4.86 - S0, -.4);
  G.seat = merge([seat, back, head, at(new THREE.BoxGeometry(.7, .02, 2.1), 0, .28, 4.0 - S0), at(new THREE.BoxGeometry(.62, .24, .3), 0, .50, 3.3 - S0), at(new THREE.BoxGeometry(.5, .2, 1), 0, .5, 5.3 - S0)]);
  G.pilot = merge([at(new THREE.SphereGeometry(.17, 18, 14), 0, .98, 4.42 - S0), at(new THREE.CapsuleGeometry(.17, .36, 6, 12), 0, .62, 4.48 - S0, -.3), at(new THREE.CapsuleGeometry(.055, .4, 4, 8), .22, .58, 4.25 - S0, 1.2), at(new THREE.CapsuleGeometry(.055, .4, 4, 8), -.22, .58, 4.25 - S0, 1.2)]);
  G.visor = merge([at(new THREE.SphereGeometry(.176, 18, 10, 0, 2 * PI, 0, 1.15), 0, .97, 4.41 - S0, -1.25)]);
  G.hud = merge([at(new THREE.PlaneGeometry(.26, .24), 0, .82, 3.32 - S0, .5)]);
  // stores
  const aim120 = z => [lathe([[0, 0], [.03, .1], [.06, .28], [.085, .5], [.089, .7], [.089, 3.6], [.075, 3.66], [0, 3.66]], 14).translate(0, 0, z)], fins = (z, r, h, c, sw, n = 4, tw = PI / 4) => { const o = []; for (let k = 0; k < n; k++) { const g = foil({ le: [r, 0, 0], c, t: .04 }, { le: [r + h, 0, sw], c: Math.max(c - sw, .06), t: .04 }, { m: 1, n: 4 }); g.forEach(q => { q.rotateZ(tw + k * PI / 2); q.translate(0, 0, z); }); o.push(...g); } return o; };
  const amraam = () => [...aim120(0), ...fins(1.75, .085, .17, .42, .36), ...fins(3.2, .085, .2, .36, .16)], winder = () => [lathe([[0, 0], [.035, .03], [.055, .1], [.0635, .22], [.0635, 2.98], [0, 2.98]], 12), ...fins(.55, .06, .14, .26, .18), ...fins(2.4, .06, .24, .55, .22)];
  const put = (l, x, y, z) => l.map(g => (g.translate(x, y, z), g)), mis = [];
  for (const s of [1, -1]) { mis.push(...put(amraam(), s * (W.xt + .19), W.y, 7.75 - S0)); mis.push(...put(winder(), s * 3.95, W.y - .42, 8.2 - S0)); }
  G.missiles = merge(mis);
  const pyl = []; for (const s of [1, -1]) { pyl.push(at(new THREE.BoxGeometry(.07, .30, 1.5), s * 3.95, W.y - .2, 9.7 - S0), at(new THREE.BoxGeometry(.1, .07, 2.1), s * 3.95, W.y - .33, 9.5 - S0)); const g = foil({ le: [0, 0, 0], c: 2.2, t: .06 }, { le: [0, -.32, .25], c: 1.75, t: .06 }, { up, m: 2, n: 8 }); pyl.push(...put(g, s * 1.95, W.y - .03, 8.3 - S0)); }
  G.pylons = merge(pyl);
  // pitot + AoA probes
  G.probe = merge([at(cyl(.012, .75, 8, .028), 0, -.10, -S0 - .33, -PI / 2), ...[1, -1].map(s => at(cyl(.02, .16, 8, .035), s * .38, -.05, 1.45 - S0, 0, 0, -s * PI / 2))]);
  // landing gear (extended), wheels centred for spinning
  const wheel = (r, w) => [lathe([[.0, -w / 2], [r * .55, -w / 2], [r * .6, -w * .3], [r * .62, -w / 2], [r * .9, -w / 2], [r, -w * .28], [r, w * .28], [r * .9, w / 2], [r * .62, w / 2], [r * .6, w * .3], [r * .55, w / 2], [0, w / 2]], 26).rotateY(PI / 2)];
  G.wheelM = merge(wheel(.345, .22)); G.wheelN = merge(wheel(.23, .145));
  G.legN = merge([at(cyl(.05, .95, 10), 0, .72, 0), at(cyl(.034, .5, 10), 0, .25, 0), at(new THREE.BoxGeometry(.24, .05, .06), 0, .02, 0), at(new THREE.BoxGeometry(.03, .25, .06), .11, .10, 0), at(cyl(.03, .9, 8), 0, .8, .38, .85)]);
  G.legM = merge([at(cyl(.065, 1.2, 10), -.30, .62, -.12, .12, 0, .62), at(cyl(.045, .95, 8), -.36, .50, .42, -.75, 0, .62), at(cyl(.05, .3, 10), -.05, 0, 0, 0, 0, PI / 2), at(new THREE.BoxGeometry(.1, .22, .16), -.12, .1, 0)]);
  G.doorN = merge([at(new THREE.BoxGeometry(.03, .42, 1.15), .27, -1.25, 5.95 - S0 + .15, 0, 0, .12)]);
  G.doorM = merge([1, -1].map(s => at(new THREE.BoxGeometry(.03, .60, 1.35), s * .78, -1.18, 9.05 - S0, 0, 0, s * .55)));
  G.hot = lathe([[0, 0], [.42, 0]], 32); return G;
}
function skinTexture() {
  const c = document.createElement('canvas'); c.width = c.height = ATL; const g = c.getContext('2d'); let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  const Z = s => (s + .6) * PX, lite = '#8d979e', dark = '#5d666d', belly = '#9ca5ab';
  g.fillStyle = lite; g.fillRect(0, 0, ATL, 620); g.fillStyle = belly; g.fillRect(0, 620, ATL, 630); g.fillStyle = lite; g.fillRect(0, 1250, ATL, 800);
  const soft = (f, b = 9) => { g.save(); g.filter = `blur(${b}px)`; f(); g.restore(); };
  soft(() => { g.fillStyle = dark; // two-tone Ghost Gray / Gunship Gray upper camouflage
    g.beginPath(); g.moveTo(Z(3.6), 0); g.bezierCurveTo(Z(4.4), 60, Z(5.6), 130, Z(6.7), 120); g.bezierCurveTo(Z(8.3), 260, Z(9.2), 420, Z(9.7), 610); g.lineTo(Z(11.2), 610); g.lineTo(Z(11.2), 0); g.fill();
    g.fillRect(Z(11.2), 0, 500, 240); g.beginPath(); g.moveTo(Z(3.0), 1700 - .32 * PX); g.lineTo(Z(6.8), 1700 - .22 * PX); g.lineTo(Z(10.4), 1700 - .25 * PX); g.lineTo(Z(12), 1700 - .32 * PX); g.lineTo(Z(14.7), 1700 - .3 * PX); g.lineTo(Z(14.7), 1700 - 1.6 * PX); g.lineTo(Z(3), 1700 - 1.6 * PX); g.fill(); });
  g.fillStyle = '#6a7278'; g.fillRect(Z(-.6), 0, Z(1.75) - Z(-.6), ATL); // radome
  // weathering
  for (let i = 0; i < 2600; i++) { const a = rnd() * .05; g.fillStyle = rnd() < .5 ? `rgba(20,24,28,${a})` : `rgba(230,235,240,${a})`; const r = 4 + rnd() * 46; g.beginPath(); g.ellipse(rnd() * ATL, rnd() * ATL, r * (1 + rnd() * 2.5), r * .35, 0, 0, 7); g.fill(); }
  const L = (x0, y0, x1, y1, w = 1.4, a = .42) => { g.strokeStyle = `rgba(22,27,31,${a})`; g.lineWidth = w; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); g.strokeStyle = `rgba(235,240,245,${a * .22})`; g.beginPath(); g.moveTo(x0, y0 + 1.5); g.lineTo(x1, y1 + 1.5); g.stroke(); };
  for (const y0 of [4, 624]) { // planform views
    const X = x => y0 + x * PX; for (const x of [1.25, 1.95, 2.8, 3.55, 4.1]) L(Z(wle(x)), X(x), Z(W.te), X(x)); for (const k of [.12, .32, .55]) L(Z(wle(.9) + k * wch(.9)), X(.9), Z(wle(4.6) + k * wch(4.6)), X(4.6), 1.3); L(Z(wle(1.25) + .778 * wch(1.25)), X(1.25), Z(wle(3.55) + .778 * wch(3.55)), X(3.55), 3, .7); L(Z(wle(.9) + .13 * wch(.9)), X(.95), Z(wle(4.6) + .16 * wch(4.6)), X(4.6), 2.4, .6);
    for (const s of [1.75, 2.5, 5.9, 6.6, 7.4, 8.3, 9.2, 10.1, 11, 11.9, 12.8, 13.6]) L(Z(s), y0, Z(s), X(.95)); for (const x of [.3, .62]) L(Z(5.9), X(x), Z(13.6), X(x)); for (let i = 0; i < 11; i++) { const x = .1 + rnd() * .7, s = 5.5 + rnd() * 8; g.strokeStyle = 'rgba(22,27,31,.35)'; g.lineWidth = 1.2; g.strokeRect(Z(s), X(x), 18 + rnd() * 50, 12 + rnd() * 26); }
    for (let i = 0; i < 10; i++) { const x = 1.2 + rnd() * 2.6; g.strokeRect(Z(wle(x) + (.2 + rnd() * .4) * wch(x)), X(x), 20 + rnd() * 34, 14 + rnd() * 20); }
    L(Z(12.4), X(1.05), Z(14.4), X(1.05)); L(Z(13.2), X(1.05), Z(14.2), X(2.95)); L(Z(12.4), X(1.2), Z(13.9), X(2.95));
  }
  const Y = y => 1700 - y * PX; for (const s of [1.75, 2.5, 3.3, 4.2, 5.2, 6.1, 7, 7.9, 8.8, 9.7, 10.6, 11.5, 12.4, 13.2]) L(Z(s), Y(.85), Z(s), Y(-1.2)); L(Z(2.5), Y(.25), Z(13.6), Y(.3)); L(Z(2.5), Y(-.3), Z(13.6), Y(-.35)); L(Z(4.4), Y(-.75), Z(11), Y(-.7)); L(Z(10.544 + .79 * 2.9), Y(1.12), Z(12.413 + .79 * 1.35), Y(2.92), 3, .7); for (const y of [1.12, 1.7, 2.3, 2.75]) L(Z(10.2 + y * .8), Y(y), Z(13.7), Y(y));
  for (let i = 0; i < 16; i++) { g.strokeStyle = 'rgba(22,27,31,.24)'; g.strokeRect(Z(2.6 + rnd() * 10), Y(.6 - rnd() * 1.5), 14 + rnd() * 54, 10 + rnd() * 26); }
  // rivet rows
  g.fillStyle = 'rgba(20,24,28,.22)'; for (let s = 2; s < 13.6; s += .055) for (const y of [.31, -.24, -.68]) g.fillRect(Z(s), Y(y), 1.5, 1.5);
  // fin tip band, exhaust soot
  g.fillStyle = 'rgba(18,20,23,.55)'; g.fillRect(Z(11.6), Y(3.2), 330, .30 * PX); soft(() => { g.fillStyle = 'rgba(25,24,24,.45)'; g.fillRect(Z(13.35), 0, 200, 80); g.fillRect(Z(13.35), 624, 200, 80); g.fillRect(Z(13.35), Y(.6), 200, 150); }, 12);
  g.fillStyle = 'rgba(15,17,19,.6)'; g.fillRect(Z(5.75), Y(.36), 46, 7); // gun port trough
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 8; return t;
}
function decalTexture() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d');
  const crescent = (x, y, r, bg) => { g.fillStyle = '#fff'; g.beginPath(); g.arc(x - r * .12, y, r * .5, 0, 7); g.fill(); g.fillStyle = bg; g.beginPath(); g.arc(x + .02 * r, y, r * .4, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); for (let i = 0; i < 10; i++) { const a = PI + i * PI / 5, q = i % 2 ? r * .1 : r * .25; g.lineTo(x + r * .36 + q * Math.cos(a), y + q * Math.sin(a)); } g.fill(); };
  // roundel (0,0,256)
  g.fillStyle = '#c8102e'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(128, 128, 84, 0, 7); g.fill(); g.fillStyle = '#c8102e'; g.beginPath(); g.arc(128, 128, 46, 0, 7); g.fill();
  // fin flash flag (256,0,384x256)
  g.fillStyle = '#c8102e'; g.fillRect(260, 4, 376, 248); crescent(440, 128, 150, '#c8102e');
  g.fillStyle = '#20262b'; g.font = 'bold 110px sans-serif'; g.textBaseline = 'middle'; g.textAlign = 'center'; g.fillText('DF-001', 832, 70); g.font = 'bold 74px sans-serif'; g.fillText('DOGFALL', 832, 180);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export class F16Model {
  constructor(ao) {
    const G = buildGeometry(), root = this.root = new THREE.Group(); let off = 0;
    const order = Object.keys(G).filter(k => G[k].isBufferGeometry); this.vertexOrder = order;
    for (const k of order) { const n = G[k].attributes.position.count, col = new Float32Array(n * 3).fill(1); if (ao && ao.length >= off + n) for (let i = 0; i < n; i++) { const a = Math.pow(ao[off + i] / 255, 1.15); col[i * 3] = col[i * 3 + 1] = col[i * 3 + 2] = .18 + .82 * a; } off += n; G[k].setAttribute('color', new THREE.BufferAttribute(col, 3)); }
    this.vertexCount = off;
    const M = o => new THREE.MeshStandardMaterial({ vertexColors: true, ...o });
    const skin = M({ map: skinTexture(), roughness: .52, metalness: .12, envMapIntensity: .9 }), metal = M({ color: 0x4a4744, roughness: .38, metalness: .9, side: 2 }), black = M({ color: 0x15171a, roughness: .8, side: 2 }), white = M({ color: 0xd5d9dc, roughness: .5 }), grey = M({ color: 0x7e878d, roughness: .55 }), rubber = M({ color: 0x1b1c1e, roughness: .9 }), leg = M({ color: 0xdfe3e6, roughness: .4, metalness: .2 });
    const add = (k, m, p = root, sh = true) => { const o = new THREE.Mesh(G[k], m); o.castShadow = sh; o.receiveShadow = sh; p.add(o); return o; };
    const pivot = (p, axis, keys) => { const q = new THREE.Group(); q.position.set(...p); const i = new THREE.Group(); i.position.set(-p[0], -p[1], -p[2]); q.add(i); keys.forEach(([k, m]) => add(k, m, i)); root.add(q); return { g: q, axis: new THREE.Vector3(...axis).normalize() }; };
    add('body', skin); add('ductIn', black); add('nozRing', metal); add('nozIn', M({ color: 0x2a2522, roughness: .7, metalness: .5, side: 2 })); this.pet = add('petals', metal); this.pet.position.set(0, .02, 13.9 - S0); root.children[root.children.length - 2].position.set(0, .02, 13.9 - S0);
    add('missiles', white); add('pylons', grey); add('probe', grey); add('frame', grey); this.cock = [add('seat', black), add('pilot', M({ color: 0x4d5240, roughness: .85 })), add('visor', M({ color: 0x0a0c10, roughness: .1, metalness: .6 }))]; this.pilot = this.cock.slice(1);
    this.hud = add('hud', new THREE.MeshBasicMaterial({ color: 0x66ffaa, transparent: true, opacity: .13, side: 2, depthWrite: false }), root, false);
    this.canopy = add('canopy', new THREE.MeshPhysicalMaterial({ color: 0x6b5a38, roughness: .03, metalness: .25, transparent: true, opacity: .34, envMapIntensity: 1.8, depthWrite: false }), root, false); this.canopy.renderOrder = 5;
    const fp = G.flapPivot, d = [fp[1][0] - fp[0][0], 0, fp[1][2] - fp[0][2]];
    this.flR = pivot(fp[0], d, [['flapR', skin]]); this.flL = pivot([-fp[0][0], fp[0][1], fp[0][2]], [d[0], 0, -d[2]], [['flapL', skin]]);
    const sp = G.stabPivot; this.stR = pivot(sp, [1, -.176, 0], [['stabR', skin]]); this.stL = pivot([-sp[0], sp[1], sp[2]], [1, .176, 0], [['stabL', skin]]);
    const rp = G.rudderPivot; this.ru = pivot(rp[0], [0, rp[1][1] - rp[0][1], rp[1][2] - rp[0][2]], [['rudder', skin]]);
    this.sU = pivot(G.sbPivot, [1, 0, 0], [['sbU', skin]]); this.sD = pivot(G.sbPivot, [1, 0, 0], [['sbD', skin]]);
    // gear
    const gear = this.gear = []; const mk = (x, z, r, L, wk, sg, hinge) => { const h = new THREE.Group(); h.position.set(x, hinge, z); const b = new THREE.Group(); b.position.y = -1.92 + r - hinge; h.add(b); const l = add(L, leg, b); if (sg < 0) l.scale.x = -1; const w = add(wk, rubber, b); w.position.x = sg ? sg * .06 : 0; root.add(h); gear.push({ h, b, w, r, by: b.position.y, sg }); };
    mk(0, -3.5, .23, 'legN', 'wheelN', 0, -.55); mk(1.18, .5, .345, 'legM', 'wheelM', 1, -.55); mk(-1.18, .5, .345, 'legM', 'wheelM', -1, -.55);
    this.doors = [add('doorN', grey), add('doorM', grey)];
    // markings
    const dt = decalTexture(), dm = new THREE.MeshStandardMaterial({ map: dt, transparent: true, roughness: .6, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, depthWrite: false });
    const dec = (u0, v0, u1, v1, w, h, pos, rot, par = root) => { const g = new THREE.PlaneGeometry(w, h), uv = g.attributes.uv; for (let i = 0; i < 4; i++) uv.setXY(i, uv.getX(i) ? u1 : u0, uv.getY(i) ? 1 - v0 : 1 - v1); const m = new THREE.Mesh(g, dm); m.position.set(...pos); m.rotation.set(...rot); m.renderOrder = 1; par.add(m); return m; };
    const wy = W.y; dec(0, 0, .25, .5, .95, .95, [-3.0, wy + .082, 9.62 - S0], [-PI / 2, 0, 0]); dec(0, 0, .25, .5, .95, .95, [3.0, wy - .052, 9.62 - S0], [PI / 2, 0, 0]);
    for (const s of [1, -1]) { dec(.25, 0, .625, .5, .8, .54, [s * .078, 2.42, 12.62 - S0], [0, s * PI / 2, 0]); dec(.625, 0, 1, .27, .82, .26, [s * .1, 1.42, 11.95 - S0], [0, s * PI / 2, 0]); dec(.625, .27, 1, .45, .95, .2, [s * .712, -.80, 5.75 - S0], [0, s * PI / 2, 0]); }
    // lights + burner
    const dot = (c, x, y, z, r = .045) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 8, 6), new THREE.MeshBasicMaterial({ color: c, toneMapped: false })); m.position.set(x, y, z); root.add(m); return m; };
    this.nav = [dot(0xff2010, -W.xt - .03, wy + .075, 9.7 - S0), dot(0x18ff50, W.xt + .03, wy + .075, 9.7 - S0), dot(0xffffff, 0, 1.0, 14.52 - S0)]; this.strobe = dot(0xffffff, 0, 3.16, 13.4 - S0, .06);
    const hot = this.hotMat = new THREE.MeshBasicMaterial({ color: 0xff8a3a, transparent: true, opacity: 0, side: 2, toneMapped: false, depthWrite: false }); this.hot = new THREE.Mesh(G.hot, hot); this.hot.position.set(0, .02, 13.0 - S0); root.add(this.hot);
    this.flame = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 28, 24, true).rotateX(PI / 2).translate(0, 0, .5), new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: 2, uniforms: { t: { value: 0 }, a: { value: 0 } },
      vertexShader: `uniform float a,t; varying float z; varying vec3 vN,vV; void main(){ z=position.z; float r=mix(.40,.05,pow(z,1.3))*(1.+.10*sin(z*26.)*(1.-z)); vec3 p=vec3(position.xy*r,z*(1.5+4.2*a)*(1.+.03*sin(t*61.))); vN=normalMatrix*vec3(position.xy,0.); vec4 m=modelViewMatrix*vec4(p,1.); vV=-m.xyz; gl_Position=projectionMatrix*m; }`,
      fragmentShader: `uniform float a,t; varying float z; varying vec3 vN,vV; void main(){ float f=abs(dot(normalize(vN),normalize(vV))); float d=.45+.55*pow(abs(sin(z*19.5)),2.); vec3 c=mix(vec3(.62,.66,1.),vec3(1.,.48,.16),smoothstep(.0,.55,z)); float k=pow(f,1.6)*(1.-smoothstep(.1,1.,z))*a*d; gl_FragColor=vec4(c*k*1.7,k); }` }));
    this.flame.position.set(0, .02, 14.55 - S0); this.flame.frustumCulled = false; root.add(this.flame); this.t = 0; this.spin = 0;
  }
  update(f, dt) {
    const r = PI / 180, rot = (p, a) => p.g.quaternion.setFromAxisAngle(p.axis, a); this.t += dt;
    const el = f.el * r, da = f.ail * r * .25; rot(this.stR, -(el - da)); rot(this.stL, -(el + da)); // trailing edge down = positive elevator
    const fl = f.tef * 20 * r, a = f.ail * r; rot(this.flR, fl - a); rot(this.flL, fl + a); rot(this.ru, f.rud * r);
    rot(this.sU, -f.sb * 60 * r); rot(this.sD, f.sb * 60 * r);
    const g = f.gearPos, show = g > .02; this.spin -= f.wow ? f.gs * dt / .3 : 0;
    this.gear.forEach((q, i) => { q.h.visible = show && !f.gearBroken; const k = (1 - g) * PI * .52; q.h.rotation.x = i ? -k : k; q.b.scale.setScalar(.6 + .4 * sm(g, 0, .5)); q.b.position.y = q.by + (f.comp[i] || 0) * .9; q.w.rotation.x = this.spin; if (!i) q.b.rotation.y = f.wow ? -f.input.yaw * .4 : 0; });
    this.doors.forEach(d => { d.visible = show && !f.gearBroken; });
    const o = f.ab > 0 ? 1.06 + .12 * f.ab : 1 - .14 * f.rpm; this.pet.scale.set(o, o, 1); // nozzle: open at idle/AB, closed at MIL
    this.hotMat.opacity = cl(f.rpm * .25 + f.ab, 0, 1); this.hotMat.color.setRGB(1.2 + f.ab, .42 + f.ab * .5, .12 + f.ab * .35); this.flame.visible = f.ab > .01; this.flame.material.uniforms.t.value = this.t; this.flame.material.uniforms.a.value = f.ab;
    this.strobe.visible = (this.t % 1.4) < .07;
  }
  cockpitView(on) { this.pilot.forEach(p => { p.visible = !on; }); this.cock[0].visible = !on; this.canopy.visible = !on; this.hud.visible = !on; }
}
