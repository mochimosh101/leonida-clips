// Big themed worlds built from Kenney's CC0 kits (assets/kenney, licence in each pack's License.txt).
// A world is laid out around the stage: characters stand near (0, 0, 0) facing the camera at +z.
// Mochi 2026-12-06: scenes should look as rich as the top "In this town" TikToks (dense props, wide openers).
import * as THREE from "./three.module.min.js";
import { GLTFLoader } from "./GLTFLoader.js";

const KIT = {};                      // "pack/name" -> THREE.Group (template)
const loader = new GLTFLoader();

export async function loadKit(names) {
  await Promise.all(names.map(async (n) => {
    if (KIT[n]) return;
    try {
      const g = await loader.loadAsync(`kenney/${n}.glb`);
      g.scene.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
      KIT[n] = g.scene;
    } catch (e) { console.error("kenney", n, e.message); }
  }));
}

function put(parent, name, x, y, z, rotY = 0, s = 1) {
  const t = KIT[name];
  if (!t) return null;
  const o = t.clone(true);
  o.position.set(x, y, z); o.rotation.y = rotY; o.scale.setScalar(s);
  if (/road/.test(name)) o.traverse((m) => { if (m.isMesh) { m.material = m.material.clone(); m.material.color.setRGB(1.0, 0.8, 0.56); } });
  parent.add(o);
  return o;
}

// ---------- town: a dense fantasy town square ----------
const FT = (n) => `fantasy-town-kit/${n}`;
const NK = (n) => `nature-kit/${n}`;
export const TOWN_PARTS = [
  "wall", "wall-window-shutters", "wall-window-glass", "wall-door", "wall-detail-cross", "wall-window-round",
  "wall-wood", "wall-wood-window-shutters", "wall-wood-window-glass", "wall-wood-detail-cross", "wall-wood-door",
  "wall-corner", "wall-wood-corner", "roof-gable", "roof-gable-end", "roof-gable-detail", "roof-high-gable",
  "roof-high-gable-end", "chimney", "road", "fountain-round", "fountain-round-detail", "stall-red", "stall-green",
  "stall-bench", "lantern", "tree", "tree-high-round", "tree-crooked", "banner-red", "banner-green", "cart",
  "fence", "hedge", "rock-large", "overhang", "planks",
].map(FT).concat(["tree_default", "tree_oak", "tree_tall", "rock_largeA", "plant_bush", "plant_bushLarge", "flower_redA",
  "flower_yellowA", "flower_purpleA"].map(NK)).concat(["survival-kit/barrel", "survival-kit/box", "survival-kit/box-large",
  "survival-kit/signpost", "holiday-kit/lantern-hanging", "castle-kit/flag"]);

const S = 7;                         // kit tile = 8 studs: a storey is a bit taller than a character

function house(g, x0, z0, w, floors, face, seed) {
  // w tiles wide (along x), 2 deep, front facing +z. Lower storey stone, upper wood.
  const h = new THREE.Group();
  const rnd = (k) => ((Math.sin(seed * 91.7 + k * 13.1) + 1) / 2);
  for (let f = 0; f < floors; f++) {
    const wood = f > 0;
    const p = (n) => (wood ? n.replace("wall", "wall-wood") : n);
    for (let i = 0; i < w; i++) {
      const cx = i + 0.5;
      let front = f === 0 && i === Math.floor(w / 2) ? "wall-door" : rnd(i + f * 7) > 0.45 ? "wall-window-shutters" : "wall-window-glass";
      if (f > 0 && rnd(i * 3 + f) > 0.7) front = "wall-detail-cross";
      put(h, FT(p(front)), cx, f, 2, -Math.PI / 2);          // front (+z)
      put(h, FT(p("wall")), cx, f, 0, Math.PI / 2);          // back
    }
    for (let j = 0; j < 2; j++) {
      put(h, FT(p(j === 1 && f > 0 ? "wall-window-glass" : "wall")), w, f, j + 0.5, 0);   // right side (+x)
      put(h, FT(p("wall")), 0, f, j + 0.5, Math.PI);                                       // left side
    }
  }
  // roof: gable along x, one piece per tile, ends at both sides
  for (let i = 0; i < w; i++) put(h, FT("roof-gable"), i + 0.5, floors, 1, 0);
  if (rnd(5) > 0.4) put(h, FT("chimney"), w - 0.6, floors + 0.2, 0.6);
  h.scale.setScalar(S);
  h.position.set(x0, 0, z0);
  h.rotation.y = face;
  g.add(h);
  return h;
}

