// The Blender F-16 (GLB) driven by the flight model. Model frame: x right, y up, z aft, origin at the CG.
import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'; import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
const D = Math.PI / 180, cl = (x, a, b) => x < a ? a : x > b ? b : x, V = (x, y, z) => new THREE.Vector3(x, y, z).normalize();
const MOVE = /^(LE_Flap|Flaperon|Stabilator|Rudder|Speedbrake|Nose_|Main_|Landing_Light|Nozzle_(Outer|Seals|Ribs|Inner|Conv)|Pilot_)/;
// hinge axes: +angle = trailing edge down (surfaces), right-hand side; mirrored for the left
const AX = { LE_Flap: V(3.26, 0, 2.3935), Flaperon: V(2.19, 0, .395), Stabilator: V(1, -.176, 0), Rudder: V(0, 1.78, .6438) };
export class Jet {
  static async load(url) { const g = await new GLTFLoader().loadAsync(url); return new Jet(g); }
  constructor(g) {
    this.root = new THREE.Group(); const src = g.scene; src.updateMatrixWorld(true); this.n = {}; const st = new Map(), mats = new Set(), rm = [];
    src.traverse(o => { if (o.name) this.n[o.name] = o; if (!o.isMesh) return; mats.add(o.material); let p = o, mv = false; while (p) { if (MOVE.test(p.name)) mv = true; p = p.parent; } if (mv) return;
      const q = new THREE.BufferGeometry(), keep = !!o.material.map; for (const k of keep ? ['position', 'normal', 'uv'] : ['position', 'normal']) if (o.geometry.attributes[k]) q.setAttribute(k, o.geometry.attributes[k].clone()); q.setIndex(o.geometry.index); q.applyMatrix4(o.matrixWorld); if (!st.has(o.material)) st.set(o.material, []); st.get(o.material).push(q); rm.push(o); });
    rm.forEach(o => o.removeFromParent()); this.root.add(src); // static parts collapse to one draw per material
    for (const [m, gs] of st) { const G = mergeGeometries(gs); if (!G) throw new Error('merge ' + m.name); const x = new THREE.Mesh(G, m); x.name = 'static_' + m.name; this.root.add(x); this.n[x.name] = x; }
    for (const m of mats) { m.envMapIntensity = /Intake|Bay|Ceramic|Heat|Turbine/.test(m.name) ? .28 : /Cockpit|Black|Seat|Cushion|Switch/.test(m.name) ? .45 : 1; if (m.name === 'Canopy_Glass') { m.depthWrite = false; m.side = 2; } if (/Intake|Ceramic/.test(m.name)) m.color.multiplyScalar(.55); if (m.map) m.map.anisotropy = 4; if (m.name === 'Screens') m.emissiveIntensity = 1.6; if (/^Nav_/.test(m.name)) m.emissiveIntensity = 3; }
    this.glass = this.n.static_Canopy_Glass; this.mx = new THREE.AnimationMixer(src); g.animations.filter(a => !/^Nozzle/.test(a.name)).forEach(a => this.mx.clipAction(a).play());
    this.morph = []; src.traverse(o => { if (o.isMesh && o.morphTargetInfluences) this.morph.push(o); }); this.base = {}; for (const k in this.n) this.base[k] = { p: this.n[k].position.clone(), q: this.n[k].quaternion.clone() };
    this.gearN = Object.keys(this.n).filter(k => /^(Nose_Gear|Main_Gear_[LR])$/.test(k)).map(k => this.n[k]); this.head = ['Pilot_Helmet', 'Pilot_Visor', 'Pilot_Mask', 'Pilot_Harness'].map(k => this.n[k]).filter(Boolean); this.t = 0; this.spin = 0; this.q = new THREE.Quaternion(); this.q2 = new THREE.Quaternion(); this.ax = new THREE.Vector3();
    const fl = this.flame = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 32, 32, true).rotateX(Math.PI / 2).translate(0, 0, .5), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: 2, uniforms: { t: { value: 0 }, a: { value: 0 } },
      vertexShader: 'uniform float a,t; varying float z; varying vec3 vN,vV; void main(){ z=position.z; float r=mix(.40,.04,pow(z,1.4))*(1.+.10*sin(z*26.)*(1.-z)); vec3 p=vec3(position.xy*r,z*(1.4+4.4*a)*(1.+.03*sin(t*61.))); vN=normalMatrix*vec3(position.xy,0.); vec4 m=modelViewMatrix*vec4(p,1.); vV=-m.xyz; gl_Position=projectionMatrix*m; }',
      fragmentShader: 'uniform float a,t; varying float z; varying vec3 vN,vV; void main(){ float f=abs(dot(normalize(vN),normalize(vV))); float d=.45+.55*pow(abs(sin(z*19.5)),2.); vec3 c=mix(vec3(.62,.66,1.),vec3(1.,.48,.16),smoothstep(.0,.55,z)); float k=pow(f,1.6)*(1.-smoothstep(.1,1.,z))*a*d; gl_FragColor=vec4(c*k*1.7,k); }' })); fl.position.set(0, .02, 5.0); fl.frustumCulled = false; this.root.add(fl);
    const hot = this.hot = new THREE.Mesh(new THREE.CircleGeometry(.47, 40), new THREE.MeshBasicMaterial({ color: 0xff8a3a, transparent: true, toneMapped: false, depthWrite: false, blending: THREE.AdditiveBlending })); hot.position.set(0, .02, 4.55); this.root.add(hot);
    // transonic vapour cone and high-g vapour over the wing
    const vm = (fs) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, uniforms: { a: { value: 0 }, t: { value: 0 } }, vertexShader: 'varying vec2 u; varying vec3 vN,vV; void main(){ u=uv; vN=normalMatrix*normal; vec4 m=modelViewMatrix*vec4(position,1.); vV=-m.xyz; gl_Position=projectionMatrix*m; }', fragmentShader: fs });
    this.cone = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 6.2, 5.2, 48, 1, true).rotateX(-Math.PI / 2), vm('uniform float a,t; varying vec2 u; varying vec3 vN,vV; void main(){ float f=1.-abs(dot(normalize(vN),normalize(vV))); float n=.75+.25*sin(u.x*90.+t*40.)*sin(u.x*37.-t*23.); float k=a*(.18+.6*f)*smoothstep(0.,.25,u.y)*pow(u.y,.7)*n; gl_FragColor=vec4(vec3(.95),k*.75); }')); this.cone.position.set(0, 0, 1.6); this.root.add(this.cone);
    const vg = new THREE.BufferGeometry(), P = [], U = []; for (const s of [-1, 1]) { const q = [[.8, .55, -2.6], [1.3, .5, -1.0], [4.4, .3, 1.0], [4.4, .3, 2.4], [1.0, 1.1, 2.6]]; for (const [i, j, k] of [[0, 1, 4], [1, 2, 4], [2, 3, 4]]) for (const v of [i, j, k]) { P.push(q[v][0] * s, q[v][1], q[v][2]); U.push(v / 4, v === 4 ? 0 : v === 3 ? .1 : 1); } } vg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); vg.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); vg.computeVertexNormals();
    this.vap = new THREE.Mesh(vg, vm('uniform float a,t; varying vec2 u; void main(){ float n=.7+.3*sin(u.x*60.+t*70.)*sin(u.y*31.-t*50.); gl_FragColor=vec4(vec3(.96),a*smoothstep(0.,1.,u.y)*n*.42); }')); this.root.add(this.vap);
  }
  rot(name, axis, a) { const o = this.n[name]; if (o) o.quaternion.copy(this.base[name].q).multiply(this.q.setFromAxisAngle(axis, a)); }
  update(f, dt) {
    this.t += dt; const m = v => this.ax.set(v.x, -v.y, -v.z), g = f.gearPos; this.mx.setTime((25 + (1 - g) * 99) / 30);
    const el = f.el * D, da = f.ail * D * .25, a = f.ail * D, tf = f.tef * 20 * D, lf = -f.lef * D;
    this.rot('Stabilator_R', AX.Stabilator, el + da); this.rot('Stabilator_L', m(AX.Stabilator), el - da); this.rot('Flaperon_R', AX.Flaperon, tf + a); this.rot('Flaperon_L', m(AX.Flaperon), tf - a); this.rot('LE_Flap_R', AX.LE_Flap, lf); this.rot('LE_Flap_L', m(AX.LE_Flap), lf); this.rot('Rudder', AX.Rudder, -f.rud * D);
    this.ax.set(1, 0, 0); const sb = f.sb * 60 * D; for (const s of ['R', 'L']) { this.rot('Speedbrake_Upper_' + s, this.ax, -sb); this.rot('Speedbrake_Lower_' + s, this.ax, sb); }
    this.spin += (f.wow ? f.gs : f.spinV || 0) * dt / .345; f.spinV = f.wow ? f.gs : (f.spinV || 0) * (1 - dt * .8);
    const N = this.n, B = this.base; for (const [ax, w, i] of [['Main_Axle_L', 'Main_Wheel_L', 1], ['Main_Axle_R', 'Main_Wheel_R', 2]]) { if (N[ax]) N[ax].position.copy(B[ax].p).y += f.comp[i] * .85; for (const p of ['_Tyre', '_Rim', '_Hub']) if (N[w + p]) N[w + p].rotation.x = -this.spin; }
    if (N.Nose_Steer) { N.Nose_Steer.position.copy(B.Nose_Steer.p).y += f.comp[0] * .85; if (f.wow) N.Nose_Steer.quaternion.multiply(this.q.setFromAxisAngle(this.ax.set(0, 1, 0), -f.input.yaw * .4)); for (const p of ['_Tyre', '_Rim', '_Hub']) if (N['Nose_Wheel' + p]) N['Nose_Wheel' + p].rotation.x = -this.spin * 1.5; }
    for (const o of this.gearN) o.visible = !f.gearBroken;
    const op = f.ab > 0 ? .55 + .45 * f.ab : cl(1 - f.rpm * 1.05, 0, .7); this.mo = (this.mo ?? op) + (op - (this.mo ?? op)) * Math.min(1, dt * 3); for (const o of this.morph) o.morphTargetInfluences[0] = this.mo;
    this.flame.visible = f.ab > .01; this.flame.material.uniforms.t.value = this.t; this.flame.material.uniforms.a.value = f.ab; this.hot.material.color.setRGB(1.1 + f.ab, .32 + f.ab * .5, .08 + f.ab * .35).multiplyScalar(cl(f.rpm * .35 + f.ab, 0, 1.2));
    const M = f.mach || 0, wet = cl(1 - (f.alt || 0) / 5000, 0, 1), c = cl(1 - Math.abs(M - .99) / .055, 0, 1) * (.4 + .6 * wet), v = f.wow ? 0 : cl((f.nz - 4.8) / 3, 0, 1) * wet; for (const [o, k] of [[this.cone, c], [this.vap, v]]) { o.visible = k > .02; o.material.uniforms.a.value = k; o.material.uniforms.t.value = this.t; }
  }
  cockpit(on) { this.head.forEach(o => { o.visible = !on; }); if (this.glass) this.glass.visible = !on; }
}
