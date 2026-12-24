// Modern Roblox-style avatars built from our own parts (Mochi 2026-12-06: "look more like the new roblox and
// variants of body features"). Body types, layered clothing, 3D hair and hats; faces stay our expressive canvas.
// Each avatar exposes the same rig as Toy in scene.js: root/body, legs[2], arms[2], head (+ headY, headTopY).
import * as THREE from "./three.module.min.js";
import { RoundedBoxGeometry } from "./RoundedBoxGeometry.js";

const C = (a) => new THREE.Color(`rgb(${a[0]},${a[1]},${a[2]})`);
const matCache = new Map();
function mat(c, rough = 0.55, extra = {}) {
  const k = c.join(",") + rough + JSON.stringify(extra);
  if (!matCache.has(k)) matCache.set(k, new THREE.MeshStandardMaterial({ color: C(c), roughness: rough, ...extra }));
  return matCache.get(k);
}
function box(w, h, d, c, r = 0.1, rough) {
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.2, h / 2.2, d / 2.2)),
    Array.isArray(c) ? mat(c, rough) : c);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}
function ball(r, c, sy = 1) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), mat(c, 0.6));
  m.scale.y = sy; m.castShadow = true;
  return m;
}
function tex(w, h, draw) {
  const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
  draw(cv.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
function printed(w, h, d, base, draw, r = 0.1) {
  // a box whose front face carries a drawn print (zip, pockets, logo); other faces plain
  const t = tex(256, 256, (g) => { g.fillStyle = `rgb(${base})`; g.fillRect(0, 0, 256, 256); draw(g); });
  const front = new THREE.MeshStandardMaterial({ map: t, roughness: 0.6 });
  const plain = mat(base, 0.6);
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [plain, plain, plain, plain, front, plain]);
  m.castShadow = true; m.receiveShadow = true;
  // soften the silhouette with a rounded shell just inside
  const shell = box(w * 0.995, h * 0.995, d * 0.97, base, r); m.add(shell);
  return m;
}
const shade = (a, f) => a.map((v) => Math.max(0, Math.min(255, Math.round(v * f))));
const INK = "#1c1a1e";

// body types: proportions in studs
const BODY = {
  classic: { legH: 2.0, legW: 0.92, hipX: 0.5, torsoW: 1.95, torsoH: 2.0, torsoD: 1.0, waistW: 1.95, armW: 0.88, armL: 1.95, headS: 1.28 },
  slender: { legH: 2.6, legW: 0.62, hipX: 0.36, torsoW: 1.5, torsoH: 1.95, torsoD: 0.8, waistW: 1.22, armW: 0.56, armL: 2.25, headS: 1.3 },
  sturdy: { legH: 2.1, legW: 0.92, hipX: 0.52, torsoW: 2.1, torsoH: 2.1, torsoD: 1.18, waistW: 2.15, armW: 0.82, armL: 2.0, headS: 1.26 },
  athletic: { legH: 2.5, legW: 0.72, hipX: 0.42, torsoW: 1.95, torsoH: 2.05, torsoD: 0.92, waistW: 1.42, armW: 0.7, armL: 2.2, headS: 1.3 },
};

// the cast: body, skin and an outfit description
export const AVATARS = {
  // Mochi 12-24 picked design 2 "Talking face" (roblox-channel/barry-designs): green bowler with a yellow band, big
  // brown moustache, tall black eyes, a mouth that shows when he talks, white sleeves, green apron, navy trousers, yellow tag
  barry: { body: "sturdy", skin: [236, 196, 150], shirt: [246, 246, 250], pants: [30, 42, 96], shoes: [50, 36, 30],
           apron: [36, 128, 58], hair: { style: "none", color: [112, 72, 40] }, hat: { style: "bowler", color: [40, 140, 60], band: [232, 196, 40] },
           face: { moustache: true, bean: true } },
  kevin: { body: "classic", skin: [245, 205, 48], shirt: [30, 110, 220], print: "smile", sleeves: "short", pants: [72, 172, 62],
           shorts: true, shoes: [236, 236, 240], soles: [72, 172, 62], hair: { style: "none" }, hat: { style: "cap", color: [230, 60, 60], back: true }, face: {} },
  mia: { body: "slender", skin: [244, 202, 176], shirt: [255, 255, 255], jacket: { color: [255, 116, 178], cropped: true }, pants: [92, 70, 160],
         skirt: true, shoes: [255, 255, 255], soles: [255, 116, 178], hair: { style: "long", color: [255, 92, 162], bow: [255, 226, 110] }, bag: [255, 190, 60], face: { lashes: true } },
  slayer: { body: "athletic", skin: [206, 150, 110], shirt: [30, 30, 38], hoodie: { color: [36, 36, 46], up: true, logo: [220, 40, 50] }, pants: [26, 26, 32],
            stripe: [220, 40, 50], shoes: [220, 40, 50], soles: [255, 255, 255], hair: { style: "none" }, headphones: [220, 40, 50], face: { visor: true } },
};

function hair(head, h, S, top) {
  const c = h.color, dark = shade(c, 0.82);
  const g = new THREE.Group(); head.add(g);
  g.position.y = -S * 0.14;                 // seat the hair on the head, not floating above it
  if (h.style === "swept") {
    const cap = box(S * 1.08, S * 0.32, S * 1.04, c, 0.12); cap.position.set(0, top + S * 0.08, -0.02); g.add(cap);
    const quiff = box(S * 0.8, S * 0.26, S * 0.4, c, 0.1); quiff.position.set(-S * 0.1, top + S * 0.24, S * 0.32); quiff.rotation.z = 0.12; quiff.rotation.x = -0.25; g.add(quiff);
    const back = box(S * 1.08, S * 0.7, S * 0.26, dark, 0.08); back.position.set(0, top - S * 0.28, -S * 0.43); g.add(back);
    for (const sx of [-1, 1]) {
      const side = box(S * 0.14, S * 0.46, S * 0.7, h.grey ? [176, 176, 182] : c, 0.05);
      side.position.set(sx * S * 0.53, top - S * 0.22, -S * 0.08); g.add(side);
    }
  } else if (h.style === "long") {
    const cap = box(S * 1.1, S * 0.3, S * 1.06, c, 0.14); cap.position.set(0, top + S * 0.06, 0); g.add(cap);
    const back = box(S * 1.1, S * 1.4, S * 0.3, c, 0.14); back.position.set(0, top - S * 0.56, -S * 0.44); g.add(back);
    for (const sx of [-1, 1]) {
      // thinner locks set back a little: from a 3/4 view the old ones merged with the back into one slab over the face
      const lock = box(S * 0.18, S * 1.1, S * 0.36, dark, 0.1); lock.position.set(sx * S * 0.56, top - S * 0.5, -S * 0.04); lock.rotation.z = sx * 0.06; g.add(lock);
    }
    const fringe = box(S * 0.9, S * 0.2, S * 0.18, c, 0.08); fringe.position.set(S * 0.08, top - S * 0.06, S * 0.47); fringe.rotation.z = -0.15; g.add(fringe);
    if (h.bow) for (const sx of [-1, 1]) {
      const b = box(S * 0.3, S * 0.24, S * 0.14, h.bow, 0.06); b.position.set(S * 0.34 + sx * S * 0.17, top + S * 0.24, S * 0.12); b.rotation.z = sx * 0.4; g.add(b);
    }
  } else if (h.style === "spiky") {
    for (let i = 0; i < 7; i++) {
      const s = new THREE.Mesh(new THREE.ConeGeometry(S * 0.2, S * 0.5, 4), mat(c)); s.castShadow = true;
      s.position.set((i % 4 - 1.5) * S * 0.28, top + S * 0.18, (Math.floor(i / 4) - 0.3) * S * 0.35); s.rotation.z = (i % 4 - 1.5) * 0.25; g.add(s);
    }
    const cap = box(S * 1.06, S * 0.2, S * 1.04, c, 0.08); cap.position.set(0, top, 0); g.add(cap);
  } else if (h.style === "curly") {
    for (let i = 0; i < 12; i++) {
      const a = i / 12 * Math.PI * 2; const b = ball(S * 0.24, c);
      b.position.set(Math.cos(a) * S * 0.42, top + S * 0.05 + (i % 2) * S * 0.1, Math.sin(a) * S * 0.38 - S * 0.04); g.add(b);
    }
    const crown = ball(S * 0.45, c, 0.6); crown.position.set(0, top + S * 0.12, -S * 0.02); g.add(crown);
  } else if (h.style === "bun") {
    const cap = box(S * 1.08, S * 0.3, S * 1.04, c, 0.14); cap.position.set(0, top + S * 0.05, 0); g.add(cap);
    const bun = ball(S * 0.3, c); bun.position.set(0, top + S * 0.38, -S * 0.25); g.add(bun);
  }
  // strands: hair on the reference channels has texture and shine, ours was a smooth plastic block (12-15)
  const hm = hairTex(c);
  g.traverse((o) => { if (o.isMesh && !(h.bow && o.material.color && o.material.color.equals(C(h.bow)))) o.material = hm; });
  g.scale.setScalar(1.05);
  return g;
}

const hairCache = new Map();
function hairTex(c) {
  const k = c.join(",");
  if (hairCache.has(k)) return hairCache.get(k);
  const t = tex(128, 128, (g, w, h) => {
    g.fillStyle = `rgb(${c})`; g.fillRect(0, 0, w, h);
    let seed = 99 + c[0] + c[1] * 3;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < 90; i++) {                                   // strands: light and dark streaks
      const x = rnd() * w, f = rnd() < 0.5 ? 0.78 : 1.22, lw = 1 + rnd() * 2.5;
      g.strokeStyle = `rgb(${c.map((v) => Math.min(255, Math.round(v * f)))})`; g.lineWidth = lw;
      g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + 6, h * 0.3, x - 6, h * 0.7, x + 3, h); g.stroke();
    }
    const sh = g.createLinearGradient(0, h * 0.2, 0, h * 0.45);       // a shine band
    sh.addColorStop(0, "rgba(255,255,255,0)"); sh.addColorStop(0.5, "rgba(255,255,255,0.22)"); sh.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = sh; g.fillRect(0, 0, w, h);
  });
  const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.55 });
  hairCache.set(k, m);
  return m;
}

