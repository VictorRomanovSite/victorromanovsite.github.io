// GLB (glTF 2.0) export of the MDC-400 3D scene, assembled state on the site.
// Simplified geometry: one box per scene object (S-offsets as sheared boxes), polylines as thin boxes, crane stands as cylinders.
// Every node is named by its object code (id) or kind, and carries extras: k (kind), layer, sys, id, lab (description), m (module: 1…5, 0 project site, -1 Customer).
// Usage: node export_glb.mjs ../data/scene.json ../data/MDC-400_3D_scene.glb
import fs from 'fs';
import * as THREE from 'three';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
if (typeof globalThis.FileReader === 'undefined') {   // minimal FileReader for Node (used by GLTFExporter in binary mode)
  globalThis.FileReader = class { readAsArrayBuffer(b) { b.arrayBuffer().then(r => { this.result = r; this.onloadend && this.onloadend(); }); }
    readAsDataURL(b) { b.arrayBuffer().then(r => { this.result = 'data:application/octet-stream;base64,' + Buffer.from(r).toString('base64'); this.onloadend && this.onloadend(); }); } };
}
const [, , inp, outp] = process.argv;
const S = JSON.parse(fs.readFileSync(inp, 'utf8'));
const { L, B, W } = S;
// model axes (x east, y north, z up) -> glTF (y up, north = -Z); origin at the MDC centre
const P = (x, y, z) => new THREE.Vector3(x - L / 2, z, W / 2 - y);
const COL = { frame: 0x5b6573, floor: 0x8a8f96, raised: 0xb9c2cc, walls: 0xd7dde3, racks: 0x2b3440, cool: 0x2d8b8b, equip: 0x46607a, svc: 0x58b368,
  trays: 0x9aa3ad, vent: 0x5b4fb0, fire: 0xc2477f, entry: 0xd35400, roof: 0xb7c3cb, light: 0xf2e6a0, cctv: 0x1a2332, outdoor: 0x6d7b8a, closure: 0x2d8b8b, cust: 0xe67e22 };
const SYS = { power: 0x8c949c, opt: 0xe8c33a, low: 0x7fc4e8 };
const mats = new Map();
const mat = (c, op = 1) => { const k = c + ':' + op; if (!mats.has(k)) mats.set(k, new THREE.MeshStandardMaterial({ color: c, transparent: op < 1, opacity: op, metalness: 0.1, roughness: 0.8 })); return mats.get(k); };
const root = new THREE.Group(); root.name = 'MDC-400';
const groups = {};
const grp = (name) => { if (!groups[name]) { const g = new THREE.Group(); g.name = name; root.add(g); groups[name] = g; } return groups[name]; };
const used = new Map();
const uname = (n) => { const c = (used.get(n) || 0) + 1; used.set(n, c); return c === 1 ? n : n + '.' + c; };
function boxMesh(b, color, op, dz) {
  const [x0, y0, z0, x1, y1, z1] = b; const sx = x1 - x0, sy = z1 - z0, sz = y1 - y0;
  const g = new THREE.BoxGeometry(Math.max(sx, 1e-3), Math.max(sy, 1e-3), Math.max(sz, 1e-3));
  const m = new THREE.Mesh(g, mat(color, op)); m.position.copy(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2));
  if (dz) {   // inclined S-offset: shear the box along its length
    const along = sx >= sz ? 'x' : 'z'; const len = along === 'x' ? sx : sz; const k = (dz[1] - dz[0]) / len;
    const sgn = along === 'x' ? 1 : -1; const M4 = new THREE.Matrix4();
    if (along === 'x') M4.set(1, 0, 0, 0, k, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1); else M4.set(1, 0, 0, 0, 0, 1, sgn * k, 0, 0, 0, 1, 0, 0, 0, 0, 1);
    g.applyMatrix4(M4); m.position.y = (dz[0] + dz[1]) / 2 + (z1 - z0) / 2;
  }
  return m;
}
function seg(a, b, w, color) {   // thin box between two model points
  const pa = P(...a), pb = P(...b); const d = pb.clone().sub(pa); const len = d.length();
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, w, Math.max(len, 1e-3)), mat(color)); m.position.copy(pa.clone().add(pb).multiplyScalar(0.5)); m.lookAt(pb); return m;
}
function tagged(obj, o, name) {
  obj.name = uname(name); obj.userData = { k: o.k, layer: o.layer || (o.m === -1 ? 'cust' : ''), sys: o.sys || '', id: o.id || '', lab: o.lab || '', m: o.m }; return obj;
}
for (const o of S.objs) {
  if (!o.b) continue;
  const b = o.b.slice();
  if (o.m >= 1) { b[1] += (o.m - 1) * B; b[4] += (o.m - 1) * B; }
  if (o.k === 'closure') continue;   // transport closures are removed on site
  const color = o.k === 'tray' ? SYS[o.sys] || COL.trays : COL[o.layer] || 0x888888;
  const op = o.layer === 'svc' ? 0.35 : 1;
  const m = boxMesh(b, color, op, o.dz);
  grp(o.m >= 1 ? 'Module M' + o.m : 'Site (project)').add(tagged(m, o, o.id || o.k));
}
for (const o of S.cust) {
  const c = { ...o, m: -1, layer: 'cust' }; let obj = null;
  if (o.b) obj = boxMesh(o.b, COL.cust, 0.5);
  else if (o.pts) { obj = new THREE.Group(); for (let i = 0; i + 1 < o.pts.length; i++) obj.add(seg(o.pts[i], o.pts[i + 1], o.thin ? 0.03 : 0.06, COL.cust)); }
  else if (o.poly) { obj = new THREE.Group(); const h = o.h || 2; for (let i = 0; i < o.poly.length; i++) { const a = o.poly[i], q = o.poly[(i + 1) % o.poly.length];
      obj.add(seg([a[0], a[1], h / 2], [q[0], q[1], h / 2], 0.05, COL.cust)); } }
  else if (o.c) { obj = new THREE.Mesh(new THREE.CylinderGeometry(3, 3, 0.05, 32), mat(COL.cust, 0.4)); obj.position.copy(P(o.c[0], o.c[1], 0.03)); }
  else if (o.p) { obj = new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 8), mat(COL.cust)); obj.position.copy(P(...o.p)); }
  if (obj) grp('Customer scope').add(tagged(obj, c, o.tag || o.k));
}
const scene = new THREE.Scene(); scene.name = 'MDC-400 on site'; scene.add(root);
new GLTFExporter().parse(scene, (res) => {
  fs.writeFileSync(outp, Buffer.from(res));
  let n = 0; root.traverse(x => { if (x.isMesh) n++; });
  console.log(outp, res.byteLength, 'bytes, meshes', n);
}, (e) => { console.error(e); process.exit(1); }, { binary: true });
