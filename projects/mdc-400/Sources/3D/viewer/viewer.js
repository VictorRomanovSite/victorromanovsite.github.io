// Interactive 3D viewer of the MDC-400 (three.js): five modules; stages factory, road, rail, convoy, crane lift, site; Customer's scope.
// Scene data: window.SCENE written by model/scene.py (geometry from mc_model.py).
// Build: build/build_page.py (esbuild viewer.js --bundle --minify --format=iife; page_template.html takes the scene JSON and the bundle).
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { CSS2DRenderer, CSS2DObject } from 'three/examples/jsm/renderers/CSS2DRenderer.js';
const S = window.SCENE; const L = S.L, B = S.B, W = S.W, HM = S.H, NM = S.NM, ZF = S.ZF, ZT = S.ZT, ZC = S.ZC;
const P = (x, y, z) => new THREE.Vector3(x - L / 2, z, W / 2 - y);   // model (x east, y north, z up) -> three (north = -Z), no mirroring
const app = document.getElementById('view');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.localClippingEnabled = true;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; app.appendChild(renderer.domElement);
const lr = new CSS2DRenderer(); lr.domElement.className = 'lr'; app.appendChild(lr.domElement);
// ---------- HTML labels
const tags = []; const PRI = { meas: 0, dim: 1, note: 2, cust: 3, mod: 4, eq: 5 };
function tag(text, cls = 'eq', maxD = 1e9, cx = 0.5, cy = 0.5) { const d = document.createElement('div'); d.className = 'lbl ' + cls; d.textContent = text;
  const o = new CSS2DObject(d); o.center.set(cx, cy); o.userData.maxD = maxD; o.userData.pri = PRI[cls.split(' ')[0]] ?? 5; o.userData.noOcc = cls === 'note'; tags.push(o); return o; }
function dropTags(g) { g.traverse(o => { if (o.isCSS2DObject) { o.element.remove(); const i = tags.indexOf(o); if (i >= 0) tags.splice(i, 1); } }); }
function chainVisible(o) { while (o) { if (!o.visible) return false; o = o.parent; } return true; }
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xeef3f1);
const camera = new THREE.PerspectiveCamera(40, 1, 0.02, 800);
const controls = new OrbitControls(camera, renderer.domElement); controls.enableDamping = true;
scene.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 1.1));
const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(-20, 34, 26); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, far: 140 }); scene.add(sun);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.MeshStandardMaterial({ color: 0xc9d3cf, roughness: 1 }));
ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
const grid = new THREE.GridHelper(400, 400, 0xb3c0bb, 0xbfcac6); grid.position.y = 0.002; scene.add(grid);
// ---------- textures
function tex(w, h, draw, rx = 1, ry = 1) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 8; return t; }
const perf = tex(256, 512, (g, w, h) => { g.fillStyle = '#2a2e33'; g.fillRect(0, 0, w, h); g.fillStyle = '#0c0d0f';
  for (let y = 40; y < h - 40; y += 7) for (let x = 14 + ((y / 7) % 2) * 3.5; x < w - 14; x += 7) { g.beginPath(); g.arc(x, y, 2.4, 0, 7); g.fill(); }
  g.fillStyle = '#9aa3ad'; g.fillRect(w - 26, h / 2 - 30, 8, 60); g.strokeStyle = '#3d434a'; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6); });
const perfRear = tex(256, 512, (g, w, h) => { g.drawImage(perf.image, 0, 0); g.fillStyle = '#3d434a'; g.fillRect(w / 2 - 3, 0, 6, h); });
const grille = tex(256, 512, (g, w, h) => { g.fillStyle = '#26292d'; g.fillRect(0, 0, w, h); g.fillStyle = '#0a0b0c';
  for (let y = 70; y < h - 20; y += 9) g.fillRect(16, y, w - 32, 5); g.fillStyle = '#5ec2b7'; g.fillRect(w / 2 - 34, 18, 68, 34); g.fillStyle = '#123'; g.font = 'bold 18px Arial'; g.fillText('22.0°', w / 2 - 26, 42); });
