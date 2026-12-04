import { clamp, lerp, smoothstep } from "./skeleton3d";

export type EyeStyle = "dot" | "wide" | "lidded" | "happyArc";
export type MouthStyle = "line" | "openOval" | "teethGrin";

export interface FaceParams {
  readonly browAngleL: number;
  readonly browAngleR: number;
  readonly browRaiseL: number;
  readonly browRaiseR: number;
  readonly eyeStyle: EyeStyle;
  readonly eyeOpen: number;
  readonly eyeScale: number;
  readonly pupilX: number;
  readonly pupilY: number;
  readonly mouthStyle: MouthStyle;
  readonly mouthCurve: number;
  readonly mouthOpen: number;
  readonly mouthWidth: number;
  readonly sweatDrop: number;
  readonly angerVein: number;
  /** -1..1: lifts one corner of a closed mouth (face v2 only). */
  readonly mouthSkew?: number;
  /** Above 0 an open mouth is a round gasp; fades with the mouth, not with the eyes (face v2 only). */
  readonly mouthRound?: number;
}

export type EmotionName =
  | "neutral"
  | "skeptical"
  | "curious"
  | "surprised"
  | "worried"
  | "determined"
  | "angry"
  | "happy";

export const EMOTION_PRESETS: Record<EmotionName, FaceParams> = {
  neutral: {
    browAngleL: 0.04,
    browAngleR: 0.04,
    browRaiseL: 0.0,
    browRaiseR: 0.0,
    eyeStyle: "dot",
    eyeOpen: 1,
    eyeScale: 1,
    pupilX: 0,
    pupilY: 0,
    mouthStyle: "line",
    mouthCurve: 0.08,
    mouthOpen: 0,
    mouthWidth: 0.72,
    sweatDrop: 0,
    angerVein: 0,
  },
  skeptical: {
    browAngleL: 0.16,
    browAngleR: -0.06,
    browRaiseL: -0.18,
    browRaiseR: 0.18,
    eyeStyle: "lidded",
    eyeOpen: 0.88,
    eyeScale: 1.02,
    pupilX: -0.15,
    pupilY: 0.05,
    mouthStyle: "line",
    mouthCurve: -0.12,
    mouthOpen: 0.12,
    mouthWidth: 0.65,
    sweatDrop: 0,
    angerVein: 0,
  },
  curious: {
    browAngleL: -0.1,
    browAngleR: -0.04,
    browRaiseL: 0.25,
    browRaiseR: 0.12,
    eyeStyle: "dot",
    eyeOpen: 1,
    eyeScale: 1.06,
    pupilX: 0.15,
    pupilY: 0.2,
    mouthStyle: "openOval",
    mouthCurve: 0,
    mouthOpen: 0.36,
    mouthWidth: 0.68,
    sweatDrop: 0,
    angerVein: 0,
  },
  surprised: {
    browAngleL: -0.18,
    browAngleR: -0.18,
    browRaiseL: 0.52,
    browRaiseR: 0.52,
    eyeStyle: "wide",
    eyeOpen: 1,
    eyeScale: 1.18,
    pupilX: 0,
    pupilY: 0.12,
    mouthStyle: "openOval",
    mouthCurve: -0.1,
    mouthOpen: 0.86,
    mouthRound: 1,
    mouthWidth: 0.84,
    sweatDrop: 1,
    angerVein: 0,
  },
  worried: {
    browAngleL: -0.34,
    browAngleR: -0.34,
    browRaiseL: 0.28,
    browRaiseR: 0.28,
    eyeStyle: "wide",
    eyeOpen: 0.94,
    eyeScale: 1.1,
    pupilX: 0.1,
    pupilY: 0.18,
    mouthStyle: "openOval",
    mouthCurve: -0.45,
    mouthOpen: 0.42,
    mouthRound: 1,
    mouthWidth: 0.78,
    sweatDrop: 0.85,
    angerVein: 0,
  },
  determined: {
    browAngleL: 0.32,
    browAngleR: 0.32,
    browRaiseL: -0.22,
    browRaiseR: -0.22,
    eyeStyle: "dot",
    eyeOpen: 1,
    eyeScale: 0.96,
    pupilX: -0.2,
    pupilY: 0.18,
    mouthStyle: "line",
    mouthCurve: -0.05,
    mouthOpen: 0,
    mouthWidth: 0.92,
    sweatDrop: 0,
    angerVein: 0,
  },
  angry: {
    browAngleL: 0.48,
    browAngleR: 0.48,
    browRaiseL: -0.34,
    browRaiseR: -0.34,
    eyeStyle: "lidded",
    eyeOpen: 0.84,
    eyeScale: 1.05,
    pupilX: 0,
    pupilY: 0,
    mouthStyle: "teethGrin",
    mouthCurve: -0.35,
    mouthOpen: 0.72,
    mouthWidth: 0.96,
    sweatDrop: 0,
    angerVein: 1,
  },
  happy: {
    browAngleL: -0.12,
    browAngleR: -0.12,
    browRaiseL: 0.25,
    browRaiseR: 0.25,
    eyeStyle: "happyArc",
    eyeOpen: 1,
    eyeScale: 1,
    pupilX: 0,
    pupilY: 0,
    mouthStyle: "line",
    mouthCurve: 0.65,
    mouthOpen: 0.15,
    mouthWidth: 0.85,
    sweatDrop: 0,
    angerVein: 0,
  },
};

