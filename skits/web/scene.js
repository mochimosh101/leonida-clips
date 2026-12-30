// 3D blocky-toy world for the Barry's Shop skits, rendered with three.js in headless Chromium.
// Everything is built from code (boxes, canvas-drawn faces and signs): no game assets or AI imagery.
// Python sends one pose per character per frame; renderFrame() draws it and returns a JPEG/PNG plus
// screen anchors so speech bubbles and name tags can be placed over the right head.
import * as THREE from "./three.module.min.js";
import { RoundedBoxGeometry } from "./RoundedBoxGeometry.js";
import { OBJLoader } from "./OBJLoader.js";
import { MTLLoader } from "./MTLLoader.js";
import { WORLDS, loadKit } from "./worlds.js";
import { GLTFLoader } from "./GLTFLoader.js";
import { loadMocap, applyClip, clipNames, clipLength } from "./mocap.js";

// Models we build from code in Blender (skits/blender/build_*.py -> assets/blender/*.glb). Missing file = old set.
const BLENDER = {};
function loadBlender() {
  const ld = new GLTFLoader();
  return Promise.all(["shop"].map((n) => ld.loadAsync(`blender/${n}.glb`).then((g) => {
    g.scene.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    BLENDER[n] = g.scene;
  }).catch(() => {})));
}
import { buildAvatar, AVATARS, extraSpec } from "./avatars.js";
import { EffectComposer } from "./pp/EffectComposer.js";
import { RenderPass } from "./pp/RenderPass.js";
import { ShaderPass } from "./pp/ShaderPass.js";
import { UnrealBloomPass } from "./pp/UnrealBloomPass.js";
import { BokehPass } from "./pp/BokehPass.js";
import { OutputPass } from "./pp/OutputPass.js";
import { GTAOPass } from "./pp/GTAOPass.js";

const W = 1080, H = 1920;
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.NeutralToneMapping;   // Roblox colours stay bright and saturated; ACES washed them toward pastel (12-24)
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 900);

// Cinematic post: ambient occlusion, soft bloom, depth-of-field on the background, gentle grade + vignette.
// Frames opt in with st.cine (stories/skits); transparent host overlays keep the plain renderer.
window.__nograde = location.search.includes("nograde");
const GRADE = {
  uniforms: { tDiffuse: { value: null }, sat: { value: 1.08 }, contrast: { value: 1.06 }, vig: { value: 0.2 },
    warm: { value: new THREE.Vector3(1.03, 1.0, 0.96) } },
  vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }",
  fragmentShader: `uniform sampler2D tDiffuse; uniform float sat, contrast, vig; uniform vec3 warm; varying vec2 vUv;
    void main(){ vec4 c = texture2D(tDiffuse, vUv); vec3 col = c.rgb * warm;
      float l = dot(col, vec3(0.2126, 0.7152, 0.0722)); col = mix(vec3(l), col, sat);
      col = (col - 0.5) * contrast + 0.5;
      vec2 d = (vUv - 0.5) * vec2(0.9, 1.0); col *= 1.0 - vig * smoothstep(0.42, 0.95, length(d));
      gl_FragColor = vec4(clamp(col, 0.0, 1.0), c.a); }`,
};
let cine = null;
function cinePipeline(w, h) {
  const rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 });
  const comp = new EffectComposer(renderer, rt);
  comp.setPixelRatio(1); comp.setSize(w, h);
  comp.addPass(new RenderPass(scene, camera));
  const ao = new GTAOPass(scene, camera, w, h);
  ao.updateGtaoMaterial({ radius: 0.5, distanceExponent: 1.6, thickness: 0.6, scale: 1.0, samples: 12 });
  ao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 12 });
  ao.blendIntensity = 0.5;
  comp.addPass(ao);
  const bloom = new UnrealBloomPass(new THREE.Vector2(w, h), 0.22, 0.4, 1.35);
  if (!location.search.includes("nobloom")) comp.addPass(bloom);
  const dof = new BokehPass(scene, camera, { focus: 30, aperture: 0.00012, maxblur: 0.006 });
  comp.addPass(dof);
  comp.addPass(new OutputPass());
  if (!window.__nograde) comp.addPass(new ShaderPass(GRADE));
  return { comp, ao, bloom, dof, w, h };
}

const rgb = (a) => new THREE.Color(`rgb(${a[0]},${a[1]},${a[2]})`);
const shade = (a, f) => a.map((v) => Math.max(0, Math.min(255, Math.round(v * f))));
const css = (a) => `rgb(${a[0]},${a[1]},${a[2]})`;
const INK = "#1c1a1e";

const matCache = new Map();
function plastic(c, opts = {}) {
  const key = c.join(",") + JSON.stringify(opts);
  if (!matCache.has(key)) {
    matCache.set(key, new THREE.MeshStandardMaterial({ color: rgb(c), roughness: opts.rough ?? 0.48,
      metalness: 0, emissive: opts.emissive ? rgb(opts.emissive) : 0x000000, emissiveIntensity: opts.ei ?? 1 }));
  }
  return matCache.get(key);
}
const geoCache = new Map();
function rbox(w, h, d, r = 0.12) {
  const key = [w, h, d, r].join(",");
  if (!geoCache.has(key)) geoCache.set(key, new RoundedBoxGeometry(w, h, d, 4, Math.min(r, w / 2.01, h / 2.01, d / 2.01)));
  return geoCache.get(key);
}
function block(w, h, d, color, r = 0.12, opts) {
  const m = new THREE.Mesh(rbox(w, h, d, r), Array.isArray(color) ? plastic(color, opts) : color);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}
function canvasTex(w, h, draw) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}
function decal(w, h, tex, z = 0) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
    new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.5, depthWrite: false,
      polygonOffset: true, polygonOffsetFactor: -2 }));
  m.position.z = z;
  m.receiveShadow = true;
  return m;
}

// ---------------- cast ----------------
const CAST = {
  barry: { skin: [247, 205, 160], shirt: [236, 236, 240], pants: [62, 64, 78], shoes: [40, 34, 32], hair: [112, 76, 46],
           apron: [40, 118, 222], glasses: true, moustache: true },
  kevin: { skin: [245, 205, 48], shirt: [30, 110, 220], pants: [72, 172, 62], shoes: [72, 172, 62], hair: null, bald: true,
           arms: [245, 205, 48] },
  slayer: { skin: [206, 150, 110], shirt: [30, 30, 38], pants: [24, 24, 30], shoes: [200, 30, 40], hair: [22, 22, 26],
            shades: true, hood: [44, 44, 56] },
  mia: { skin: [240, 196, 170], shirt: [255, 116, 178], pants: [92, 62, 146], shoes: [255, 255, 255], hair: [255, 92, 162],
         long_hair: true },
};

// Face drawn on a 256px canvas: eyes, brows, mouth, glasses, moustache, shades, blush.
function drawFace(g, c, f) {
  const S = 256, cx = 128, cy = 136;
  g.clearRect(0, 0, S, S);
  g.lineCap = "round"; g.lineJoin = "round";
  const { expr, mouth, blink, look } = f;
  const ey = cy - 18, ex = 56;
  // blush
  g.fillStyle = "rgba(255,110,110,0.28)";
  for (const sx of [-1, 1]) { g.beginPath(); g.ellipse(cx + sx * 78, cy + 30, 22, 12, 0, 0, 7); g.fill(); }
  if (c.shades) {
    g.fillStyle = INK;
    g.beginPath(); g.roundRect(cx - 100, ey - 28, 200, 54, 18); g.fill();
    g.fillStyle = "rgba(140,150,200,0.85)";
    g.beginPath(); g.moveTo(cx - 80, ey - 18); g.lineTo(cx - 52, ey - 18); g.lineTo(cx - 70, ey + 12); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(cx + 24, ey - 18); g.lineTo(cx + 52, ey - 18); g.lineTo(cx + 34, ey + 12); g.closePath(); g.fill();
    if (expr === "angry" || expr === "smug") {
      g.strokeStyle = INK; g.lineWidth = 12;
      g.beginPath(); g.moveTo(cx - 92, ey - 56); g.lineTo(cx - 24, ey - 36); g.stroke();
      g.beginPath(); g.moveTo(cx + 92, ey - 56); g.lineTo(cx + 24, ey - 36); g.stroke();
    }
  } else {
    const er0 = expr === "shocked" ? 31 : 25;   // bigger eyes and mouth: reference faces fill the head (12-15)
    for (const sx of [-1, 1]) {
      const x = cx + sx * ex;
      // dazed (after a hit or a fall: baffled, not hurt): one eye small, one wide, one brow shot up
      const er = expr === "dazed" ? (sx < 0 ? 20 : 31) : er0;
      if (blink || expr === "happy") {
        g.strokeStyle = INK; g.lineWidth = 10;
        g.beginPath();
        if (expr === "happy") g.arc(x, ey + 10, er * 0.9, Math.PI * 1.15, Math.PI * 1.85);
        else { g.moveTo(x - er, ey + 2); g.quadraticCurveTo(x, ey + 10, x + er, ey + 2); }
        g.stroke();
      } else if (c.bean) {               // Barry (design 2): tall glossy black eyes, no whites
        const h = er * (expr === "shocked" ? 1.45 : 1.25), w = er * 0.62;
        g.fillStyle = INK; g.beginPath(); g.ellipse(x + look * 6, ey + 2, w, h, 0, 0, 7); g.fill();
        g.fillStyle = "#fff"; g.beginPath(); g.ellipse(x + look * 6 - w * 0.3, ey - h * 0.45, w * 0.32, h * 0.22, 0, 0, 7); g.fill();
        if (expr === "smug") {
          g.fillStyle = css(c.skin); g.fillRect(x - er - 3, ey - h - 4, er * 2 + 6, h * 0.95);
        }
      } else {
        g.fillStyle = "#fff"; g.strokeStyle = INK; g.lineWidth = 6;
        g.beginPath(); g.ellipse(x, ey, er, er * 1.22, 0, 0, 7); g.fill(); g.stroke();
        const pr = er * (expr === "shocked" || expr === "dazed" ? 0.42 : 0.62);
        const px = x + look * er * 0.38;
        g.fillStyle = "#2a2230";
        g.beginPath(); g.ellipse(px, ey + 3, pr, pr * 1.12, 0, 0, 7); g.fill();
        g.fillStyle = "#fff";
        g.beginPath(); g.arc(px - pr * 0.35, ey - pr * 0.35, pr * 0.34, 0, 7); g.fill();
        if (expr === "smug") {   // heavy lids
          g.fillStyle = css(c.skin);
          g.fillRect(x - er - 3, ey - er * 1.35, er * 2 + 6, er * 1.05);
          g.strokeStyle = INK; g.lineWidth = 7;
          g.beginPath(); g.moveTo(x - er, ey - er * 0.3); g.lineTo(x + er, ey - er * 0.3); g.stroke();
        }
        if (expr === "sad") {
          g.fillStyle = "#6cb6ff";
          g.beginPath(); g.ellipse(x + sx * 6, ey + er * 1.7, 7, 12, 0, 0, 7); g.fill();
        }
      }
      // brows
      const by = ey - er * 1.55 - 6;
      const tilt = { angry: [16, -10], sad: [-12, 10], shocked: [-14, -14], smug: sx < 0 ? [-6, -6] : [6, 6], dazed: sx < 0 ? [8, 8] : [-22, -22] }[expr] || [0, 0];
      g.strokeStyle = css(c.hair || [40, 34, 32]); g.lineWidth = 12;
      g.beginPath(); g.moveTo(x - sx * 26, by + tilt[0] * 0.7); g.lineTo(x + sx * 20, by + tilt[1] * 0.7); g.stroke();
    }
    if (c.glasses) {
      g.strokeStyle = INK; g.lineWidth = 7;
      for (const sx of [-1, 1]) { g.beginPath(); g.roundRect(cx + sx * ex - 34, ey - 30, 68, 58, 10); g.stroke(); }
      g.beginPath(); g.moveTo(cx - ex + 34, ey - 4); g.lineTo(cx + ex - 34, ey - 4); g.stroke();
      g.fillStyle = "rgba(255,255,255,0.18)";
      for (const sx of [-1, 1]) { g.beginPath(); g.roundRect(cx + sx * ex - 28, ey - 24, 22, 46, 6); g.fill(); }
    }
  }
  const my = cy + 52 + (c.bean ? 16 : 0);   // Barry: the mouth sits under the big moustache, where it shows
  const mw = c.bean ? 46 : 60;
  g.strokeStyle = INK; g.lineWidth = 6;
  if (mouth > 0) {
    const h = 10 + 13 * mouth, w2 = mw * (0.72 + 0.12 * mouth);
    g.fillStyle = "#6e1a28";
    g.beginPath(); g.ellipse(cx, my + h * 0.35, w2, h * 0.62, 0, 0, 7); g.fill(); g.stroke();
    if (mouth >= 2) {
      g.save(); g.beginPath(); g.ellipse(cx, my + h * 0.35, w2 - 3, h * 0.62 - 3, 0, 0, 7); g.clip();
      g.fillStyle = "#fff"; g.fillRect(cx - w2, my + h * 0.35 - h * 0.62, w2 * 2, h * 0.28);
      g.fillStyle = "#e85a70"; g.beginPath(); g.ellipse(cx, my + h * 0.35 + h * 0.5, w2 * 0.6, h * 0.35, 0, 0, 7); g.fill();
      g.restore();
    }
  } else if (expr === "happy") {
    g.fillStyle = "#6e1a28";
    g.beginPath(); g.moveTo(cx - mw, my - 2); g.quadraticCurveTo(cx, my + 46, cx + mw, my - 2); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#fff"; g.fillRect(cx - mw + 8, my, mw * 2 - 16, 7);
  } else if (expr === "smug") {
    g.lineWidth = 9; g.beginPath(); g.moveTo(cx - mw, my + 6); g.quadraticCurveTo(cx + 6, my + 18, cx + mw + 6, my - 6); g.stroke();
  } else if (expr === "sad" || expr === "angry") {
    g.lineWidth = 9; g.beginPath(); g.moveTo(cx - mw, my + 16); g.quadraticCurveTo(cx, my - 6, cx + mw, my + 16); g.stroke();
  } else if (expr === "dazed") {         // wobbly, lopsided line
    g.lineWidth = 8; g.beginPath(); g.moveTo(cx - mw * 0.75, my + 10);
    g.bezierCurveTo(cx - mw * 0.35, my - 4, cx - mw * 0.1, my + 22, cx + mw * 0.2, my + 8);
    g.quadraticCurveTo(cx + mw * 0.5, my - 4, cx + mw * 0.8, my + 2); g.stroke();
  } else if (expr === "shocked") {
    g.fillStyle = "#6e1a28"; g.beginPath(); g.ellipse(cx, my + 12, 15, 21, 0, 0, 7); g.fill(); g.stroke();
  } else {
    g.lineWidth = 9; g.beginPath(); g.moveTo(cx - mw * 0.7, my + 6); g.quadraticCurveTo(cx, my + 12, cx + mw * 0.7, my + 6); g.stroke();
  }
  if (c.moustache && c.bean) {           // Barry (design 2): a big curled handlebar moustache over the mouth
    g.save(); g.translate(cx, my - 22); g.fillStyle = css(c.hair); g.strokeStyle = INK; g.lineWidth = 4;
    for (const sx of [-1, 1]) {
      g.beginPath(); g.moveTo(0, -12);
      g.bezierCurveTo(sx * 30, -30, sx * 70, -22, sx * 88, 2);
      g.bezierCurveTo(sx * 96, 14, sx * 104, -6, sx * 98, -16);        // curled tip
      g.bezierCurveTo(sx * 112, 0, sx * 100, 30, sx * 78, 22);
      g.bezierCurveTo(sx * 52, 12, sx * 24, 14, 0, 6);
      g.closePath(); g.fill(); g.stroke();
    }
    g.restore();
  } else if (c.moustache) {
    g.fillStyle = css(c.hair); g.strokeStyle = INK; g.lineWidth = 4;
    g.beginPath();
    g.moveTo(cx - 54, my - 12); g.quadraticCurveTo(cx - 28, my - 34, cx, my - 26);
    g.quadraticCurveTo(cx + 28, my - 34, cx + 54, my - 12); g.quadraticCurveTo(cx + 30, my - 8, cx, my - 14);
    g.quadraticCurveTo(cx - 30, my - 8, cx - 54, my - 12); g.closePath(); g.fill(); g.stroke();
  }
}