const tiles = tex(240, 240, (g, w, h) => { g.fillStyle = '#d7dbd9'; g.fillRect(0, 0, w, h); g.strokeStyle = '#9aa29f'; g.lineWidth = 3; g.strokeRect(1.5, 1.5, w - 3, h - 3); }, (L - 0.32) / 0.6, B / 0.6);
const panel = tex(256, 256, (g, w, h) => { g.fillStyle = '#e4e7ea'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c3c8cd'; g.lineWidth = 2; for (let x = 0; x < w; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } });
const cab = (bg, line, extra) => tex(256, 512, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = line; g.lineWidth = 6; g.strokeRect(4, 4, w - 8, h - 8);
  g.beginPath(); g.moveTo(w / 2, 4); g.lineTo(w / 2, h - 4); g.stroke(); g.fillStyle = line; g.fillRect(w / 2 - 22, h / 2 - 30, 8, 60); g.fillRect(w / 2 + 14, h / 2 - 30, 8, 60); extra && extra(g, w, h); });
const boardT = cab('#d3d8dd', '#8d969f'), weakT = cab('#55606c', '#2c333b'), batT = cab('#3f6f6a', '#24423f', (g, w) => { g.fillStyle = '#9fd3c7'; g.fillRect(w / 2 - 40, 40, 80, 24); });
const upsT = tex(256, 512, (g, w, h) => { g.fillStyle = '#eceff1'; g.fillRect(0, 0, w, h); g.fillStyle = '#26292d'; g.fillRect(40, 50, w - 80, 70); g.fillStyle = '#5ec2b7'; g.fillRect(56, 64, 70, 40);
  g.strokeStyle = '#b8bfc6'; g.lineWidth = 3; for (let y = 170; y < h - 30; y += 34) { g.strokeRect(20, y, w - 40, 26); } });
const fanT = tex(256, 256, (g, w, h) => { g.fillStyle = '#c5ccd3'; g.fillRect(0, 0, w, h); g.fillStyle = '#2b3036'; g.beginPath(); g.arc(w / 2, h / 2, 100, 0, 7); g.fill(); g.strokeStyle = '#8d969f'; g.lineWidth = 4;
  for (let r = 20; r < 100; r += 16) { g.beginPath(); g.arc(w / 2, h / 2, r, 0, 7); g.stroke(); } });
const louvT = tex(256, 256, (g, w, h) => { g.fillStyle = '#55657a'; g.fillRect(0, 0, w, h); g.fillStyle = '#323d4b'; for (let y = 10; y < h; y += 14) g.fillRect(10, y, w - 20, 7); });
// ---------- materials
const std = (o) => new THREE.MeshStandardMaterial(o);
const M = {
  svc: std({ color: 0x2e9e5b, transparent: true, opacity: 0.35, depthWrite: false }),
  steel: std({ color: 0x3e4a5c, metalness: 0.5, roughness: 0.5 }), fitting: std({ color: 0x23272d, metalness: 0.6, roughness: 0.4 }),
  floorbase: std({ color: 0x8a9096, roughness: 0.8 }), rf: std({ map: tiles, roughness: 0.9 }), ped: std({ color: 0x9ba3a8, metalness: 0.6, roughness: 0.4 }),
  ceiling: std({ color: 0xf4f5f6, roughness: 0.9, side: THREE.DoubleSide }), roof: std({ color: 0x9fa9b4, roughness: 0.7 }),
  wall: std({ map: panel, roughness: 0.8 }), part: std({ color: 0xdfe4e8, roughness: 0.85 }), door: std({ color: 0x5e7a91, roughness: 0.6 }),
  closure: std({ color: 0x2d8b8b, transparent: true, opacity: 0.18, side: THREE.DoubleSide, depthWrite: false }),
  body: std({ color: 0x1b1e22, roughness: 0.6, metalness: 0.3 }), front: std({ map: perf, roughness: 0.6, metalness: 0.3 }), rear: std({ map: perfRear, roughness: 0.6, metalness: 0.3 }),
  inrow: std({ map: grille, roughness: 0.6, metalness: 0.3 }), brush: std({ color: 0x050505, roughness: 1 }), pdu: std({ color: 0x111111, roughness: 0.5 }),
  trayP: std({ color: 0xc0c4c8, metalness: 0.9, roughness: 0.3 }), trayL: std({ color: 0x86a9c4, metalness: 0.7, roughness: 0.35 }), trayO: std({ color: 0xd4b106, metalness: 0.5, roughness: 0.4 }),
  lum: std({ color: 0xffffff, emissive: 0xfff6d8, emissiveIntensity: 0.6 }), lumout: std({ color: 0xffffff, emissive: 0xfff6d8, emissiveIntensity: 0.6 }),
  exit: std({ color: 0x1e9e4a, emissive: 0x1e9e4a, emissiveIntensity: 0.5 }), cam: std({ color: 0x20262e, roughness: 0.4 }), ppku: std({ color: 0xd9dde1, roughness: 0.6 }),
  ups: std({ map: upsT, roughness: 0.5 }), upsS: std({ color: 0xdfe3e6, roughness: 0.5 }), board: std({ map: boardT, roughness: 0.6 }), boardS: std({ color: 0xc9ced3, roughness: 0.6 }),
  weak: std({ map: weakT, roughness: 0.6 }), weakS: std({ color: 0x4a545f }), bat: std({ map: batT, roughness: 0.6 }), batS: std({ color: 0x35605b }),
  zip: std({ color: 0xa8b3bd }), gas: std({ color: 0xb8312f, metalness: 0.3, roughness: 0.4 }), vent: std({ color: 0x8aa0b3 }), split: std({ color: 0xf2f4f6 }),
  gzsh: std({ color: 0xc8a03c, metalness: 0.7, roughness: 0.3 }), plinth: std({ color: 0x4a5560 }), hot: std({ color: 0xa9b6c2, transparent: true, opacity: 0.55 }),
  outunit: std({ map: fanT }), outS: std({ color: 0xc5ccd3 }), dgu: std({ map: louvT }), dguS: std({ color: 0x55657a }), step: std({ color: 0xa7a59c, roughness: 1 }),
  veh: std({ color: 0x51606e, roughness: 0.7, metalness: 0.3 }), vehDeck: std({ color: 0x7a5a3a, roughness: 0.9 }), tyre: std({ color: 0x151515, roughness: 0.9 }),
  cab: std({ color: 0x2d8b8b, roughness: 0.5, metalness: 0.2 }), concrete: std({ color: 0xa7a59c, roughness: 1 }),
  sling: new THREE.LineBasicMaterial({ color: 0xd9822b }), gauge: new THREE.LineDashedMaterial({ color: 0xc0392b, dashSize: 0.2, gapSize: 0.12 }),
  cust: std({ color: 0xe67e22, transparent: true, opacity: 0.38, depthWrite: false, side: THREE.DoubleSide }),
  custS: std({ color: 0xe67e22, roughness: 0.7 }), custF: std({ color: 0xe67e22, transparent: true, opacity: 0.11, depthWrite: false, side: THREE.DoubleSide }),
  custLine: new THREE.LineDashedMaterial({ color: 0xd35400, dashSize: 0.35, gapSize: 0.2 })
};
const pickables = [];
function boxMesh(b, mat, info) { const [x0, y0, z0, x1, y1, z1] = b; const g = new THREE.BoxGeometry(Math.max(x1 - x0, 1e-3), Math.max(z1 - z0, 1e-3), Math.max(y1 - y0, 1e-3));
  const m = new THREE.Mesh(g, mat); m.position.copy(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); m.castShadow = m.receiveShadow = !(mat.transparent);
  if (info) { m.userData.info = info; pickables.push(m); } return m; }
// three box faces: [+x,-x,top,bottom,+Z (south, model -y),-Z (north, model +y)]; equipment front faces the aisle: model -y or +y
function faced(mat, side, face) { const a = [side, side, side, side, side, side]; a[face] = mat; return a; }
// ---------- groups: MDC (modules), project objects on the site, Customer scope
const mcod = new THREE.Group(); scene.add(mcod);
const mods = {}; for (let m = 1; m <= NM; m++) { mods[m] = new THREE.Group(); mods[m].userData.m = m; mcod.add(mods[m]); }
const siteP = new THREE.Group(); scene.add(siteP); const custG = new THREE.Group(); scene.add(custG);
const LG = {}, layersOf = {};
function lay(m, name) { const k = m + '|' + name; if (!LG[k]) { const g = new THREE.Group(); (m > 0 ? mods[m] : siteP).add(g); LG[k] = g; (layersOf[name] = layersOf[name] || []).push(g); } return LG[k]; }
// ---------- racks and air conditioners
function cabinet(o, parent) {
  const [x0, y0, z0, x1, y1, z1] = o.b, w = x1 - x0, d = y1 - y0, h = z1 - z0; const g = new THREE.Group();
  const body = boxMesh([x0 + 0.004, y0 + 0.02, z0, x1 - 0.004, y1 - 0.02, z1], M.body, o.lab); g.add(body);
  if (o.k === 'filler') { body.material = M.steel; return g; }
  const dF = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.01, h - 0.06), o.k === 'inrow' ? M.inrow : M.front);
  dF.position.copy(P((x0 + x1) / 2, y0 + 0.018, z0 + h / 2)); dF.userData.info = o.lab; pickables.push(dF); g.add(dF);
  const dR = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.01, h - 0.06), o.k === 'inrow' ? M.inrow : M.rear);
  dR.position.copy(P((x0 + x1) / 2, y1 - 0.018, z0 + h / 2)); dR.rotation.y = Math.PI; dR.userData.info = o.lab; pickables.push(dR); g.add(dR);
  if (o.k !== 'inrow') {
    for (const xx of [x0 + 0.12, x1 - 0.18]) g.add(boxMesh([xx, y0 + d / 2 - 0.12, z1 - 0.003, xx + 0.06, y0 + d / 2 + 0.12, z1 + 0.001], M.brush));
    for (const xx of [x0 + 0.06, x1 - 0.11]) g.add(boxMesh([xx, y1 - 0.2, z0 + 0.15, xx + 0.05, y1 - 0.14, z1 - 0.15], M.pdu, 'PDU APC AP8886: 0U, 32 A, three phases'));
  }
  const s = tag(o.id, o.k === 'inrow' ? 'eq c' : 'eq', 9); s.position.copy(P((x0 + x1) / 2, y0 - 0.02, z1 + 0.08)); parent.add(s);
  return g;
}
function tray(o) {
  const [x0, y0, z0, x1, y1] = o.b; const alongX = (x1 - x0) > (y1 - y0); const len = alongX ? x1 - x0 : y1 - y0; const w = alongX ? y1 - y0 : x1 - x0;
  const g = new THREE.Group(); const mat = o.sys === 'power' ? M.trayP : o.sys === 'opt' ? M.trayO : M.trayL; const r = 0.003, hW = o.b[5] - o.b[2]; const im = new THREE.Matrix4();
  const geoL = new THREE.CylinderGeometry(r, r, len, 5); geoL.rotateZ(Math.PI / 2); const inst = new THREE.InstancedMesh(geoL, mat, 6);
  for (let i = 0; i < 6; i++) { const off = -w / 2 + (i / 5) * w; const zz = (i === 0 || i === 5) ? hW : 0;
    const c = alongX ? P((x0 + x1) / 2, (y0 + y1) / 2 + off, z0 + zz) : P((x0 + x1) / 2 + off, (y0 + y1) / 2, z0 + zz); im.makeRotationY(alongX ? 0 : Math.PI / 2); im.setPosition(c); inst.setMatrixAt(i, im); }
  g.add(inst); const nC = Math.max(2, Math.floor(len / 0.1)); const instC = new THREE.InstancedMesh(new THREE.CylinderGeometry(r, r, 1, 5), mat, nC * 3); let k = 0;
  const q = new THREE.Quaternion(), sc = new THREE.Vector3();
  for (let j = 0; j < nC; j++) { const a = (alongX ? x0 : y0) + ((j + 0.5) / nC) * len;
    for (const [u0, v0, u1, v1] of [[-w / 2, 0, w / 2, 0], [-w / 2, 0, -w / 2, hW], [w / 2, 0, w / 2, hW]]) {
      const pa = alongX ? P(a, (y0 + y1) / 2 + u0, z0 + v0) : P((x0 + x1) / 2 + u0, a, z0 + v0), pb = alongX ? P(a, (y0 + y1) / 2 + u1, z0 + v1) : P((x0 + x1) / 2 + u1, a, z0 + v1);
      const dir = new THREE.Vector3().subVectors(pb, pa); const l = dir.length(); q.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize()); im.compose(pa.clone().lerp(pb, 0.5), q, sc.set(1, l, 1)); instC.setMatrixAt(k++, im); } }
  g.add(instC); g.add(boxMesh([x0, y0, z0, x1, y1, z0 + hW], new THREE.MeshBasicMaterial({ visible: false }), o.lab));
  if (o.dz) { const k = (o.dz[1] - o.dz[0]) / len, S4 = new THREE.Matrix4();   // inclined S-offset: upward shear along the part length
    if (alongX) S4.set(1, 0, 0, 0, k, 1, 0, -k * (x0 - L / 2), 0, 0, 1, 0, 0, 0, 0, 1); else S4.set(1, 0, 0, 0, 0, 1, -k, k * (W / 2 - y0), 0, 0, 1, 0, 0, 0, 0, 1);
    g.matrixAutoUpdate = false; g.matrix.copy(S4); }
  return g;
}
// switchroom, battery and fire extinguishing equipment: front towards the passage
const EQM = { ups: ['ups', 'upsS'], board: ['board', 'boardS'], weak: ['weak', 'weakS'], bat: ['bat', 'batS'] };
function equip(o, parent) {
  const [x0, y0, z0, x1, y1, z1] = o.b; let m;
  if (o.k === 'gas') { const r = (x1 - x0) / 2; m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, z1 - z0, 20), M.gas); m.position.copy(P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); m.castShadow = true; m.userData.info = o.lab; pickables.push(m); }
  else if (EQM[o.k]) { const yl = y0 + (o.m - 1) * B; const face = (yl < 2.5 && o.k !== 'bat') || (o.k === 'bat' && y0 + (o.m - 1) * B < 3.0) ? 5 : 4;   // at the south wall facing north (model +y), at the partition facing south
    m = boxMesh(o.b, faced(M[EQM[o.k][0]], M[EQM[o.k][1]], face), o.lab); }
  else m = boxMesh(o.b, M[o.k] || M.steel, o.lab);
  if (o.id && ['ups', 'board', 'weak', 'bat', 'gas', 'vent', 'ppku'].includes(o.k)) { const s = tag(o.id, 'eq', 9); s.position.copy(P((x0 + x1) / 2, (y0 + y1) / 2, z1 + 0.1)); parent.add(s); }
  return m;
}
for (const o of S.objs) {
  if (o.k === 'mod') { const s = tag(o.lab.split(':')[0], 'mod'); s.userData.full = o.lab; s.position.copy(P(o.b[0], o.b[1], o.b[2])); lay(o.m, 'modtags').add(s); continue; }
  const g = lay(o.m, o.layer);
  if (['rack', 'rack800', 'inrow', 'filler'].includes(o.k)) g.add(cabinet(o, g));
  else if (o.k === 'tray') g.add(tray(o));
  else if (o.k === 'pedestals') { const [x0, y0, z0, x1, y1, z1] = o.b; const pts = []; for (let x = x0 + 0.3; x < x1; x += 0.6) for (let y = y0 + 0.05; y < y1; y += 0.6) pts.push([x, y]);
    const inst = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.012, 0.012, z1 - z0, 6), M.ped, pts.length); const im = new THREE.Matrix4();
    pts.forEach(([x, y], i) => { im.makeTranslation(P(x, y, (z0 + z1) / 2)); inst.setMatrixAt(i, im); }); g.add(inst); }
  else if (o.k === 'rf') g.add(boxMesh(o.b, [M.floorbase, M.floorbase, M.rf, M.floorbase, M.floorbase, M.floorbase], o.lab));
  else if (o.m === 0 && o.k === 'outunit') { const m = boxMesh(o.b, [M.outS, M.outS, M.outunit, M.outS, M.outS, M.outS], o.lab); g.add(m); }
  else if (o.m === 0 && o.k === 'dgu') { g.add(boxMesh(o.b, [M.dgu, M.dgu, M.dguS, M.dguS, M.dgu, M.dgu], o.lab)); const s = tag('DGS (design, location nominal)', 'mod'); s.position.copy(P((o.b[0] + o.b[3]) / 2, (o.b[1] + o.b[4]) / 2, 3.3 + 0.5)); g.add(s); }
  else if (['ups', 'board', 'weak', 'bat', 'gas', 'vent', 'split', 'zip', 'gzsh', 'plinth', 'ppku'].includes(o.k)) g.add(equip(o, g));
  else g.add(boxMesh(o.b, M[o.k] || M.steel, o.lab));
}
{ const s = tag('Condensers OU01–OU14 on the ground (design)', 'mod'); s.position.copy(P(7.215, 16.435, 2.4)); lay(0, 'outdoor').add(s); }   // centre of the condenser zone: OUT_FRAME (0; 13.61; 14.43 × 5.65 m)
// ---------- Customer scope
function dashed(pts, parent) { const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), M.custLine); l.computeLineDistances(); parent.add(l); return l; }
function outline(b, parent) { const [x0, y0, z0, x1, y1, z1] = b; const zz = z1 + 0.01; dashed([P(x0, y0, zz), P(x1, y0, zz), P(x1, y1, zz), P(x0, y1, zz), P(x0, y0, zz)], parent);
  if (z1 - z0 > 0.2) { dashed([P(x0, y0, z0 + 0.01), P(x1, y0, z0 + 0.01), P(x1, y1, z0 + 0.01), P(x0, y1, z0 + 0.01), P(x0, y0, z0 + 0.01)], parent);
    for (const [x, y] of [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) dashed([P(x, y, z0), P(x, y, z1)], parent); } }
const CM = new THREE.MeshStandardMaterial({ color: 0xd35400, roughness: 0.6 });
function bar(a, b, r, mat) { const d = new THREE.Vector3().subVectors(b, a); const l = d.length(); const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, l, 8), mat);
  m.position.copy(a).lerp(b, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return m; }
