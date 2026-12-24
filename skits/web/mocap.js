// Real animation clips for the blocky cast (Mochi 2026-12-15: "the animation looks bad and actions are non existent").
// The clips come from Quaternius's Universal Animation Library 1 + 2 (CC0, assets/anims/). We play a clip on the
// library's mannequin (never drawn), read where its bones point, and turn our own box rig to match:
//   hips + waist + head copy the bone's rotation change from its rest pose,
//   upper arms, forearms, thighs and shins aim along the matching bone,
//   the hips move with the pelvis (scaled to our leg length), so crouches, jumps, rolls and knock-downs read.
// A frame asks for it with ch.clip (+ ch.clip_t seconds); ch.clip2 / ch.clip2_t / ch.mix crossfade to a second clip.
import * as THREE from "./three.module.min.js";
import { GLTFLoader } from "./GLTFLoader.js";

const LIB = { rig: null, bones: {}, clips: {}, mixer: null, fix: new THREE.Quaternion(), rest: {}, hipH: 1, ready: false };
const PACKS = ["anims/ual1/UAL1_Standard.glb", "anims/ual2/UAL2_Standard.glb"];
const NEED = ["pelvis", "spine_01", "spine_03", "neck_01", "Head", "upperarm_l", "lowerarm_l", "hand_l", "upperarm_r",
  "lowerarm_r", "hand_r", "thigh_l", "calf_l", "foot_l", "thigh_r", "calf_r", "foot_r", "root"];

export function mocapReady() { return LIB.ready; }
export function clipNames() { return Object.keys(LIB.clips); }
export function clipLength(name) { return LIB.clips[name] ? LIB.clips[name].duration : 0; }

export async function loadMocap() {
  const ld = new GLTFLoader();
  for (const p of PACKS) {
    let g;
    try { g = await ld.loadAsync(p); } catch (e) { console.error("mocap", p, e.message); continue; }
    if (!LIB.rig) {
      LIB.rig = g.scene;
      LIB.rig.traverse((o) => { if (NEED.includes(o.name)) LIB.bones[o.name] = o; });
      LIB.mixer = new THREE.AnimationMixer(LIB.rig);
    }
    for (const c of g.animations) if (!LIB.clips[c.name]) LIB.clips[c.name] = c;
  }
  if (!LIB.rig || !LIB.bones.pelvis) return;
  // rest pose = the rig as loaded (A-pose); work out which way it faces so its forward maps to our +Z
  LIB.rig.updateMatrixWorld(true);
  const w = (n) => LIB.bones[n].getWorldPosition(new THREE.Vector3());
  const fwd = w("foot_l").clone().add(w("foot_r")).multiplyScalar(0.5);
  const toes = new THREE.Vector3();
  LIB.rig.traverse((o) => { if (o.name === "ball_l" || o.name === "ball_r") toes.add(o.getWorldPosition(new THREE.Vector3()).multiplyScalar(0.5)); });
  const f = toes.sub(fwd); f.y = 0; f.normalize();
  LIB.fix.setFromUnitVectors(f, new THREE.Vector3(0, 0, 1));
  LIB.hipH = Math.max(0.01, (w("thigh_l").y + w("thigh_r").y) / 2 - (w("foot_l").y + w("foot_r").y) / 2 + 0.08 * (w("pelvis").y));
  LIB.rest = snapshot();
  // which mannequin side sits at our -x (arms[0] / legs[0])?
  LIB.leftAtNegX = rot(LIB.rest.pos.upperarm_l).x < 0;
  // posture: the library's idle stands with bent knees and a forward lean, which on a blocky Roblox body reads as a
  // hunch (Mochi 2026-12-15: "they're just hunching"). Re-zero every bone on the idle's first frame instead of the
  // A-pose, so idle is the upright Roblox stance and every clip plays relative to it.
  LIB.base = sample("Idle_Loop", 0) || LIB.rest;
  LIB.corr = {};
  for (const [a, b] of LIMBS) LIB.corr[a] = new THREE.Quaternion().setFromUnitVectors(dir(LIB.base, a, b), DOWN);
  LIB.mixer.stopAllAction();
  LIB.ready = true;
}