export function buildTown() {
  const g = new THREE.Group();
  // cobbled plaza + grass beyond
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), new THREE.MeshStandardMaterial({ color: 0x6fb64f, roughness: 0.9 }));
  grass.rotation.x = -Math.PI / 2; grass.position.y = -0.02; grass.receiveShadow = true; g.add(grass);
  for (let x = -6; x < 6; x++) for (let z = -5; z < 3; z++) put(g, FT("road"), (x + 0.5) * S, 0, (z + 0.5) * S, 0, S);
  // back row of houses behind the stage, and side rows facing in
  let x = -58, k = 0;
  for (const w of [3, 2, 3, 2, 3, 2]) { house(g, x, -62, w, k % 3 === 1 ? 3 : 2, 0, k + 1); x += w * S + 2; k++; }
  for (const [z, w] of [[-40, 2], [-18, 3]]) {
    house(g, -64, z + w * S, w, 2, Math.PI / 2, z);          // left row, front faces +x
    house(g, 64, z, w, 2, -Math.PI / 2, -z);                 // right row, front faces -x
  }
  // plaza dressing
  put(g, FT("fountain-round"), 0, 0, -26, 0, S); put(g, FT("fountain-round-detail"), 0, 0, -26, 0, S);
  put(g, FT("stall-red"), -30, 0, -20, 0.3, S); put(g, FT("stall-green"), 30, 0, -22, -0.3, S);
  put(g, FT("stall-bench"), -22, 0, -12, 0.2, S); put(g, FT("cart"), 24, 0, -8, -0.6, S);
  for (const [lx, lz] of [[-18, -4], [18, -4], [-40, -34], [40, -34], [-12, -40], [12, -40]]) put(g, FT("lantern"), lx, 0, lz, 0, S);
  for (const [bx, bz, n] of [[-46, -52, "banner-red"], [46, -52, "banner-green"]]) put(g, FT(n), bx, 0, bz, 0, S);
  for (const [tx, tz, n, s] of [[-50, -10, "tree-high-round", S], [52, -12, "tree", S], [-36, 8, "tree-crooked", S * 0.8], [40, 10, "tree", S * 0.9]]) put(g, FT(n), tx, 0, tz, 0, s);
  for (const [hx, hz] of [[-26, 6], [28, 4], [-8, -46], [8, -46]]) put(g, FT("hedge"), hx, 0, hz, 0, S * 0.8);
  // close dressing so tight shots have depth: barrels, crates, flower beds, bushes
  for (const [px, pz, n, s] of [[-21, -6, "survival-kit/barrel", 9], [-24, -8, "survival-kit/barrel", 9],
    [14, -7, "survival-kit/box-large", 8], [17, -5, "survival-kit/box", 8], [-9, -18, NK("plant_bushLarge"), 7],
    [10, -18, NK("plant_bushLarge"), 7], [-20, -30, NK("plant_bushLarge"), 7], [20, -30, NK("plant_bushLarge"), 7], [-28, -2, NK("plant_bush"), 7], [27, -1, NK("plant_bush"), 7]]) {
    put(g, n, px, 0, pz, (px * 7) % 3, s);
  }
  // far ring of forest so wide shots never show an empty edge
  for (let a = 0; a < 48; a++) {
    const r = 150 + (a % 5) * 14, th = a / 48 * Math.PI * 2;
    put(g, NK(["tree_default", "tree_oak", "tree_tall"][a % 3]), Math.cos(th) * r, 0, Math.sin(th) * r - 30, th, 14 + (a % 4) * 3);
  }
  g.userData.establish = { pos: [70, 70, 120], look: [0, 6, -30] };
  return g;
}

// ---------- sky: floating grass islands above the clouds, an obby trail of platforms ----------
const PK = (n) => `platformer-kit/${n}`;
export const SKY_PARTS = ["block-grass-large-tall", "block-grass-large", "block-grass-low-large", "block-grass-low",
  "block-grass-low-hexagon", "block-grass-hexagon", "flag", "coin-gold", "tree", "tree-pine", "flowers", "flowers-tall",
  "mushrooms", "rocks", "fence-rope", "sign", "chest", "star", "spring", "platform", "ladder-long"].map(PK);

function cloudPuff(g, x, y, z, s, rnd) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, emissive: 0xeaf2ff, emissiveIntensity: 0.35 });
  const c = new THREE.Group();
  for (let i = 0; i < 6; i++) {
    const r = s * (0.5 + rnd(i) * 0.6);
    const b = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 10), m);
    b.scale.y = 0.55;
    b.position.set((rnd(i + 9) - 0.5) * s * 2.4, (rnd(i + 3) - 0.3) * s * 0.4, (rnd(i + 5) - 0.5) * s * 1.2);
    c.add(b);
  }
  c.position.set(x, y, z);
  g.add(c);
}