/**
 * Blends any two parametric face states so mixed emotions (e.g. surprised + worried)
 * work seamlessly without pre-drawn face sheets.
 */
export function blendFace(a: FaceParams, b: FaceParams, weight: number): FaceParams {
  const t = clamp(weight, 0, 1);
  return {
    browAngleL: lerp(a.browAngleL, b.browAngleL, t),
    browAngleR: lerp(a.browAngleR, b.browAngleR, t),
    browRaiseL: lerp(a.browRaiseL, b.browRaiseL, t),
    browRaiseR: lerp(a.browRaiseR, b.browRaiseR, t),
    eyeStyle: t < 0.5 ? a.eyeStyle : b.eyeStyle,
    eyeOpen: lerp(a.eyeOpen, b.eyeOpen, t),
    eyeScale: lerp(a.eyeScale, b.eyeScale, t),
    pupilX: lerp(a.pupilX, b.pupilX, t),
    pupilY: lerp(a.pupilY, b.pupilY, t),
    mouthStyle: t < 0.5 ? a.mouthStyle : b.mouthStyle,
    mouthCurve: lerp(a.mouthCurve, b.mouthCurve, t),
    mouthOpen: lerp(a.mouthOpen, b.mouthOpen, t),
    mouthWidth: lerp(a.mouthWidth, b.mouthWidth, t),
    sweatDrop: lerp(a.sweatDrop, b.sweatDrop, t),
    angerVein: lerp(a.angerVein, b.angerVein, t),
    mouthSkew: lerp(a.mouthSkew ?? 0, b.mouthSkew ?? 0, t),
    mouthRound: lerp(a.mouthRound ?? 0, b.mouthRound ?? 0, t),
  };
}

export interface StaggeredTransitionResult {
  readonly face: FaceParams;
  readonly headSquash: number;
}

/**
 * 10-frame staggered expression transition:
 * - Frames 0..5: Eyebrows lead first
 * - Frames 2..6.5: Eye style switch is hidden inside a rapid blink (eyes shut at f=4.2)
 * - Frames 4..10: Mouth follows after brows
 * - Subtle head squash-and-bounce accompanies the blink & reveal.
 */