function torsoDecal(id) {
  if (id === "kevin") return canvasTex(256, 256, (g) => {
    g.fillStyle = "#fff"; g.strokeStyle = INK; g.lineWidth = 8;
    g.beginPath(); g.roundRect(58, 80, 140, 90, 14); g.fill(); g.stroke();
    g.fillStyle = INK; g.font = "bold 64px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText(":)", 128, 128);
  });
  if (id === "mia") return canvasTex(256, 256, (g) => {
    g.font = "900 150px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
    g.lineWidth = 12; g.strokeStyle = INK; g.strokeText("$", 128, 136); g.fillStyle = "#ffe27a"; g.fillText("$", 128, 136);
  });
  if (id === "slayer") return canvasTex(256, 256, (g) => {
    g.strokeStyle = "#d8d8e0"; g.lineWidth = 9;
    g.beginPath(); g.moveTo(100, 30); g.lineTo(96, 120); g.stroke();
    g.beginPath(); g.moveTo(156, 30); g.lineTo(160, 120); g.stroke();
    g.fillStyle = "#e0303c"; g.beginPath(); g.moveTo(128, 150); g.lineTo(160, 200); g.lineTo(96, 200); g.closePath(); g.fill();
  });
  return null;
}

class Toy {
  constructor(id) {
    const c = CAST[id];
    this.id = id; this.c = c;
    this.root = new THREE.Group();
    this.body = new THREE.Group();       // rotates/squashes for falls and spins
    this.root.add(this.body);
    const legH = 2.0, torsoH = 2.0, headS = 1.62;
    this.headS = headS;
    // legs
    this.legs = [-0.5, 0.5].map((x) => {
      const g = new THREE.Group(); g.position.set(x, legH, 0);
      const pant = block(0.96, legH * 0.78, 0.96, c.pants, 0.14); pant.position.y = -legH * 0.39;
      const shoe = block(0.98, legH * 0.26, 1.06, c.shoes, 0.14); shoe.position.set(0, -legH * 0.87, 0.04);
      g.add(pant, shoe); this.body.add(g); return g;
    });
    // torso
    const torso = block(2.0, torsoH, 1.0, c.shirt, 0.16);
    torso.position.y = legH + torsoH / 2;
    this.body.add(torso);
    const belt = block(2.02, 0.22, 1.02, shade(c.pants, 0.8), 0.06); belt.position.y = legH + 0.11; this.body.add(belt);
    if (c.apron) {
      const ap = block(1.5, 1.75, 0.08, c.apron, 0.04); ap.position.set(0, legH + 0.92, 0.53); this.body.add(ap);
      const strap = block(1.2, 0.14, 0.06, shade(c.apron, 0.8), 0.03); strap.position.set(0, legH + 1.84, 0.53); this.body.add(strap);
      const badge = block(0.38, 0.26, 0.06, [255, 198, 0], 0.04); badge.position.set(0.38, legH + 1.38, 0.59); this.body.add(badge);
      const b = decal(0.34, 0.24, canvasTex(128, 96, (g) => {
        g.fillStyle = INK; g.font = "900 72px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("B", 64, 52);
      }), 0); b.position.set(0.38, legH + 1.38, 0.625); this.body.add(b);
    }
    const td = torsoDecal(id);
    if (td) { const p = decal(1.7, 1.7, td, 0); p.position.set(0, legH + torsoH / 2, 0.505); this.body.add(p); }
    if (c.hood) {   // hood collar
      const hc = block(1.7, 0.4, 1.1, c.hood, 0.18); hc.position.set(0, legH + torsoH + 0.05, -0.05); this.body.add(hc);
    }
    // arms (pivot at the shoulder)
    this.arms = [-1, 1].map((sx) => {
      const g = new THREE.Group(); g.position.set(sx * 1.48, legH + torsoH - 0.3, 0);
      const sleeve = block(0.92, 1.25, 0.92, c.shirt, 0.14); sleeve.position.y = -0.42;
      const hand = block(0.9, 0.9, 0.9, c.skin, 0.16); hand.position.y = -1.42;
      g.add(sleeve, hand); this.body.add(g); return g;
    });
    // head (pivot at the neck)
    // Mochi 2026-12-10: "Barry still has a long neck": the head sits 0.16 lower, into the collar
    this.headY = legH + torsoH - 0.16;
    this.head = new THREE.Group(); this.head.position.set(0, this.headY, 0); this.body.add(this.head);
    const neck = block(0.6, 0.3, 0.6, c.skin, 0.08); neck.position.y = 0.08; this.head.add(neck);
    const hm = block(headS, headS * 0.96, headS * 0.94, c.skin, 0.36); hm.position.y = 0.2 + headS * 0.48; this.head.add(hm);
    this.headTopY = 0.2 + headS;
    const fy = 0.2 + headS * 0.48, fz = headS * 0.47 + 0.004;
    if (c.hair && !c.hood) {
      const top = block(headS * 1.06, 0.42, headS * 1.0, c.hair, 0.16); top.position.set(0, 0.2 + headS * 0.95, -0.02); this.head.add(top);
      const back = block(headS * 1.06, headS * 0.62, 0.3, c.hair, 0.12); back.position.set(0, 0.2 + headS * 0.66, -headS * 0.4); this.head.add(back);
      const fringe = block(headS * 0.5, 0.28, 0.2, c.hair, 0.08); fringe.position.set(-headS * 0.24, 0.2 + headS * 0.82, headS * 0.46);
      fringe.rotation.z = 0.25; this.head.add(fringe);
      for (const sx of [-1, 1]) {
        const side = block(0.2, headS * 0.48, headS * 0.7, c.hair, 0.08); side.position.set(sx * headS * 0.52, 0.2 + headS * 0.7, -0.15); this.head.add(side);
      }
    }
    if (c.long_hair) {
      const back = block(headS * 1.14, headS * 1.5, 0.42, c.hair, 0.18); back.position.set(0, 0.2 + headS * 0.3, -headS * 0.42); this.head.add(back);
      for (const sx of [-1, 1]) {
        const lock = block(0.3, headS * 1.2, 0.5, c.hair, 0.12); lock.position.set(sx * headS * 0.56, 0.2 + headS * 0.38, 0.05); this.head.add(lock);
      }
      for (const sx of [-1, 1]) {
        const bow = block(0.42, 0.34, 0.2, [255, 226, 110], 0.1); bow.position.set(headS * 0.36 + sx * 0.24, 0.2 + headS * 1.04, 0.1);
        bow.rotation.z = sx * 0.35; this.head.add(bow);
      }
    }
    if (c.hood) {
      const top = block(headS * 1.2, 0.3, headS * 1.12, c.hood, 0.14); top.position.set(0, 0.2 + headS * 1.04, -0.06); this.head.add(top);
      const back = block(headS * 1.2, headS * 1.05, 0.26, c.hood, 0.12); back.position.set(0, 0.2 + headS * 0.5, -headS * 0.56); this.head.add(back);
      for (const sx of [-1, 1]) {
        const side = block(0.24, headS * 1.05, headS * 1.05, c.hood, 0.1); side.position.set(sx * headS * 0.6, 0.2 + headS * 0.5, -0.06); this.head.add(side);
      }
      this.headTopY = 0.2 + headS * 1.2;
    }
    if (c.bald) {
      const shine = block(0.5, 0.06, 0.34, shade(c.skin, 1.18), 0.03); shine.position.set(-0.3, 0.2 + headS * 0.965, 0.1); this.head.add(shine);
    }
    if (c.hair && !c.hood && !c.long_hair) this.headTopY = 0.2 + headS * 1.17;
    if (c.long_hair) this.headTopY = 0.2 + headS * 1.25;
    // face canvas
    this.faceCanvas = document.createElement("canvas"); this.faceCanvas.width = this.faceCanvas.height = 256;
    this.faceTex = new THREE.CanvasTexture(this.faceCanvas); this.faceTex.colorSpace = THREE.SRGBColorSpace; this.faceTex.anisotropy = 8;
    const face = decal(headS * 0.92, headS * 0.92, this.faceTex, 0); face.position.set(0, fy, fz); this.head.add(face);
    this.faceKey = "";
    this.root.traverse((o) => { if (o.isMesh && !o.material.transparent) o.castShadow = true; });
  }
  setFace(f) {
    const k = [f.expr, f.mouth, f.blink ? 1 : 0, Math.round((f.look || 0) * 4)].join("|");
    if (k === this.faceKey) return;
    this.faceKey = k;
    drawFace(this.faceCanvas.getContext("2d"), this.faceC || this.c, f);
    this.faceTex.needsUpdate = true;
  }
  pose(p) {
    const D = Math.PI / 180;
    if (this.elbows && this.upper && p.clip && applyClip(this, p)) return;
    if (this.elbows && this.upper) {
      for (const g of [this.body, this.upper, this.head, ...this.legs, ...this.knees, ...this.arms, ...this.elbows]) g.quaternion.identity();
      this.body.position.set(0, 0, 0);
      return this.pose2(p);
    }
    // arms: positive = raised; swing out to the side and a bit forward so it reads from the front
    const al = (p.arm_l || 0) * D, ar = (p.arm_r || 0) * D;
    if (p.wave) this.arms[0].rotation.set(-0.15, 0, -al);   // straight up beside the head (a wave), not toward camera
    else this.arms[0].rotation.set(-al * 0.75, 0, -al * 0.3);
    this.arms[1].rotation.set(-ar * 0.75, 0, ar * 0.3);
    const lg = (p.leg || 0) * D;
    this.legs[0].rotation.x = lg; this.legs[1].rotation.x = -lg;
    this.head.rotation.set((p.nod || 0) * D, (p.look || 0) * 0.22, -(p.head_tilt || 0) * D);
    this.head.position.y = (this.headY ?? 4.0) - (p.head_dy || 0) / 150;
    this.body.rotation.z = -(p.rot || 0) * D;
    this.body.scale.set(Math.max(0.06, p.squash ?? 1), 1, 1);
    this.root.rotation.y = (p.turn || 0) * D;
    this.setFace(p);
  }
}