function island(g, x, y, z, w, d, seed, dress = true) {
  // w x d grid of 2x2 blocks (kit units) scaled by K, grass top at y, rocky underside tapering down
  const K = 5, rnd = (k) => (Math.sin(seed * 57.3 + k * 11.7) + 1) / 2;
  for (let i = 0; i < w; i++) for (let j = 0; j < d; j++) {
    const bx = x + (i - (w - 1) / 2) * 2.08 * K, bz = z + (j - (d - 1) / 2) * 2.08 * K;
    put(g, PK("block-grass-large-tall"), bx, y - 2 * K, bz, 0, K);
    const edge = i === 0 || j === 0 || i === w - 1 || j === d - 1;
    if (!edge || rnd(i * 7 + j) > 0.5) put(g, PK("block-grass-large-tall"), bx, y - 4 * K, bz, 0, K * 0.85);
    if (!edge && w > 2 && d > 2) put(g, PK("block-grass-large-tall"), bx, y - 6 * K, bz, 0, K * 0.6);
  }
  if (!dress) return;
  for (let k = 0; k < w * d; k++) {
    const px = x + (rnd(k + 20) - 0.5) * w * 2 * K * 0.9, pz = z + (rnd(k + 40) - 0.5) * d * 2 * K * 0.9;
    const n = ["tree", "tree-pine", "flowers", "flowers-tall", "mushrooms", "rocks"][Math.floor(rnd(k + 60) * 6)];
    if ((Math.abs(px - x) < 10 && Math.abs(pz - z) < 9) || pz > z + 2) continue;   // keep the stage and camera side clear
    put(g, PK(n), px, y, pz, rnd(k) * 6, n.startsWith("tree") ? K * 1.6 : K * 1.2);
  }
}

export function buildSky() {
  const g = new THREE.Group();
  const rnd = (k) => (Math.sin(k * 12.9898) * 43758.5453) % 1 + (Math.sin(k * 12.9898) * 43758.5453 < 0 ? 1 : 0);
  island(g, 0, 0, -4, 4, 3, 1);                                    // the stage island
  put(g, PK("flag"), 14, 0, -12, 0, 6); put(g, PK("sign"), -13, 0, -2, 0.4, 5); put(g, PK("chest"), -16, 0, -14, 0.3, 5);
  // obby trail: platforms stepping up and away from the camera
  for (let i = 0; i < 9; i++) {
    const px = (i % 2 ? 10 : -6) + Math.sin(i) * 6, py = 2 + i * 3.2, pz = -30 - i * 16;
    put(g, PK(i % 3 === 2 ? "block-grass-low-hexagon" : "block-grass-low-large"), px, py, pz, i * 0.4, 4);
    if (i % 2 === 0) put(g, PK("coin-gold"), px, py + 3.5, pz, 0, 6);
  }
  island(g, 6, 34, -190, 3, 3, 7);                                  // finish island with a flag
  put(g, PK("flag"), 6, 34, -190, 0, 9); put(g, PK("star"), 0, 40, -186, 0, 8);
  // distant islands
  for (const [ix, iy, iz, w, d, sd] of [[-90, 20, -120, 3, 2, 3], [100, 10, -140, 2, 3, 4], [-150, 40, -260, 4, 3, 5],
    [160, 30, -280, 3, 3, 6], [-60, -10, -330, 2, 2, 8], [60, 55, -380, 3, 2, 9], [-200, 0, -60, 2, 2, 10], [210, 15, -70, 2, 2, 11]]) {
    island(g, ix, iy, iz, w, d, sd);
  }
  // cloud sea below and a few puffs around
  for (let k = 0; k < 70; k++) cloudPuff(g, (rnd(k) - 0.5) * 700, -48 - rnd(k + 1) * 14, 60 - rnd(k + 2) * 560, 22 + rnd(k + 3) * 18, (i) => rnd(k * 31 + i));
  for (let k = 0; k < 10; k++) cloudPuff(g, (rnd(k + 300) - 0.5) * 400, 30 + rnd(k + 301) * 50, -100 - rnd(k + 302) * 300, 10 + rnd(k + 303) * 8, (i) => rnd(k * 17 + i));
  g.userData.establish = { pos: [60, 60, 120], look: [0, 0, -40] };
  return g;
}

export const WORLDS = { town: { parts: TOWN_PARTS, build: buildTown }, sky: { parts: SKY_PARTS, build: buildSky } };