function hat(head, h, S, top) {
  if (h.style === "cap") {
    const dome = box(S * 1.08, S * 0.4, S * 1.06, h.color, 0.18); dome.position.set(0, top - S * 0.02, 0); head.add(dome);
    const brim = box(S * 0.95, S * 0.07, S * 0.55, shade(h.color, 0.85), 0.03);
    brim.position.set(0, top - S * 0.16, (h.back ? -1 : 1) * S * 0.7); head.add(brim);
    const btn = box(S * 0.16, S * 0.08, S * 0.16, shade(h.color, 0.8), 0.04); btn.position.set(0, top + S * 0.2, 0); head.add(btn);
    return S * 0.35;
  }
  if (h.style === "bowler") {
    const dome = ball(S * 0.5, h.color, 0.85); dome.position.set(0, top + S * 0.02, 0); head.add(dome);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(S * 0.505, S * 0.505, S * 0.12, 28), mat(h.band || shade(h.color, 0.6), 0.5));
    band.position.set(0, top + S * 0.02, 0); head.add(band);
    const brim = new THREE.Mesh(new THREE.CylinderGeometry(S * 0.76, S * 0.76, S * 0.06, 32), mat(h.color, 0.6));
    brim.position.set(0, top - S * 0.04, 0); brim.castShadow = true; head.add(brim);
    return S * 0.45;
  }
  if (h.style === "beanie") {
    const b = box(S * 1.12, S * 0.5, S * 1.1, h.color, 0.2); b.position.set(0, top + S * 0.12, 0); head.add(b);
    const cuff = box(S * 1.16, S * 0.18, S * 1.14, shade(h.color, 0.85), 0.06); cuff.position.set(0, top - S * 0.1, 0); head.add(cuff);
    const pom = ball(S * 0.18, h.pom || [255, 255, 255]); pom.position.set(0, top + S * 0.45, 0); head.add(pom);
    return S * 0.55;
  }
  return 0;
}


