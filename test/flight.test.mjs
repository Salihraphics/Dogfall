// Flight-model checks against published F-16C numbers. Run: node test/flight.test.mjs
import { Flight, atmosphere, F16, KAAN, KT, FT, R2D, D2R } from '../game/src/flight.js';
const H = 1 / 120; let bad = 0;
const ok = (n, v, a, b, u = '') => { const p = v >= a && v <= b; if (!p) bad++; console.log(`${p ? 'OK  ' : 'FAIL'} ${n}: ${v.toFixed(2)} ${u} [${a}..${b}]`); };
const air = (ftAlt, mach, o = {}) => { const f = new Flight(); const h = ftAlt / FT; f.reset({ pos: [0, 0, -h], speed: mach * atmosphere(h).a, gear: false, ...o }); return f; };
const run = (f, s, cb) => { for (let i = 0; i < s / H; i++) { cb && cb(f, i * H); f.step(H); if (f.crashed) break; } return f; };
const level = (f, h) => { f.input.pitch = Math.max(-.3, Math.min(.3, ((h - f.alt) * .02 - f.vs * .06) * .1)); f.input.roll = Math.max(-1, Math.min(1, -f.phi * 1.5)); };
{ // trimmed cruise
  const f = air(15000, .6, { throttle: .5 }); run(f, 20, () => { level(f, 15000 / FT); f.input.throttle = .5; }); ok('level alpha @15kft', f.alpha * R2D, 1, 6, 'deg'); ok('nz', f.nz, .9, 1.1, 'g');
}
for (const [ft, m0, lo, hi] of [[500, .9, 1.1, 1.25], [36000, 1.4, 1.85, 2.1], [500, .7, .85, 1.0]]) { // top speed
  const ab = hi !== 1.0; const f = air(ft, m0); f.fuel = 1600; const h = ft / FT; run(f, 240, () => { f.fuel = 1600; f.input.throttle = ab ? 1 : .8; level(f, h); }); ok(`max Mach ${ab ? 'AB' : 'MIL'} @${ft}ft`, f.mach, lo, hi, 'M'); console.log('   KCAS', f.cas.toFixed(0), 'alt', (f.alt * FT).toFixed(0));
}
{ const f = air(10000, .85); f.fuel = 1600; f.input.throttle = 1; run(f, 4, () => { f.input.pitch = 1; }); ok('max g hard pull (450+ KCAS)', f.maxG, 8.3, 9.7, 'g'); }
{ // sustained turn at sea level: 9 g class
  const f = air(1000, .8); f.fuel = 1600; let g = 0, n = 0, v0; run(f, 14, (f, t) => { f.fuel = 1600; f.input.throttle = 1; const tb = 81 * D2R; f.input.roll = Math.max(-1, Math.min(1, (tb - f.phi) * 1.5)); f.input.pitch = t > 1.5 ? .78 : 0; if (t > 4) { if (!v0) v0 = f.V; g += f.nz; n++; } }); ok('sustained g @1kft M.8 AB', g / n, 6.3, 9.2, 'g'); console.log('   dV', (f.V - v0).toFixed(1), 'm/s over 10 s'); }
{ const f = air(15000, .7); f.input.throttle = .8; let p = 0; run(f, 1.8, () => { f.input.roll = 1; p = Math.max(p, f.w[0] * R2D); }); ok('roll rate', p, 230, 330, 'deg/s'); ok('beta in roll', Math.abs(f.beta * R2D), 0, 6, 'deg'); }
{ const f = air(1000, .9); f.fuel = 1600; run(f, 20, (f, t) => { f.fuel = 1600; f.input.throttle = 1; f.input.roll = -f.phi; const c = Math.min(.95, .42 + t * .02); f.input.pitch = Math.max(-1, Math.min(1, (55 * D2R - f.gamma) * 1.2)); if (t > 8) { f.vm = Math.max(f.vm || 0, f.vs * FT * 60); } }); ok('climb rate', f.vm, 40000, 65000, 'fpm'); }
{ // 1g deceleration: AoA limiter holds, aircraft sinks but does not depart
  const f = air(15000, .5); let am = 0; run(f, 60, (f, t) => { f.input.throttle = 0; f.input.pitch = 1; f.input.roll = Math.max(-1, Math.min(1, -f.phi)); if (t > 5) am = Math.max(am, f.alpha * R2D); }); ok('limited AoA', am, 21, 28, 'deg'); ok('min-speed KCAS full aft stick', f.cas, 85, 150, 'kt'); ok('sink', -f.vs, 15, 90, 'm/s'); }
{ const f = air(20000, .45); let am = 0; run(f, 12, () => { f.input.limiter = false; f.input.throttle = .3; f.input.pitch = 1; am = Math.max(am, f.alpha * R2D); }); ok('limiter OFF peak AoA', am, 35, 180, 'deg'); run(f, 40, (f, t) => { f.input.limiter = true; f.input.pitch = 0; f.input.throttle = 1; f.input.roll = Math.max(-1, Math.min(1, -f.phi)); }); ok('recovers AoA', Math.abs(f.alpha * R2D), 0, 18, 'deg'); }
{ // take-off, full internal fuel, AB
  const f = new Flight(); f.reset({ pos: [0, 0, -1.9] }); run(f, 4, () => { f.input.brake = 1; }); ok('sits still', f.gs, 0, .3); ok('static pitch', f.theta * R2D, -2, 2, 'deg'); const n0 = f.p[0]; let lo, tl; f.input.brake = 0;
  run(f, 40, (f, t) => { f.input.throttle = 1; f.input.brake = 0; f.input.pitch = f.cas > 140 ? (f.wow ? .75 : Math.max(-.2, Math.min(1, (10 * D2R - f.theta) * 4))) : 0; if (!lo && f.events.some(e => e.t === 'liftoff')) { lo = { v: f.cas, d: f.p[0] - n0, a: f.theta * R2D }; tl = t; } if (f.agl > 30) f.input.gear = false; });
  ok('lift-off speed', lo?.v || 0, 150, 185, 'KCAS'); ok('ground roll', lo?.d || 0, 380, 1000, 'm'); ok('time', tl || 0, 9, 20, 's'); console.log('   crashed', f.crashed, 'gear', f.gearPos.toFixed(2)); }
{ // approach on 11 deg AoA / 3 deg glideslope, flare, aerobrake, stop
  const f = new Flight(); f.reset({ pos: [-9000, 0, -450], speed: 80, gear: true, fuel: .3, throttle: .4 }); f.input.speedbrake = true; let td, ap, apa, thr = .4;
  run(f, 220, (f) => { const I = f.input; I.roll = Math.max(-1, Math.min(1, -f.phi - f.p[1] * .001)); if (!td) { const gt = f.agl > 14 ? -3 : -.8; I.pitch = Math.max(-.5, Math.min(.9, (gt * D2R - f.gamma) * 5)); thr = Math.max(0, Math.min(.8, thr + (f.alpha * R2D - 11) * .0006)); I.throttle = f.agl > 5 ? Math.max(0, Math.min(.8, thr + (f.alpha * R2D - 11) * .05)) : 0; if (f.agl > 40) { ap = f.cas; apa = f.alpha * R2D; } } else { I.throttle = 0; I.brake = f.cas < 112 ? 1 : 0; I.pitch = f.cas > 112 ? Math.max(0, Math.min(1, (11 * D2R - f.theta) * 3)) : 0; } td ||= f.events.find(e => e.t === 'touchdown'); });
  ok('approach speed light', ap, 118, 150, 'KCAS'); ok('approach AoA', apa, 9, 13, 'deg'); ok('touchdown fpm', td?.fpm || 0, 30, 700, 'fpm'); ok('stopped', f.gs, 0, 1); ok('landing roll', f.p[0] - (td?.N || 0), 400, 1500, 'm'); console.log('   crash', f.crashed, 'pitch@td', td?.pitch.toFixed(1), f.events.map(e => e.t + (e.fpm | 0)).join()); }
{ const f = air(500, .9); let t0 = 0; run(f, 600, (f, t) => { f.input.throttle = 1; level(f, 200); if (f.fuel > 0) t0 = t; else f.events.length = 0; if (t % 30 < H && t === 0) console.log('   AB fuel flow', f.ff | 0); }); ok('AB endurance at sea level', t0 / 60, 4, 9, 'min'); }
{ const f = air(300, .5); f.fuel = 0; run(f, 20, () => level(f, 100)); ok('flame-out rpm', f.rpm, -.3, .35); }
{ // wind-milling robustness: random stick, must stay finite
  let fin = 1; for (let k = 0; k < 6; k++) { const f = air(25000, .6); let s = k * 97 + 1; run(f, 40, () => { if (Math.random() < .02) { f.input.pitch = Math.random() * 2 - 1; f.input.roll = Math.random() * 2 - 1; f.input.yaw = Math.random() * 2 - 1; f.input.throttle = Math.random(); f.input.limiter = Math.random() < .5; } }); if (![...f.p, ...f.v, ...f.w].every(Number.isFinite) || Math.hypot(...f.w) > 12) fin = 0; } ok('fuzz finite', fin, 1, 1); }
{ // KAAN: heavier, slower and lazier than the F-16, still able to take off, turn and land
  const K = { F16, KAAN }, r = {};
  for (const n in K) { const sp = K[n], mk = (h, m) => { const f = new Flight(sp); f.reset({ pos: [0, 0, -h], speed: m * atmosphere(h).a, gear: false }); return f; }, o = r[n] = {};
    for (const [k, h, m] of [['lo', 150, .95], ['hi', 11000, 1.5]]) { const f = mk(h, m); run(f, 150, () => { f.fuel = sp.fuelMax * .5; f.input.throttle = 1; level(f, h); }); o[k] = f.mach; }
    { const f = mk(1500, .75); f.input.throttle = .8; let p = 0; run(f, 1.5, () => { f.input.roll = 1; p = Math.max(p, f.w[0] * R2D); }); o.roll = p; }
    { const f = mk(1000, .8); f.fuel = sp.fuelMax * .5; f.input.throttle = 1; let t5 = 9; run(f, 4, (f, t) => { f.input.pitch = 1; if (f.nz > 5 && t5 === 9) t5 = t; }); o.g = f.maxG; o.t5 = t5; } }
  const a = r.F16, k = r.KAAN; ok('KAAN max Mach high', k.hi, 1.7, 1.85, 'M'); ok('KAAN max Mach low', k.lo, 1.05, a.lo - .03, 'M'); ok('KAAN roll rate', k.roll, 170, a.roll * .75, 'deg/s'); ok('KAAN max g', k.g, 7, 8, 'g'); ok('KAAN time to 5 g vs F-16', k.t5 / a.t5, 1.05, 4, 'x');
  const f = new Flight(KAAN); f.reset({ pos: [0, 0, -2.14] }); run(f, 4, () => { f.input.brake = 1; }); ok('KAAN sits still', f.gs, 0, .3); ok('KAAN static pitch', f.theta * R2D, -2, 2, 'deg'); f.input.brake = 0;
  let lo; run(f, 30, () => { f.input.throttle = 1; f.input.pitch = f.cas > 140 ? (f.wow ? .6 : Math.max(-.2, Math.min(1, (10 * D2R - f.theta) * 4))) : 0; if (!lo && f.events.some(e => e.t === 'liftoff')) lo = f.cas; }); ok('KAAN lift-off', lo || 0, 135, 180, 'KCAS'); ok('KAAN climbs away', f.crashed ? 0 : f.alt, 150, 9999, 'm');
}
console.log(bad ? `${bad} FAILED` : 'ALL OK'); process.exit(bad ? 1 : 0);