// ---------- indoor rooms and outdoor places (Mochi 2026-12-07: "we're reusing too many scenes") ----------
const FK = (n) => `furniture-kit/${n}`;
const CK = (n) => `castle-kit/${n}`;
const F = 7;                          // furniture-kit unit -> studs (a desk comes up to a character's hip)

function canvasPlane(w, h, draw, pw = 1024, ph = 512) {
  const c = document.createElement("canvas"); c.width = pw; c.height = ph;
  draw(c.getContext("2d"), pw, ph);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t, roughness: 0.85 }));
  m.receiveShadow = true;
  return m;
}

function room(g, wallC, floorC, stripe) {
  const floor = canvasPlane(120, 60, (x, w, h) => {
    x.fillStyle = floorC; x.fillRect(0, 0, w, h);
    x.strokeStyle = "rgba(0,0,0,0.12)"; x.lineWidth = 3;
    for (let i = 0; i < w; i += 64) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, h); x.stroke(); }
    for (let j = 0; j < h; j += 256) for (let i = 0; i < w; i += 128) { x.beginPath(); x.moveTo(i + (j / 256 % 2) * 64, j); x.lineTo(i + (j / 256 % 2) * 64, j + 256); x.stroke(); }
  });
  floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, -10); g.add(floor);
  const wall = (w, h, rotY, x, z) => {
    const p = canvasPlane(w, h, (c, pw, ph) => {
      c.fillStyle = wallC; c.fillRect(0, 0, pw, ph);
      if (stripe) { c.fillStyle = stripe; for (let i = 0; i < pw; i += 48) c.fillRect(i, 0, 18, ph); }
      c.fillStyle = "rgba(255,255,255,0.85)"; c.fillRect(0, ph - 34, pw, 34);   // skirting board
    });
    p.rotation.y = rotY; p.position.set(x, h / 2, z); g.add(p); return p;
  };
  wall(120, 30, 0, 0, -12);
  wall(40, 30, Math.PI / 2, -30, 6);
  wall(40, 30, -Math.PI / 2, 30, 6);
  const sky = canvasPlane(9, 7, (c, w, h) => {                       // window with sky
    const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#5aa6ff"); gr.addColorStop(1, "#cfe8ff");
    c.fillStyle = gr; c.fillRect(0, 0, w, h);
    c.fillStyle = "#fff"; c.beginPath(); c.arc(w * 0.3, h * 0.35, 60, 0, 7); c.arc(w * 0.42, h * 0.3, 80, 0, 7); c.fill();
    c.strokeStyle = "#f4f1ea"; c.lineWidth = 40; c.strokeRect(0, 0, w, h); c.beginPath(); c.moveTo(w / 2, 0); c.lineTo(w / 2, h); c.moveTo(0, h / 2); c.lineTo(w, h / 2); c.stroke();
  }, 512, 400);
  sky.name = "win_sky"; sky.position.set(-10, 13, -11.9); g.add(sky);
  const lamp = new THREE.PointLight(0xffe2b0, 60, 60, 1.6); lamp.position.set(4, 20, -2); g.add(lamp);
  g.userData.bgColor = 0x2b2b33;
  return g;
}

function poster(g, x, y, text, bg, fg) {
  const p = canvasPlane(4, 5.4, (c, w, h) => {
    c.fillStyle = bg; c.fillRect(0, 0, w, h); c.fillStyle = fg; c.font = "bold 90px sans-serif"; c.textAlign = "center";
    text.split("\n").forEach((l, i) => c.fillText(l, w / 2, 170 + i * 110));
    c.strokeStyle = "#ffffff"; c.lineWidth = 16; c.strokeRect(8, 8, w - 16, h - 16);
  }, 512, 690);
  p.position.set(x, y, -11.85); g.add(p);
}

function wallClock(g, x, y) {
  const p = canvasPlane(3, 3, (c, w, h) => {
    c.fillStyle = "#fff"; c.beginPath(); c.arc(w / 2, h / 2, w / 2 - 8, 0, 7); c.fill();
    c.lineWidth = 18; c.strokeStyle = "#333"; c.stroke();
    c.lineWidth = 14; c.beginPath(); c.moveTo(w / 2, h / 2); c.lineTo(w / 2, h * 0.18); c.moveTo(w / 2, h / 2); c.lineTo(w * 0.72, h / 2); c.stroke();
  }, 256, 256);
  p.material.transparent = true; p.position.set(x, y, -11.85); g.add(p);
}