// Fabric (Mochi 12-15: "models look like shit"; reference channels' clothes are fabric, not flat plastic): every
// clothing part gets a woven texture with painted fold shading toward its edges, jeans get a denim twill.
const clothCache = new Map();
function clothTex(c, denim) {
  const k = c.join(",") + (denim ? "d" : "c");
  if (clothCache.has(k)) return clothCache.get(k);
  const t = tex(128, 128, (g, w, h) => {
    const img = g.createImageData(w, h);
    let seed = 1234 + c[0] * 7 + c[1] * 13 + c[2];
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const ex = Math.min(x, w - 1 - x) / (w / 2), ey = Math.min(y, h - 1 - y) / (h / 2);
      let f = 0.8 + 0.2 * Math.min(1, Math.min(ex, ey) * 3.2);          // folds: darker toward the edges
      f *= 0.95 + rnd() * 0.1;                                          // weave grain
      if (denim) f *= ((x + y) % 4 < 2 ? 1.06 : 0.94);                   // twill diagonals
      else f *= (y % 3 === 0 ? 0.97 : 1.0);                             // knit rows
      if (Math.min(x, w - 1 - x) === 5) f *= denim ? 1.25 : 0.88;       // a stitched seam line
      const i = (y * w + x) * 4;
      img.data[i] = Math.min(255, c[0] * f); img.data[i + 1] = Math.min(255, c[1] * f); img.data[i + 2] = Math.min(255, c[2] * f); img.data[i + 3] = 255;
    }
    g.putImageData(img, 0, 0);
  });
  const m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.88 });
  clothCache.set(k, m);
  return m;
}
const PLASTIC = true;
function dressUp(t, spec) {
  const skin = C(spec.skin), pants = spec.pants && C(spec.pants);
  const groups = [t.body, ...t.legs, ...t.arms];
  for (const g of groups) g.traverse((o) => {
    if (!o.isMesh || Array.isArray(o.material) || !o.material.color || o.material.map) return;
    const col = o.material.color;
    if (col.equals(skin)) return;
    const rgb = [Math.round(col.r * 255), Math.round(col.g * 255), Math.round(col.b * 255)];
    // material colours are linear; convert back to the sRGB triple the spec used
    const s = col.clone().convertLinearToSRGB();
    const c = [Math.round(s.r * 255), Math.round(s.g * 255), Math.round(s.b * 255)];
    // Mochi 12-24: "more Roblox like". Roblox avatars are smooth plastic in flat colours, not woven fabric
    o.material = PLASTIC ? mat(c, 0.42) : clothTex(c, !!(pants && col.equals(pants)));
  });
}