const DOWN = new THREE.Vector3(0, -1, 0);
const LIMBS = [["upperarm_l", "lowerarm_l"], ["lowerarm_l", "hand_l"], ["upperarm_r", "lowerarm_r"], ["lowerarm_r", "hand_r"],
  ["thigh_l", "calf_l"], ["calf_l", "foot_l"], ["thigh_r", "calf_r"], ["calf_r", "foot_r"]];
function rot(v) { return v.clone().applyQuaternion(LIB.fix); }

function snapshot() {
  LIB.rig.updateMatrixWorld(true);
  const pos = {}, q = {};
  for (const [n, b] of Object.entries(LIB.bones)) {
    pos[n] = b.getWorldPosition(new THREE.Vector3());
    q[n] = b.getWorldQuaternion(new THREE.Quaternion());
  }
  return { pos, q };
}

function sample(name, t) {
  const clip = LIB.clips[name];
  if (!clip) return null;
  LIB.mixer.stopAllAction();
  const a = LIB.mixer.clipAction(clip);
  a.reset(); a.play();
  const loop = /Loop/.test(name);
  a.time = loop ? ((t % clip.duration) + clip.duration) % clip.duration : Math.min(Math.max(0, t), clip.duration - 1e-3);
  LIB.mixer.update(0);
  return snapshot();
}

// rotation change of a bone from rest, in our character space
function delta(s, n) {
  const d = s.q[n].clone().multiply((LIB.base || LIB.rest).q[n].clone().invert());
  return LIB.fix.clone().multiply(d).multiply(LIB.fix.clone().invert());
}
function dir(s, a, b) { return rot(s.pos[b].clone().sub(s.pos[a])).normalize(); }
function ldir(s, a, b) { const d = dir(s, a, b); return LIB.corr && LIB.corr[a] ? d.applyQuaternion(LIB.corr[a]) : d; }

// world-in-character rotation of a group's parent (our rig has no scale/rotation above root other than root itself)
function parentQ(g, root) {
  const q = new THREE.Quaternion();
  let o = g.parent;
  const chain = [];
  while (o && o !== root) { chain.unshift(o); o = o.parent; }
  for (const p of chain) q.multiply(p.quaternion);
  return q;
}
function aim(g, root, d) {
  const local = d.clone().applyQuaternion(parentQ(g, root).invert());
  g.quaternion.setFromUnitVectors(DOWN, local.normalize());
}

// ---- Roblox-style restyle (reports/Roblox animation motion and staging.md, 2026-12-15) ----
// Raw mocap is smooth, small and continuous, the opposite of hand-keyed Roblox animation. At play time we:
//  * step one-shot actions on twos (15 poses/s), the stepped look premium Roblox animators use;
//  * run the Cartoon Animation Filter (Wang et al. 2006): d* = d - A * second difference, which adds a wind-up
//    before every move and an overshoot after it;
//  * push arm angles further (x ARM_GAIN), keep the torso calmer (x TORSO_GAIN) unless the move is big (falls, rolls),
//  * straighten elbows and widen the arm swing in walks, jogs and idles (Roblox limbs are straight).
const STYLE = { step: 15, A: 1.6, h: 0.08, ARM_GAIN: 1.35, LOCO_ARM_GAIN: 1.6, TORSO_GAIN: 0.55, STRAIGHT: 0.65, LOCO_BOB: 0.2, LOCO_KNEE: 0.45,
  LOCO_ARM_MAX: 70, LOCO_LEG_MAX: 55, ELBOW_MAX: 100, LOCO_ELBOW_MAX: 30 };
// 12-15 motion study (larpniverse, zaylento, neyroblox23, vette_tv at 12 fps): Roblox runs swing straight arms about
// 60 deg and legs about 50 deg; arms never fly overhead in a run, and an elbow never folds flat so the forearm never
// floats beside the upper arm. Caps in degrees.
// Roblox walks (watch log session 6, luvellydreamer measured the big channels): legs swing straight from the hip, the
// knee bends only in the step, the hips never drop. So walks and idles keep almost no bob and straighter knees.
const LOCO = /^(Walk|Jog|Sprint|Idle|Crouch_Fwd|Zombie_Walk)/;

