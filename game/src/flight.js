// 6-DOF F-16C flight model. NED world frame, body frame x fwd / y right / z down, SI units.
import * as A from './f16aero.js';
const G = 9.80665, D2R = Math.PI / 180, R2D = 180 / Math.PI, KT = 1.943844, FT = 3.28084, LB = 2.204623;
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
const lerp = (a, b, t) => a + (b - a) * t;
const ramp = (x, x0, x1, y0, y1) => lerp(y0, y1, clamp((x - x0) / (x1 - x0), 0, 1));
function interp(xs, ys, x) {
  if (x <= xs[0]) return ys[0];
  for (let i = 1; i < xs.length; i++) if (x <= xs[i]) return lerp(ys[i - 1], ys[i], (x - xs[i - 1]) / (xs[i] - xs[i - 1]));
  return ys[ys.length - 1];
}
const aidx = a => { const s = clamp((a + 10) / 5, 0, 10.9999); return [s | 0, s - (s | 0)]; };
const t1 = (r, [i, f]) => r[i] + (r[i + 1] - r[i]) * f;
function t2(tab, s, ai) { s = clamp(s, 0, tab.length - 1.0001); const j = s | 0; return lerp(t1(tab[j], ai), t1(tab[j + 1], ai), s - j); }
function thrustFrac(tab, mach, kft) {
  const h = clamp(kft / 10, 0, 5.9999), j = h | 0, f = h - j, ms = tab.m;
  const col = c => interp(ms, tab.t.map(r => r[c]), mach);
  return lerp(col(j), col(j + 1), f);
}
export function atmosphere(h) {
  let T, p;
  if (h < 11000) { T = 288.15 - .0065 * h; p = 101325 * Math.pow(T / 288.15, 5.25588); }
  else { T = 216.65; p = 22632.1 * Math.exp(-G * (h - 11000) / (287.053 * T)); }
  return { rho: p / (287.053 * T), a: Math.sqrt(1.4 * 287.053 * T), p };
}
export const F16 = {
  name: 'F-16C', S: 27.87, b: 9.144, c: 3.45,
  Ixx: 12875, Iyy: 75674, Izz: 85552, Ixz: 1331,
  empty: 8940,              // kg: airframe + pilot + 2 wing-tip AIM-120 / 2 AIM-9
  fuelMax: 3249,            // kg = 7,162 lb internal (Block 50)
  mil: 67500, max: 116500,  // N installed static (uninstalled 17,155 / 29,500 lbf, ~11% inlet/bleed loss)
  tsfcMil: .70, tsfcAB: 1.95, idleFF: 900, // lb/lbf/h, lb/lbf/h, lb/h
  gLim: 9, gNeg: -3, aLim: 25.5, pMax: 324, vGear: 300, vne: 800, mmo: 2.05,
  // gear contact points (body, m): x fwd, y right, z down, spring N/m, damper, stroke
  gear: [{ x: 3.5, y: 0, z: 1.92, k: 1.9e5, d: 2.2e4, steer: 1 }, { x: -.5, y: -1.18, z: 1.92, k: 5.2e5, d: 8e4 }, { x: -.5, y: 1.18, z: 1.92, k: 5.2e5, d: 8e4 }],
  body: [{ x: -5.0, y: 0, z: .78, n: 'nozul' }, { x: 8.6, y: 0, z: .1, n: 'burun' }, { x: 3.6, y: 0, z: 1.12, n: 'hava alığı' }, { x: -1.6, y: -4.9, z: -.1, n: 'sol kanat' }, { x: -1.6, y: 4.9, z: -.1, n: 'sağ kanat' }, { x: -4.6, y: 0, z: -3.2, n: 'kuyruk' }],
};
// KAAN: size, wing area and engine type are published; masses, inertias and the limits below are game estimates, set so it is
// heavier, slower and lazier than the F-16.
export const KAAN = {
  name: 'KAAN', S: 71.6, b: 13.4, c: 6.3,
  Ixx: 62000, Iyy: 305000, Izz: 355000, Ixz: 3200, empty: 17400, fuelMax: 8200,
  mil: 124000, max: 206000, tsfcMil: .72, tsfcAB: 1.95, idleFF: 1800,
  gLim: 7.5, gNeg: -2.5, aLim: 24, pMax: 215, qMax: 20, agi: .62, lag: .3, cd0: .0052, wd: .40, vGear: 300, vne: 750, mmo: 1.85,
  gear: [{ x: 5.7, y: 0, z: 2.2, k: 4.2e5, d: 5e4, steer: 1 }, { x: -.9, y: -1.6, z: 2.2, k: 1.15e6, d: 1.8e5 }, { x: -.9, y: 1.6, z: 2.2, k: 1.15e6, d: 1.8e5 }],
  body: [{ x: -7.0, y: -.74, z: .55, n: 'nozul' }, { x: -7.0, y: .74, z: .55, n: 'nozul' }, { x: 11.3, y: 0, z: 0, n: 'burun' }, { x: 6, y: 0, z: 1.0, n: 'hava alığı' }, { x: -2.9, y: -6.6, z: 0, n: 'sol kanat' }, { x: -2.9, y: 6.6, z: 0, n: 'sağ kanat' }, { x: -7.2, y: 0, z: -2.9, n: 'kuyruk' }],
};
// F-15C: size, weights, fuel and top speeds are published; inertias, installed thrust and response rates are estimates.
export const F15 = {
  name: 'F-15C', S: 56.5, b: 13.05, c: 4.86,
  Ixx: 39000, Iyy: 224000, Izz: 255000, Ixz: 700, empty: 13154, fuelMax: 6103,
  mil: 124000, max: 211000, tsfcMil: .73, tsfcAB: 2.1, idleFF: 1700,
  gLim: 9, gNeg: -3, aLim: 25, pMax: 255, qMax: 25, agi: .8, lag: .13, cd0: 0, wd: .8, inl: .62, /* variable-ramp intakes keep their pressure recovery above Mach 1.3 */ vGear: 300, vne: 800, mmo: 2.5,
  gear: [{ x: 4.65, y: 0, z: 2.4, k: 3.3e5, d: 4e4, steer: 1 }, { x: -.8, y: -1.6, z: 2.4, k: 9e5, d: 1.4e5 }, { x: -.8, y: 1.6, z: 2.4, k: 9e5, d: 1.4e5 }],
  body: [{ x: -6.9, y: -.75, z: .9, n: 'nozul' }, { x: -6.9, y: .75, z: .9, n: 'nozul' }, { x: 11, y: 0, z: .5, n: 'burun' }, { x: 3.5, y: 0, z: 1.07, n: 'hava alığı' }, { x: -3, y: -6.4, z: .2, n: 'sol kanat' }, { x: -3, y: 6.4, z: .2, n: 'sağ kanat' }, { x: -7.3, y: 0, z: -3.1, n: 'kuyruk' }],
};
// F-22A: size, weights, fuel, thrust class and top speeds are published; inertias, installed thrust and response rates are estimates.
// tv: pitch thrust vectoring in degrees, arm: nozzle distance behind the CG.
export const F22 = {
  name: 'F-22A', S: 78.04, b: 13.56, c: 6.0,
  Ixx: 52000, Iyy: 280000, Izz: 322000, Ixz: 1500, empty: 19700, fuelMax: 8165,
  mil: 222000, max: 300000, tsfcMil: .75, tsfcAB: 1.95, idleFF: 2000,
  gLim: 9, gNeg: -3, aLim: 32, pMax: 285, qMax: 38, agi: 1.15, tv: 20, arm: 5.4, cd0: 0, wd: .8, inl: .32, dry: .63, /* low-bypass engine: supercruise without afterburner */ vGear: 300, vne: 800, mmo: 2.25,
  gear: [{ x: 5.3, y: 0, z: 2.0, k: 4.2e5, d: 5e4, steer: 1 }, { x: -.8, y: -1.6, z: 2.0, k: 1.2e6, d: 1.9e5 }, { x: -.8, y: 1.6, z: 2.0, k: 1.2e6, d: 1.9e5 }],
  body: [{ x: -5.8, y: -.7, z: .45, n: 'nozul' }, { x: -5.8, y: .7, z: .45, n: 'nozul' }, { x: 10.7, y: 0, z: .4, n: 'burun' }, { x: 4, y: 0, z: 1.07, n: 'hava alığı' }, { x: -2.4, y: -6.7, z: .3, n: 'sol kanat' }, { x: -2.4, y: 6.7, z: .3, n: 'sağ kanat' }, { x: -7.6, y: 0, z: -2.9, n: 'kuyruk' }],
};
export class Flight {
  constructor(spec = F16) {
    this.spec = spec; this.ground = () => ({ h: 0, hard: true, water: false });
    this.wind = [0, 0, 0]; this.input = { pitch: 0, roll: 0, yaw: 0, throttle: 0, brake: 0, speedbrake: false, gear: true, limiter: true, ab: false };
    this.events = []; this.reset({});
  }
  reset({ pos = [0, 0, 0], hdg = 0, pitch = 0, speed = 0, gear = true, fuel = 1, throttle = 0 }) {
    this.p = pos.slice(); // N,E,D
    const ch = Math.cos(hdg / 2), sh = Math.sin(hdg / 2), cp = Math.cos(pitch / 2), sp = Math.sin(pitch / 2);
    this.q = [ch * cp, -sh * sp, ch * sp, sh * cp];
    const a = speed > 10 ? 3 * D2R : 0;
    this.v = [speed * Math.cos(a), 0, speed * Math.sin(a)]; this.w = [0, 0, 0];
    this.el = 0; this.ail = 0; this.rud = 0; this.gearPos = gear ? 1 : 0; this.sb = 0; this.lef = 0; this.tef = gear ? 1 : 0;
    this.rpm = throttle; this.ab = 0; this.fuel = fuel * this.spec.fuelMax; this.input.throttle = throttle; this.input.gear = gear; this.input.brake = 0; this.input.speedbrake = false;
    this.nz = speed > 10 ? 1 : 0; this.ny = 0; this.nzI = 0; this.pcf = 0; this.tv = 0; this.tvM = 0; this.alpha = a; this.beta = 0; this.acc = 0; this.t = 0; this.crashed = null; this.wow = false; this.wowN = false; this.overG = 0; this.maxG = 1;
    this.comp = [0, 0, 0]; this.stalled = false; this.gearBroken = false; this.airT = 0; this.derive();
  }
  get mass() { return this.spec.empty + this.fuel; }
  rot() { // body->NED matrix rows
    const [w, x, y, z] = this.q;
    return [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)];
  }
  derive() {
    const R = this.R = this.rot(), v = this.v;
    this.theta = Math.asin(clamp(-R[6], -1, 1)); this.phi = Math.atan2(R[7], R[8]); this.psi = Math.atan2(R[3], R[0]);
    this.vn = [R[0] * v[0] + R[1] * v[1] + R[2] * v[2], R[3] * v[0] + R[4] * v[1] + R[5] * v[2], R[6] * v[0] + R[7] * v[1] + R[8] * v[2]];
    this.alt = -this.p[2]; const at = this.atm = atmosphere(Math.max(this.alt, -100));
    const wn = this.wind, a = [0, 1, 2].map(i => v[i] - (R[i] * wn[0] + R[3 + i] * wn[1] + R[6 + i] * wn[2])); this.va = a;
    this.V = Math.hypot(a[0], a[1], a[2]); this.alpha = this.V > 3 ? Math.atan2(a[2], a[0]) : 0; this.beta = this.V > 3 ? Math.asin(clamp(a[1] / this.V, -1, 1)) : 0;
    this.mach = this.V / at.a; this.qbar = .5 * at.rho * this.V * this.V;
    const M2 = this.mach * this.mach, pr = M2 <= 1 ? Math.pow(1 + .2 * M2, 3.5) : 166.921 * Math.pow(M2, 3.5) / Math.pow(7 * M2 - 1, 2.5); // isentropic / Rayleigh pitot
    const qr = at.p * (pr - 1) / 101325; let ms = Math.sqrt(5 * (Math.pow(qr + 1, 1 / 3.5) - 1));
    if (ms > 1) for (let i = 0; i < 6; i++) ms = .881285 * Math.sqrt((qr + 1) * Math.pow(1 - 1 / (7 * ms * ms), 2.5));
    this.cas = 340.294 * ms * KT;
    this.gs = Math.hypot(this.vn[0], this.vn[1]); this.gamma = Math.atan2(-this.vn[2], this.gs); this.vs = -this.vn[2];
    const g = this.gnd = this.ground(this.p[0], this.p[1]); this.agl = this.alt - g.h;
  }
  // non-dimensional aero coefficients; el/ail/rud in degrees
  coeffs(el, ail, rud) {
    const ad = this.alpha * R2D, bd = this.beta * R2D, ai = aidx(ad), M = this.mach, s = this.spec;
    let cx = t2(A.CX, (el + 24) / 12, ai), cz = t1(A.CZ, ai) * (1 - this.beta * this.beta) - .19 * el / 25, cm = t2(A.CM, (el + 24) / 12, ai);
    const ab = clamp(Math.abs(bd) / 5, 0, 6), sg = bd < 0 ? -1 : 1, bi = (bd + 30) / 10;
    let cl = t2(A.CL, ab, ai) * sg, cn = t2(A.CN, ab, ai) * sg, cy = -.02 * bd + .021 * ail / 20 + .086 * rud / 30;
    let dla = t2(A.DLDA, bi, ai), dlr = t2(A.DLDR, bi, ai), dna = t2(A.DNDA, bi, ai), dnr = t2(A.DNDR, bi, ai);
    // beyond the 45 deg table edge: blend into a separated flat plate (deep stall / tail slide)
    const ex = ad > 45 ? clamp((ad - 45) / 25, 0, 1) : ad < -10 ? clamp((-10 - ad) / 25, 0, 1) : 0;
    if (ex > 0) {
      const sa = Math.sin(this.alpha), ca = Math.cos(this.alpha);
      cz = lerp(cz, -2.1 * sa, ex); cx = lerp(cx, -.12 * ca, ex);
      cm = lerp(cm, -.28 * sa - .10 * el / 25 * Math.abs(ca) + .02 * Math.sin(2 * this.alpha), ex);
      cl *= 1 - .7 * ex; cn = lerp(cn, .05 * Math.sin(this.beta) * 3, ex); const k = 1 - .75 * ex; dla *= k; dlr *= k; dna *= k; dnr *= k;
    }
    // Mach effects (the tunnel data are M<0.6)
    const sup = ramp(M, .88, 1.12, 0, 1), lift = M < .9 ? 1 + .12 * ramp(M, .5, .9, 0, 1) : lerp(1.12, clamp(1.12 / Math.sqrt(Math.max(M, 1)), .55, 1), sup);
    cz *= lift; cm *= lerp(1, .85, sup);
    const wave = interp([0, .85, .92, 1, 1.08, 1.2, 1.5, 1.8, 2.05, 2.3], [0, 0, .006, .0195, .0265, .0265, .0235, .021, .0205, .024], M);
    const cl2 = cz * cz; cx -= wave * (s.wd || 1) + (s.cd0 || 0) + sup * .05 * cl2;
    cm += sup * .13 * cz;                         // aerodynamic-centre moves aft: strongly stable when supersonic
    const eff = 1 - .45 * sup; dla *= eff; dnr *= eff; dna *= eff; dlr *= eff;
    // configuration
    const ca = Math.cos(this.alpha), sa = Math.sin(this.alpha);
    let cd = .027 * this.gearPos + .075 * this.sb + .018 * this.tef; const dcl = .30 * this.tef;
    const hb = clamp((this.agl) / s.b, 0, 1), ge = 1 + .16 * Math.pow(1 - hb, 2); // ground effect
    cz *= ge; if (cz < 0) cx -= -.05 * cz * cz * (1 - hb) * .5;
    cx += -cd * ca + dcl * sa; cz += -cd * sa - dcl * ca; cm += -.012 * this.tef;
    cl += dla * ail / 20 + dlr * rud / 30; cn += dna * ail / 20 + dnr * rud / 30;
    return { cx, cy, cz, cl, cm, cn, dla: dla / 20, dlr: dlr / 30, dna: dna / 20, dnr: dnr / 30, ai };
  }
  // Fly-by-wire: g-command / AoA+g limiter, roll-rate command, turn co-ordination. Surface demands come from
  // inverting the same aerodynamic tables, so authority really runs out at low airspeed.
  flcs(dt) {
    const I = this.input, s = this.spec, ad = this.alpha * R2D, qS = this.qbar * s.S, [p, q, r] = this.w;
    const V = Math.max(this.V, 40), cth = Math.cos(this.theta), cph = Math.cos(this.phi), sph = Math.sin(this.phi);
    const landing = this.gearPos > .5, ground = this.wow;
    let qc, pc = I.roll * s.pMax * D2R;
    if (qS > 25 * s.S) {
      const gmax = I.limiter ? Math.min(s.gLim, ad < 15 ? s.gLim : ramp(ad, 15, s.aLim, s.gLim, 1)) : s.gLim + 1.5;
      const trim = clamp(cth, .0, 1);
      const sp = landing || ground || !s.lag ? I.pitch : this.pcf + (I.pitch - this.pcf) * Math.min(1, dt / s.lag); this.pcf = sp; // heavier jets answer the stick with a lag
      const nzc = this.nzc = sp >= 0 ? trim + sp * (gmax - trim) : trim + sp * (trim - s.gNeg);
      // low-speed: pitch-rate command so the stick stays effective; high speed: g command
      const err = nzc - this.nz;
      const slow = ramp(this.cas, 160, 330, 1, 0);
      if (!ground) this.nzI = clamp(this.nzI + (Math.abs(err) < 2.5 ? err : 0) * dt * .9 * (1 - slow * .7), -1.2, 1.2); else this.nzI = 0;
      const qg = G / V * (nzc - cth * cph) + (err * (landing ? .55 : 1.25 * (s.agi || 1)) + this.nzI) * G / V * (1 - slow * .6);
      const ql = I.pitch * (landing ? 14 : s.qMax || 30) * D2R + G / V * (Math.max(cth, .1) - cth * cph) ;
      qc = lerp(qg, ql, slow);
      if (I.limiter) { // AoA limiter
        const lim = landing ? 21 : s.aLim - clamp(Math.abs(p) * R2D / 60, 0, 4);
        const qa = G / V * (this.nz - cth * cph) + ((lim - ad) * 2.2) * D2R; qc = Math.min(qc, qa);
        const qn = G / V * (this.nz - cth * cph) + ((-9 - ad) * 2.2) * D2R; qc = Math.max(qc, qn);
      } else qc = I.pitch * 45 * D2R + G / V * (cth - cth * cph);
      if (ground) { // hold / rotate attitude on the wheels
        qc = I.pitch * 11 * D2R; if (this.theta * R2D > 13.5 && I.pitch > 0) qc = Math.min(qc, (14 - this.theta * R2D) * 2 * D2R);
        if (this.wowN && I.pitch <= .05) qc = Math.min(qc, 0);
      }
      const qd = (qc - q) * (landing || ground ? 7 : 10 * (s.agi || 1)); // rad/s2
      const c0 = this.coeffs(0, 0, 0), damp = t1(A.DAMP[6], c0.ai) * s.c * q / (2 * V);
      const mg = ground ? (this.Mg || 0) * clamp(I.pitch * 4, 0, 1) : 0; // wheel-reaction feed-forward for rotation and aerobraking
      const need = (qd * s.Iyy - mg - (s.Izz - s.Ixx) * p * r - s.Ixz * (r * r - p * p)) / (qS * s.c) - damp - this.tvM / (qS * s.c);
      // find stabilator deflection giving the needed Cm (monotonic in el)
      let lo = -25, hi = 25; for (let i = 0; i < 9; i++) { const m = (lo + hi) / 2; const cm = this.coeffs(m, 0, 0).cm; if (cm > need) lo = m; else hi = m; }
      this.elC = (lo + hi) / 2;
      // roll
      const am = Math.abs(ad); pc *= clamp(this.qbar / (landing ? 9000 : 7000), .12, 1) * ramp(am, 12, 26, 1, I.limiter ? .22 : .5); if (landing) pc = clamp(pc, -167 * D2R, 167 * D2R) * .75;
      if (ground) pc = 0;
      const pd = (pc - p) * (landing ? 5.5 : 9 * (s.agi || 1)), cl0 = c0.cl + (s.b / (2 * V)) * (t1(A.DAMP[5], c0.ai) * p + t1(A.DAMP[4], c0.ai) * r);
      // yaw: co-ordinated about the velocity vector, rudder pedal commands sideslip
      const bc = I.yaw * ramp(am, 15, 28, 8, 1) * D2R * -1, rc = p * Math.tan(clamp(this.alpha, -.3, .8)) + G / V * sph * cth / Math.max(Math.cos(this.alpha), .3) + (this.beta - bc) * 1.6;
      const rd = ground ? (I.yaw * 6 * D2R * clamp(this.gs / 30, 0, 1) - r) * 3 : (rc - r) * 4;
      const cn0 = c0.cn + (s.b / (2 * V)) * (t1(A.DAMP[8], c0.ai) * p + t1(A.DAMP[7], c0.ai) * r);
      const nl = (s.Ixx * pd - s.Ixz * rd + (s.Izz - s.Iyy) * q * r) / (qS * s.b) - cl0, nn = (s.Izz * rd - s.Ixz * pd + (s.Iyy - s.Ixx) * p * q) / (qS * s.b) - cn0;
      const det = c0.dla * c0.dnr - c0.dlr * c0.dna;
      this.ailC = Math.abs(det) > 1e-7 ? (nl * c0.dnr - nn * c0.dlr) / det : 0; this.rudC = Math.abs(det) > 1e-7 ? (nn * c0.dla - nl * c0.dna) / det : 0;
      this.qc = qc; this.pc = pc;
    } else { this.elC = -I.pitch * 25; this.ailC = -I.roll * 21; this.rudC = -I.yaw * 30; }
    const act = (x, c, lim, rate) => x + clamp((clamp(c, -lim, lim) - x) * Math.min(1, 20.2 * dt), -rate * dt, rate * dt);
    this.el = act(this.el, this.elC, 25, 60); this.ail = act(this.ail, this.ailC, 21.5, 80); this.rud = act(this.rud, this.rudC, 30, 120);
    if (s.tv) this.tv += clamp((ground ? 0 : clamp(this.elC * .8, -s.tv, s.tv)) - this.tv, -60 * dt, 60 * dt);
    this.lef += clamp((ground ? -2 : clamp(1.38 * ad - 9.05 * this.qbar / this.atm.p + 1.45, -2, 25)) - this.lef, -25 * dt, 25 * dt);
    this.tef += clamp(((I.gear && this.cas < 370) ? 1 : 0) - this.tef, -.4 * dt, .4 * dt);
    const sbt = I.speedbrake ? (landing && !this.wowN ? 43 / 60 : 1) : 0; this.sb += clamp(sbt - this.sb, -.6 * dt, .6 * dt);
    this.gearPos += clamp((I.gear ? 1 : 0) - this.gearPos, -dt / 5, dt / 5);
  }
  engine(dt) {
    const I = this.input, s = this.spec, run = this.fuel > 0;
    const c = run ? I.throttle : 0, mil = clamp(c / .8, 0, 1), abc = c > .82 && run ? clamp((c - .82) / .18, .08, 1) : 0;
    if (!run) this.rpm += (-.25 - this.rpm) * dt * .3; else this.rpm += clamp(mil - this.rpm, -dt * .30, dt * lerp(.16, .45, clamp(this.rpm, 0, 1)));
    this.ab += clamp((this.rpm > .97 ? abc : 0) - this.ab, -dt * 1.6, dt * .8);
    const kft = this.alt * FT / 1000, M = this.mach, r = clamp(this.rpm, 0, 1);
    const inl = 1 + (s.inl || 0) * clamp(M - 1.3, 0, 1.3), tm = s.mil * thrustFrac(A.MIL, M, kft) * inl * (1 + (s.dry || 0) * clamp(M - .9, 0, .9)), tx = s.max * thrustFrac(A.MAX, M, kft) * inl, idle = run ? s.mil * (.045 - .06 * M) * Math.exp(-kft / 40) : -s.mil * .06 * M;
    this.T = lerp(idle, tm, Math.pow(r, 1.35)) + (tx - tm) * this.ab;
    const den = Math.exp(-kft / 35);
    const ff = run ? s.idleFF * den * (1 - r) + s.tsfcMil * tm / 4.448 * Math.pow(r, 1.35) + (s.tsfcAB * tx - s.tsfcMil * tm) / 4.448 * this.ab : 0;
    this.ff = ff; const b = ff / LB / 3600 * dt; this.fuel = Math.max(0, this.fuel - b); // lb/h
  }
  step(dt) {
    if (this.crashed) return;
    this.derive(); this.flcs(dt); this.engine(dt);
    const s = this.spec, m = this.mass, qS = this.qbar * s.S, V = Math.max(this.V, 20), [p, q, r] = this.w, R = this.R, I = this.input;
    const c = this.coeffs(this.el, this.ail, this.rud), D = A.DAMP, ai = c.ai, kq = s.c / (2 * V), kb = s.b / (2 * V);
    let fx = qS * (c.cx + kq * t1(D[0], ai) * q) + this.T, fy = qS * (c.cy + kb * (t1(D[1], ai) * r + t1(D[2], ai) * p)), fz = qS * (c.cz + kq * t1(D[3], ai) * q);
    let L = qS * s.b * (c.cl + kb * (t1(D[4], ai) * r + t1(D[5], ai) * p)), Mm = qS * s.c * (c.cm + kq * t1(D[6], ai) * q), N = qS * s.b * (c.cn + kb * (t1(D[7], ai) * r + t1(D[8], ai) * p));
    if (s.tv) { const t = this.T * Math.sin(this.tv * D2R); this.tvM = -t * s.arm; Mm += this.tvM; fz -= t; }
    // pre-stall buffet
    const buf = this.buffet = clamp((this.alpha * R2D - 14) / 14, 0, 1) * clamp(this.qbar / 8000, 0, 1.5) + (this.mach > .94 && this.mach < 1.03 ? .12 : 0) + this.sb * .12 * clamp(this.qbar / 20000, 0, 1);
    const nzAero = -fz / (m * G); this.ny = fy / (m * G);
    // wheels
    let on = 0; const M0 = Mm; this.wowN = false; const was = this.wow;
    if (this.agl < 9) for (let i = 0; i < 3; i++) {
      const g = s.gear[i]; this.comp[i] = 0; if (this.gearPos < .95 || this.gearBroken) continue;
      const wx = R[0] * g.x + R[1] * g.y + R[2] * g.z, wy = R[3] * g.x + R[4] * g.y + R[5] * g.z, wz = R[6] * g.x + R[7] * g.y + R[8] * g.z;
      const gr = this.ground(this.p[0] + wx, this.p[1] + wy), pen = this.p[2] + wz + gr.h; if (pen <= 0) continue;
      const vb = [this.v[0] + q * g.z - r * g.y, this.v[1] + r * g.x - p * g.z, this.v[2] + p * g.y - q * g.x];
      const vz = R[6] * vb[0] + R[7] * vb[1] + R[8] * vb[2];
      if (gr.water) return this.crash('Denize düştün');
      if (!was && i) { this.touch(vz, gr); if (this.crashed) return; }
      this.comp[i] = Math.min(pen, .4); on++; if (!i) this.wowN = true;
      const Fn = Math.max(0, g.k * pen * (1 + 3 * Math.max(0, pen - .25)) + g.d * vz);
      // rolling / side friction in body axes
      const st = g.steer ? I.yaw * lerp(32, 2, clamp(this.gs / 45, 0, 1)) * D2R : 0, cs = Math.cos(st), sn = Math.sin(st);
      const vl = vb[0] * cs + vb[1] * sn, vt = -vb[0] * sn + vb[1] * cs, soft = gr.hard ? 0 : .13;
      const brk = i ? I.brake * .42 : 0, mu = (gr.hard ? .018 : .05) + soft + brk;
      const fl = -Fn * mu * clamp(vl / .35, -1, 1), ft = -Fn * clamp(Math.atan2(vt, Math.max(Math.abs(vl), 1.2)) * 9, -.75, .75);
      const Fx = fl * cs - ft * sn, Fy = fl * sn + ft * cs, nx = R[6], ny = R[7], nz = R[8]; // down vector in body
      const f = [Fx - Fn * nx, Fy - Fn * ny, -Fn * nz]; fx += f[0]; fy += f[1]; fz += f[2];
      L += g.y * f[2] - g.z * f[1]; Mm += g.z * f[0] - g.x * f[2]; N += g.x * f[1] - g.y * f[0];
    } else this.comp = [0, 0, 0];
    this.Mg = Mm - M0;
    this.wow = on > 0; this.airT = on ? 0 : this.airT + dt;
    if (was && !this.wow && this.airT === dt) this.events.push({ t: 'liftoff' });
    // airframe strikes
    if (this.agl < 9) for (const b of s.body) {
      const wx = R[0] * b.x + R[1] * b.y + R[2] * b.z, wy = R[3] * b.x + R[4] * b.y + R[5] * b.z, wz = R[6] * b.x + R[7] * b.y + R[8] * b.z, gr = this.ground(this.p[0] + wx, this.p[1] + wy), pen = this.p[2] + wz + gr.h;
      if (pen <= 0) continue;
      if (gr.water) return this.crash('Denize düştün');
      const vz = R[6] * (this.v[0] + q * b.z) + R[8] * (this.v[2] - q * b.x) + R[7] * this.v[1];
      if (vz > 5 || b.n === 'burun' && this.gs > 25 || b.n === 'kuyruk' || (b.n !== 'nozul' && this.gs > 95)) return this.crash('Yere çarptın');
      if (!this.scrape || this.t - this.scrape > 1.5) { this.scrape = this.t; this.events.push({ t: 'scrape', n: b.n }); }
      const Fn = Math.max(0, 5e5 * pen + 6e4 * vz), mu = .45, h = Math.max(1, this.gs);
      const wfx = -Fn * mu * this.vn[0] / h * Math.min(1, this.gs), wfy = -Fn * mu * this.vn[1] / h * Math.min(1, this.gs), wfz = -Fn;
      const f = [R[0] * wfx + R[3] * wfy + R[6] * wfz, R[1] * wfx + R[4] * wfy + R[7] * wfz, R[2] * wfx + R[5] * wfy + R[8] * wfz];
      fx += f[0]; fy += f[1]; fz += f[2]; L += b.y * f[2] - b.z * f[1]; Mm += b.z * f[0] - b.x * f[2]; N += b.x * f[1] - b.y * f[0];
    }
    this.nz += (nzAero - this.nz) * Math.min(1, dt * 25); this.gLoad = -fz / (m * G);
    if (!this.wow) this.maxG = Math.max(this.maxG, this.nz);
    // integrate translational (body axes)
    const [u, v, w] = this.v;
    this.v = [u + dt * (r * v - q * w + fx / m + G * R[6]), v + dt * (p * w - r * u + fy / m + G * R[7]), w + dt * (q * u - p * v + fz / m + G * R[8])];
    // rotational with Ixz
    const { Ixx, Iyy, Izz, Ixz } = s, Gm = Ixx * Izz - Ixz * Ixz;
    const Lr = L + (Iyy - Izz) * q * r + Ixz * p * q, Nr = N + (Ixx - Iyy) * p * q - Ixz * q * r;
    this.w = [p + dt * (Izz * Lr + Ixz * Nr) / Gm, q + dt * (Mm + (Izz - Ixx) * p * r - Ixz * (p * p - r * r)) / Iyy, r + dt * (Ixz * Lr + Ixx * Nr) / Gm];
    if (this.wow && this.gs < .5 && I.throttle < .12) { this.v = this.v.map(x => x * .9); this.w = this.w.map(x => x * .95); }
    const [W1, X1, Y1, Z1] = this.q, [P, Q, Rr] = this.w, h = dt / 2;
    const nq = [W1 - h * (X1 * P + Y1 * Q + Z1 * Rr), X1 + h * (W1 * P + Y1 * Rr - Z1 * Q), Y1 + h * (W1 * Q - X1 * Rr + Z1 * P), Z1 + h * (W1 * Rr + X1 * Q - Y1 * P)];
    const n = Math.hypot(...nq); this.q = nq.map(x => x / n);
    this.R = this.rot(); const Q2 = this.R, b = this.v;
    this.p[0] += dt * (Q2[0] * b[0] + Q2[1] * b[1] + Q2[2] * b[2]); this.p[1] += dt * (Q2[3] * b[0] + Q2[4] * b[1] + Q2[5] * b[2]); this.p[2] += dt * (Q2[6] * b[0] + Q2[7] * b[1] + Q2[8] * b[2]);
    this.t += dt;
    // status
    const ad = this.alpha * R2D; this.stalled = !this.wow && this.airT > 1 && (ad > Math.max(26.5, s.aLim + 2) || (this.cas < 115 && ad > 20));
    if (this.gearPos > .1 && this.cas > s.vGear + 40 && !this.gearBroken) { this.gearBroken = true; this.events.push({ t: 'gearfail' }); }
    if (this.agl < -3) this.crash('Yere çarptın');
  }
  touch(vz, gr) {
    const roll = this.phi * R2D, pitch = this.theta * R2D, dr = Math.abs(((Math.atan2(this.vn[1], this.vn[0]) - this.psi) * R2D + 540) % 360 - 180);
    if (this.airT < .6) return; 
    if (vz > 7.5) return this.crash('Çok sert indin: iniş takımı çöktü');
    if (Math.abs(roll) > 25) return this.crash('Kanat yere çarptı');
    this.events.push({ t: 'touchdown', vs: vz, fpm: vz * FT * 60, cas: this.cas, pitch, roll, drift: dr, air: this.airT, alpha: this.alpha * R2D, hard: gr.hard, rwy: gr.rwy, N: this.p[0], E: this.p[1], g: 1 + vz * .55 });
    this.airT = 0;
    if (vz > 5.2) { this.gearBroken = true; this.events.push({ t: 'gearfail' }); }
  }
  crash(why) { this.crashed = why; this.events.push({ t: 'crash', why }); }
  update(dt, h = 1 / 120) { this.acc += Math.min(dt, .1); let n = 0; while (this.acc >= h && n++ < 14) { this.step(h); this.acc -= h; } }
}
export { D2R, R2D, KT, FT, LB, clamp, lerp, ramp };
