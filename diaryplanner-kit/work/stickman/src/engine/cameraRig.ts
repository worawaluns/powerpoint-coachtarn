import * as THREE from "three";
import { clamp, lerp, lerpVec3, Vec3Tuple } from "./skeleton3d";

/**
 * Symmetric quintic smootherstep (6t^5 - 15t^4 + 10t^3) for camera glides:
 * zero velocity & zero acceleration at endpoints, smooth ~20-35 frame glides.
 */
export function smootherstep(t: number): number {
  const x = clamp(t, 0, 1);
  return x * x * x * (x * (x * 6 - 15) + 10);
}

/**
 * Continuous exponential push-in toward lookAt target so quiet "hold" shots
 * always breathe forward (0.2% - 0.6% per frame, never dead-still).
 */
export function applyContinuousPush(
  pos: Vec3Tuple,
  look: Vec3Tuple,
  framesElapsed: number,
  ratePerFrame = 0.0032,
): [number, number, number] {
  const factor = Math.pow(1 - ratePerFrame, Math.max(0, framesElapsed));
  return [
    look[0] + (pos[0] - look[0]) * factor,
    look[1] + (pos[1] - look[1]) * factor,
    look[2] + (pos[2] - look[2]) * factor,
  ];
}

export interface CameraState {
  readonly pos: Vec3Tuple;
  readonly look: Vec3Tuple;
  readonly fov: number;
  readonly roll?: number;
  readonly dofFocusTarget?: Vec3Tuple;
  readonly dofFocusRange?: number;
  readonly dofBokehScale?: number;
}

export interface CameraKeyframe {
  readonly frame: number;
  /** Duration of smootherstep glide in frames (ignored if cut = true). */
  readonly glideFrames?: number;
  /** Hard cut on this exact frame (used for reverse OTS / room angle flips). */
  readonly cut?: boolean;
  /** Continuous push-in rate while holding after this keyframe. */
  readonly holdPushRate?: number;
  readonly state: (frame: number) => CameraState;
}

export interface EvaluatedCameraState {
  readonly pos: [number, number, number];
  readonly look: [number, number, number];
  readonly fov: number;
  readonly roll: number;
  readonly dofFocusTarget: [number, number, number];
  readonly dofFocusRange: number;
  readonly dofBokehScale: number;
}

function normalizeCameraState(
  raw: CameraState,
  frame: number,
  keyStartFrame: number,
  pushRate: number,
): EvaluatedCameraState {
  const pushedPos =
    pushRate > 0
      ? applyContinuousPush(raw.pos, raw.look, frame - keyStartFrame, pushRate)
      : ([raw.pos[0], raw.pos[1], raw.pos[2]] as [number, number, number]);
  const focus = raw.dofFocusTarget ?? raw.look;
  return {
    pos: pushedPos,
    look: [raw.look[0], raw.look[1], raw.look[2]],
    fov: raw.fov,
    roll: raw.roll ?? 0,
    dofFocusTarget: [focus[0], focus[1], focus[2]],
    dofFocusRange: raw.dofFocusRange ?? 2.8,
    dofBokehScale: raw.dofBokehScale ?? 0,
  };
}

function mixCameraStates(
  a: EvaluatedCameraState,
  b: EvaluatedCameraState,
  w: number,
): EvaluatedCameraState {
  return {
    pos: lerpVec3(a.pos, b.pos, w),
    look: lerpVec3(a.look, b.look, w),
    fov: lerp(a.fov, b.fov, w),
    roll: lerp(a.roll, b.roll, w),
    dofFocusTarget: lerpVec3(a.dofFocusTarget, b.dofFocusTarget, w),
    dofFocusRange: lerp(a.dofFocusRange, b.dofFocusRange, w),
    dofBokehScale: lerp(a.dofBokehScale, b.dofBokehScale, w),
  };
}

/**
 * Evaluates a multi-keyframe camera timeline with smooth glides,
 * continuous push-ins on holds, beat-matched cuts, Dutch roll, and focus targets.
 */
export function evaluateCameraTimeline(
  keys: readonly CameraKeyframe[],
  frame: number,
): EvaluatedCameraState {
  if (keys.length === 0) {
    return {
      pos: [0, 1.4, 3],
      look: [0, 1.2, 0],
      fov: 44,
      roll: 0,
      dofFocusTarget: [0, 1.2, 0],
      dofFocusRange: 3,
      dofBokehScale: 0,
    };
  }

  let current = normalizeCameraState(
    keys[0].state(frame),
    frame,
    keys[0].frame,
    keys[0].holdPushRate ?? 0,
  );

  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (frame < k.frame) break;
    const nextState = normalizeCameraState(
      k.state(frame),
      frame,
      k.frame,
      k.holdPushRate ?? 0,
    );
    if (k.cut) {
      current = nextState;
    } else {
      const dur = Math.max(1, k.glideFrames ?? 24);
      const u = smootherstep((frame - k.frame) / dur);
      current = mixCameraStates(current, nextState, u);
    }
  }

  return current;
}

/**
 * Applies evaluated camera state synchronously to a Three.js PerspectiveCamera
 * so billboard projections and ThreeCanvas read the exact frame-accurate view matrix.
 */
export function syncEvaluatedCamera(
  camera: THREE.Camera,
  evaluated: EvaluatedCameraState,
  aspectRatio?: number,
): void {
  camera.position.set(evaluated.pos[0], evaluated.pos[1], evaluated.pos[2]);
  if (camera instanceof THREE.PerspectiveCamera) {
    if (aspectRatio !== undefined && aspectRatio > 0) {
      camera.aspect = aspectRatio;
    }
    camera.fov = evaluated.fov;
    camera.near = 0.08;
    camera.far = 140;
    camera.updateProjectionMatrix();
  }
  camera.up.set(0, 1, 0);
  camera.lookAt(evaluated.look[0], evaluated.look[1], evaluated.look[2]);
  if (Math.abs(evaluated.roll) > 1e-5) {
    camera.rotateZ(evaluated.roll);
  }
  camera.updateMatrixWorld();
}