for (const c of S.cust) {
  if (c.k === 'pad' || c.k === 'box' || c.k === 'road') { const m = boxMesh(c.b, c.k === 'road' ? M.custF : M.cust, c.lab); m.renderOrder = 2; custG.add(m); outline(c.b, custG);
    if (c.tag) { const s = tag(c.tag, 'cust'); s.position.copy(P((c.b[0] + c.b[3]) / 2, (c.b[1] + c.b[4]) / 2, c.b[5] + 0.4)); custG.add(s); } }
  else if (c.k === 'fence') { const pts = c.poly.concat([c.poly[0]]);
    for (let i = 0; i < 4; i++) { const [a, b] = [pts[i], pts[i + 1]]; const spans = [];
      if (i === 3) { spans.push([a, [a[0], c.gate[1]]], [[a[0], c.gate[0]], b]); } else spans.push([a, b]);
      for (const [p, q] of spans) { const len = Math.hypot(q[0] - p[0], q[1] - p[1]); const n = Math.max(1, Math.round(len / 2.5));
        const pane = boxMesh([Math.min(p[0], q[0]) - 0.01, Math.min(p[1], q[1]) - 0.01, 0, Math.max(p[0], q[0]) + 0.01, Math.max(p[1], q[1]) + 0.01, c.h], M.custF, c.lab); custG.add(pane);
        for (let j = 0; j <= n; j++) { const x = p[0] + (q[0] - p[0]) * j / n, y = p[1] + (q[1] - p[1]) * j / n; custG.add(bar(P(x, y, 0), P(x, y, c.h), 0.035, CM)); }
        dashed([P(p[0], p[1], c.h), P(q[0], q[1], c.h)], custG); } }
    const s = tag('Fence and gate (nominal)', 'cust'); s.position.copy(P(c.poly[0][0], (c.gate[0] + c.gate[1]) / 2, c.h + 0.5)); custG.add(s); }
  else if (c.k === 'cable') { const pts = c.pts.map(p => P(...p)); for (let i = 0; i < pts.length - 1; i++) { const m = bar(pts[i], pts[i + 1], c.thin ? 0.045 : 0.08, CM); m.userData.info = c.lab; pickables.push(m); custG.add(m); }
    const s = tag(c.tag, 'cust'); s.position.copy(pts[0].clone().lerp(pts[1], 0.3).add(new THREE.Vector3(0, 0.6, 0))); custG.add(s); }
  else if (c.k === 'loop') { dashed(c.pts.map(p => P(...p)), custG); const lk = c.link.map(p => P(...p)); for (let i = 0; i < lk.length - 1; i++) custG.add(bar(lk[i], lk[i + 1], 0.03, CM));
    for (const p of c.pts.slice(0, 4)) { const m = bar(P(p[0], p[1], -0.3), P(p[0], p[1], 0.3), 0.04, CM); m.userData.info = c.lab; pickables.push(m); custG.add(m); }
    const s = tag(c.tag, 'cust'); s.position.copy(P(c.pts[1][0], c.pts[1][1], 0.5)); custG.add(s); }
  else if (c.k === 'crane') { const [x, y] = c.c; const ring = new THREE.Mesh(new THREE.RingGeometry(0.7, 0.95, 40), CM); ring.rotation.x = -Math.PI / 2; ring.position.copy(P(x, y, 0.06)); ring.userData.info = c.lab; pickables.push(ring); custG.add(ring);
    custG.add(bar(P(x - 1.4, y, 0.06), P(x + 1.4, y, 0.06), 0.04, CM), bar(P(x, y - 1.4, 0.06), P(x, y + 1.4, 0.06), 0.04, CM));
    const s = tag(c.tag, 'cust'); s.position.copy(P(x, y, 0.9)); custG.add(s); }
  else if (c.k === 'note') { const s = tag(c.tag, 'cust'); s.position.copy(P(...c.p)); custG.add(s); }
}
// supports under the bottom fittings (Customer): built at the site stage
const supports = new THREE.Group(); custG.add(supports);
for (let m = 1; m <= NM; m++) for (const x of [0, S.pos40, L - S.pos40 - S.FW, L - S.FW]) for (const y of [0, B - S.FL]) {
  const b = [x - 0.15, y + (m - 1) * B - 0.12, 0, x + S.FW + 0.15, y + (m - 1) * B + S.FL + 0.12, 0.35]; supports.add(boxMesh(b, M.custS, 'Support under a lower fitting (Customer): supports under all eight lower fittings of each module, embedded parts; up to 37.3 kN per support with 8 supports, up to 74.6 kN with 4 supports; foundation design per site surveys (Book TI, section 4); height nominal')); }
{ const s = tag('Foundation supports: up to 37.3 kN per support', 'cust'); s.position.copy(P(-0.2, -0.3, 0.2)); supports.add(s); }
// ---------- dimensions
const DM = new THREE.MeshBasicMaterial({ color: 0x1a2332 }), DMC = new THREE.MeshBasicMaterial({ color: 0xd35400 });
const mdims = new THREE.Group(); mcod.add(mdims); const gdims = new THREE.Group(); scene.add(gdims);
function dim(parent, a, b, off, text, ax = null, cu = false) {
  const A = P(...a), Bp = P(...b), o = new THREE.Vector3(off[0], off[2], -off[1]); const A2 = A.clone().add(o), B2 = Bp.clone().add(o); const mat = cu ? DMC : DM;
  const ext = o.clone().normalize().multiplyScalar(0.12); parent.add(bar(A, A2.clone().add(ext), 0.005, mat), bar(Bp, B2.clone().add(ext), 0.005, mat), bar(A2, B2, 0.009, mat));
  const dir = new THREE.Vector3().subVectors(B2, A2).normalize(); const t = new THREE.Vector3().crossVectors(dir, o.clone().normalize()).normalize().multiplyScalar(0.07);
  for (const p of [A2, B2]) { const k = dir.clone().multiplyScalar(0.07); parent.add(bar(p.clone().sub(k).sub(t), p.clone().add(k).add(t), 0.008, mat)); }
  const l = tag(text, cu ? 'dim cu' : 'dim'); l.userData.ax = ax; l.position.copy(A2).lerp(B2, 0.5); parent.add(l); }