// Roblox rooms are packed right behind the players (12-24: wide shots showed a bare wall behind every head).
// The band the camera sees behind a two-shot is about x -9..9, y 0..11 on the back wall.
function shelf(g, x, y, w, items) {
  const board = new THREE.Mesh(new THREE.BoxGeometry(w, 0.35, 1.4), new THREE.MeshStandardMaterial({ color: 0x8a5a34, roughness: 0.7 }));
  board.position.set(x, y, -11.25); board.castShadow = board.receiveShadow = true; g.add(board);
  items.forEach((it, i) => {
    const ix = x - w / 2 + (i + 0.5) * (w / items.length);
    let m;
    if (it === "trophy") {
      m = new THREE.Group();
      const gold = new THREE.MeshStandardMaterial({ color: 0xf2c230, roughness: 0.3, metalness: 0.4 });
      const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.2, 0.8, 12), gold); cup.position.y = 0.9;
      const stem = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, 0.5), gold); stem.position.y = 0.25;
      m.add(cup, stem);
    } else if (it === "books") {
      m = new THREE.Group();
      [0xe04848, 0x3a7be0, 0x48b860, 0xf0b030].forEach((c, k) => {
        const b = new THREE.Mesh(new THREE.BoxGeometry(0.32, 1.1 + (k % 2) * 0.25, 0.9), new THREE.MeshStandardMaterial({ color: c, roughness: 0.6 }));
        b.position.set(-0.55 + k * 0.36, 0.6, 0); m.add(b);
      });
    } else {
      const col = { red: 0xe84a4a, blue: 0x3a8ee8, green: 0x52c060, purple: 0xa060e0, yellow: 0xf6d040 }[it] || 0xffffff;
      m = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.8, 0.8), new THREE.MeshStandardMaterial({ color: col, roughness: 0.45 }));
      m.position.y = 0.4;
    }
    m.traverse((o) => { if (o.isMesh) { o.castShadow = true; } });
    m.position.x = ix; m.position.y += y + 0.18; m.position.z = -11.2; g.add(m);
  });
}
function framed(g, x, y, w, h, draw) {
  const p = canvasPlane(w, h, (c, pw, ph) => { draw(c, pw, ph); c.strokeStyle = "#5a3a22"; c.lineWidth = 22; c.strokeRect(0, 0, pw, ph); }, 384, Math.round(384 * h / w));
  p.position.set(x, y, -11.85); g.add(p);
}
function lights(g, x0, x1, y, cols) {                 // string of fairy lights along the wall
  for (let i = 0, x = x0; x <= x1; x += 1.1, i++) {
    const c = new THREE.Color(cols[i % cols.length]);
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.18, 8, 6), new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 1.4 }));
    b.position.set(x, y - Math.sin((x - x0) / (x1 - x0) * Math.PI * 4) ** 2 * 0.5, -11.7); g.add(b);
  }
}
function sunWindow(g, x, y, w = 6, h = 5) {
  const sky = canvasPlane(w, h, (c, pw, ph) => {
    const gr = c.createLinearGradient(0, 0, 0, ph); gr.addColorStop(0, "#5aa6ff"); gr.addColorStop(1, "#cfe8ff");
    c.fillStyle = gr; c.fillRect(0, 0, pw, ph);
    c.fillStyle = "#fff"; c.beginPath(); c.arc(pw * 0.3, ph * 0.38, 46, 0, 7); c.arc(pw * 0.44, ph * 0.32, 62, 0, 7); c.fill();
    c.fillStyle = "#6cc04a"; c.fillRect(0, ph * 0.8, pw, ph * 0.2);
    c.strokeStyle = "#f4f1ea"; c.lineWidth = 34; c.strokeRect(0, 0, pw, ph); c.beginPath(); c.moveTo(pw / 2, 0); c.lineTo(pw / 2, ph); c.moveTo(0, ph / 2); c.lineTo(pw, ph / 2); c.stroke();
  }, 512, Math.round(512 * h / w));
  sky.name = "win_sky"; sky.position.set(x, y, -11.88); g.add(sky);
  const sill = new THREE.Mesh(new THREE.BoxGeometry(w + 0.8, 0.3, 0.9), new THREE.MeshStandardMaterial({ color: 0xf4f1ea, roughness: 0.6 }));
  sill.position.set(x, y - h / 2 - 0.1, -11.5); sill.castShadow = true; g.add(sill);
  for (const sx of [-1, 1]) {                         // curtains
    const cur = new THREE.Mesh(new THREE.BoxGeometry(1.1, h + 1.6, 0.25), new THREE.MeshStandardMaterial({ color: 0xe0606a, roughness: 0.8 }));
    cur.position.set(x + sx * (w / 2 + 0.5), y + 0.2, -11.6); cur.castShadow = true; g.add(cur);
  }
}