function blended(ch, dt) {
  const tt = (ch.clip_t || 0) + dt;
  const s = sample(ch.clip, tt);
  if (!s) return null;
  if (ch.clip2 && (ch.mix || 0) > 0) {
    const s2 = sample(ch.clip2, (ch.clip2_t || 0) + dt);
    if (s2) {
      const k = Math.min(1, ch.mix);
      for (const n of Object.keys(s.pos)) { s.pos[n].lerp(s2.pos[n], k); s.q[n].slerp(s2.q[n], k); }
    }
  }
  return s;
}
function scaleQ(q, g) {          // rotation angle x g, same axis
  const w = Math.min(1, Math.abs(q.w)), ang = 2 * Math.acos(w) * (q.w < 0 ? -1 : 1);
  if (Math.abs(ang) < 1e-5) return q.clone();
  const ax = new THREE.Vector3(q.x, q.y, q.z).normalize();
  return new THREE.Quaternion().setFromAxisAngle(ax, ang * g);
}
function capDir(d, maxDeg) {     // limit the angle away from hanging straight down
  const ang = d.angleTo(DOWN), mx = maxDeg * Math.PI / 180;
  if (ang <= mx) return d;
  const ax = new THREE.Vector3().crossVectors(DOWN, d);
  if (ax.lengthSq() < 1e-8) return d;
  return DOWN.clone().applyAxisAngle(ax.normalize(), mx);
}
function capBend(up, fore, maxDeg) {   // limit the bend between two segments
  const ang = up.angleTo(fore), mx = maxDeg * Math.PI / 180;
  if (ang <= mx) return fore;
  const ax = new THREE.Vector3().crossVectors(up, fore);
  if (ax.lengthSq() < 1e-8) return up.clone();
  return up.clone().applyAxisAngle(ax.normalize(), mx);
}
function gainDir(d, g) {         // angle away from hanging straight down x g (capped short of straight up)
  const ang = d.angleTo(DOWN);
  if (ang < 1e-4) return d.clone();
  const ax = new THREE.Vector3().crossVectors(DOWN, d).normalize();
  if (ax.lengthSq() < 1e-8) return d.clone();
  return DOWN.clone().applyAxisAngle(ax, Math.min(Math.PI * 0.94, ang * g));
}

const TALK = /^(Idle_Talking_Loop|Idle_Loop|Sitting_Talking_Loop)$/;
// Box arms hang from the shoulder at the side of a box torso, so an upper arm that swings inward, or a forearm that
// folds back across the belly, goes straight through the body (12-24 stills: hands buried in torsos, "tangled
// bodies" in the reviewer's notes). Keep the upper arm out to its own side, and let a forearm cross the body only
// in front of it.
function clearOfBody(up, fore, side) {
  up = up.clone(); fore = fore.clone();
  if (up.y < 0.2 && side * up.x < 0.06) { up.x = side * 0.06; up.normalize(); }
  if (side * fore.x < -0.25 && fore.z < 0.45) {          // reaching across the body: bring it forward instead
    fore.x = side * -0.25; fore.z = Math.max(fore.z, 0.45); fore.normalize();
  }
  if (fore.z < -0.35 && fore.y > -0.6) { fore.z = -0.35; fore.normalize(); }   // never folded back into the torso
  return [up, fore];
}