// Build the parts into an existing Toy-like object t (rig groups already exist). Returns t.
export function buildAvatar(t, id, spec = AVATARS[id]) {
  const B = BODY[spec.body] || BODY.classic;
  const S = B.headS;
  // clear the procedural toy's meshes but keep its rig groups and face decal
  const face = t.head.children.find((o) => o.material && o.material.map === t.faceTex);
  for (const grp of [t.body, ...t.legs, ...t.arms, t.head]) for (const o of [...grp.children]) if (o.isMesh) grp.remove(o);

  // legs + shoes (pivot at hip) with a knee: thigh in the hip group, shin + shoe in a knee group
  t.knees = [];
  t.legs.forEach((g, i) => {
    const sx = i ? 1 : -1;
    g.position.set(sx * B.hipX, B.legH, 0);
    const shoeH = 0.42, legLen = B.legH - shoeH, K = B.legH * 0.5;
    const kn = new THREE.Group(); kn.position.y = -K; g.add(kn); t.knees.push(kn);
    const seg = (grp, y0, y1, c, w = 1) => { if (y0 - y1 < 0.02) return; const m = box(B.legW * w, y0 - y1, B.legW * w, c, 0.04); m.position.y = (y0 + y1) / 2; grp.add(m); };
    if (spec.shorts) {
      const sh = legLen * 0.45;
      seg(g, 0, -Math.min(sh, K), spec.pants); if (sh < K) seg(g, -sh, -K, spec.skin, 0.86);
      kn.add(box(B.legW * 0.86, B.legW * 0.7, B.legW * 0.86, spec.skin, 0.3));
      seg(kn, 0, -(legLen - K), spec.skin, 0.86);
    } else {
      seg(g, 0, -K, spec.pants);
      kn.add(box(B.legW * 0.99, B.legW * 0.7, B.legW * 0.99, spec.pants, 0.04));
      seg(kn, 0, -(legLen - K), spec.pants);
      if (spec.stripe) for (const [grp, y0, y1] of [[g, 0, -K], [kn, 0, -(legLen - K)]]) {
        const st = box(0.06, (y0 - y1) * 0.96, B.legW * 0.3, spec.stripe, 0.02); st.position.set(sx * B.legW / 2, (y0 + y1) / 2, 0); grp.add(st);
      }
    }
    const shoe = box(B.legW * 1.05, shoeH, B.legW * 1.28, spec.shoes, 0.14); shoe.position.set(0, -(B.legH - K) + shoeH / 2, B.legW * 0.12); kn.add(shoe);
    if (spec.soles) { const sole = box(B.legW * 1.08, 0.1, B.legW * 1.32, spec.soles, 0.04); sole.position.set(0, -(B.legH - K) + 0.05, B.legW * 0.12); kn.add(sole); }
  });

  // torso: chest + waist taper, optional skirt / apron / jacket / hoodie
  const ty = B.legH;
  const shirtC = spec.hoodie ? spec.hoodie.color : spec.shirt;
  const chest = spec.print === "smile"
    ? printed(B.torsoW, B.torsoH * 0.62, B.torsoD, shirtC, (g) => {
        g.fillStyle = "#fff"; g.strokeStyle = INK; g.lineWidth = 9; g.beginPath(); g.arc(128, 128, 62, 0, 7); g.fill(); g.stroke();
        g.fillStyle = INK; for (const x of [104, 152]) { g.beginPath(); g.arc(x, 112, 9, 0, 7); g.fill(); }
        g.lineWidth = 9; g.beginPath(); g.arc(128, 132, 34, 0.2, Math.PI - 0.2); g.stroke();
      })
    : spec.hoodie ? printed(B.torsoW, B.torsoH * 0.62, B.torsoD, shirtC, (g) => {
        g.fillStyle = `rgb(${spec.hoodie.logo})`; g.beginPath(); g.moveTo(128, 70); g.lineTo(178, 160); g.lineTo(78, 160); g.closePath(); g.fill();
        g.strokeStyle = "#ddd"; g.lineWidth = 6; for (const x of [112, 144]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x - 4, 60); g.stroke(); }
      })
    : box(B.torsoW, B.torsoH * 0.62, B.torsoD, shirtC, 0.14);
  chest.position.y = ty + B.torsoH * 0.69; t.body.add(chest);
  const waist = box(B.waistW, B.torsoH * 0.42, B.torsoD * 0.94, spec.skirt ? spec.shirt : shirtC, 0.05); waist.position.y = ty + B.torsoH * 0.21; t.body.add(waist);
  const belt = box(B.waistW * 1.02, 0.16, B.torsoD * 0.97, spec.skirt ? spec.pants : shade(spec.pants, 0.75), 0.04); belt.position.y = ty + 0.06; t.body.add(belt);
  if (spec.skirt) {
    const sk = new THREE.Mesh(new THREE.CylinderGeometry(B.waistW * 0.56, B.waistW * 0.78, 0.8, 4, 1), mat(spec.pants));
    sk.rotation.y = Math.PI / 4; sk.scale.z = 0.62; sk.position.y = ty - 0.3; sk.castShadow = true; t.body.add(sk);
  }
  if (spec.apron) {
    const ap = box(B.torsoW * 0.78, B.torsoH * 0.95, 0.08, spec.apron, 0.04); ap.position.set(0, ty + B.torsoH * 0.44, B.torsoD / 2 + 0.03); t.body.add(ap);
    const pocket = box(B.torsoW * 0.42, 0.36, 0.06, shade(spec.apron, 0.85), 0.03); pocket.position.set(0, ty + B.torsoH * 0.25, B.torsoD / 2 + 0.09); t.body.add(pocket);
    for (const sx of [-1, 1]) { const strap = box(0.16, B.torsoH * 0.3, 0.06, shade(spec.apron, 0.85), 0.02); strap.position.set(sx * B.torsoW * 0.3, ty + B.torsoH * 0.9, B.torsoD / 2 + 0.04); t.body.add(strap); }
    const badge = tex(128, 96, (g) => { g.fillStyle = "#ffc600"; g.beginPath(); g.roundRect(4, 4, 120, 88, 14); g.fill(); g.fillStyle = INK; g.font = "900 70px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("B", 64, 52); });
    const bd = new THREE.Mesh(new THREE.PlaneGeometry(0.36, 0.27), new THREE.MeshStandardMaterial({ map: badge, transparent: true }));
    bd.position.set(B.torsoW * 0.22, ty + B.torsoH * 0.68, B.torsoD / 2 + 0.075); t.body.add(bd);
    const bow = box(0.4, 0.18, 0.1, [200, 40, 50], 0.04); bow.position.set(0, ty + B.torsoH * 0.98, B.torsoD / 2 + 0.06); t.body.add(bow);
  }
  if (spec.jacket) {
    const jc = spec.jacket.color, h = spec.jacket.cropped ? B.torsoH * 0.7 : B.torsoH * 1.02;
    for (const sx of [-1, 1]) {
      const panel = box(B.torsoW * 0.36, h, B.torsoD * 1.08, jc, 0.08);
      panel.position.set(sx * B.torsoW * 0.33, ty + B.torsoH - h / 2 + 0.02, 0.02); t.body.add(panel);
    }
    const backP = box(B.torsoW * 1.04, h, B.torsoD * 0.3, jc, 0.08); backP.position.set(0, ty + B.torsoH - h / 2 + 0.02, -B.torsoD * 0.42); t.body.add(backP);
    const collar = box(B.torsoW * 0.9, 0.2, B.torsoD * 1.1, shade(jc, 0.85), 0.06); collar.position.set(0, ty + B.torsoH + 0.02, 0); t.body.add(collar);
  }
  if (spec.hoodie) {
    const pocket = box(B.torsoW * 0.6, 0.4, 0.08, shade(spec.hoodie.color, 0.8), 0.06); pocket.position.set(0, ty + B.torsoH * 0.28, B.torsoD / 2 + 0.03); t.body.add(pocket);
  }
  if (spec.bag) {
    const bag = box(0.62, 0.5, 0.26, spec.bag, 0.1); bag.position.set(B.torsoW * 0.58, ty + 0.15, 0.1); t.body.add(bag);
    const strap = box(0.08, B.torsoH * 1.05, 0.06, shade(spec.bag, 0.8), 0.02); strap.position.set(B.torsoW * 0.1, ty + B.torsoH * 0.58, B.torsoD / 2 + 0.05); strap.rotation.z = 0.55; t.body.add(strap);
  }

  // arms (pivot at shoulder) with a real elbow (Mochi 2026-12-09: "better rigging and animation"): upper arm in the
  // shoulder group, forearm + hand in an elbow group, a joint block at the elbow so a bend never shows a gap
  const shoulderY = ty + B.torsoH - 0.32;
  t.elbows = [];
  t.arms.forEach((g, i) => {
    const sx = i ? 1 : -1;
    g.position.set(sx * (B.torsoW / 2 + B.armW / 2 + 0.03), shoulderY, 0);
    const sleeveC = spec.jacket ? spec.jacket.color : spec.hoodie ? spec.hoodie.color : spec.shirt;
    const L = B.armL, handL = 0.62, U = L * 0.48, F = L - U;          // upper arm, forearm (incl. hand)
    const sleeveLen = spec.sleeves === "short" ? L * 0.38 : spec.sleeves === "rolled" ? L * 0.6 : L - handL;
    const el = new THREE.Group(); el.position.y = -U; g.add(el); t.elbows.push(el);
    const seg = (grp, y0, y1, c, w = 1) => { if (y0 - y1 < 0.02) return; const m = box(B.armW * w, y0 - y1, B.armW * w, c, 0.04); m.position.y = (y0 + y1) / 2; grp.add(m); };
    // upper arm: sleeve from just above the shoulder down to the elbow (or to the short sleeve's end, then skin)
    seg(g, 0.3, -Math.min(sleeveLen, U), sleeveC);
    if (sleeveLen < U) seg(g, -sleeveLen, -U, spec.skin, 0.9);
    // elbow joint block (sleeve colour if the sleeve covers it)
    const jc = sleeveLen > U ? sleeveC : spec.skin, jw = sleeveLen > U ? 0.99 : 0.9;
    const joint = box(B.armW * jw, B.armW * 0.9, B.armW * jw, jc, 0.04); el.add(joint);
    // forearm: rest of the sleeve, then skin, then the hand
    const sl2 = Math.max(0, sleeveLen - U);
    seg(el, 0, -Math.min(sl2, F - handL), sleeveC);
    if (sl2 < F - handL) seg(el, -sl2, -(F - handL), spec.skin, 0.9);
    if (spec.sleeves === "rolled") { const roll = box(B.armW * 1.06, 0.2, B.armW * 1.06, shade(sleeveC, 0.9), 0.06); roll.position.y = -sl2 + 0.05; el.add(roll); }
    else if (sleeveLen >= L - handL) { const cuff = box(B.armW * 1.02, 0.16, B.armW * 1.02, shade(sleeveC, 0.82), 0.05); cuff.position.y = -(F - handL) + 0.06; el.add(cuff); }
    const hand = box(B.armW * 0.92, handL, B.armW * 0.92, spec.skin, 0.2); hand.position.y = -F + handL / 2; el.add(hand);
    el.userData.handY = -F;
  });

  // head (pivot at neck)
  const neckY = ty + B.torsoH;
  t.head.position.set(0, neckY, 0); t.headY = neckY;
  // Mochi 2026-12-09: "Barry has too long of a neck and the others": the head sits right on the shoulders now
  const HO = 0.03;
  const neck = box(0.5, 0.1, 0.5, spec.skin, 0.04); neck.position.y = 0.0; t.head.add(neck);
  const hm = box(S, S * 0.98, S * 0.94, spec.skin, 0.3); hm.position.y = HO + S * 0.49; t.head.add(hm);
  const top = HO + S * 0.98;
  let extraTop = 0;
  if (spec.hair && spec.hair.style !== "none") { hair(t.head, spec.hair, S, top); extraTop = S * 0.3; }
  if (spec.hat) extraTop = Math.max(extraTop, hat(t.head, spec.hat, S, top));
  if (spec.hoodie && spec.hoodie.up) {
    const hc = spec.hoodie.color;
    const hoodTop = box(S * 1.22, S * 0.26, S * 1.14, hc, 0.14); hoodTop.position.set(0, top + S * 0.06, -0.05); t.head.add(hoodTop);
    const hoodBack = box(S * 1.22, S * 1.1, S * 0.26, hc, 0.12); hoodBack.position.set(0, HO + S * 0.5, -S * 0.58); t.head.add(hoodBack);
    for (const sx of [-1, 1]) { const s = box(S * 0.2, S * 1.08, S * 1.12, hc, 0.08); s.position.set(sx * S * 0.6, HO + S * 0.5, -0.05); t.head.add(s); }
    extraTop = S * 0.2;
  }
  if (spec.headphones) {
    const band = box(S * 1.3, 0.14, 0.2, [30, 30, 36], 0.05); band.position.set(0, top + S * 0.18, 0); t.head.add(band);
    for (const sx of [-1, 1]) { const cup = box(0.26, 0.5, 0.5, spec.headphones, 0.1); cup.position.set(sx * S * 0.7, HO + S * 0.55, 0); t.head.add(cup); }
  }
  t.headTopY = top + extraTop;
  // waist pivot: the chest, arms and head move together for leans, twists and slumps
  if (!t.upper) {
    t.upper = new THREE.Group(); t.upper.position.y = ty + 0.1; t.body.add(t.upper);
    for (const o of [...t.body.children]) {
      if (o === t.upper || t.legs.includes(o)) continue;
      if (o.isMesh && o.position.y < ty + 0.2) continue;                // belt, skirt stay with the hips
      t.body.remove(o); o.position.y -= ty + 0.1; t.upper.add(o);
    }
    t.headY -= ty + 0.1;
  }
  if (face) {
    face.scale.setScalar((S * 0.9) / (t.headS * 0.92));
    face.position.set(0, HO + S * 0.47, S * 0.47 + 0.006);
    t.head.add(face);
  }
  dressUp(t, spec);
  const f = spec.face || {};
  t.faceC = { ...t.c, skin: spec.skin, glasses: !!f.glasses, moustache: !!f.moustache, shades: !!f.visor, bean: f.bean ?? true };   // classic Roblox face: solid black eyes for everyone
  t.v2 = true;
  return t;
}

// Background extras: random townsfolk from the same parts, so sets feel lived-in (big story channels
// always have a crowd). Deterministic per index so the same extra keeps the same outfit every frame.
export function extraSpec(i) {
  let s = (i + 1) * 2654435761 >>> 0;
  const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const pick = (a) => a[Math.floor(r() * a.length)];
  const skins = [[245, 205, 48], [240, 196, 158], [206, 150, 110], [150, 102, 70], [252, 220, 196], [120, 80, 56]];
  const cols = [[220, 64, 64], [64, 128, 230], [60, 170, 100], [250, 190, 60], [150, 90, 200], [240, 240, 244], [40, 40, 50], [255, 140, 180], [80, 200, 210]];
  const body = pick(["classic", "slender", "athletic", "sturdy", "slender"]);
  const spec = { body, skin: pick(skins), shirt: pick(cols), pants: pick([[50, 60, 90], [40, 40, 48], [90, 70, 50], [70, 120, 200], ...cols]),
                 shoes: pick([[240, 240, 244], [40, 40, 46], [200, 60, 60]]), sleeves: pick(["short", "long", "long"]), face: {} };
  spec.soles = [240, 240, 244];
  const hs = pick(["swept", "long", "spiky", "curly", "bun", "none"]);
  spec.hair = { style: hs, color: pick([[40, 30, 26], [120, 84, 52], [230, 200, 120], [200, 80, 40], [255, 120, 180], [90, 140, 240]]) };
  if (hs === "none" || r() < 0.25) spec.hat = { style: pick(["cap", "beanie"]), color: pick(cols), back: r() < 0.5 };
  if (r() < 0.3) spec.hoodie = { color: pick(cols), up: false };
  if (body === "slender" && r() < 0.4) spec.skirt = true;
  return spec;
}
