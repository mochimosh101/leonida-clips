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
