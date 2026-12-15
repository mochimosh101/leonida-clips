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

// pose one of our toys from a clip sample. Returns false if the clip is missing (caller falls back to pose2).
export function applyClip(t, ch) {
  if (!LIB.ready || !ch.clip) return false;
  let s = sample(ch.clip, ch.clip_t || 0);
  if (!s) return false;
  if (ch.clip2 && (ch.mix || 0) > 0) {
    const s2 = sample(ch.clip2, ch.clip2_t || 0);
    if (s2) {
      const k = Math.min(1, ch.mix);
      for (const n of Object.keys(s.pos)) { s.pos[n].lerp(s2.pos[n], k); s.q[n].slerp(s2.q[n], k); }
    }
  }
  const L = LIB.leftAtNegX ? "_l" : "_r", R = LIB.leftAtNegX ? "_r" : "_l";   // [our index 0 (-x), index 1 (+x)]
  const sides = [L, R];
  const legH = t.legs[0].position.y;
  const k = legH / LIB.hipH;
  // hips: rotation from the pelvis, position from the pelvis (relative to the rig's root bone on the ground)
  const hipQ = delta(s, "pelvis");
  t.body.quaternion.copy(hipQ);
  const p = rot(s.pos.pelvis.clone().sub(LIB.base.pos.pelvis));
  const travel = ch.clip_travel ? 0 : 1;          // keep sideways drift unless Python moves the root itself
  const hipNow = new THREE.Vector3(p.x * k * travel, legH + p.y * k, p.z * k * travel);
  t.body.position.copy(hipNow.sub(new THREE.Vector3(0, legH, 0).applyQuaternion(hipQ)));
  t.body.scale.set(1, 1, 1);
  // waist: spine_03 change relative to the hips
  t.upper.quaternion.copy(hipQ.clone().invert().multiply(delta(s, "spine_03")));
  // head
  const hq = parentQ(t.head, t.root).invert().multiply(delta(s, "Head"));
  t.head.quaternion.copy(hq);
  if (ch.head_yaw) t.head.rotateY(ch.head_yaw * Math.PI / 180);
  t.head.position.y = t.headY ?? 4.0;
  // limbs aim along the bones
  t.root.updateMatrixWorld(true);
  sides.forEach((sd, i) => {
    aim(t.arms[i], t.root, ldir(s, "upperarm" + sd, "lowerarm" + sd));
    aim(t.elbows[i], t.root, ldir(s, "lowerarm" + sd, "hand" + sd));
    aim(t.legs[i], t.root, ldir(s, "thigh" + sd, "calf" + sd));
    aim(t.knees[i], t.root, ldir(s, "calf" + sd, "foot" + sd));
  });
  t.root.rotation.y = (ch.turn || 0) * Math.PI / 180;
  t.setFace(ch);
  return true;
}