// Jointed pose for the v2 cast (elbows, knees, waist). Every field is optional; degrees.
//   arm_l / arm_r      raise forward (0 hangs, 90 straight ahead, 170 overhead)
//   out_l / out_r      raise out to the side;  elbow_l / elbow_r  forearm bend forward
//   leg_l / leg_r      thigh swing (or leg = opposite swing);  knee_l / knee_r  bend
//   lean, twist, sway  waist pitch / yaw / roll;  nod, head_yaw, head_tilt  head
Toy.prototype.pose2 = function (p) {
  const D = Math.PI / 180;
  const al = (p.arm_l || 0) * D, ar = (p.arm_r || 0) * D;
  const ol = (p.out_l ?? Math.min(12, (p.arm_l || 0) * 0.18)) * D, or = (p.out_r ?? Math.min(12, (p.arm_r || 0) * 0.18)) * D;
  if (p.wave) this.arms[0].rotation.set(-0.15, 0, -al);
  else this.arms[0].rotation.set(-al, 0, -ol);
  this.arms[1].rotation.set(-ar, 0, or);
  this.elbows[0].rotation.x = -(p.elbow_l ?? 10) * D;
  this.elbows[1].rotation.x = -(p.elbow_r ?? 10) * D;
  const lg = (p.leg || 0);
  this.legs[0].rotation.x = -(p.leg_l ?? -lg) * D; this.legs[1].rotation.x = -(p.leg_r ?? lg) * D;
  this.knees[0].rotation.x = (p.knee_l || 0) * D; this.knees[1].rotation.x = (p.knee_r || 0) * D;
  this.upper.rotation.set((p.lean || 0) * D, (p.twist || 0) * D, -(p.sway || 0) * D);
  this.head.rotation.set((p.nod || 0) * D, (p.head_yaw ?? (p.look || 0) * 12) * D, -(p.head_tilt || 0) * D);
  this.head.position.y = (this.headY ?? 4.0) - (p.head_dy || 0) / 150;
  this.body.rotation.z = -(p.rot || 0) * D;
  this.body.scale.set(Math.max(0.06, p.squash ?? 1), 1, 1);
  // crouch: bent knees lower the whole body so the feet stay on the floor
  const kb = Math.max(p.knee_l || 0, p.knee_r || 0) * D;
  this.body.position.y = -(1 - Math.cos(kb)) * 1.0 + (p.bob || 0);
  this.root.rotation.y = (p.turn || 0) * D;
  this.setFace(p);
};

