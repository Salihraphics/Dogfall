// Bakes per-vertex ambient occlusion for the F-16 (run after changing f16model.js geometry).
import * as THREE from 'three'; import { MeshBVH } from 'three-mesh-bvh'; import { writeFileSync } from 'fs'; import { buildGeometry } from './src/f16model.js';
const G = buildGeometry(), keys = Object.keys(G).filter(k => G[k].isBufferGeometry), occ = ['body', 'flapR', 'flapL', 'stabR', 'stabL', 'rudder', 'sbU', 'sbD', 'missiles', 'pylons', 'ductIn', 'nozRing', 'seat', 'pilot', 'frame'], P = [];
for (const k of occ) P.push(...G[k].attributes.position.array); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); const bvh = new MeshBVH(g);
const local = new Set(['wheelM', 'wheelN', 'legN', 'legM', 'petals', 'hot', 'canopy', 'hud', 'nozIn']), out = [], cache = new Map(), N = 72, ray = new THREE.Ray(), dirs = [];
for (let i = 0; i < N; i++) { const z = 1 - (i + .5) / N, r = Math.sqrt(1 - z * z), a = i * 2.39996; dirs.push([r * Math.cos(a), r * Math.sin(a), z]); }
for (const k of keys) { const p = G[k].attributes.position, n = G[k].attributes.normal; for (let i = 0; i < p.count; i++) {
  if (local.has(k)) { out.push(255); continue; } const key = [p.getX(i), p.getY(i), p.getZ(i), n.getX(i), n.getY(i), n.getZ(i)].map(v => Math.round(v * 200)).join(); let v = cache.get(key);
  if (v === undefined) { const nn = new THREE.Vector3().fromBufferAttribute(n, i).normalize(), t = new THREE.Vector3(Math.abs(nn.x) > .8 ? 0 : 1, Math.abs(nn.x) > .8 ? 1 : 0, 0).cross(nn).normalize(), b = nn.clone().cross(t); let s = 0, w = 0;
    for (const d of dirs) { ray.direction.set(0, 0, 0).addScaledVector(t, d[0]).addScaledVector(b, d[1]).addScaledVector(nn, d[2]); ray.origin.fromBufferAttribute(p, i).addScaledVector(nn, .012); const h = bvh.raycastFirst(ray, 2); w += d[2]; s += d[2] * (h ? Math.min(1, h.distance / 2.5) : 1); }
    v = Math.round(255 * s / w); cache.set(key, v); } out.push(v); } }
writeFileSync('public/assets/f16ao.bin', new Uint8Array(out)); console.log('ao', out.length, 'unique', cache.size);