export const ROOM_PARTS = ["bedSingle", "bookcaseOpen", "books", "desk", "chairDesk", "computerScreen", "computerKeyboard",
  "lampRoundFloor", "rugRectangle", "rugRound", "pottedPlant", "plantSmall1", "cardboardBoxClosed", "cardboardBoxOpen",
  "loungeSofa", "tableCoffee", "televisionModern", "cabinetTelevision", "kitchenCabinet", "kitchenFridge", "kitchenStove",
  "kitchenSink", "kitchenCabinetUpper", "kitchenMicrowave", "kitchenCoffeeMachine", "table", "chair", "trashcan",
  "sideTable", "lampRoundTable", "pillow", "radio", "speaker", "laptop", "coatRackStanding"].map(FK);

export function buildBedroom() {
  const g = room(new THREE.Group(), "#9ec9f0", "#c69c6d", "rgba(255,255,255,0.18)");
  put(g, FK("bedSingle"), -20, 0, -11, 0, F); put(g, FK("pillow"), -19, 3.6, -10.5, 0, F);
  put(g, FK("rugRound"), 0, 0.02, -4, 0, F);
  put(g, FK("desk"), 12, 0, -11.6, 0, F); put(g, FK("chairDesk"), 14, 0, -7.5, Math.PI, F);
  put(g, FK("computerScreen"), 13.5, 2.7, -11.4, 0, F); put(g, FK("computerKeyboard"), 13.5, 2.7, -9.6, 0, F);
  put(g, FK("bookcaseOpen"), 22, 0, -11.2, 0, F); put(g, FK("books"), 23, 3.2, -11, 0, F);
  put(g, FK("lampRoundFloor"), -6, 0, -10.8, 0, F); put(g, FK("pottedPlant"), 26, 0, -6, 0, F);
  put(g, FK("cardboardBoxOpen"), -27, 0, -3, 0.4, F); put(g, FK("cardboardBoxClosed"), -25, 0, 0, 0.2, F);
  poster(g, 2, 15, "OBBY\nKING", "#ff5a5a", "#fff"); poster(g, 7, 14, "LVL\n999", "#3a3a8c", "#ffd84a");
  sunWindow(g, -3.5, 8.2); lights(g, -9, 9, 11.6, [0xff5a5a, 0xffd84a, 0x5ad0ff, 0x7cff6a]);
  shelf(g, 4.5, 7.2, 5, ["trophy", "books", "blue", "trophy"]); shelf(g, 4.5, 4.4, 5, ["red", "books", "green"]);
  poster(g, 9.5, 8, "GG", "#1f1f2e", "#7cff6a");
  put(g, FK("sideTable"), -9, 0, -10.6, 0, F); put(g, FK("lampRoundTable"), -9, 2.2, -10.6, 0, F);
  put(g, FK("speaker"), 9, 0, -10.8, 0, F); put(g, FK("plantSmall1"), -1, 0, -11, 0, F);
  g.userData.establish = { pos: [14, 18, 30], look: [0, 4, -8] };
  return g;
}

export function buildClassroom() {
  const g = room(new THREE.Group(), "#f2e2b6", "#a8b4bf", null);
  const board = canvasPlane(26, 9, (c, w, h) => {
    c.fillStyle = "#2f5e3f"; c.fillRect(0, 0, w, h); c.strokeStyle = "#8a5a2b"; c.lineWidth = 30; c.strokeRect(0, 0, w, h);
    // reviewer 12-15: sentence text got cropped at the frame edges in close shots and clashed with our sign banner;
    // chalk doodles and one short centred sum read as a board from any framing
    c.fillStyle = "rgba(255,255,255,0.85)"; c.strokeStyle = "rgba(255,255,255,0.6)"; c.lineWidth = 6;
    c.textAlign = "center"; c.font = "bold 90px sans-serif"; c.fillText("1 + 1 = ?", w / 2, 200);
    for (const [x0, y0] of [[90, 90], [120, 260], [820, 110], [790, 270]]) {
      c.beginPath(); c.moveTo(x0, y0); for (let k = 1; k < 8; k++) c.lineTo(x0 + k * 16, y0 + (k % 2 ? -14 : 14)); c.stroke();
    }
  }, 1024, 360);
  board.position.set(2, 10.5, -11.85); g.add(board);   // lowered so it sits behind the heads, not above the frame
  wallClock(g, 20, 17); wallClock(g, 18, 9);
  const abc = canvasPlane(22, 1.4, (c, w, h) => {
    const L = "ABCDEFGHIJK"; for (let i = 0; i < L.length; i++) {
      c.fillStyle = ["#e84a4a", "#3a8ee8", "#52c060", "#f6c030", "#a060e0"][i % 5]; c.fillRect(i * w / L.length + 4, 4, w / L.length - 8, h - 8);
      c.fillStyle = "#fff"; c.font = "bold 70px sans-serif"; c.textAlign = "center"; c.fillText(L[i], (i + 0.5) * w / L.length, h * 0.78);
    }
  }, 1100, 100);
  abc.position.set(2, 16.2, -11.84); g.add(abc);
  shelf(g, -7, 4.2, 4, ["books", "red", "blue"]); shelf(g, 10, 4.2, 4, ["green", "books", "yellow"]);
  put(g, FK("pottedPlant"), -10.5, 0, -10.8, 0, F);
  for (let r = 0; r < 2; r++) for (let k = -2; k <= 2; k++) {
    const x = k * 9 + (r ? 4 : 0), z = -6 - r * 0 + (r ? 14 : 0);
    if (r === 1 && Math.abs(x) < 7) continue;                         // keep the front of the stage clear
    put(g, FK("desk"), x, 0, r ? 12 : -7.5, Math.PI, F * 0.9); put(g, FK("chairDesk"), x, 0, r ? 15 : -10.5, 0, F * 0.9);
  }
  put(g, FK("bookcaseOpen"), -26, 0, -11.2, 0, F); put(g, FK("books"), -25, 3.2, -11, 0, F);
  put(g, FK("pottedPlant"), 27, 0, -9, 0, F); put(g, FK("trashcan"), -16, 0, -10.5, 0, F);
  g.userData.establish = { pos: [12, 20, 34], look: [0, 4, -8] };
  return g;
}