export function transitionEmotion10Frames(
  from: FaceParams,
  to: FaceParams,
  localFrame: number,
  durationFrames = 10,
): StaggeredTransitionResult {
  const f = clamp(localFrame, 0, durationFrames);
  const scale = 10 / Math.max(1, durationFrames);
  const u = f * scale; // normalized to 0..10 timeline

  // 1. Brows move first (0 -> 5.2)
  const tBrow = smoothstep(0, 5.2, u);

  // 2. Eye switch hidden inside a blink (2.0 -> 4.2 close, swap at 4.2, 4.2 -> 6.8 open)
  const needsEyeSwap = from.eyeStyle !== to.eyeStyle;
  let eyeStyle: EyeStyle;
  let eyeOpen: number;
  const baseOpen = lerp(from.eyeOpen, to.eyeOpen, smoothstep(2, 7, u));
  if (needsEyeSwap) {
    if (u < 4.2) {
      eyeStyle = from.eyeStyle;
      eyeOpen = from.eyeOpen * (1 - smoothstep(1.8, 4.1, u));
    } else {
      eyeStyle = to.eyeStyle;
      eyeOpen = to.eyeOpen * smoothstep(4.3, 6.8, u);
    }
  } else {
    eyeStyle = to.eyeStyle;
    const microBlink = 1 - 0.85 * Math.exp(-Math.pow((u - 4.2) / 1.1, 2));
    eyeOpen = baseOpen * microBlink;
  }

  // 3. Mouth lags behind brows (4.2 -> 9.6)
  const tMouth = smoothstep(4.2, 9.6, u);
  const tExtras = smoothstep(5.5, 9.5, u);

  // 4. Head squash at blink midpoint (u ~ 4.2) + upward bounce at reveal (u ~ 7.4)
  const squashDip = -0.065 * Math.exp(-Math.pow((u - 4.0) / 1.5, 2));
  const bouncePeak = 0.052 * Math.exp(-Math.pow((u - 7.3) / 1.6, 2));
  const headSquash = 1 + squashDip + bouncePeak;

  return {
    face: {
      browAngleL: lerp(from.browAngleL, to.browAngleL, tBrow),
      browAngleR: lerp(from.browAngleR, to.browAngleR, tBrow),
      browRaiseL: lerp(from.browRaiseL, to.browRaiseL, tBrow),
      browRaiseR: lerp(from.browRaiseR, to.browRaiseR, tBrow),
      eyeStyle,
      eyeOpen: clamp(eyeOpen, 0, 1),
      eyeScale: lerp(from.eyeScale, to.eyeScale, smoothstep(3, 7.5, u)),
      pupilX: lerp(from.pupilX, to.pupilX, smoothstep(2.5, 7.5, u)),
      pupilY: lerp(from.pupilY, to.pupilY, smoothstep(2.5, 7.5, u)),
      mouthStyle: tMouth < 0.35 ? from.mouthStyle : to.mouthStyle,
      mouthCurve: lerp(from.mouthCurve, to.mouthCurve, tMouth),
      mouthOpen: lerp(from.mouthOpen, to.mouthOpen, tMouth),
      mouthWidth: lerp(from.mouthWidth, to.mouthWidth, tMouth),
      sweatDrop: lerp(from.sweatDrop, to.sweatDrop, tExtras),
      angerVein: lerp(from.angerVein, to.angerVein, tExtras),
      mouthSkew: lerp(from.mouthSkew ?? 0, to.mouthSkew ?? 0, tMouth),
      mouthRound: lerp(from.mouthRound ?? 0, to.mouthRound ?? 0, tMouth),
    },
    headSquash,
  };
}

/**
 * Adds natural periodic blinking on idle/hold frames without interfering with active transitions.
 */
export function applyIdleBlink(face: FaceParams, frame: number, blinkFrames: readonly number[]): FaceParams {
  let factor = 1;
  for (const bf of blinkFrames) {
    const d = Math.abs(frame - bf);
    if (d < 2.6) {
      factor = Math.min(factor, smoothstep(0.4, 2.6, d));
    }
  }
  if (factor >= 0.999) return face;
  return {
    ...face,
    eyeOpen: face.eyeOpen * factor,
  };
}