function moduleDims(g, chain = true) {   // in module coordinates 0…B
  dim(g, [0, 0, 0], [L, 0, 0], [0, -0.8, 0], '12 720', 'nx'); dim(g, [0, 0, 0], [0, B, 0], [-0.8, 0, 0], '2 500'); dim(g, [0, 0, 0], [0, 0, HM], [-0.8, 0, 0], '3 000');
  if (chain) { const ZR = ZC + 0.2146;   // height chain bottom to top: 181 + 200 + 2 400 + 214.6 + margin 4.4 = 3 000
    dim(g, [L, B, 0], [L, B, ZF], [0.6, 0, 0], 'module floor 181', 'x'); dim(g, [L, B, ZF], [L, B, ZT], [0.6, 0, 0], 'raised floor 200', 'x');
    dim(g, [L, B, ZT], [L, B, ZC], [0.6, 0, 0], 'room height 2 400', 'x'); dim(g, [L, B, ZC], [L, B, ZR], [0.6, 0, 0], 'roof 214.6', 'x');
    dim(g, [L, B, ZR], [L, B, HM], [0.6, 0, 0], 'margin 4.4', 'x'); } }
// ---------- stages
const env = new THREE.Group(); scene.add(env);
function wheelSet(xc, r = 0.42, w = 0.3, z = 0.42) { const g = new THREE.Group(); for (const y of [0.25, B - 0.25]) { const geo = new THREE.CylinderGeometry(r, r, w, 20); geo.rotateX(Math.PI / 2); const m = new THREE.Mesh(geo, M.tyre); m.position.copy(P(xc, y, z)); m.castShadow = true; g.add(m); } return g; }
function gaugePoly(prof) { const pts = prof.map(([u, z]) => P(L + 0.4, B / 2 + u, z)); const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), M.gauge); l.computeLineDistances(); return l; }
const MASS = { 1: 18.4, 2: 19.9, 3: 16.4, 4: 16.8, 5: 13.6 }, CR = { 1: ['south', 7.25, 20.0], 2: ['south', 9.75, 21.4], 3: ['south', 12.25, 17.9], 4: ['north', 9.75, 18.4], 5: ['north', 7.25, 15.2] };
const fmt = v => String(v);
const GAP = 1.2, TOFF = (W - B) / 2;
const STAGES = {
  factory: { z: 0, place: m => -((m - 1) * (B + GAP) - 2 * GAP), ext: [-W / 2 - 2 * GAP, W / 2 + 2 * GAP], R: 34, c: [0, 1.3, 0], build() { return new THREE.Group(); },
    note: () => 'Five modules at the factory: frame, floor, raised floor, partitions, equipment, trays. The open long sides are closed with transport closures (turquoise). Frame posts only in the walls and partitions; there are no intermediate posts on the open sides (the frame is calculated by the manufacturer).' },
  road: { z: 0.83, tr: true, R: 26, c: [-2, 2, 0], build() { const g = new THREE.Group(); const zd = 0.83;
    g.add(boxMesh([0.0, 0.1, zd - 0.25, L + 0.2, B - 0.1, zd], M.vehDeck), boxMesh([-3.2, 0.2, zd - 0.1, 0.0, B - 0.2, 1.4], M.veh));
    for (const x of [L - 3.2, L - 1.7, L - 0.2]) g.add(wheelSet(x)); g.add(boxMesh([-7.6, 0.15, 0.5, -3.4, B - 0.15, 1.1], M.veh), boxMesh([-7.6, 0.1, 1.1, -5.8, B - 0.1, 3.5], M.cab));
    for (const x of [-6.8, -4.6, -3.6]) g.add(wheelSet(x, 0.5, 0.35, 0.5));
    g.add(gaugePoly([[-1.275, 0], [1.275, 0], [1.275, 4.0], [-1.275, 4.0], [-1.275, 0]])); const s = tag('Dimensions 2.55 × 4.0 m; margin 170 mm', 'note'); s.position.copy(P(L + 0.6, B / 2, 4.3)); g.add(s); return g; },
    note: m => `Road transport without a special permit: module M${m} (${fmt(MASS[m])} t) on an extendable semi-trailer with a 0.83 m deck extended to the module length; top 3.83 m against the 4.0 m limit, width 2.50 m against 2.55 m, from the front point of the gooseneck to the rear point of the semi-trailer 16.12 m against 16.4 m (Order No. 342, cl.6). Transport nominal.` },
  rail: { z: 1.275, tr: true, R: 28, c: [0, 2.5, 0], build() { const g = new THREE.Group(); const zd = 1.275, x0 = L / 2 - 9.2, x1 = L / 2 + 9.2;
    g.add(boxMesh([x0, 0.0, zd - 0.35, x1, B, zd], M.veh));
    for (const xc of [x0 + 2.0, x1 - 2.0]) { g.add(boxMesh([xc - 1.3, 0.3, 0.45, xc + 1.3, B - 0.3, zd - 0.35], M.veh)); for (const dx of [-0.9, 0.9]) g.add(wheelSet(xc + dx, 0.475, 0.14, 0.475)); }
    for (const y of [B / 2 - 0.76, B / 2 + 0.76]) g.add(boxMesh([x0 - 3, y - 0.04, 0, x1 + 3, y + 0.04, 0.18], M.steel));
    g.add(gaugePoly([[-1.625, 0.0], [1.625, 0.0], [1.625, 3.999], [1.252, 4.48], [-1.252, 4.48], [-1.625, 3.999], [-1.625, 0.0]])); const s = tag('Loading gauge: height margin 205 mm; per side 375 mm at the bottom, about 161 mm at the module top', 'note'); s.position.copy(P(L + 0.6, B / 2, 4.85)); g.add(s); return g; },
    note: m => `Rail transport: module M${m} (${fmt(MASS[m])} t) on a container flat wagon 13-470 (height 1 275 mm, length 18.4 m), within the basic loading gauge. Wagon nominal.` },
  crane: { z: 2.0, tr: true, R: 28, c: [0, 4, 0], build() { const g = new THREE.Group(); const zt = 2.0 + HM, zb = zt + 2.2, zh = zb + 3.0, xa = S.pos40 + 0.09, xb = L - S.pos40 - 0.09;
    g.add(boxMesh([xa - 0.15, B / 2 - 0.12, zb, xb + 0.15, B / 2 + 0.12, zb + 0.3], M.cab)); const pts = [];
    for (const x of [xa, xb]) for (const y of [0.08, B - 0.08]) pts.push(P(x, y, zt), P(x, B / 2, zb)); for (const x of [xa, xb]) pts.push(P(x, B / 2, zb + 0.3), P(L / 2, B / 2, zh));
    g.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), M.sling), boxMesh([L / 2 - 0.25, B / 2 - 0.2, zh, L / 2 + 0.25, B / 2 + 0.2, zh + 0.6], M.fitting));
    const s = tag('Spreader beam on the upper fittings at the 40-foot position', 'note'); s.center.set(1, 0.5); s.position.copy(P(-0.8, B / 2, zt + 2.6)); g.add(s);
    ['Installation 3 days, crane 2 days', 'Day 1: module from the lowbed directly into the design position', 'Day 2: condensers and DGS into place', 'Day 3 without crane: joints, trays, cables, earthing'].forEach((t, i) => { const d = tag(t, 'note'); d.center.set(0, 0.5); d.position.copy(P(L + 2.2, B / 2, zt + 2.6 - i * 0.9)); g.add(d); }); return g; },
    note: m => `Crane installation: module M${m}, spreader beam on the four upper fittings at the 40-foot position (ISO 3874, amendment 4). Crane position on the ${CR[m][0]} side, radius ${fmt(CR[m][1])} m in the design position, mass on the hook with rigging ${fmt(CR[m][2])} t. Day 1: the panel of the side being joined is removed on the lowbed before lifting, the open end is covered with a tarpaulin; the module is placed from the lowbed directly into the design position (order M1–M5), the joint is sealed on the same day; installation in dry weather with wind within the crane data sheet limits; day 2: condensers and DGS into place; day 3 without crane: securing the fittings, joints, trays, cables, earthing. The duration by day is a guide, confirmed by the contractor’s work execution plan. Crane and spreader beam nominal.` },
  convoy: { z: 0, conv: true, R: 165, c: [62, 1, 0], build: convoy,
    note: () => 'Convoy: all MDC cargo in one trip, 9 vehicles (MDC-400-CA, calculation of road transport options). Lowbeds 1–5 carry modules M1–M5; vehicles 6 and 9: flatbed semi-trailers with 14 packed condensers (10 + 4); vehicle 7: container carrier with the DGS; vehicle 8: ADR van with the battery modules and the GFES spare stock. Unloading on day 1 in the installation order: first M1, M2, M3 from the south crane position, then M4, M5 from the north, then the DGS, condensers and batteries; vehicles 4–9 wait at the site, all vehicles leave on the same day. Special permits are not needed: all vehicles are within the limits of Order No. 342. Vehicles nominal.' },
  site: { z: 0.35, site: true, place: m => -(m - 1) * B, ext: [-W / 2, W / 2], R: 46, c: [2.4, 1.5, -0.5], build() { return new THREE.Group(); },
    note: () => 'Assembled MDC 12 720 × 12 500 mm on the site. Design colours: modules, 14 condensers on the ground at the north wall, DGS, porch (supply). Orange: what the Customer provides (Book MDC-400-TI): site, foundation supports, condenser bases, two incomers from the TS, earthing, communications, access road and crane positions, fence and guard post. Transport closures removed.' }
};