export function buildHome() {
  const g = room(new THREE.Group(), "#f6d7c3", "#b88a5a", null);
  for (let i = 0; i < 4; i++) put(g, FK(i === 1 ? "kitchenStove" : i === 2 ? "kitchenSink" : "kitchenCabinet"), -26 + i * 4.6, 0, -11.4, 0, F);
  put(g, FK("kitchenFridge"), -31, 0, -11.2, 0, F); put(g, FK("kitchenMicrowave"), -21, 3.6, -11.4, 0, F);
  put(g, FK("kitchenCoffeeMachine"), -13, 3.6, -11.2, 0, F);
  put(g, FK("loungeSofa"), 16, 0, -10.5, 0, F); put(g, FK("pillow"), 14, 2.6, -9.8, 0, F);
  put(g, FK("tableCoffee"), 16, 0, -5, 0, F); put(g, FK("cabinetTelevision"), 6, 0, -11.4, 0, F);
  put(g, FK("televisionModern"), 6, 2.7, -11.3, 0, F);
  put(g, FK("rugRectangle"), 14, 0.02, -6, 0, F); put(g, FK("pottedPlant"), 27, 0, -10, 0, F);
  put(g, FK("coatRackStanding"), -4, 0, -11, 0, F); put(g, FK("lampRoundFloor"), 25, 0, -8, 0, F);
  poster(g, 1, 14, "HOME\nSWEET\nHOME", "#fff4dc", "#c0563a");
  sunWindow(g, -2.5, 8.2);
  framed(g, 4, 8.6, 3.2, 2.4, (c, w, h) => { c.fillStyle = "#8fd0ff"; c.fillRect(0, 0, w, h); c.fillStyle = "#4aa040"; c.fillRect(0, h * 0.6, w, h * 0.4); c.fillStyle = "#ffe066"; c.beginPath(); c.arc(w * 0.7, h * 0.3, 34, 0, 7); c.fill(); });
  framed(g, 7.6, 7.6, 2.2, 2.8, (c, w, h) => { c.fillStyle = "#ffd7a8"; c.fillRect(0, 0, w, h); c.fillStyle = "#f2c94c"; c.fillRect(w * 0.3, h * 0.3, w * 0.4, h * 0.4); });
  shelf(g, 5.6, 5.4, 5.5, ["green", "books", "yellow"]);
  put(g, FK("sideTable"), -8.5, 0, -10.6, 0, F); put(g, FK("lampRoundTable"), -8.5, 2.2, -10.6, 0, F);
  put(g, FK("plantSmall1"), 9.5, 0, -10.8, 0, F); put(g, FK("radio"), 1.5, 0, -11, 0, F);
  g.userData.establish = { pos: [10, 20, 34], look: [0, 4, -8] };
  return g;
}

