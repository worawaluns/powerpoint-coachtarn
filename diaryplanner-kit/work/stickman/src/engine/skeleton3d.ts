import * as THREE from "three";

export type Vec3Tuple = readonly [number, number, number];

export interface CharacterProportions {
  readonly hipHeight: number;
  readonly spineLength: number;
  readonly neckLength: number;
  readonly headCenterOffset: number;
  readonly shoulderHalfWidth: number;
  readonly shoulderHeightRatio: number;
  readonly upperArmLength: number;
  readonly foreArmLength: number;
  readonly hipHalfWidth: number;
  readonly thighLength: number;
  readonly shinLength: number;
  readonly footLength: number;
}

export const DEFAULT_PROPORTIONS: CharacterProportions = {
  hipHeight: 0.72,
  spineLength: 0.54,
  neckLength: 0.0,
  headCenterOffset: 0.18,
  shoulderHalfWidth: 0.11,
  shoulderHeightRatio: 0.80,
  upperArmLength: 0.34,
  foreArmLength: 0.33,
  hipHalfWidth: 0.095,
  thighLength: 0.37,
  shinLength: 0.37,
  footLength: 0.14,
};

export interface KneelLegTarget {
  readonly kneeWorld: Vec3Tuple;
  readonly ankleWorld: Vec3Tuple;
  readonly toeWorld: Vec3Tuple;
}

export interface CharacterPoseInput {
  readonly hipWorld: Vec3Tuple;
  readonly bodyYaw: number;
  readonly spinePitch?: number;
  readonly spineRoll?: number;
  readonly headYaw: number;
  readonly headPitch?: number;
  readonly headRoll?: number;
  readonly headSquash?: number;
  readonly footLWorld: Vec3Tuple;
  readonly footRWorld: Vec3Tuple;
  readonly footLYaw?: number;
  readonly footRYaw?: number;
  readonly kneelL?: KneelLegTarget;
  readonly kneelR?: KneelLegTarget;
  readonly handLWorld: Vec3Tuple;
  readonly handRWorld: Vec3Tuple;
  readonly elbowPoleL?: Vec3Tuple;
  readonly elbowPoleR?: Vec3Tuple;
  readonly kneePoleL?: Vec3Tuple;
  readonly kneePoleR?: Vec3Tuple;
  readonly proportions?: CharacterProportions;
}

export interface SolvedSkeleton3D {
  readonly hips: THREE.Vector3;
  readonly chest: THREE.Vector3;
  readonly neck: THREE.Vector3;
  readonly head: THREE.Vector3;
  readonly shoulderL: THREE.Vector3;
  readonly elbowL: THREE.Vector3;
  readonly handL: THREE.Vector3;
  readonly shoulderR: THREE.Vector3;
  readonly elbowR: THREE.Vector3;
  readonly handR: THREE.Vector3;
  readonly hipL: THREE.Vector3;
  readonly kneeL: THREE.Vector3;
  readonly footL: THREE.Vector3;
  readonly toeL: THREE.Vector3;
  readonly hipR: THREE.Vector3;
  readonly kneeR: THREE.Vector3;
  readonly footR: THREE.Vector3;
  readonly toeR: THREE.Vector3;
  readonly bodyYaw: number;
  readonly spinePitch: number;
  readonly spineRoll: number;
  readonly headYaw: number;
  readonly headPitch: number;
  readonly headRoll: number;
  readonly headSquash: number;
}

export function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

export function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