// ---------- convoy: all loads in one trip (transport calculation, sheet “All loads and convoy”)
function convoy() { const g = new THREE.Group(); const lane = { 1: 9, 2: -9 };   // model y of the lanes, m
  const CARGO = std({ color: 0xb8c0c8, roughness: 0.6 }), FR = std({ color: 0x4a5560 }), CONT = std({ color: 0x55657a }), VAN = std({ color: 0xe9ecef });
  function wheels(x, y, n, r = 0.45) { for (let i = 0; i < n; i++) for (const dy of [0.25, 2.25]) { const geo = new THREE.CylinderGeometry(r, r, 0.3, 16); geo.rotateX(Math.PI / 2); const m = new THREE.Mesh(geo, M.tyre); m.position.copy(P(x + i * 1.4, y + dy, r)); g.add(m); } }
  function tractor(x, y) { g.add(boxMesh([x, y + 0.15, 0.5, x + 6.2, y + 2.35, 1.1], M.veh), boxMesh([x, y + 0.1, 1.1, x + 2.0, y + 2.4, 3.6], M.cab)); wheels(x + 0.9, y, 1, 0.5); wheels(x + 4.2, y, 2, 0.5); }
  function veh(x, y, kind, info, tagText, np) { let len;
    if (kind === 'tral') { tractor(x, y); const xd = x + 6.4; g.add(boxMesh([xd, y + 0.1, 0.58, xd + 3.2 + L + 0.2, y + 2.4, 0.83], M.vehDeck)); wheels(xd + 3.2 + L - 3.2, y, 3, 0.42);
      g.add(boxMesh([xd + 3.2, y, 0.83, xd + 3.2 + L, y + B, 0.83 + HM], CARGO, info)); len = 6.4 + 3.2 + L + 0.2; }
    else if (kind === 'flat') { tractor(x, y); const xd = x + 6.4; g.add(boxMesh([xd, y + 0.1, 1.15, xd + 13.6, y + 2.4, 1.4], M.vehDeck)); wheels(xd + 9.8, y, 3, 0.45);
      for (let k = 0; k < np; k++) g.add(boxMesh([xd + 0.3 + k * 1.31, y + 0.007, 1.4, xd + 0.3 + k * 1.31 + 1.27, y + 2.293, 1.4 + 1.397], M.outS, info)); len = 20.0; }   // ACCD75232 package 2 286 × 1 270 × 1 397 mm across the platform
    else if (kind === 'cont') { tractor(x, y); const xd = x + 6.4; g.add(boxMesh([xd, y + 0.15, 1.15, xd + 7.0, y + 2.35, 1.4], M.veh)); wheels(xd + 4.0, y, 2, 0.45);
      g.add(boxMesh([xd + 0.4, y + 0.03, 1.4, xd + 0.4 + 6.058, y + 2.468, 1.4 + 2.591], CONT, info)); len = 13.4; }
    else { g.add(boxMesh([x, y + 0.2, 0.5, x + 7.5, y + 2.3, 0.9], M.veh), boxMesh([x, y + 0.2, 0.9, x + 1.8, y + 2.3, 3.0], M.cab), boxMesh([x + 1.9, y + 0.15, 0.9, x + 7.5, y + 2.35, 3.4], VAN, info)); wheels(x + 1.0, y, 1, 0.45); wheels(x + 5.6, y, 2, 0.45); len = 7.5; }
    const t = tag(tagText, kind === 'tral' ? 'mod' : 'cust'); if (kind !== 'tral') t.element.className = 'lbl mod'; t.position.copy(P(x + len / 2, y + B / 2, kind === 'tral' ? 4.5 : 4.2)); g.add(t); return len; }
  const R1 = [['tral', 'Module M1: 12 720 × 2 500 × 3 000 mm, 18.4 t (with battery modules, on the safe side); extendable semi-trailer 0.83 m, height with cargo 3.83 m; no permit', 'Lowbed 1: M1, 18.4 t'],
    ['tral', 'Module M2: 19.9 t (with battery modules, on the safe side; GFES modules G5, G6, G9, G10); extendable semi-trailer; no permit', 'Lowbed 2: M2, 19.9 t'],
    ['tral', 'Module M3: 16.4 t (7 air conditioners of row B); extendable semi-trailer; no permit', 'Lowbed 3: M3, 16.4 t'],
    ['tral', 'Module M4: 16.8 t; extendable semi-trailer; no permit; waits at the site while M1–M3 are placed', 'Lowbed 4: M4, 16.8 t'],
    ['tral', 'Module M5: 13.6 t (GFES modules G1–G4); extendable semi-trailer; no permit; waits at the site while M1–M3 are placed', 'Lowbed 5: M5, 13.6 t']];
  const R2 = [['flat', 'Vehicle 6: condensers OU01–OU10 ACCD75232 in factory packaging, 10 pcs of 150 kg (package 2 286 × 1 270 × 1 397 mm), 1.5 t; flatbed semi-trailer 13.6 m; no permit', 'Vehicle 6: condensers OU01–OU10', 10],
    ['cont', 'Vehicle 7: DGS in a 20-foot container, example Cummins C1250 D5A: 6 058 × 2 438 × 2 591 mm, at least 8.6 t; container carrier with a loading height not more than 1.40 m; no permit', 'Vehicle 7: DGS, 20-foot container', 0],
    ['van', 'Vehicle 8: battery modules (Ampace 40 pcs of 54 kg, 2.16 t, or SmartLi 64 pcs of 35 kg, 2.24 t) and 2 GFES spare modules 368 kg: up to 2.61 t; ADR dangerous goods (batteries UN 3480, class 9; pressurized HFC cylinders, class 2); van and driver with ADR approval; no permit', 'Vehicle 8: ADR van, up to 2.61 t', 0],
    ['flat', 'Vehicle 9: condensers OU11–OU14 ACCD75232 in factory packaging, 4 pcs, 0.6 t; flatbed semi-trailer 13.6 m; no permit', 'Vehicle 9: condensers OU11–OU14', 4]];
  for (const [n, rows] of [[1, R1], [2, R2]]) { let x = -6; const y = lane[n];
    for (const [k, info, tt, np] of rows) { const len = veh(x, y, k, info, tt, np); x += len + 5; }
    const s = tag(n === 1 ? 'One trip, no permits. Vehicles 1–5: lowbeds with modules' : 'Vehicles 6–9: condensers, DGS, batteries and GFES spare stock', 'note'); s.position.copy(P(-9, y + B / 2, 1.5)); s.center.set(1, 0.5); g.add(s);
    g.add(boxMesh([-12, y - 1.5, 0, x + 2, y + B + 1.5, 0.02], std({ color: 0x8d969f, roughness: 1 }))); }
  return g; }