// pose one of our toys from a clip sample. Returns false if the clip is missing (caller falls back to pose2).
export function applyClip(t, ch) {
  if (!LIB.ready || !ch.clip || !LIB.clips[ch.clip]) return false;
  const loco = LOCO.test(ch.clip) && !(ch.clip2 && (ch.mix || 0) > 0.5 && !LOCO.test(ch.clip2));
  const c = { ...ch };
  if (!loco && !/Loop/.test(ch.clip)) c.clip_t = Math.floor((ch.clip_t || 0) * STYLE.step) / STYLE.step;   // on twos
  const s = blended(c, 0), sa = blended(c, -STYLE.h), sb = blended(c, STYLE.h);
  if (!s) return false;
  const L = LIB.leftAtNegX ? "_l" : "_r", R = LIB.leftAtNegX ? "_r" : "_l";   // [our index 0 (-x), index 1 (+x)]
  const sides = [L, R];
  const legH = t.legs[0].position.y;
  const k = legH / LIB.hipH;
  // hips: rotation from the pelvis (calmer unless it's a big move), position from the pelvis
  const hipRaw = delta(s, "pelvis");
  const big = 2 * Math.acos(Math.min(1, Math.abs(hipRaw.w))) > 0.6;
  const tg = big ? 1.0 : STYLE.TORSO_GAIN;
  const hipQ = scaleQ(hipRaw, tg);
  t.body.quaternion.copy(hipQ);
  const p = rot(s.pos.pelvis.clone().sub(LIB.base.pos.pelvis));
  const travel = ch.clip_travel ? 0 : 1;          // keep sideways drift unless Python moves the root itself
  const hipNow = new THREE.Vector3(p.x * k * travel, legH + p.y * k * (loco ? STYLE.LOCO_BOB : 1.0), p.z * k * travel);   // a bigger walk bob
  t.body.position.copy(hipNow.sub(new THREE.Vector3(0, legH, 0).applyQuaternion(hipQ)));
  t.body.scale.set(1, 1, 1);
  // waist: spine_03 change relative to the hips
  const spineQ = scaleQ(delta(s, "spine_03"), tg);
  t.upper.quaternion.copy(hipQ.clone().invert().multiply(spineQ));
  // head
  const hq = parentQ(t.head, t.root).invert().multiply(scaleQ(delta(s, "Head"), big ? 1.0 : 0.8));
  t.head.quaternion.copy(hq);
  if (ch.head_yaw) t.head.rotateY(ch.head_yaw * Math.PI / 180);
  t.head.position.y = t.headY ?? 4.0;
  // limbs: cartoon filter on the bone directions, then exaggerate the arms
  const filt = (a, b) => {
    const d = ldir(s, a, b), d0 = ldir(sa, a, b), d1 = ldir(sb, a, b);
    return d.clone().sub(d1.add(d0).sub(d.clone().multiplyScalar(2)).multiplyScalar(STYLE.A)).normalize();
  };
  t.root.updateMatrixWorld(true);
  sides.forEach((sd, i) => {
    const g = loco ? STYLE.LOCO_ARM_GAIN : STYLE.ARM_GAIN;
    let up = gainDir(filt("upperarm" + sd, "lowerarm" + sd), g);
    let fore = gainDir(filt("lowerarm" + sd, "hand" + sd), g);
    if (loco) {                                                      // straight Roblox arms when walking or idling
      up.x *= 0.35; up.normalize();                                  // swing front-to-back, not out to the side
      up = capDir(up, STYLE.LOCO_ARM_MAX);
      fore = fore.lerp(up, STYLE.STRAIGHT).normalize();
    }
    if (TALK.test(ch.clip) && !(ch.clip2 && (ch.mix || 0) > 0.5)) {   // talking idles: gestures in front, not flung wide
      up.x *= 0.55; up = capDir(up.normalize(), 50);                     // (12-24: Barry's arms out through the counter)
    }
    fore = capBend(up, fore, loco ? STYLE.LOCO_ELBOW_MAX : STYLE.ELBOW_MAX);
    [up, fore] = clearOfBody(up, fore, i === 0 ? -1 : 1);
    aim(t.arms[i], t.root, up);
    t.arms[i].updateMatrixWorld(true);
    aim(t.elbows[i], t.root, fore);
    // legs keep the plain clip: a filtered leg kicked out stiffly (reviewer 12-15, Mia at 9.6 s) and slides the feet
    let thigh = ldir(s, "thigh" + sd, "calf" + sd);
    if (loco) { thigh.x *= 0.5; thigh = capDir(thigh.normalize(), STYLE.LOCO_LEG_MAX); }
    aim(t.legs[i], t.root, thigh);
    let shin = ldir(s, "calf" + sd, "foot" + sd);
    if (loco) shin = capBend(thigh, shin.lerp(thigh, STYLE.LOCO_KNEE).normalize(), 40);
    aim(t.knees[i], t.root, shin);
  });
  t.root.rotation.y = (ch.turn || 0) * Math.PI / 180;
  t.setFace(ch);
  return true;
}