export function smoothstep(edge0: number, edge1: number, x: number): number {
  if (edge1 === edge0) return x < edge0 ? 0 : 1;
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

export function easeInOutCubic(t: number): number {
  const c = clamp(t, 0, 1);
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
}

export function lerpVec3(a: Vec3Tuple, b: Vec3Tuple, t: number): [number, number, number] {
  return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
}

export function v3(tuple: Vec3Tuple): THREE.Vector3 {
  return new THREE.Vector3(tuple[0], tuple[1], tuple[2]);
}

/**
 * Analytic 3D two-bone IK solver using law of cosines and a world-space pole direction.
 * Returns [midJoint, clampedEndTarget].
 */
export function solveTwoBoneIK3D(
  origin: THREE.Vector3,
  target: THREE.Vector3,
  len1: number,
  len2: number,
  poleDir: THREE.Vector3,
): readonly [THREE.Vector3, THREE.Vector3] {
  const toTarget = target.clone().sub(origin);
  const rawDist = toTarget.length();
  const minDist = Math.abs(len1 - len2) + 1e-4;
  const maxDist = (len1 + len2) * 0.998;
  const dist = clamp(rawDist, minDist, maxDist);

  const forward =
    rawDist > 1e-6 ? toTarget.clone().divideScalar(rawDist) : new THREE.Vector3(0, -1, 0);

  const clampedEnd = origin.clone().addScaledVector(forward, rawDist <= maxDist ? rawDist : maxDist);

  // Project pole direction onto plane perpendicular to forward
  let bendAxis = poleDir
    .clone()
    .addScaledVector(forward, -poleDir.dot(forward));
  if (bendAxis.lengthSq() < 1e-6) {
    const fallback = Math.abs(forward.y) < 0.9 ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(1, 0, 0);
    bendAxis = fallback.sub(forward.clone().multiplyScalar(fallback.dot(forward)));
  }
  bendAxis.normalize();

  const cosAngle = clamp((len1 * len1 + dist * dist - len2 * len2) / (2 * len1 * dist), -1, 1);
  const sinAngle = Math.sqrt(Math.max(0, 1 - cosAngle * cosAngle));

  const mid = origin
    .clone()
    .addScaledVector(forward, len1 * cosAngle)
    .addScaledVector(bendAxis, len1 * sinAngle);

  return [mid, clampedEnd] as const;
}

/**
 * Solves the full 3D character skeleton for the current frame.
 */
export function solveCharacterSkeleton(input: CharacterPoseInput): SolvedSkeleton3D {
  const p = input.proportions ?? DEFAULT_PROPORTIONS;
  const spinePitch = input.spinePitch ?? 0;
  const spineRoll = input.spineRoll ?? 0;
  const headPitch = input.headPitch ?? 0;
  const headRoll = input.headRoll ?? 0;
  const headSquash = input.headSquash ?? 1;

  const hips = v3(input.hipWorld);

  // Spine basis: Yaw (+Y), then Pitch (local X, leaning forward toward +Z), then Roll (local Z)
  const spineQuat = new THREE.Quaternion().setFromEuler(
    new THREE.Euler(spinePitch, input.bodyYaw, spineRoll, "YXZ"),
  );
  const bodyQuat = new THREE.Quaternion().setFromAxisAngle(
    new THREE.Vector3(0, 1, 0),
    input.bodyYaw,
  );

  const spineUp = new THREE.Vector3(0, 1, 0).applyQuaternion(spineQuat);
  const spineRight = new THREE.Vector3(-1, 0, 0).applyQuaternion(spineQuat);
  const bodyForward = new THREE.Vector3(0, 0, 1).applyQuaternion(bodyQuat);
  const bodyRight = new THREE.Vector3(-1, 0, 0).applyQuaternion(bodyQuat);

  const chest = hips.clone().addScaledVector(spineUp, p.spineLength * 0.52);
  const shoulderCenter = hips
    .clone()
    .addScaledVector(spineUp, p.spineLength * p.shoulderHeightRatio);
  const neck = hips.clone().addScaledVector(spineUp, p.spineLength);

  const headQuat = new THREE.Quaternion().setFromEuler(
    new THREE.Euler(headPitch, input.headYaw, headRoll, "YXZ"),
  );
  const headUp = new THREE.Vector3(0, 1, 0).applyQuaternion(headQuat);
  const head = neck
    .clone()
    .addScaledVector(spineUp, p.neckLength)
    .addScaledVector(headUp, p.headCenterOffset * headSquash);

  // Shoulders (+local X = character's left, -local X = character's right)
  const shoulderL = shoulderCenter
    .clone()
    .addScaledVector(spineRight, -p.shoulderHalfWidth)
    .addScaledVector(bodyForward, 0.03);
  const shoulderR = shoulderCenter
    .clone()
    .addScaledVector(spineRight, p.shoulderHalfWidth)
    .addScaledVector(bodyForward, 0.03);

  const defaultElbowPoleL = bodyForward
    .clone()
    .multiplyScalar(-0.35)
    .addScaledVector(spineRight, -0.9)
    .add(new THREE.Vector3(0, -0.2, 0));
  const defaultElbowPoleR = bodyForward
    .clone()
    .multiplyScalar(-0.35)
    .addScaledVector(spineRight, 0.9)
    .add(new THREE.Vector3(0, -0.2, 0));

  const [elbowL, handL] = solveTwoBoneIK3D(
    shoulderL,
    v3(input.handLWorld),
    p.upperArmLength,
    p.foreArmLength,
    input.elbowPoleL ? v3(input.elbowPoleL) : defaultElbowPoleL,
  );
  const [elbowR, handR] = solveTwoBoneIK3D(
    shoulderR,
    v3(input.handRWorld),
    p.upperArmLength,
    p.foreArmLength,
    input.elbowPoleR ? v3(input.elbowPoleR) : defaultElbowPoleR,
  );

  // Hips & Legs
  const hipL = hips.clone().addScaledVector(bodyRight, -p.hipHalfWidth);
  const hipR = hips.clone().addScaledVector(bodyRight, p.hipHalfWidth);

  const defaultKneePoleL = bodyForward
    .clone()
    .addScaledVector(bodyRight, -0.18)
    .normalize();
  const defaultKneePoleR = bodyForward
    .clone()
    .addScaledVector(bodyRight, 0.18)
    .normalize();

  let kneeL: THREE.Vector3;
  let footL: THREE.Vector3;
  let toeL: THREE.Vector3;
  if (input.kneelL) {
    kneeL = v3(input.kneelL.kneeWorld);
    footL = v3(input.kneelL.ankleWorld);
    toeL = v3(input.kneelL.toeWorld);
  } else {
    const solvedL = solveTwoBoneIK3D(
      hipL,
      v3(input.footLWorld),
      p.thighLength,
      p.shinLength,
      input.kneePoleL ? v3(input.kneePoleL) : defaultKneePoleL,
    );
    kneeL = solvedL[0];
    footL = solvedL[1];
    const yawL = input.footLYaw ?? input.bodyYaw;
    toeL = footL
      .clone()
      .add(new THREE.Vector3(Math.sin(yawL) * p.footLength, 0, Math.cos(yawL) * p.footLength));
  }

  let kneeR: THREE.Vector3;
  let footR: THREE.Vector3;
  let toeR: THREE.Vector3;
  if (input.kneelR) {
    kneeR = v3(input.kneelR.kneeWorld);
    footR = v3(input.kneelR.ankleWorld);
    toeR = v3(input.kneelR.toeWorld);
  } else {
    const solvedR = solveTwoBoneIK3D(
      hipR,
      v3(input.footRWorld),
      p.thighLength,
      p.shinLength,
      input.kneePoleR ? v3(input.kneePoleR) : defaultKneePoleR,
    );
    kneeR = solvedR[0];
    footR = solvedR[1];
    const yawR = input.footRYaw ?? input.bodyYaw;
    toeR = footR
      .clone()
      .add(new THREE.Vector3(Math.sin(yawR) * p.footLength, 0, Math.cos(yawR) * p.footLength));
  }

  return {
    hips,
    chest,
    neck,
    head,
    shoulderL,
    elbowL,
    handL,
    shoulderR,
    elbowR,
    handR,
    hipL,
    kneeL,
    footL,
    toeL,
    hipR,
    kneeR,
    footR,
    toeR,
    bodyYaw: input.bodyYaw,
    spinePitch,
    spineRoll,
    headYaw: input.headYaw,
    headPitch,
    headRoll,
    headSquash,
  };
}

/**
 * Planted-foot step interpolation: holds foot locked on ground during stance,
 * lifts along a parabolic arc only during [startFrame..endFrame]. Zero foot sliding.
 */
export function solvePlantedFoot(
  fromPos: Vec3Tuple,
  toPos: Vec3Tuple,
  frame: number,
  startFrame: number,
  endFrame: number,
  stepLift = 0.11,
): [number, number, number] {
  if (frame <= startFrame) return [fromPos[0], fromPos[1], fromPos[2]];
  if (frame >= endFrame) return [toPos[0], toPos[1], toPos[2]];
  const t = easeInOutCubic((frame - startFrame) / (endFrame - startFrame));
  const arc = Math.sin(Math.PI * clamp((frame - startFrame) / (endFrame - startFrame), 0, 1)) * stepLift;
  return [
    lerp(fromPos[0], toPos[0], t),
    lerp(fromPos[1], toPos[1], t) + arc,
    lerp(fromPos[2], toPos[2], t),
  ];
}