let stage = 'factory', cur = 0, target = 0; const msel = document.getElementById('msel');
function setStage(n) { stage = n; const st = STAGES[n], sm = +msel.value; dropTags(env); env.clear(); dropTags(mdims); mdims.clear(); dropTags(gdims); gdims.clear();
  for (let m = 1; m <= NM; m++) { mods[m].visible = st.conv ? false : st.tr ? m === sm : true; mods[m].position.z = (st.tr || st.conv) ? -TOFF : st.place(m); }
  if (st.tr) { env.position.z = -TOFF; env.add(st.build()); mdims.position.z = -TOFF; moduleDims(mdims); }
  else if (st.conv) { env.position.z = 0; env.add(st.build()); }
  else if (n === 'factory') { env.position.z = 0; mdims.position.z = st.place(1); moduleDims(mdims); }
  else { env.position.z = 0; mdims.position.z = 0;
    dim(mdims, [0, 0, 0], [L, 0, 0], [0, -3.3, 0], '12 720', 'nx'); dim(mdims, [0, 0, 0], [0, W, 0], [-2.1, 0, 0], '12 500'); dim(mdims, [0, W, 0], [0, W, HM], [-1.4, 0, 0], '3 000');
    const [x0, y0, x1, y1] = S.pad; dim(gdims, [x0, y0, 0], [x1, y0, 0], [0, -2.6, 0], 'site ' + (S.pad[2] - S.pad[0]).toFixed(2).replace(/0$/, '') + ' m', 'nx', true); dim(gdims, [x1, y0, 0], [x1, y1, 0], [2.6, 0, 0], 'site ' + (S.pad[3] - S.pad[1]).toFixed(2).replace(/0$/, '') + ' m', null, true); }
  siteP.visible = !!st.site; custG.visible = !!st.site && custOn;
  for (const g of layersOf.closure || []) g.visible = !st.site && n !== 'crane' && document.getElementById('ly-closure').checked;   // assembly without extension: the panel of the mating side is removed on the lowbed
  target = st.z; document.getElementById('note').textContent = st.note(sm);
  document.querySelectorAll('[data-stage]').forEach(b => b.classList.toggle('on', b.dataset.stage === n)); upd(); view(curView); }