export const FOREST_PARTS = ["tree_oak", "tree_default", "tree_tall", "tree_fat", "tree_pineTallA", "tree_pineRoundB", "log_large", "log", "stump_round",
  "campfire_logs", "mushroom_redGroup", "mushroom_tanGroup", "rock_largeA", "rock_tallA", "plant_bushLarge", "plant_bush", "grass_large",
  "flower_redA", "flower_yellowA", "flower_purpleA", "tent_detailedOpen", "path_stoneCircle", "fence_simple"].map(NK);

export function buildForest() {
  const g = new THREE.Group();
  const grass = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), new THREE.MeshStandardMaterial({ color: 0x5ea845, roughness: 0.95 }));
  grass.rotation.x = -Math.PI / 2; grass.position.y = -0.02; grass.receiveShadow = true; g.add(grass);
  put(g, NK("path_stoneCircle"), 0, 0.02, -2, 0, 12);
  put(g, NK("campfire_logs"), 9, 0, -6, 0, 12); put(g, NK("log_large"), 16, 0, -9, 0.3, 9); put(g, NK("log"), -14, 0, -8, -0.4, 9);
  put(g, NK("tent_detailedOpen"), -24, 0, -18, 0.5, 10); put(g, NK("stump_round"), 22, 0, -3, 0, 9);
  for (const [x, z, n, s] of [[-12, -4, "mushroom_redGroup", 8], [12, 2, "mushroom_tanGroup", 8], [-26, -2, "plant_bushLarge", 9],
    [27, -6, "plant_bushLarge", 9], [-6, -14, "flower_redA", 9], [5, -15, "flower_yellowA", 9], [-18, 2, "flower_purpleA", 9],
    [20, -15, "rock_largeA", 10], [-30, -10, "rock_tallA", 10], [0, -18, "grass_large", 10], [-9, 4, "grass_large", 8], [10, 6, "grass_large", 8]]) put(g, NK(n), x, 0, z, (x * 3) % 6, s);
  const trees = ["tree_oak", "tree_default", "tree_tall", "tree_fat", "tree_pineTallA", "tree_pineRoundB"];
  for (let i = 0; i < 70; i++) {
    const a = i * 2.39996, r = 26 + (i % 7) * 9 + (i > 40 ? 40 : 0);
    const x = Math.cos(a) * r, z = Math.sin(a) * r * 0.8 - 30;
    if (z > -12 && Math.abs(x) < 24) continue;                       // keep the stage and camera line clear
    put(g, NK(trees[i % trees.length]), x, 0, z, a, 13 + (i % 5) * 2);
  }
  g.userData.establish = { pos: [40, 50, 90], look: [0, 4, -20] };
  return g;
}

export const CASTLE_PARTS = ["wall", "wall-half", "tower-square", "tower-square-top-roof", "tower-square-mid-windows", "gate",
  "flag-banner-long", "flag", "tree-large", "rocks-large", "ground", "stairs-stone"].map(CK);

export function buildCastle() {
  const g = new THREE.Group();
  const yard = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), new THREE.MeshStandardMaterial({ color: 0xb8ad98, roughness: 0.95 }));
  yard.rotation.x = -Math.PI / 2; yard.position.y = -0.02; yard.receiveShadow = true; g.add(yard);
  const C = 9;
  for (let i = -5; i <= 5; i++) put(g, CK(i === 0 ? "gate" : "wall"), i * C, 0, -28, Math.PI / 2, C);
  for (const x of [-6 * C, 6 * C]) { put(g, CK("tower-square"), x, 0, -28, 0, C); put(g, CK("tower-square-mid-windows"), x, C * 1.31, -28, 0, C); put(g, CK("tower-square-top-roof"), x, C * 2.62, -28, 0, C); }
  for (const z of [-19, -10, -1]) { put(g, CK("wall"), -6 * C, 0, z, Math.PI / 2, C); put(g, CK("wall"), 6 * C, 0, z, Math.PI / 2, C); }
  for (const x of [-2.5 * C, 2.5 * C]) put(g, CK("flag-banner-long"), x, C * 1.3, -27, 0, C);
  put(g, CK("tree-large"), -30, 0, -12, 0, 10); put(g, CK("rocks-large"), 28, 0, -10, 0, 8); put(g, CK("stairs-stone"), 0, 0, -24, 0, C * 0.8);
  g.userData.establish = { pos: [40, 50, 100], look: [0, 8, -28] };
  return g;
}

WORLDS.bedroom = { parts: ROOM_PARTS, build: buildBedroom };
WORLDS.classroom = { parts: ROOM_PARTS, build: buildClassroom };
WORLDS.home = { parts: ROOM_PARTS, build: buildHome };
WORLDS.forest = { parts: FOREST_PARTS, build: buildForest };
WORLDS.castle = { parts: CASTLE_PARTS, build: buildCastle };