// ---------------- sets ----------------
function skyTex(top, bottom) {
  return canvasTex(8, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, css(top)); gr.addColorStop(1, css(bottom));
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
  });
}
function studTex(base) {
  const t = canvasTex(128, 128, (g) => {
    g.fillStyle = css(base); g.fillRect(0, 0, 128, 128);
    for (const [x, y] of [[32, 32], [96, 32], [32, 96], [96, 96]]) {
      g.fillStyle = css(shade(base, 0.84)); g.beginPath(); g.arc(x + 3, y + 4, 19, 0, 7); g.fill();
      g.fillStyle = css(shade(base, 1.1)); g.beginPath(); g.arc(x, y, 18, 0, 7); g.fill();
      g.strokeStyle = css(shade(base, 0.9)); g.lineWidth = 3; g.stroke();
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
function plankTex(base, vertical = false) {
  const t = canvasTex(512, 512, (g) => {
    g.fillStyle = css(base); g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 8; i++) {
      g.fillStyle = css(shade(base, 0.9 + ((i * 37) % 5) * 0.04));
      if (vertical) g.fillRect(i * 64 + 3, 0, 58, 512); else g.fillRect(0, i * 64 + 3, 512, 58);
      g.fillStyle = css(shade(base, 0.7));
      if (vertical) g.fillRect(i * 64, 0, 3, 512); else g.fillRect(0, i * 64, 512, 3);
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
function signTex(text, bg, fg, w = 1024, h = 220) {
  return canvasTex(w, h, (g) => {
    g.fillStyle = css(bg); g.beginPath(); g.roundRect(0, 0, w, h, 40); g.fill();
    g.strokeStyle = "rgba(255,255,255,0.35)"; g.lineWidth = 10; g.beginPath(); g.roundRect(18, 18, w - 36, h - 36, 28); g.stroke();
    g.font = `900 ${Math.round(h * 0.52)}px Montserrat, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
    g.lineWidth = 14; g.strokeStyle = INK; g.strokeText(text, w / 2, h / 2 + 6);
    g.fillStyle = css(fg); g.fillText(text, w / 2, h / 2 + 6);
  });
}
function ground(tex, rep, color = [255, 255, 255]) {
  tex.repeat.set(rep, rep);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), new THREE.MeshStandardMaterial({ map: tex, color: rgb(color), roughness: 0.7 }));
  m.rotation.x = -Math.PI / 2; m.receiveShadow = true;
  return m;
}
function tree(x, z, s = 1) {
  const g = new THREE.Group();
  const trunk = block(0.9 * s, 3.2 * s, 0.9 * s, [138, 92, 56], 0.1); trunk.position.y = 1.6 * s; g.add(trunk);
  const l1 = block(3.6 * s, 2.0 * s, 3.6 * s, [72, 168, 64], 0.4); l1.position.y = 3.8 * s; g.add(l1);
  const l2 = block(2.4 * s, 1.6 * s, 2.4 * s, [92, 188, 76], 0.4); l2.position.y = 5.3 * s; g.add(l2);
  g.position.set(x, 0, z); return g;
}
function cloud(x, y, z, s = 1) {
  const g = new THREE.Group();
  const m = plastic([255, 255, 255], { rough: 0.9, emissive: [235, 242, 255], ei: 0.35 });
  for (const [dx, dy, w, h] of [[0, 0, 4, 1.4], [1.0, 0.7, 2.4, 1.4], [-1.2, 0.4, 2, 1.2]]) {
    const b = new THREE.Mesh(rbox(w * s, h * s, 1.6 * s, 0.5 * s), m); b.position.set(dx * s, dy * s, 0); g.add(b);
  }
  g.position.set(x, y, z); return g;
}

const sets = {};
function buildSet(name) {
  const g = new THREE.Group();
  let bg = skyTex([110, 180, 255], [205, 232, 255]);
  let fog = null;
  if (name === "shop") {
    bg = null;
    if (BLENDER.shop) { g.add(BLENDER.shop.clone(true)); } else {
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(60, 30), new THREE.MeshStandardMaterial({ map: (() => { const t = plankTex([196, 148, 100]); t.repeat.set(6, 3); return t; })(), roughness: 0.8 }));
    wall.position.set(0, 15, -7); wall.receiveShadow = true; g.add(wall);
    g.add(Object.assign(ground((() => plankTex([150, 104, 64], true))(), 10), {}));
    // shelves with goods
    const goods = [[232, 64, 64], [60, 160, 232], [250, 200, 40], [120, 204, 80], [180, 100, 230]];
    for (let s = 0; s < 4; s++) {
      const x = -9 + s * 6;
      for (const y of [6.2, 9.4, 12.6]) {
        const shelf = block(5.2, 0.3, 1.6, [120, 82, 50], 0.05); shelf.position.set(x, y, -6.2); g.add(shelf);
        for (let k = 0; k < 4; k++) {
          const col = goods[(s * 3 + k + Math.round(y)) % goods.length];
          if ((k + s + Math.round(y)) % 2) {
            const b = block(0.9, 1.1, 0.9, col, 0.12); b.position.set(x - 1.8 + k * 1.2, y + 0.7, -6.1); g.add(b);
          } else {
            const p = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.42, 1.0, 20),
              new THREE.MeshStandardMaterial({ color: rgb(col), roughness: 0.15, emissive: rgb(col), emissiveIntensity: 0.25 }));
            p.position.set(x - 1.8 + k * 1.2, y + 0.65, -6.1); p.castShadow = true; g.add(p);
            const cap = block(0.4, 0.2, 0.4, [240, 240, 240], 0.05); cap.position.set(x - 1.8 + k * 1.2, y + 1.25, -6.1); g.add(cap);
          }
        }
      }
    }
    const counter = block(18, 2.6, 2.2, [150, 100, 60], 0.12); counter.position.set(0, 1.3, -3.4); g.add(counter);
    const ctop = block(18.4, 0.3, 2.5, [184, 130, 84], 0.08); ctop.position.set(0, 2.72, -3.4); g.add(ctop);
    }
    const sign = decal(7.0, 1.45, signTex("BARRY'S SHOP", [40, 118, 222], [255, 255, 255]), 0); sign.position.set(-1.2, 1.35, -2.29); sign.name = "shop_sign"; g.add(sign);
    const reg = block(1.6, 1.1, 1.1, [70, 70, 84], 0.12); reg.position.set(5.5, 3.4, -3.4); g.add(reg);
    // wrapped gifts on the counter (shown only when a frame asks for them, e.g. the giveaway end card)
    const gifts = new THREE.Group(); gifts.name = "shop_gifts"; gifts.visible = false;
    for (const [x, sz, col, rib] of [[-3.95, 1.0, [232, 52, 60], [255, 214, 40]], [-2.6, 1.15, [46, 125, 220], [255, 255, 255]],
                                    [0.05, 1.15, [80, 190, 110], [232, 52, 60]], [1.05, 0.75, [255, 190, 40], [46, 125, 220]]]) {
      const b = block(sz, sz, sz, col, 0.08); b.position.set(x, 2.87 + sz / 2, -3.1); gifts.add(b);
      const r1 = block(sz + 0.04, sz + 0.04, sz * 0.2, rib, 0.02); r1.position.copy(b.position); gifts.add(r1);
      const r2 = block(sz * 0.2, sz + 0.04, sz + 0.04, rib, 0.02); r2.position.copy(b.position); gifts.add(r2);
      const bow = block(sz * 0.45, sz * 0.22, sz * 0.25, rib, 0.06); bow.position.set(x, 2.87 + sz + sz * 0.1, -3.1); gifts.add(bow);
    }
    g.add(gifts);
    const regs = block(1.3, 0.5, 0.1, [120, 230, 140], 0.04, { emissive: [80, 200, 110], ei: 0.6 }); regs.position.set(5.5, 3.6, -2.82); g.add(regs);
    const lamp = new THREE.PointLight(0xffd9a0, 60, 30, 1.6); lamp.position.set(0, 13, 2); g.add(lamp);
    fog = new THREE.Fog(0x5a4030, 30, 80);
    g.userData.bgColor = 0x6b4b33;
  } else if (name === "obby") {
    bg = skyTex([96, 170, 255], [200, 230, 255]);
    const lava = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({ color: 0xff5a14, emissive: 0xff4a00, emissiveIntensity: 0.9, roughness: 0.4 }));
    lava.rotation.x = -Math.PI / 2; lava.position.y = -3; g.add(lava);
    const plat = block(16, 1.2, 6, [236, 72, 72], 0.15); plat.position.set(0, -0.6, 0); g.add(plat);
    const steps = [[-7, 3, -12, [70, 160, 240]], [0, 6, -18, [250, 200, 40]], [7, 9, -24, [120, 204, 80]], [12, 12, -30, [180, 100, 230]], [-12, 5, -20, [250, 140, 40]]];
    for (const [x, y, z, col] of steps) { const b = block(4, 0.9, 4, col, 0.15); b.position.set(x, y, z); g.add(b); }
    const kill = block(3, 0.5, 3, [255, 40, 40], 0.1, { emissive: [255, 30, 30], ei: 0.6 }); kill.position.set(-3, 1.5, -8); g.add(kill);
    for (const cl of [cloud(-10, 20, -40, 2), cloud(12, 24, -50, 2.5), cloud(2, 28, -60, 2)]) { cl.name = "opt_prop"; g.add(cl); }
    fog = new THREE.Fog(0xcfe6ff, 40, 120);
  } else if (name === "spawn") {
    bg = skyTex([110, 182, 255], [210, 236, 255]);
    g.add(ground(studTex([92, 170, 72]), 60));
    const pad = block(6, 0.5, 6, [150, 150, 162], 0.1); pad.position.set(0, 0.25, -1); g.add(pad);
    const padTop = decal(5.6, 5.6, canvasTex(256, 256, (c) => {
      for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { c.fillStyle = (i + j) % 2 ? "#4b4b55" : "#e8e8ee"; c.fillRect(i * 32, j * 32, 32, 32); }
    }), 0); padTop.rotation.x = -Math.PI / 2; padTop.position.set(0, 0.51, -1); g.add(padTop);
    g.add(tree(-9, -8, 1.2), tree(10, -12, 1.5), tree(-15, -20, 1.6), tree(4, -26, 1.4));
    const tower = block(4, 10, 4, [200, 200, 210], 0.2); tower.position.set(15, 5, -24); tower.name = "opt_prop"; g.add(tower);
    for (const cl of [cloud(-12, 22, -50, 2.2), cloud(10, 26, -60, 2.6)]) { cl.name = "opt_prop"; g.add(cl); }
    fog = new THREE.Fog(0xd2ecff, 40, 110);
  } else if (name === "trade") {
    bg = skyTex([255, 180, 130], [255, 228, 196]);
    g.add(ground(studTex([196, 196, 204]), 60));
    for (const [x, col] of [[-8.5, [232, 70, 70]], [8.5, [70, 140, 232]]]) {
      const stall = block(6, 3, 3, [190, 140, 90], 0.12); stall.position.set(x, 1.5, -6); g.add(stall);
      for (const sx of [-1, 1]) { const post = block(0.4, 6, 0.4, [150, 104, 64], 0.05); post.position.set(x + sx * 2.8, 3, -4.7); g.add(post); }
      for (let i = 0; i < 6; i++) {
        const st = block(1.04, 0.3, 3.4, i % 2 ? col : [245, 245, 245], 0.05); st.position.set(x - 2.6 + i * 1.04, 6.1, -5.6);
        st.rotation.x = 0.25; g.add(st);
      }
      for (let k = 0; k < 3; k++) { const it = block(0.9, 0.9, 0.9, [[250, 200, 40], [120, 204, 80], [180, 100, 230]][k], 0.15); it.position.set(x - 1.5 + k * 1.5, 3.45, -6); g.add(it); }
    }
    for (const x of [-8.5, 8.5]) {
      const st = decal(4.6, 1.0, signTex("TRADE", [255, 198, 0], [28, 26, 30], 600, 130), 0); st.position.set(x, 1.6, -4.49); g.add(st);
    }
    g.add(tree(-16, -18, 1.4), tree(16, -20, 1.5));
    // 12-24: the middle of the plaza behind the traders was empty sky. A row of booths, bunting and crates fills it.
    [[-3.6, [255, 196, 60], "PETS"], [3.6, [120, 200, 255], "ITEMS"]].forEach(([x, col, label]) => {
      const back = block(6.4, 5.2, 2.4, col, 0.12); back.position.set(x, 2.6, -11); g.add(back);
      const roof = block(7.2, 0.6, 3.2, [250, 250, 250], 0.08); roof.position.set(x, 5.5, -10.6); g.add(roof);
      const sg = decal(4.4, 1.0, signTex(label, [255, 255, 255], [30, 30, 36], 600, 130), 0); sg.position.set(x, 6.5, -10.0); g.add(sg);   // on the roof, above the name tags (12-29 skit reviews: tags over "PETS")
      for (let k = 0; k < 3; k++) { const it = block(0.9, 0.9, 0.9, [[232, 70, 70], [120, 204, 80], [180, 100, 230]][(k + (x > 0 ? 1 : 0)) % 3], 0.15); it.position.set(x - 1.8 + k * 1.8, 1.0, -9.6); g.add(it); }
    });
    for (let i = 0; i < 18; i++) {                         // bunting
      const fl = block(0.7, 0.9, 0.08, [[232, 70, 70], [255, 198, 0], [70, 140, 232], [120, 204, 80]][i % 4], 0.02);
      const x = -10 + i * 1.18; fl.position.set(x, 8.6 - Math.sin((i / 17) * Math.PI) * 0.9, -8.5); fl.rotation.z = Math.PI / 4; g.add(fl);
    }
    for (const [x, z] of [[-11.5, -3.5], [11.8, -2.8], [-12.6, -1.8]]) { const cr = block(1.4, 1.4, 1.4, [176, 120, 70], 0.06); cr.position.set(x, 0.7, z); cr.rotation.y = x * 0.3; g.add(cr); }
    fog = new THREE.Fog(0xffe2c4, 40, 110);
  } else {
    bg = skyTex([40, 44, 70], [90, 100, 150]);
    g.add(ground(studTex([110, 110, 130]), 60));
    fog = new THREE.Fog(0x5a6490, 30, 90);
  }
  g.userData.bg = bg; g.userData.fog = fog;
  return g;
}

// lights
const hemi = new THREE.HemisphereLight(0xdfeeff, 0x6b5a48, 1.25); scene.add(hemi);
// Roblox daylight (watch log session 6, measured on the big channels): a pure white sun 45 degrees to the side and a
// little above the faces (a key from the camera's direction left faces flat), blue sky spill, pale grey shadows
const key = new THREE.DirectionalLight(0xffffff, 2.6);
key.position.set(13, 16, 13); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
Object.assign(key.shadow.camera, { left: -14, right: 14, top: 14, bottom: -6, near: 1, far: 60 });
key.shadow.bias = -0.0006; key.shadow.normalBias = 0.03; key.shadow.radius = 4;
scene.add(key); scene.add(key.target);
const rim = new THREE.DirectionalLight(0xbfd8ff, 1.3); rim.position.set(-10, 10, -12); scene.add(rim);
const fill = new THREE.DirectionalLight(0xffffff, 0.5); fill.position.set(-6, 4, 12); scene.add(fill);
// Real night in the 3D scene (dry run 12-24: "the caption reads NIGHT but the scene is lit like daytime"; a colour
// grade on top of a sunny frame still read as day). Outdoors: navy sky with stars, a dim blue moon key, warm fill.
const DAY_LIGHT = { hemi: [hemi.intensity, hemi.color.getHex(), hemi.groundColor.getHex()], key: [key.intensity, key.color.getHex()], rim: rim.intensity, fill: fill.intensity };
const DAY_KEY_POS = key.position.clone();
const SKIES = {};
// Sky moods. night (12-24 dry run: a NIGHT caption over a sunny frame), plus golden hour and aurora from Mochi's
// 12-27 reference (TikTok @idlemerchantrng, 818K views: purple-to-orange sunset skies, warm low sun, aurora at night).
function skyCanvas(mode) {
  if (SKIES[mode]) return SKIES[mode];
  SKIES[mode] = canvasTex(512, 1024, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    if (mode === "golden") { gr.addColorStop(0, "#3b2d6e"); gr.addColorStop(0.35, "#a0569a"); gr.addColorStop(0.62, "#f08a6a"); gr.addColorStop(0.8, "#ffd08a"); gr.addColorStop(1, "#ffe8b8"); }
    else { gr.addColorStop(0, "#0b1030"); gr.addColorStop(1, "#2c3a74"); }
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    if (mode === "golden") {
      const sun = g.createRadialGradient(w * 0.7, h * 0.74, 8, w * 0.7, h * 0.74, w * 0.45);
      sun.addColorStop(0, "rgba(255,250,220,1)"); sun.addColorStop(0.12, "rgba(255,230,160,0.9)"); sun.addColorStop(1, "rgba(255,180,120,0)");
      g.fillStyle = sun; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 14; i++) {                    // long soft clouds lit from below
        const y = h * (0.12 + (i % 7) * 0.075), x = ((i * 173) % w) - 60, cw = 180 + (i % 4) * 70;
        const cg = g.createLinearGradient(0, y - 18, 0, y + 18); cg.addColorStop(0, "rgba(120,80,150,0.55)"); cg.addColorStop(1, "rgba(255,170,140,0.7)");
        g.fillStyle = cg; g.beginPath(); g.ellipse(x + cw / 2, y, cw / 2, 16 + (i % 3) * 5, 0, 0, 7); g.fill();
      }
    } else {
      for (let i = 0; i < 160; i++) { g.fillStyle = "rgba(255,255,255," + (0.4 + (i % 5) * 0.12) + ")"; g.fillRect((i * 97) % w, (i * 53) % (h * 0.7), 2, 2); }
      if (mode === "aurora") {
        for (let b = 0; b < 3; b++) for (let x = 0; x < w; x += 2) {
          const y0 = h * (0.18 + b * 0.08) + Math.sin(x / 60 + b * 2) * 40 + Math.sin(x / 23 + b) * 12;
          const ag = g.createLinearGradient(0, y0 - 120, 0, y0 + 10);
          ag.addColorStop(0, "rgba(80,255,170,0)"); ag.addColorStop(0.7, `rgba(90,255,170,${0.18 + 0.1 * Math.sin(x / 40 + b)})`); ag.addColorStop(1, "rgba(140,255,210,0.5)");
          g.fillStyle = ag; g.fillRect(x, y0 - 120, 2, 130);
        }
      } else { g.fillStyle = "#f4f0d8"; g.beginPath(); g.arc(w * 0.75, h * 0.16, 30, 0, 7); g.fill(); }
    }
  });
  return SKIES[mode];
}
function applySky(mode, set, outdoors) {
  if (set && set.userData.dayFog === undefined) set.userData.dayFog = scene.fog ? scene.fog.color.getHex() : null;
  const dark = mode === "night" || mode === "aurora";
  if (set && mode === "day") {
    scene.background = set.userData.bg || new THREE.Color(set.userData.bgColor || 0x000000);
    if (scene.fog && set.userData.dayFog !== null) scene.fog.color.setHex(set.userData.dayFog);
  }
  if (set) set.traverse((o) => { if (o.name === "win_sky") o.material.color.setHex(dark ? 0x1c2650 : mode === "golden" ? 0xffb894 : 0xffffff); });   // windows follow the sky
  key.position.copy(DAY_KEY_POS);
  if (mode === "day") {
    hemi.intensity = DAY_LIGHT.hemi[0]; hemi.color.setHex(DAY_LIGHT.hemi[1]); hemi.groundColor.setHex(DAY_LIGHT.hemi[2]);
    key.intensity = DAY_LIGHT.key[0]; key.color.setHex(DAY_LIGHT.key[1]); rim.intensity = DAY_LIGHT.rim; rim.color.setHex(0xbfd8ff); fill.intensity = DAY_LIGHT.fill;
    return;
  }
  if (mode === "golden") {   // a low warm sun from the side, a hot orange rim behind, lilac sky fill
    hemi.intensity = 0.95; hemi.color.setHex(0xc9a0d8); hemi.groundColor.setHex(0x5a3a3a);
    key.intensity = 2.5; key.color.setHex(0xffb47a); key.position.set(15, 7, 7);
    rim.intensity = 2.6; rim.color.setHex(0xff9a5a); fill.intensity = 0.45;
  } else {
    hemi.intensity = 0.6; hemi.color.setHex(mode === "aurora" ? 0x6a92c8 : 0x6a82cc); hemi.groundColor.setHex(0x1a1c30);
    key.intensity = 1.15; key.color.setHex(0xaec2ff); rim.intensity = 1.6; rim.color.setHex(mode === "aurora" ? 0xa8f0d8 : 0xbfd8ff); fill.intensity = 0.5;   // 0.8 key read muddy (dry run 51657194613)
  }
  if (!outdoors || !set) return;
  scene.background = skyCanvas(mode);
  if (scene.fog) scene.fog.color.setHex(mode === "golden" ? 0xd88a86 : 0x26305e);
}


// ---------------- Roblox Studio assets (assets/studio, exported as OBJ in studs) ----------------
const STUDIO = { sets: {}, chars: {} };
function studioMat(m) {
  // Studio writes linear colours; MTLLoader assumes sRGB, so undo its conversion. Keep the diffuse map, drop alpha/bump maps.
  const col = m.color ? m.color.clone().convertLinearToSRGB() : new THREE.Color(1, 1, 1);
  return new THREE.MeshStandardMaterial({ color: col, map: m.map || null, roughness: 0.62, metalness: 0.0,
    alphaTest: m.map ? 0.5 : 0, side: THREE.FrontSide });
}
const _avgCache = new Map();
function avgColor(m) {
  // flat sRGB colour [r,g,b] 0-255: the material colour times the average of its texture (if any)
  const base = m.color ? m.color.clone() : new THREE.Color(1, 1, 1);   // already converted back to sRGB values
  let f = [1, 1, 1];
  const img = m.map && m.map.image;
  if (img && img.width) {
    if (!_avgCache.has(img)) {
      const c = document.createElement("canvas"); c.width = c.height = 16;
      const g = c.getContext("2d"); g.drawImage(img, 0, 0, 16, 16);
      const d = g.getImageData(0, 0, 16, 16).data; let r = 0, gg = 0, b = 0, a = 0;
      for (let i = 0; i < d.length; i += 4) { const w = d[i + 3] / 255; r += d[i] * w; gg += d[i + 1] * w; b += d[i + 2] * w; a += w; }
      _avgCache.set(img, a ? [r / a / 255, gg / a / 255, b / a / 255] : [1, 1, 1]);
    }
    f = _avgCache.get(img);
  }
  return [base.r * f[0], base.g * f[1], base.b * f[2]].map((v) => Math.round(Math.min(1, v) * 255));
}
async function waitMaps(obj) {
  const imgs = [];
  obj.traverse((o) => { if (o.isMesh) for (const m of [].concat(o.material)) if (m.map && m.map.image === undefined) imgs.push(m.map); });
  const t0 = Date.now();
  while (imgs.some((t) => !t.image || !t.image.width) && Date.now() - t0 < 15000) await new Promise((r) => setTimeout(r, 50));
}
async function loadStudioObj(dir) {
  const base = `studio/${dir}/`;
  const mtl = await new MTLLoader().setPath(base).loadAsync(`${dir}.mtl`);
  mtl.preload();
  const obj = await new OBJLoader().setMaterials(mtl).setPath(base).loadAsync(`${dir}.obj`);
  obj.traverse((o) => {
    if (!o.isMesh) return;
    o.material = Array.isArray(o.material) ? o.material.map(studioMat) : studioMat(o.material);
    o.castShadow = true; o.receiveShadow = true;
  });
  return obj;
}
// scene name -> studio set, offset into our world (characters stand at y=0 around x=0, camera at +z looking -z)
const STUDIO_SETS = {
  shop: { dir: "barry_shop", scale: 0.75, off: [0, -0.75, -1.0], cullZ: 4, hide: /^(Ceiling|Lampcord|Lampbulb)/ },
  spawn: { dir: "town_street", off: [-148.3, -1.6, -11.5], cullZ: 1.2 },
  obby: { dir: "lava_obby", rotY: Math.PI / 2, off: [0, -4, 272], cullZ: 7 },   // turned so the jumps run away from the camera
};
const STUDIO_CHARS = { barry: "Barry", kevin: "Kevin", mia: "Mia", slayer: "Slayer" };
async function loadStudio() {
  for (const [name, d] of Object.entries(STUDIO_SETS)) {
    try { STUDIO.sets[name] = await loadStudioObj(d.dir); } catch (e) { console.error("studio set", name, e.message); }
  }
  for (const id of Object.keys(STUDIO_CHARS)) {
    try {
      const obj = await loadStudioObj(id);            // accessories we built from our own parts
      const rig = await (await fetch(`studio/${id}/rig.json`)).json();   // R15 part boxes (sizes only)
      for (const [name, b] of Object.entries(rig)) {
        const m = new THREE.Mesh(new THREE.BoxGeometry(b[3] - b[0], b[4] - b[1], b[5] - b[2])
          .translate((b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2), plastic([255, 255, 255]));
        m.name = name; obj.add(m);
      }
      STUDIO.chars[id] = obj;
    } catch (e) { console.error("studio char", id, e.message); }
  }
}
function buildStudioSet(name) {
  const src = STUDIO.sets[name], d = STUDIO_SETS[name];
  const base = buildSet(name);              // keep the sky, fog and lamp of the procedural set
  const g = new THREE.Group(); g.userData = base.userData;
  base.traverse((o) => { if (o.isLight) g.add(o.clone()); });
  const s = src.clone(true);
  s.scale.setScalar(d.scale || 1);
  s.rotation.y = d.rotY || 0;
  s.position.set(...d.off);
  g.add(s);
  g.updateMatrixWorld(true);
  const box = new THREE.Box3(), c = new THREE.Vector3();
  s.traverse((o) => {                       // anything between the cast and the camera goes
    if (!o.isMesh) return;
    if (d.hide && d.hide.test(o.name)) { o.visible = false; return; }
    if (/^(Lava|Killbrick|Lamphead|Registerscreen|Spawnpad)/.test(o.name)) {
      for (const m of [].concat(o.material)) { m.emissive = m.color.clone(); m.emissiveIntensity = 0.8; }
    }
    box.setFromObject(o); box.getCenter(c);
    if (c.z > d.cullZ && box.max.y > 0.3) o.visible = false;
  });
  return g;
}
// R15 joints relative to the feet (studs): hips, shoulders, neck
function studioToy(id) {
  const t = new Toy(id);
  const src = STUDIO.chars[id];
  if (!src) return t;
  // strip the procedural body, keep the groups (pivots) and the face canvas
  const faceMesh = t.head.children.find((o) => o.material && o.material.map === t.faceTex);
  for (const grp of [t.body, ...t.legs, ...t.arms, t.head]) {
    for (const o of [...grp.children]) if (o.isMesh) grp.remove(o);
  }
  const all = new THREE.Box3().setFromObject(src);
  const cx = (all.min.x + all.max.x) / 2, cz = (all.min.z + all.max.z) / 2, y0 = all.min.y;
  const prep = new THREE.Matrix4().makeTranslation(-cx, -y0, -cz);   // Studio rigs already face +z
  const parts = [];
  src.traverse((o) => { if (o.isMesh) parts.push(o); });
  const cap = STUDIO_CHARS[id];
  // Licence-safe rebuild: Roblox's own R15 body meshes and material textures stay in Roblox. Each body part becomes
  // our own rounded block at the same size and place, and every part gets a flat colour sampled from its texture.
  const body = new RegExp(`^${cap}\\d+$`);
  const meshes = parts.map((o) => {
    let geo = o.geometry.clone().applyMatrix4(prep); geo.computeBoundingBox();
    const src = [].concat(o.material)[0];
    let mat = plastic(avgColor(src));
    if (body.test(o.name)) {
      const n = +o.name.slice(cap.length), pal = t.c;    // R15 part numbers -> our palette
      const role = n === 1 ? pal.skin : [3, 7].includes(n) ? pal.shirt : [5, 9].includes(n) ? pal.shoes
        : [2, 4, 6, 8].includes(n) ? pal.pants : [14, 15].includes(n) ? pal.skin : (pal.arms || pal.shirt);
      mat = plastic(role);
    } else if (/^Apron/.test(o.name) && t.c.apron) {
      mat = plastic(/pocket/i.test(o.name) ? shade(t.c.apron, 0.85) : t.c.apron);
      const b = geo.boundingBox, sz = new THREE.Vector3(), c = new THREE.Vector3(); b.getSize(sz); b.getCenter(c);
      const r = Math.min(0.12, Math.min(sz.x, sz.y, sz.z) * 0.18);
      geo = new RoundedBoxGeometry(sz.x, sz.y, sz.z, 3, r).translate(c.x, c.y, c.z); geo.computeBoundingBox();
    }
    const m = new THREE.Mesh(geo, mat);
    m.name = o.name; m.castShadow = true;
    return m;
  });
  const head = meshes.find((m) => m.name === `${cap}1`);
  const neckY = head ? head.geometry.boundingBox.min.y : 4.27;
  const torso = meshes.find((m) => m.name === `${cap}7`);
  const shoulderY = torso ? torso.geometry.boundingBox.max.y - 0.35 : 3.9;
  const hipY = (meshes.find((m) => m.name === `${cap}3`)?.geometry.boundingBox.min.y) ?? 2.2;
  const attach = (grp, m, jx, jy) => { m.geometry.translate(-jx, -jy, 0); grp.add(m); };
  t.headY = neckY; t.head.position.set(0, neckY, 0);
  let topY = 0;
  for (const m of meshes) {
    if (/^Glass/.test(m.name)) continue;      // Barry's glasses are drawn on his face instead
    const b = m.geometry.boundingBox, c = new THREE.Vector3(); b.getCenter(c);
    const w = b.max.x - b.min.x;
    if (m === head || (c.y > neckY + 0.2 && m !== torso)) {
      if (m === head) {                       // our expression face goes on a plain head
        m.material = plastic(t.c.skin);
      }
      topY = Math.max(topY, b.max.y);
      attach(t.head, m, 0, neckY);
    } else if (c.y < hipY - 0.05 && w < 1.3) {
      const side = c.x < 0 ? 0 : 1; const jx = side ? 0.5 : -0.5;
      t.legs[side].position.set(jx, hipY, 0); attach(t.legs[side], m, jx, hipY);
    } else if (Math.abs(c.x) > 1.05 && w < 1.3 && b.max.y < shoulderY + 0.6) {
      const side = c.x < 0 ? 0 : 1; const jx = side ? 1.5 : -1.5;
      t.arms[side].position.set(jx, shoulderY, 0); attach(t.arms[side], m, jx, shoulderY);
    } else {
      t.body.add(m);
    }
  }
  t.headTopY = topY - neckY;
  if (faceMesh && head) {
    head.geometry.computeBoundingBox();
    const hb = head.geometry.boundingBox;           // already relative to the neck
    const hw = (hb.max.x - hb.min.x) * 1.0;
    faceMesh.scale.setScalar(hw / (t.headS * 0.92));
    faceMesh.position.set(0, (hb.min.y + hb.max.y) / 2 + 0.02, hb.max.z + 0.01);
    t.head.add(faceMesh);
  }
  t.faceC = { ...t.c, moustache: false, shades: false };
  t.studio = true;
  return t;
}

const toys = {};
const studioSets = {};
let curSet = null, curSetName = "";
const cam = { x: 0, dist: null };

function frameWidthAt(dist) { return 2 * dist * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * camera.aspect; }

// ---------- hand props (Mochi 2026-12-07: "holding a phone, looking at a clock... poor movement and objects") ----------
function cylinder(r, h, color, seg = 24, opts) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg), plastic(color, opts)); m.castShadow = true; return m;
}
function faceTex(draw, size = 256) { return canvasTex(size, size, (c) => draw(c, size)); }
const PROP_MAKERS = {
  phone: () => { const g = new THREE.Group(); g.add(block(0.62, 1.15, 0.12, [30, 30, 36], 0.06));
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.52, 0.98), new THREE.MeshBasicMaterial({ map: faceTex((c, n) => {
      const gr = c.createLinearGradient(0, 0, 0, n); gr.addColorStop(0, "#58b8ff"); gr.addColorStop(1, "#b36bff"); c.fillStyle = gr; c.fillRect(0, 0, n, n);
      c.fillStyle = "#fff"; for (let i = 0; i < 4; i++) c.fillRect(30, 40 + i * 52, n - 60, 30); }) }));
    scr.position.z = 0.07; g.add(scr); return g; },
  egg: () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.42, 24, 18), plastic([250, 238, 214])); m.scale.set(1, 1.3, 1); m.castShadow = true;
    const g = new THREE.Group(); g.add(m); for (const [x, y] of [[0.23, 0.15], [-0.19, -0.11], [0.04, 0.34]]) { const sp = new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), plastic([120, 190, 110])); sp.position.set(x, y, 0.37); g.add(sp); } return g; },
  clock: () => { const g = new THREE.Group(); const rim = cylinder(0.7, 0.2, [220, 60, 60]); rim.rotation.x = Math.PI / 2; g.add(rim);
    const face = new THREE.Mesh(new THREE.CircleGeometry(0.6, 32), new THREE.MeshStandardMaterial({ map: faceTex((c, n) => {
      c.fillStyle = "#fff"; c.fillRect(0, 0, n, n); c.strokeStyle = "#222"; c.lineWidth = 14; c.beginPath(); c.moveTo(n / 2, n / 2); c.lineTo(n / 2, n * 0.16); c.moveTo(n / 2, n / 2); c.lineTo(n * 0.76, n * 0.58); c.stroke();
      c.fillStyle = "#222"; for (let k = 0; k < 12; k++) { const a = k / 12 * Math.PI * 2; c.fillRect(n / 2 + Math.sin(a) * n * 0.4 - 5, n / 2 - Math.cos(a) * n * 0.4 - 5, 10, 10); } }) }));
    face.position.z = 0.11; g.add(face); for (const x of [-0.45, 0.45]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 10), plastic([230, 200, 60])); b.position.set(x, 0.72, 0); g.add(b); } return g; },
  sword: () => { const g = new THREE.Group(); const bl = block(0.22, 2.4, 0.08, [205, 215, 230], 0.04, { metalness: 0.6 }); bl.position.y = 1.4; g.add(bl);
    const gd = block(0.9, 0.16, 0.2, [214, 170, 60], 0.05); gd.position.y = 0.15; g.add(gd); const hd = block(0.18, 0.55, 0.18, [90, 52, 30], 0.05); hd.position.y = -0.2; g.add(hd); return g; },
  book: () => { const g = new THREE.Group(); g.add(block(0.85, 1.1, 0.26, [190, 50, 60], 0.05)); const p = block(0.78, 1.02, 0.2, [250, 246, 230], 0.02); p.position.x = 0.05; g.add(p); return g; },
  cup: () => { const g = new THREE.Group(); g.add(cylinder(0.32, 0.7, [255, 255, 255])); const tea = cylinder(0.29, 0.05, [120, 70, 40]); tea.position.y = 0.33; g.add(tea); return g; },
  key: () => { const g = new THREE.Group(); const ring = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.08, 10, 24), plastic([240, 200, 60], { metalness: 0.5 })); ring.position.y = 0.55; g.add(ring);
    const sh = block(0.12, 0.9, 0.1, [240, 200, 60], 0.03); g.add(sh); const t = block(0.3, 0.12, 0.1, [240, 200, 60], 0.03); t.position.set(0.12, -0.35, 0); g.add(t); return g; },
  coin: () => {   // a thick gold coin with a raised rim and a stamped face on both sides (a plain disc read as a
    const g = new THREE.Group();   // flat yellow bar in 69% of skit reviews, 12-29)
    const body = cylinder(0.6, 0.16, [236, 178, 40], 40, { metalness: 0.55, roughness: 0.35 }); body.rotation.x = Math.PI / 2; g.add(body);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.56, 0.06, 10, 40), plastic([255, 214, 90], { metalness: 0.6, roughness: 0.3 })); g.add(rim);
    const tex = faceTex((c, n) => {
      const gr = c.createRadialGradient(n * 0.4, n * 0.35, n * 0.05, n / 2, n / 2, n / 2); gr.addColorStop(0, "#fff0a8"); gr.addColorStop(1, "#e0a21e");
      c.fillStyle = gr; c.fillRect(0, 0, n, n); c.strokeStyle = "#b07810"; c.lineWidth = n * 0.04; c.beginPath(); c.arc(n / 2, n / 2, n * 0.4, 0, Math.PI * 2); c.stroke();
      c.fillStyle = "#a86e0a"; c.font = "bold " + Math.round(n * 0.55) + "px sans-serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText("$", n / 2, n * 0.53); });
    for (const z of [0.085, -0.085]) { const f = new THREE.Mesh(new THREE.CircleGeometry(0.52, 40), new THREE.MeshStandardMaterial({ map: tex, metalness: 0.4, roughness: 0.4 }));
      f.position.z = z; if (z < 0) f.rotation.y = Math.PI; g.add(f); }
    return g; },
  letter: () => {   // an envelope: tan paper with a V flap (a red dot on white read as a flag, 12-24 sample 5)
    const g = new THREE.Group(); g.add(block(1.1, 0.75, 0.04, [236, 214, 170], 0.02));
    for (const s of [-1, 1]) { const e = block(0.66, 0.05, 0.02, [150, 118, 76], 0.01); e.rotation.z = s * 0.6; e.position.set(-s * 0.27, 0.17, 0.035); g.add(e); }
    const seal = cylinder(0.08, 0.04, [190, 40, 40]); seal.rotation.x = Math.PI / 2; seal.position.set(0, -0.02, 0.05); g.add(seal); return g; },
  gift: () => { const g = new THREE.Group(); g.add(block(0.9, 0.8, 0.9, [80, 160, 240], 0.06)); g.add(block(0.2, 0.82, 0.92, [250, 220, 70], 0.03)); g.add(block(0.92, 0.82, 0.2, [250, 220, 70], 0.03)); return g; },
  flashlight: () => { const g = new THREE.Group(); const b = cylinder(0.16, 0.9, [60, 60, 70]); g.add(b); const h = cylinder(0.24, 0.3, [80, 80, 90]); h.position.y = 0.55; g.add(h);
    const l = new THREE.Mesh(new THREE.CircleGeometry(0.2, 20), new THREE.MeshBasicMaterial({ color: 0xfff6c0 })); l.rotation.x = -Math.PI / 2; l.position.y = 0.71; g.add(l); return g; },
  trophy: () => { const g = new THREE.Group(); const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.2, 0.7, 24), plastic([250, 200, 50], { metalness: 0.6 })); cup.position.y = 0.55; g.add(cup);
    g.add(cylinder(0.08, 0.4, [250, 200, 50])); const base = block(0.6, 0.2, 0.4, [90, 60, 40], 0.04); base.position.y = -0.25; g.add(base); return g; },
  wand: () => { const g = new THREE.Group(); const st = cylinder(0.05, 1.3, [70, 45, 30]); st.position.y = 0.5; g.add(st);
    const star = new THREE.Mesh(new THREE.OctahedronGeometry(0.22), new THREE.MeshStandardMaterial({ color: 0xffe14a, emissive: 0xffb000, emissiveIntensity: 0.8 })); star.position.y = 1.25; g.add(star); return g; },
  map: () => block(1.2, 0.85, 0.04, [228, 205, 150], 0.02),
  ball: () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.5, 24, 18), plastic([240, 120, 40])); m.castShadow = true; return m; },
  pizza: () => { const sh = new THREE.Shape(); sh.moveTo(0, 0.7); sh.lineTo(-0.5, -0.5); sh.lineTo(0.5, -0.5); sh.closePath();
    const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.08, bevelEnabled: false }), plastic([245, 190, 70])); return m; },
  // Mochi 2026-12-08: show the subject (a cake, a photo...)
  cake: () => { const g = new THREE.Group(); const plate = cylinder(0.75, 0.06, [245, 245, 250]); plate.position.y = -0.3; g.add(plate);
    const sp = cylinder(0.6, 0.5, [140, 80, 50]); g.add(sp); const ic = cylinder(0.62, 0.14, [255, 182, 210]); ic.position.y = 0.3; g.add(ic);
    const cd = cylinder(0.05, 0.3, [120, 190, 255]); cd.position.y = 0.52; g.add(cd);
    const fl = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffc040 })); fl.position.y = 0.72; g.add(fl);
    const ch = new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 10), plastic([210, 30, 40])); ch.position.set(0.25, 0.42, 0.2); g.add(ch); return g; },
  // cake preview review: "holding an intact whole cake" undercut the eaten-cake joke; one sad slice left on the plate
  cake_slice: () => { const g = new THREE.Group(); const plate = cylinder(0.75, 0.06, [245, 245, 250]); plate.position.y = -0.3; g.add(plate);
    const wedge = (r, h, col, y) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 16, 1, false, 0, Math.PI / 3), plastic(col));
      m.position.y = y; m.rotation.y = -Math.PI / 6 - Math.PI / 2; m.castShadow = true; g.add(m); return m; };
    wedge(0.6, 0.5, [140, 80, 50], 0); wedge(0.62, 0.14, [255, 182, 210], 0.3);
    for (const [x, z] of [[-0.3, 0.1], [0.35, -0.2], [0.1, 0.45]]) { const cr = block(0.09, 0.05, 0.09, [140, 80, 50], 0.01); cr.position.set(x, -0.25, z); g.add(cr); }
    return g; },
  photo: () => { const g = new THREE.Group(); g.add(block(1.05, 0.85, 0.06, [120, 80, 50], 0.02));
    const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 0.65), new THREE.MeshBasicMaterial({ map: faceTex((c, n) => {
      const gr = c.createLinearGradient(0, 0, 0, n); gr.addColorStop(0, "#8fd3ff"); gr.addColorStop(1, "#f6e7b0"); c.fillStyle = gr; c.fillRect(0, 0, n, n);
      c.fillStyle = "#4caf50"; c.fillRect(0, n * 0.72, n, n * 0.28); c.fillStyle = "#ffd23a"; c.fillRect(n * 0.3, n * 0.36, n * 0.16, n * 0.16);
      c.fillStyle = "#3b6fd8"; c.fillRect(n * 0.28, n * 0.52, n * 0.2, n * 0.22); c.fillStyle = "#ffd23a"; c.fillRect(n * 0.58, n * 0.4, n * 0.14, n * 0.14);
      c.fillStyle = "#e0447a"; c.fillRect(n * 0.56, n * 0.54, n * 0.18, n * 0.2); }) }));
    pic.position.z = 0.035; g.add(pic); return g; },
  burger: () => { const g = new THREE.Group(); const b1 = cylinder(0.5, 0.18, [215, 150, 70]); b1.position.y = -0.2; g.add(b1);
    const p = cylinder(0.52, 0.16, [110, 60, 35]); g.add(p); const l = cylinder(0.55, 0.05, [90, 190, 70]); l.position.y = 0.1; g.add(l);
    const top = new THREE.Mesh(new THREE.SphereGeometry(0.5, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), plastic([225, 160, 75])); top.position.y = 0.12; g.add(top); return g; },
  balloon: () => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.6, 24, 18), plastic([235, 60, 80], { roughness: 0.3 }));
    b.scale.set(1, 1.2, 1); b.position.y = 2.2; g.add(b); const st = cylinder(0.015, 1.6, [240, 240, 240], 6); st.position.y = 0.8; g.add(st); return g; },
  camera: () => { const g = new THREE.Group(); g.add(block(0.95, 0.6, 0.45, [40, 40, 46], 0.06)); const ln = cylinder(0.22, 0.3, [20, 20, 24]);
    ln.rotation.x = Math.PI / 2; ln.position.z = 0.3; g.add(ln); const gl = cylinder(0.15, 0.02, [120, 170, 230]); gl.rotation.x = Math.PI / 2; gl.position.z = 0.46; g.add(gl);
    const fl = block(0.2, 0.1, 0.1, [230, 230, 230], 0.02); fl.position.set(-0.3, 0.33, 0); g.add(fl); return g; },
  money: () => { const g = new THREE.Group(); for (let i = 0; i < 4; i++) { const n = block(1.0, 0.04, 0.5, [110, 190, 100], 0.01); n.position.y = i * 0.05; n.rotation.y = (i % 2 ? 0.08 : -0.06); g.add(n); }
    const band = block(0.2, 0.24, 0.52, [240, 210, 80], 0.01); band.position.y = 0.08; g.add(band); g.rotation.x = Math.PI / 2; return g; },
  // 12-24 dry runs: the narration named a jar and a flower nobody could show ("object not shown" is a fatal defect)
  jar: () => { const g = new THREE.Group(); const gl = cylinder(0.42, 0.8, [190, 230, 255], 24, { transparent: true, opacity: 0.55, roughness: 0.1 }); g.add(gl);
    const lid = cylinder(0.45, 0.14, [220, 60, 60]); lid.position.y = 0.46; g.add(lid);
    for (const [x, y, c] of [[-0.12, -0.2, [255, 200, 60]], [0.14, -0.05, [255, 120, 180]], [0, 0.15, [120, 220, 120]]]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.13, 10, 8), plastic(c)); b.position.set(x, y, 0.05); g.add(b); }
    return g; },
  flower: () => { const g = new THREE.Group(); const st = cylinder(0.05, 1.1, [70, 160, 70], 8); st.position.y = 0.3; g.add(st);
    const mid = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 10), plastic([255, 210, 60])); mid.position.set(0, 0.95, 0.06); g.add(mid);
    for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; const p = new THREE.Mesh(new THREE.SphereGeometry(0.17, 10, 8), plastic([255, 110, 160])); p.scale.set(1, 1, 0.4); p.position.set(Math.cos(a) * 0.28, 0.95 + Math.sin(a) * 0.28, 0); g.add(p); }
    const lf = block(0.35, 0.08, 0.18, [70, 170, 70], 0.03); lf.position.set(0.18, 0.35, 0); lf.rotation.z = 0.5; g.add(lf); return g; },
  cookie: () => { const c = cylinder(0.5, 0.12, [200, 140, 70], 28); c.rotation.x = Math.PI / 2; const g = new THREE.Group(); g.add(c);
    for (const [x, y] of [[-0.2, 0.15], [0.18, -0.1], [0.05, 0.25], [-0.1, -0.22]]) { const ch = block(0.1, 0.1, 0.06, [80, 45, 25], 0.02); ch.position.set(x, y, 0.07); g.add(ch); } return g; },
  bag: () => { const g = new THREE.Group(); g.add(block(0.9, 0.8, 0.45, [150, 100, 60], 0.08)); const h = new THREE.Mesh(new THREE.TorusGeometry(0.25, 0.05, 8, 18, Math.PI), plastic([90, 60, 35])); h.position.y = 0.4; g.add(h); return g; },
  bottle: () => { const g = new THREE.Group(); g.add(cylinder(0.25, 0.8, [80, 200, 120], 20, { transparent: true, opacity: 0.8, roughness: 0.15 })); const n = cylinder(0.1, 0.3, [80, 200, 120], 12); n.position.y = 0.55; g.add(n);
    const c = cylinder(0.12, 0.1, [230, 230, 230], 12); c.position.y = 0.73; g.add(c); return g; },
  bucket: () => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.38, 0.75, 24, 1, true), plastic([70, 140, 230], { side: THREE.DoubleSide })); g.add(b);
    const w = cylinder(0.45, 0.05, [120, 190, 255]); w.position.y = 0.25; g.add(w); const h = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.03, 6, 20, Math.PI), plastic([200, 200, 210])); h.position.y = 0.36; g.add(h); return g; },
  rock: () => { const m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.5), plastic([140, 140, 150])); m.scale.set(1, 0.8, 0.9); m.castShadow = true; return m; },
  fish: () => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.4, 18, 12), plastic([255, 150, 60])); b.scale.set(1.5, 0.8, 0.5); g.add(b);
    const tl = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.45, 4), plastic([255, 120, 40])); tl.rotation.z = Math.PI / 2; tl.position.x = -0.75; g.add(tl);
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), plastic([20, 20, 20])); e.position.set(0.4, 0.08, 0.2); g.add(e); return g; },
  teddy: () => { const g = new THREE.Group(); const br = [170, 110, 60];   // scaled 0.7 below: it was as big as a head
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.42, 16, 12), plastic(br)); b.scale.set(1, 1.15, 0.85); g.add(b);
    const h = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 12), plastic(br)); h.position.y = 0.62; g.add(h);
    for (const x of [-0.22, 0.22]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.11, 10, 8), plastic(br)); e.position.set(x, 0.88, 0); g.add(e); }
    const sn = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 8), plastic([240, 210, 170])); sn.position.set(0, 0.57, 0.27); g.add(sn); g.scale.setScalar(0.7); const w = new THREE.Group(); w.add(g); return w; },
  potion: () => { const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.38, 18, 14), new THREE.MeshStandardMaterial({ color: 0xb04cff, emissive: 0x6a10c0, emissiveIntensity: 0.6, transparent: true, opacity: 0.85 })); g.add(b);
    const n = cylinder(0.1, 0.35, [210, 230, 255], 12); n.position.y = 0.45; g.add(n); const c = cylinder(0.12, 0.12, [150, 100, 60], 12); c.position.y = 0.66; g.add(c); return g; },
};
export const PROP_NAMES = Object.keys(PROP_MAKERS);
// Grip: where the hand holds each prop (prop-local, before PROP_SCALE) and how it tilts toward the camera. The prop
// used to hang off the forearm along its axis, so a phone held at the chest pointed out like a stick and a gift floated
// past the fist (12-24 stills). Now it sits in the hand, upright, facing where the character faces, every frame.
const PROP_SCALE = 1.2;
const FACE_CAMERA = new Set(["coin", "photo", "letter", "money", "map"]);
const PROP_SIZE = { clock: 0.55 };   // a hand-held alarm clock the size of a torso hid Slayer's face (12-24 review)
const GRIP = {   // [x, y, z] offset of the prop's centre from the hand, tilt back (rad)
  phone: [0, 0.45, 0.15, -0.35], book: [0, 0.4, 0.2, -0.3], letter: [0, 0.35, 0.15, -0.3], map: [0, 0.35, 0.15, -0.3],
  photo: [0, 0.4, 0.15, -0.25], clock: [0, 0.55, 0.2, -0.1], sword: [0, 0.15, 0.15, 0.25], wand: [0, 0.1, 0.12, 0.2],
  flashlight: [0, 0.1, 0.2, 1.2], key: [0, 0.0, 0.15, -0.1], coin: [0, 0.4, 0.15, -0.2], balloon: [0, 0, 0, 0],
  cup: [0, 0.3, 0.1, 0], trophy: [0, 0.45, 0.15, 0], cake: [0, 0.35, 0.35, 0], cake_slice: [0, 0.35, 0.35, 0],
  pizza: [0, 0.4, 0.3, -0.6], burger: [0, 0.35, 0.2, 0], gift: [0, 0.45, 0.3, 0], egg: [0, 0.5, 0.15, 0],
  ball: [0, 0.5, 0.25, 0], camera: [0, 0.35, 0.3, 0], money: [0, 0.3, 0.2, -0.3],
  jar: [0, 0.45, 0.25, 0], flower: [0, 0.05, 0.15, 0.1], cookie: [0, 0.4, 0.15, -0.2], bag: [0, -0.35, 0.1, 0],
  bottle: [0, 0.3, 0.12, 0], bucket: [0, -0.3, 0.15, 0], rock: [0, 0.4, 0.25, 0], fish: [0, 0.3, 0.25, 0],
  teddy: [0, 0.35, 0.3, 0], potion: [0, 0.4, 0.2, 0],
};
// ---------- overlap check (12-24: every dry run turned up new clipping; this finds it before a reviewer does) ----------
// Each frame lists what touches what: another character's body, a held prop in its holder's face, a hand inside the
// shop counter. render3d writes the list into the anchors file (key _clash); skits/stage_check.py reads it.
const SET_SOLIDS = { shop: [[-9.2, 0.0, -4.65, 9.2, 2.87, -2.15]] };   // the counter (x0, y0, z0, x1, y1, z1)
const _b = () => new THREE.Box3();
let LIVE = {};                                  // this frame's cast, by character id
function partBox(obj, skip) {
  const box = _b(); obj.updateMatrixWorld(true);
  obj.traverse((o) => {
    if (!o.isMesh || !o.visible) return;
    for (let p = o; p && p !== obj; p = p.parent) if (skip && skip.includes(p)) return;
    if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
    box.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld));
  });
  return box;
}
function shrink(box, k) { const c = box.getCenter(new THREE.Vector3()), h = box.getSize(new THREE.Vector3()).multiplyScalar(k / 2); return new THREE.Box3(c.clone().sub(h), c.clone().add(h)); }
function clashCheck(st) {
  const out = [], parts = [];
  for (const ch of st.chars || []) {
    const t = LIVE[ch.id]; if (!t || !t.root.parent || !t.elbows || !t.upper) continue;
    if (ch.lie) continue;                                   // a lying body is checked by eye
    const props = Object.values(t.props || {}).filter((p) => p.visible);
    const torso = shrink(partBox(t.upper, [...t.arms, ...t.elbows, t.head, ...props]), 0.85);
    const head = shrink(partBox(t.head), 0.9);
    const hands = t.elbows.map((e) => shrink(partBox(e, props), 0.8));
    const core = shrink(partBox(t.head), 0.72);             // own forearm through own head (cry pose, dry run 12-24)
    const fists = t.elbows.map((e) => shrink(partBox(e, props), 0.55));
    fists.forEach((f, i) => { if (f.intersectsBox(core)) out.push(ch.id + ":hand" + i + "-in-own-head"); });
    const prop = props.length && ch.hold !== "sword" ? shrink(partBox(props[0]), 0.8) : null;   // a blade's box always reaches the head
    parts.push({ id: ch.id, torso, head, hands, prop });
  }
  for (const a of parts) {
    if (a.prop && a.prop.intersectsBox(a.head)) out.push(a.id + ":prop-in-face");
    for (const s of SET_SOLIDS[st.scene] || []) {
      const solid = new THREE.Box3(new THREE.Vector3(s[0], s[1], s[2]), new THREE.Vector3(s[3], s[4], s[5]));
      a.hands.forEach((h, i) => { if (h.intersectsBox(solid) && h.getCenter(new THREE.Vector3()).y < s[4] - 0.05) out.push(a.id + ":hand" + i + "-in-set"); });
      if (a.prop && a.prop.intersectsBox(solid) && a.prop.getCenter(new THREE.Vector3()).y < s[4]) out.push(a.id + ":prop-in-set");
    }
    for (const b of parts) {
      if (a === b) continue;
      if (a.id < b.id && (a.torso.intersectsBox(b.torso) || a.head.intersectsBox(b.head))) out.push(a.id + "+" + b.id + ":bodies");
      a.hands.forEach((h, i) => { if (h.intersectsBox(b.torso) || h.intersectsBox(b.head)) out.push(a.id + ":hand" + i + "-in-" + b.id); });
    }
  }
  if (st.clash_debug) out.push("DBG " + JSON.stringify(parts.map((p) => ({ id: p.id, torso: [p.torso.min, p.torso.max], hands: p.hands.map((h) => [h.min, h.max]), head: [p.head.min, p.head.max] }))) + " scene=" + st.scene + " n=" + (st.chars || []).length);
  return out;
}

// Carry poses (Mochi 12-24: "the way they hold shit is horrible"). A mocap idle or walk swings the arm as if the
// hand were empty, so the prop dangled at the hip. While a character just stands, talks or walks with a prop, the
// holding arm (or both, for big things) is set to a real carry: forearm level in front of the chest, a blade raised,
// a bag hanging. Python sets ch.carry only when the move leaves the arms free.
const TWO_HANDS = new Set(["cake", "gift", "pizza", "jar", "trophy", "ball", "rock", "fish"]);   // the small teddy read as stuck to the chest (12-24)
const LOW_CARRY = new Set(["bag", "bucket"]);
const BLADES = new Set(["sword", "wand", "flashlight"]);
// Gesture layer (Mochi 12-24: "it lacks animation ... they're just standing"). The mocap talking idle replaced the
// hand-made gestures timed to each word, so a speaker only swayed. While ch.layer > 0, the arms are pulled toward the
// jointed gesture pose (arm_r, elbow_r, ...) on top of the clip, and the head takes its nod and tilt.
const _q = new THREE.Quaternion(), _e = new THREE.Euler();
function gestureLayer(t, ch) {
  const w = ch.layer || 0;
  if (!w || !t.elbows) return;
  const D = Math.PI / 180;
  for (const i of [0, 1]) {
    const a = (i ? ch.arm_r : ch.arm_l) || 0, o = (i ? ch.out_r : ch.out_l) ?? 6, e = (i ? ch.elbow_r : ch.elbow_l) ?? 10;
    const oo = o * 1.6 + 14, aa = a * 0.8;     // open the gesture to the side: a forearm aimed at the lens reads as nothing
    _e.set(-aa * D, 0, (i ? oo : -oo) * D); _q.setFromEuler(_e); t.arms[i].quaternion.slerp(_q, w);
    _e.set(-e * D, (i ? -1 : 1) * Math.min(40, e * 0.4) * D, 0); _q.setFromEuler(_e); t.elbows[i].quaternion.slerp(_q, w);
  }
  t.head.rotateX((ch.nod || 0) * D * w * 0.8);
  t.head.rotateZ(-(ch.head_tilt || 0) * D * w * 0.8);
}

function carryPose(t, ch) {
  if (!ch.carry || !ch.hold || !t.elbows) return;
  // fwd: upper arm forward; out: away from the body; inn: forearm swung across the chest (a forearm pointing at the
  // camera reads as a hanging arm from the front, 12-24 still); elb: forearm bend
  const D = Math.PI / 180, n = ch.hold, bob = Math.sin((ch.clip_t ?? ch.t ?? 0) * 3.1) * 2.5;
  const set = (i, fwd, out, inn, elb) => {
    const sx = i ? 1 : -1;
    t.arms[i].quaternion.identity(); t.arms[i].rotation.set(-fwd * D, -sx * inn * D, sx * out * D, "YXZ");
    t.elbows[i].quaternion.identity(); t.elbows[i].rotation.x = -elb * D;
  };
  if (LOW_CARRY.has(n)) set(1, 4 + bob * 0.4, 8, 0, 8);
  else if (BLADES.has(n)) set(1, 20 + bob, 16, -15, 60);
  else if (TWO_HANDS.has(n)) { set(1, 8 + bob, 4, 40, 78); set(0, 8 + bob, 4, 40, 78); }   // at the belly: at the chest a teddy sat in the face (12-24 dry run, 280 frames)
  else if (n === "phone" && ch.look_phone) set(1, 30 + bob * 0.5, 4, 40, 125);
  else set(1, 10 + bob, 8, 42, 82);    // waist high: at 100 a clock covered Slayer's face (12-24 review)
}

function holdProp(t, name) {
  t.props = t.props || {};
  for (const k in t.props) t.props[k].visible = (k === name);
  if (!name || !PROP_MAKERS[name]) return;
  const arm = t.elbows ? t.elbows[1] : t.arms[1];
  if (!t.props[name]) {
    let low = 0;                                   // lowest point of the arm in its own (shoulder-pivot) space = the hand
    for (const o of arm.children) if (o.isMesh) { o.geometry.computeBoundingBox(); low = Math.min(low, o.position.y + o.geometry.boundingBox.min.y * o.scale.y); }
    t.handY = (low < -0.5 ? low : -2.4) + 0.25;
    const p = PROP_MAKERS[name]();
    p.scale.setScalar(PROP_SCALE * (PROP_SIZE[name] || 1));
    p.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    t.root.add(p);
    t.props[name] = p;
  }
  const p = t.props[name];
  t.root.updateMatrixWorld(true);
  const hand = arm.localToWorld(new THREE.Vector3(0, t.handY, 0));
  t.root.worldToLocal(hand);
  if (t.carryTwo && t.elbows) {          // big things sit between both hands
    const h2 = t.elbows[0].localToWorld(new THREE.Vector3(0, t.handY, 0)); t.root.worldToLocal(h2);
    hand.add(h2).multiplyScalar(0.5);
    hand.y -= 0.35;                      // cradled: the prop sits in the hands, not on top of them
  }
  const g = GRIP[name] || [0, 0.35, 0.2, 0];
  p.rotation.set(g[3], 0, 0);
  if (FACE_CAMERA.has(name)) {       // flat things turn their face to the camera, whichever way the holder faces
    const q = new THREE.Quaternion(); t.root.getWorldQuaternion(q);
    const e = new THREE.Euler().setFromQuaternion(q, "YXZ");
    const wp = new THREE.Vector3(); t.root.getWorldPosition(wp);
    const cy = Math.atan2(camera.position.x - wp.x, camera.position.z - wp.z);
    p.rotation.set(g[3], cy - e.y, 0, "YXZ");
  }
  const k = PROP_SCALE * (PROP_SIZE[name] || 1);
  p.position.set(hand.x + g[0] * k, hand.y + g[1] * k, hand.z + g[2] * k);
}

// state: {scene, zoom, focus_px, transparent, chars: [{id, x_px, dy_px, ...pose}]}
window.renderFrame = function (st) {
  const studioSet = !!(st.studio || st.studio_sets), studioChars = !!(st.studio || st.studio_chars);
  const setKey = (st.world ? "world:" + st.world : st.scene) + (studioSet ? "|studio" : "");
  if (setKey !== curSetName) {
    if (curSet) scene.remove(curSet);
    const useStudio = studioSet && STUDIO.sets[st.scene];
    const pool = useStudio ? studioSets : sets;
    if (st.world && WORLDS[st.world]) {
      const wk = "world:" + st.world;
      if (!sets[wk]) {
        const w = WORLDS[st.world].build();
        w.userData.bg = skyTex([92, 166, 255], [214, 236, 255]);
        w.userData.fog = new THREE.Fog(0xcfe6ff, 120, 420);
        sets[wk] = w;
      }
      curSet = sets[wk];
    } else {
      if (!pool[st.scene] && st.scene !== "none") pool[st.scene] = useStudio ? buildStudioSet(st.scene) : buildSet(st.scene);
      curSet = pool[st.scene] || null;
    }
    curSetName = setKey;
    if (curSet) { scene.add(curSet); scene.background = curSet.userData.bg || new THREE.Color(curSet.userData.bgColor || 0x000000); scene.fog = curSet.userData.fog; }
    else { scene.background = null; scene.fog = null; }
  }
  applySky(st.sky && st.sky !== "day" ? st.sky : (st.night ? "night" : "day"), curSet, /^(world:|spawn|obby|trade)/.test(setKey));
  // camera: frame ~ 13 studs wide at 3 characters, closer for fewer (zoom = old 2D scale)
  const baseW = st.frame_w || 14.0 / (st.zoom || 0.8) * 0.8;
  const dist = baseW / frameWidthAt(1);
  cam.dist = dist;
  const fw = frameWidthAt(dist);
  { const sg = scene.getObjectByName("shop_sign"); if (sg) sg.visible = !st.hide_sign;
    const gf = scene.getObjectByName("shop_gifts"); if (gf) gf.visible = !!st.gifts; }
  scene.traverse((o) => { if (o.name === "opt_prop") o.visible = !st.hide_props; });
  if (scene.fog) { if (st.world) { scene.fog.near = dist + 90; scene.fog.far = dist + 380; } else { scene.fog.near = dist + 18; scene.fog.far = dist + 95; } }   // fog starts behind the cast at any zoom
  const pxu = (window.__W || W) / fw;                    // pixels per stud at the stage plane
  const camX = st.cam_x_st ?? ((st.focus_px ?? 540) - 540) / (W / fw);
  const camY = st.cam_y ?? (dist * 0.30 + 1.0);
  camera.position.set(camX + (st.sway_x || 0), camY + (st.sway_y || 0), dist);
  // aim so the floor line lands near y=FLOOR (85% down) like the 2D layout
  const floorFrac = st.floor_frac ?? 0.85;
  const vfov = THREE.MathUtils.degToRad(camera.fov);
  const pitch = Math.atan2(camY, dist) - (floorFrac - 0.5) * vfov;
  camera.rotation.set(-pitch, 0, 0);
  // angled shots (Mochi 2026-12-14: "not much scenes and not much going on"): orbit the camera around the point
  // it aims at on the stage plane, so a shot can be a 3/4 view, a low hero angle or a dutch tilt instead of
  // always the same straight-on view. cam_yaw / cam_roll in degrees, cam_lift in studs (negative = low angle).
  if (!st.cam_pos && (st.cam_yaw || st.cam_lift || st.cam_roll)) {
    camera.updateMatrixWorld();
    const dir = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
    const aim = camera.position.clone().addScaledVector(dir, camera.position.z / -dir.z);
    const rel = camera.position.clone().sub(aim);
    rel.applyAxisAngle(new THREE.Vector3(0, 1, 0), THREE.MathUtils.degToRad(st.cam_yaw || 0));
    if (st.cam_lift) rel.y = Math.max(0.35 - aim.y, rel.y + st.cam_lift);
    camera.position.copy(aim).add(rel);
    camera.up.set(0, 1, 0);
    camera.lookAt(aim);
    if (st.cam_roll) camera.rotateZ(THREE.MathUtils.degToRad(st.cam_roll));
  }
  if (st.cam_pos && st.cam_look) {          // free camera for establishing shots and fly-overs
    camera.position.set(...st.cam_pos);
    camera.lookAt(...st.cam_look);
    if (scene.fog) { scene.fog.near = 170; scene.fog.far = 650; }
  }
  camera.updateMatrixWorld();
  // key light follows the camera a little so shadows stay in frame
  key.position.set(camX + 13, 16, 13); key.target.position.set(camX, 0, 0);

  const seen = new Set();
  const anchors = {};
  LIVE = {};
  for (const ch of st.chars) {
    let t;
    // townsfolk (townie1..townie8): one-shot characters for montage vignettes, each a fixed random look
    const townie = /^townie(\d+)$/.exec(ch.id);
    const v2 = st.avatars === "v2" && (AVATARS[ch.id] || townie);
    const tk = ch.id + (v2 ? "|v2" : studioChars && STUDIO.chars[ch.id] ? "|studio" : "");
    if (toys[tk] === undefined) toys[tk] = townie ? buildAvatar(new Toy("barry"), "extra", extraSpec(40 + Number(townie[1])))
      : v2 ? buildAvatar(new Toy(ch.id), ch.id) : (tk.endsWith("|studio") ? studioToy(ch.id) : new Toy(ch.id));
    t = toys[tk]; LIVE[ch.id] = t;
    if (!t.root.parent) scene.add(t.root);
    seen.add(tk);
    const sc = ch.size || 1;
    t.root.scale.setScalar(sc);
    const wx = ch.x_st ?? ((ch.x_px ?? 540) - 540) / (W / fw);
    t.root.position.set(wx, -(ch.dy_px || 0) / (W / fw) + (ch.lift || 0), ch.z || 0);
    t.pose(ch);
    if (ch.lie) {                       // sleeping: the whole body tips onto its side about the feet, resting on the floor
      const k = ch.lie / 90;
      t.root.rotation.z = -ch.lie * Math.PI / 180;
      t.root.position.y += 1.0 * sc * k;
      t.root.position.x -= 2.7 * sc * k;   // centre the lying body where the character stood (feet were the pivot)
    } else t.root.rotation.z = 0;
    if (ch.clip) gestureLayer(t, ch);
    carryPose(t, ch);
    t.carryTwo = !!(ch.carry && TWO_HANDS.has(ch.hold));
    holdProp(t, ch.hold);
    // anchors: head top and feet in screen pixels
    t.root.updateMatrixWorld(true);
    const top = new THREE.Vector3(0, t.headTopY, 0); t.head.localToWorld(top); top.project(camera);
    const feet = new THREE.Vector3(0, 0, 0); t.root.localToWorld(feet); feet.project(camera);
    const CW = window.__W || W, CH = window.__H || H;
    anchors[ch.id] = { x: Math.round((top.x + 1) / 2 * CW), top: Math.round((1 - top.y) / 2 * CH), feet: Math.round((1 - feet.y) / 2 * CH), fx: Math.round((feet.x + 1) / 2 * CW) };
  }
  // background extras strolling across the back of the set (st.extras = count, st.t = seconds)
  const nx = st.cam_pos ? 0 : (st.extras || 0), tt = st.t || 0;
  const castX = st.chars.map((c) => c.x_st ?? 0);
  for (let i = 0; i < nx; i++) {
    const k = "extra|" + i;
    if (toys[k] === undefined) toys[k] = buildAvatar(new Toy("barry"), "extra", extraSpec(i));
    const t = toys[k]; if (!t.root.parent) scene.add(t.root); seen.add(k);
    const dir = i % 2 ? 1 : -1, sp = 1.1 + (i % 3) * 0.35, span = 34;
    const x = camX + ((((i * 7.3 + dir * sp * tt) % span) + span) % span) - span / 2;
    const z = -9 - (i % 4) * 2.2 - (i % 3) * 0.7;
    t.root.scale.setScalar(1); t.root.position.set(x, 0, z);
    // an extra passing right behind a cast member reads as a floating head or a second body growing out of them
    // (12-24 dry run): it ducks out of sight while it's behind someone
    t.root.visible = !castX.some((cx) => Math.abs(cx - x) < 2.6);
    const ph = tt * sp * 3.2 + i;
    t.pose({ leg: 24 * Math.sin(ph), arm_l: 10 - 18 * Math.sin(ph), arm_r: 10 + 18 * Math.sin(ph), turn: dir * 90, expr: "happy",
             blink: ((tt * 1.3 + i) % 4) < 0.12, look: 0 });
  }
  for (const id in toys) if (!seen.has(id) && toys[id].root.parent) scene.remove(toys[id].root);
  if (st.transparent) { scene.background = null; renderer.setClearColor(0x000000, 0); }
  if (st.cine && !st.transparent) {
    const CW = window.__W || W, CH = window.__H || H;
    if (!cine || cine.w !== CW || cine.h !== CH) cine = cinePipeline(CW, CH);
    const free = st.cam_pos && st.cam_look;
    const focus = free ? Math.hypot(st.cam_pos[0] - st.cam_look[0], st.cam_pos[1] - st.cam_look[1], st.cam_pos[2] - st.cam_look[2])
      : camera.position.distanceTo(new THREE.Vector3(camX, 3, 0));
    cine.dof.enabled = !free && st.dof !== false;
    cine.dof.uniforms.focus.value = focus;
    cine.dof.uniforms.aperture.value = (st.dof_ap ?? 0.00012) * (14 / Math.max(6, fw));
    cine.ao.enabled = st.ao === true;      // opt-in: GTAO leaves a box artifact behind some poses (2026-12-06)
    const tm = renderer.toneMapping, ex = renderer.toneMappingExposure;
    renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = st.night ? 1.08 : st.sky === "golden" ? 1.18 : 1.3;   // keeps sky blue + saturated; night darker
    cine.comp.render();
    renderer.toneMapping = tm; renderer.toneMappingExposure = ex;
  } else {
    renderer.render(scene, camera);
  }
  const url = renderer.domElement.toDataURL(st.transparent ? "image/png" : "image/jpeg", 0.93);
  if (window.__clash !== false) { const cl = clashCheck(st); if (cl.length) anchors._clash = cl; }
  return { img: url.slice(url.indexOf(",") + 1), anchors };
};
window.setSize = function (w, h) {
  renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
  window.__W = w; window.__H = h;
};
window.clipInfo = () => Object.fromEntries(clipNames().map((n) => [n, clipLength(n)]));
Promise.all([loadMocap(), loadStudio(), loadBlender(), ...[...new Set(Object.values(WORLDS).flatMap((w) => w.parts))].map((n) => loadKit([n]))]).finally(() => { window.ready = true; });
// Export one posed frame as GLB + camera, for offline renderers (Blender test, skits/blender/).
window.exportGLB = async function (st) {
  window.renderFrame(st);
  const { GLTFExporter } = await import("./GLTFExporter.js");
  const root = new THREE.Group();
  scene.traverse((o) => { if (o.isMesh && o.visible) { const c = o.clone(); o.updateWorldMatrix(true, false); c.matrixAutoUpdate = false; c.matrix.copy(o.matrixWorld); root.add(c); } });
  root.updateMatrixWorld(true);
  const glb = await new GLTFExporter().parseAsync(root, { binary: true, onlyVisible: true });
  let bin = ""; const u8 = new Uint8Array(glb);
  for (let i = 0; i < u8.length; i += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
  const q = camera.quaternion;
  return { glb: btoa(bin), cam: { pos: camera.position.toArray(), quat: [q.x, q.y, q.z, q.w], fov: camera.fov, aspect: camera.aspect },
           sun: key.position.toArray() };
};