msel.onchange = () => setStage(stage);
let custOn = true; const cbtn = document.getElementById('cbtn');
cbtn.onclick = () => { custOn = !custOn; cbtn.classList.toggle('on', custOn); cbtn.textContent = 'Customer’s zone: ' + (custOn ? 'shown' : 'hidden'); custG.visible = custOn && !!STAGES[stage].site; gdims.visible = custOn; };
// ---------- layers
const LAY = [['roof', 'Roof and ceiling'], ['walls', 'Walls, partitions, doors'], ['closure', 'Transport closures'], ['frame', 'Frame and fittings'], ['floor', 'Module floor'], ['raised', 'Raised floor'],
  ['racks', 'Racks and hot aisle'], ['cool', 'Hall air conditioners'], ['equip', 'UPS, boards, batteries, fire extinguishing, FACP, ventilation'], ['svc', 'Service zones of the UPS, SBB and boards (green)'], ['trays', 'Trays: power (grey), SCS copper and low-voltage (light blue), SCS fibre (yellow)'], ['light', 'Luminaires and «Exit» signs'], ['cctv', 'CCTV cameras'], ['outdoor', 'Design outdoor equipment'], ['labels', 'Labels and dimensions']];
const lp = document.getElementById('layers');
for (const [k, t] of LAY) { const id = 'ly-' + k; lp.insertAdjacentHTML('beforeend', `<label><input type="checkbox" id="${id}" checked> ${t}</label>`);
  document.getElementById(id).onchange = e => { if (k === 'labels') { lr.domElement.style.display = e.target.checked ? '' : 'none'; mdims.visible = gdims.visible = e.target.checked; return; }
    for (const g of layersOf[k] || []) g.visible = e.target.checked; if (k === 'closure') setStage(stage); }; }
// ---------- sections
const clipX = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 1000), clipY = new THREE.Plane(new THREE.Vector3(0, -1, 0), 1000), clipZ = new THREE.Plane(new THREE.Vector3(0, 0, -1), 1000);
const sx = document.getElementById('cx'), sy = document.getElementById('cy'), sz = document.getElementById('cz');
function upd() { const vx = +sx.value, vy = +sy.value, vz = +sz.value; const st = STAGES[stage]; const ext = st.tr || st.conv ? [-B / 2, B / 2] : st.ext;
  clipX.constant = vx >= 100 ? 1000 : (vx / 100) * L - L / 2; clipY.constant = vy >= 100 ? 1000 : (vy / 100) * (HM + 0.1) + cur; clipZ.constant = vz >= 100 ? 1000 : ext[0] + (vz / 100) * (ext[1] - ext[0]);
  mcod.traverse(o => { if (o.material) (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => m.clippingPlanes = [clipX, clipY, clipZ]); }); }
[sx, sy, sz].forEach(s => s.oninput = upd);
// ---------- views
const DIRS = { iso: [-0.62, 0.52, 0.6], rear: [0.55, 0.5, -0.7], front: [0, 0.16, 1], side: [-1, 0.14, 0], end: [1, 0.14, 0], top: [0, 1, 0.002] };
let curView = 'iso';
function view(n) { curView = n; const st = STAGES[stage];
  if (n === 'inside' && st.conv) n = 'iso';
  if (n === 'inside') { const m = st.tr ? +msel.value : 3; const g = mods[m]; g.updateWorldMatrix(true, false);
    const yc = m === 3 ? 0.65 : m === 4 ? 0.6 : B / 2; camera.position.copy(g.localToWorld(P(0.55, yc, ZT + 1.65))); controls.target.copy(g.localToWorld(P(8, yc, ZT + 1.3))); controls.update(); return; }
  const c = new THREE.Vector3(...st.c).add(new THREE.Vector3(0, cur, 0)); const d = new THREE.Vector3(...DIRS[n]).normalize().multiplyScalar(n === 'top' ? st.R * 1.1 : st.R);
  camera.position.copy(c).add(d); controls.target.copy(c); controls.update(); }
document.querySelectorAll('[data-view]').forEach(b => b.onclick = () => view(b.dataset.view));
document.querySelectorAll('[data-stage]').forEach(b => b.onclick = () => setStage(b.dataset.stage));
// ---------- selection and measurement
const ray = new THREE.Raycaster(); const mouse = new THREE.Vector2(); let sel = null, selMat = null, measure = false, mPts = []; const mGroup = new THREE.Group(); scene.add(mGroup);
const info = document.getElementById('info'); const IDLE = 'Click on an element to see what it is.';
document.getElementById('mbtn').onclick = e => { measure = !measure; e.target.classList.toggle('on', measure); mPts = []; dropTags(mGroup); mGroup.clear(); info.textContent = measure ? 'Measure: click two points on the surfaces.' : IDLE; };
let down = null; renderer.domElement.addEventListener('pointerdown', e => down = [e.clientX, e.clientY]);
renderer.domElement.addEventListener('pointerup', e => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 4) return;
  const r = renderer.domElement.getBoundingClientRect(); mouse.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(mouse, camera);
  const vis = pickables.filter(m => chainVisible(m));
  const hit = ray.intersectObjects(vis, false).find(h => !mcodChild(h.object) || [clipX, clipY, clipZ].every(p => p.distanceToPoint(h.point) >= 0)); if (!hit) return;
  if (measure) { mPts.push(hit.point.clone()); const dot = new THREE.Mesh(new THREE.SphereGeometry(0.03), new THREE.MeshBasicMaterial({ color: 0xc0392b, depthTest: false })); dot.position.copy(hit.point); dot.renderOrder = 11; mGroup.add(dot);
    if (mPts.length === 2) { const [a, b] = mPts; mGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([a, b]), new THREE.LineBasicMaterial({ color: 0xc0392b, depthTest: false })));
      const d = Math.round(a.distanceTo(b) * 1000); const s = tag(d.toLocaleString('en-GB') + ' mm', 'meas'); s.userData.noOcc = true; s.position.copy(a.clone().lerp(b, 0.5)); mGroup.add(s);
      info.textContent = 'Distance: ' + d.toLocaleString('en-GB') + ' mm (straight line). Next two points: new measurement.'; mPts = []; }
    return; }
  if (sel) sel.material = selMat; sel = hit.object; selMat = sel.material; if (!Array.isArray(selMat)) { sel.material = selMat.clone(); sel.material.emissive = new THREE.Color(0x2d8b8b); sel.material.emissiveIntensity = 0.6; }
  const inf = hit.object.userData.info; const k = inf.indexOf(':'); info.innerHTML = k > 0 ? '<b>' + inf.slice(0, k) + '</b>' + inf.slice(k) : '<b>' + inf + '</b>'; });
function mcodChild(o) { while (o) { if (o === mcod) return true; o = o.parent; } return false; }
// ---------- labels: visibility, occlusion by the structure, layout without overlaps
const _w = new THREE.Vector3(), _d = new THREE.Vector3(), orc = new THREE.Raycaster(); let occT = 0, occ = [];
function occluders() { const a = []; for (const g of [mcod, siteP]) g.traverse(o => { if (o.isMesh && chainVisible(o) && !(o.material.transparent) && o.material !== DM && o.material.visible !== false) a.push(o); }); return a; }
function hidden(t) { t.getWorldPosition(_w); _d.subVectors(_w, camera.position); const dist = _d.length(); orc.set(camera.position, _d.normalize()); orc.far = dist - 0.12;
  return orc.intersectObjects(occ, false).some(h => !mcodChild(h.object) || [clipX, clipY, clipZ].every(p => p.distanceToPoint(h.point) >= 0)); }
function axisOk(t) { const ax = t.userData.ax; if (!ax) return true; camera.getWorldDirection(_d); return ax === 'x' ? Math.abs(_d.x) > 0.75 : Math.abs(_d.x) < 0.9; }
function declutter() {
  const vis = tags.filter(t => t.visible && t.element.style.display !== 'none'); for (const t of vis) t.element.style.translate = '0px 0px';
  const R = vis.map(t => t.element.getBoundingClientRect()); const host = app.getBoundingClientRect();
  const ord = vis.map((t, i) => i).sort((a, b) => vis[a].userData.pri - vis[b].userData.pri || a - b); const placed = []; const pad = 3;
  const hit = (r) => placed.some(p => r.l < p.r + pad && r.r > p.l - pad && r.t < p.b + pad && r.b > p.t - pad);
  for (const i of ord) { const r = R[i], t = vis[i], h = r.height + pad, w = r.width / 2 + 6; let ok = null;
    const cand = [[0, 0], [0, -h], [0, h], [w, 0], [-w, 0], [0, -2 * h], [0, 2 * h], [w, -h], [-w, -h], [w, h], [-w, h], [0, -3 * h], [0, 3 * h]];
    for (const [dx, dy] of (t.userData.pri <= 2 ? cand : cand.slice(0, 7))) { const rr = { l: r.left + dx, r: r.right + dx, t: r.top + dy, b: r.bottom + dy };
      if (rr.l < host.left || rr.r > host.right || rr.t < host.top || rr.b > host.bottom - 60) continue; if (!hit(rr)) { ok = [dx, dy, rr]; break; } }
    if (ok) { placed.push(ok[2]); t.element.style.translate = ok[0] + 'px ' + ok[1] + 'px'; t.element.style.visibility = ''; } else t.element.style.visibility = 'hidden'; } }
// ---------- render loop
function resize() { const w = app.clientWidth, h = app.clientHeight; renderer.setSize(w, h); lr.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); }
let K = 1.25; const setK = () => document.documentElement.style.setProperty('--k', K);
document.getElementById('kp').onclick = () => { K = Math.min(2, K + 0.15); setK(); }; document.getElementById('km').onclick = () => { K = Math.max(0.8, K - 0.15); setK(); }; setK();
addEventListener('resize', resize); resize(); setStage('factory');
renderer.setAnimationLoop(() => { if (Math.abs(cur - target) > 1e-4) { cur += (target - cur) * 0.08; mcod.position.y = cur; upd(); } controls.update(); renderer.render(scene, camera);
  for (const t of tags) t.userData.v = !!t.parent && chainVisible(t.parent) && (t.userData.maxD > 1e8 || camera.position.distanceTo(t.getWorldPosition(_w)) < t.userData.maxD) && axisOk(t);
  const now = performance.now(); if (now - occT > 150) { occT = now; occ = occluders(); for (const t of tags) t.userData.h = t.userData.v && !t.userData.noOcc && hidden(t); }
  for (const t of tags) t.visible = t.userData.v && !t.userData.h; lr.render(scene, camera); declutter(); });
