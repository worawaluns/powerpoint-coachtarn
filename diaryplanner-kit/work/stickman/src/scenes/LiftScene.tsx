import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { Bloom, DepthOfField, EffectComposer, HueSaturation, ToneMapping, Vignette } from "@react-three/postprocessing";
import { ToneMappingMode } from "postprocessing";
import { AbsoluteFill, Audio, continueRender, delayRender, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import track from "../../voice/lift.voice.json";
import { CameraKeyframe, EvaluatedCameraState, evaluateCameraTimeline, syncEvaluatedCamera } from "../engine/cameraRig";
import { Character2D3D, CharacterStyle } from "../engine/char2d3d";
import { applyIdleBlink, blendFace, EMOTION_PRESETS, EmotionName, FaceParams } from "../engine/expressions";
import { Block, canvasTex, Inked, Tube, useDisposable } from "../engine/shapes";
import {
  CharacterProportions,
  clamp,
  DEFAULT_PROPORTIONS,
  lerp,
  lerpVec3,
  smoothstep,
  solveCharacterSkeleton,
  Vec3Tuple,
} from "../engine/skeleton3d";

/**
 * Example story "ลิฟต์ค้าง" (22 s, 1080x1920, 30 fps).
 * Two people think the lift is stuck, confess small secrets, then find that nobody pressed a floor.
 * A sticker on the back wall ("don't forget to press your floor") is seen at the start and pays off at the end.
 * Change the story by editing the cast, the set, the poses, CAMERA and BUBBLES below.
 */
export const LIFT_FRAMES = 660;

const SUN: Vec3Tuple = [0.6, 3.2, 2.4];
const THAI_FONT = "'Leelawadee UI', 'Thonburi', 'Noto Sans Thai', Tahoma, sans-serif";

// ---------------------------------------------------------------- cast
/** Shorter legs and a bigger head than the engine default: reads better in vertical close shots. */
const BODY: CharacterProportions = {
  ...DEFAULT_PROPORTIONS,
  hipHeight: 0.56,
  thighLength: 0.28,
  shinLength: 0.27,
  upperArmLength: 0.3,
  foreArmLength: 0.29,
};
const HIP_Y = 0.56;

const PON: CharacterStyle = {
  outfit: "plainTee",
  shirtColor: "#2f8f86",
  hat: "none",
  hairTone: "dark",
  hasMoustache: false,
  headShape: "square",
  headScale: 1.14,
};
const MIN: CharacterStyle = {
  outfit: "plainTee",
  shirtColor: "#e0607e",
  hat: "none",
  hairTone: "brown",
  hasMoustache: false,
  headShape: "round",
  headScale: 1.12,
};

// ---------------------------------------------------------------- set
const W = 1.25; // half width of the lift car (sized for the big-headed cast, not a real lift)
const D = 1.5; // half depth; the doors are on the +z wall
const H = 2.7;
const WAINSCOT = 1.0;
/** Button panel on the door wall, right of the doors. */
const PANEL: Vec3Tuple = [0.86, 1.28, D - 0.035];

const MUSTARD = "#e2ad48";
const WOOD = "#7a4a2d";
const BRASS = "#d6a23f";

const upperWallTex = (): THREE.CanvasTexture =>
  canvasTex(512, 512, (g) => {
    g.fillStyle = MUSTARD;
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 4; i++) {
      const x = i * 128;
      const grad = g.createLinearGradient(x, 0, x + 128, 0);
      grad.addColorStop(0, "#eab757");
      grad.addColorStop(1, "#d39b3a");
      g.fillStyle = grad;
      g.fillRect(x + 4, 0, 120, 512);
    }
  });

const woodTex = (): THREE.CanvasTexture =>
  canvasTex(512, 256, (g) => {
    g.fillStyle = WOOD;
    g.fillRect(0, 0, 512, 256);
    g.strokeStyle = "#653a22";
    g.lineWidth = 3;
    for (let y = 8; y < 256; y += 14) {
      g.beginPath();
      g.moveTo(0, y);
      for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x * 0.03 + y) * 3);
      g.stroke();
    }
    g.strokeStyle = "#4e2c18";
    g.lineWidth = 6;
    for (let x = 0; x <= 512; x += 128) {
      g.beginPath();
      g.moveTo(x, 0);
      g.lineTo(x, 256);
      g.stroke();
    }
  });

const floorTex = (): THREE.CanvasTexture => {
  const t = canvasTex(256, 256, (g) => {
    for (let i = 0; i < 4; i++)
      for (let j = 0; j < 4; j++) {
        g.fillStyle = (i + j) % 2 === 0 ? "#ece3c8" : "#5f8a6b";
        g.fillRect(i * 64, j * 64, 64, 64);
      }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(2, 2);
  return t;
};

const mirrorTex = (): THREE.CanvasTexture =>
  canvasTex(512, 384, (g) => {
    const grad = g.createLinearGradient(0, 0, 512, 384);
    grad.addColorStop(0, "#c8dbe0");
    grad.addColorStop(1, "#8fb0ba");
    g.fillStyle = grad;
    g.fillRect(0, 0, 512, 384);
    g.fillStyle = "rgba(255,255,255,0.45)";
    for (const [x, w] of [
      [80, 40],
      [150, 14],
      [330, 52],
    ] as const) {
      g.beginPath();
      g.moveTo(x, 0);
      g.lineTo(x + w, 0);
      g.lineTo(x + w - 120, 384);
      g.lineTo(x - 120, 384);
      g.closePath();
      g.fill();
    }
  });

/** Paper sign drawn with Thai text. */
const signTex = (lines: readonly string[], bg: string, fg: string, size: number, frame?: string): (() => THREE.CanvasTexture) => () =>
  canvasTex(512, 360, (g) => {
    g.fillStyle = bg;
    g.fillRect(0, 0, 512, 360);
    if (frame) {
      g.strokeStyle = frame;
      g.lineWidth = 14;
      g.strokeRect(10, 10, 492, 340);
    }
    g.fillStyle = fg;
    g.textAlign = "center";
    g.textBaseline = "middle";
    lines.forEach((line, i) => {
      g.font = `bold ${i === 0 ? size : Math.round(size * 0.62)}px ${THAI_FONT}`;
      g.fillText(line, 256, 180 + (i - (lines.length - 1) / 2) * size * 1.15);
    });
  });

const coffeeTex = (): THREE.CanvasTexture =>
  canvasTex(360, 512, (g) => {
    g.fillStyle = "#24524d";
    g.fillRect(0, 0, 360, 512);
    g.fillStyle = "#f4e7cf";
    g.font = `bold 64px ${THAI_FONT}`;
    g.textAlign = "center";
    g.fillText("กาแฟ", 180, 96);
    g.font = `bold 34px ${THAI_FONT}`;
    g.fillText("ชั้น 1 ซ้ายมือ", 180, 150);
    // cup
    g.fillStyle = "#f4e7cf";
    g.beginPath();
    g.moveTo(100, 220);
    g.lineTo(260, 220);
    g.lineTo(240, 420);
    g.lineTo(120, 420);
    g.closePath();
    g.fill();
    g.fillStyle = "#e2ad48";
    g.fillRect(104, 280, 152, 60);
    g.strokeStyle = "#f4e7cf";
    g.lineWidth = 10;
    for (const x of [150, 185, 220]) {
      g.beginPath();
      g.moveTo(x, 200);
      g.bezierCurveTo(x - 18, 175, x + 18, 160, x, 130);
      g.stroke();
    }
  });

/** A flat textured board with an ink rim, fixed to a wall. */
const Board: React.FC<{
  readonly make: () => THREE.CanvasTexture;
  readonly pos: Vec3Tuple;
  readonly rotY: number;
  readonly size: readonly [number, number];
  readonly roll?: number;
}> = ({ make, pos, rotY, size, roll = 0 }) => {
  const tex = useDisposable(make);
  return <Block pos={pos} rot={[0, rotY, roll]} size={[size[0], size[1], 0.012]} color="#ffffff" map={tex} ink={0.004} />;
};

const PanelDisplay: React.FC<{ readonly floor: string; readonly arrow: boolean }> = ({ floor, arrow }) => {
  const tex = useMemo(
    () =>
      canvasTex(256, 128, (g) => {
        g.fillStyle = "#17151c";
        g.fillRect(0, 0, 256, 128);
        g.fillStyle = "#ff8a3d";
        g.font = "bold 96px sans-serif";
        g.textAlign = "center";
        g.textBaseline = "middle";
        g.fillText(floor, arrow ? 156 : 128, 70);
        if (arrow) {
          g.beginPath();
          g.moveTo(66, 26);
          g.lineTo(100, 76);
          g.lineTo(32, 76);
          g.closePath();
          g.fill();
        }
      }),
    [floor, arrow],
  );
  useEffect(() => () => tex.dispose(), [tex]);
  return <Block pos={[0, 0.3, -0.012]} rot={[0, Math.PI, 0]} size={[0.2, 0.1, 0.01]} color="#ffffff" map={tex} emissive="#ffffff" glow={0.45} ink={0.004} />;
};

const ButtonFace: React.FC<{ readonly n: number; readonly on: boolean; readonly pos: Vec3Tuple }> = ({ n, on, pos }) => {
  const tex = useMemo(
    () =>
      canvasTex(128, 128, (g) => {
        g.fillStyle = BRASS;
        g.fillRect(0, 0, 128, 128);
        g.fillStyle = on ? "#ffd27a" : "#f2ead8";
        g.beginPath();
        g.arc(64, 64, 58, 0, Math.PI * 2);
        g.fill();
        g.fillStyle = on ? "#8a3e00" : "#3a3440";
        g.font = "bold 76px sans-serif";
        g.textAlign = "center";
        g.textBaseline = "middle";
        g.fillText(String(n), 64, 68);
      }),
    [n, on],
  );
  useEffect(() => () => tex.dispose(), [tex]);
  return (
    <Inked
      make={() => new THREE.CylinderGeometry(0.026, 0.026, 0.012, 28).rotateY(-Math.PI / 2).rotateX(Math.PI / 2)}
      pos={pos}
      color="#ffffff"
      map={tex}
      ink={0.003}
      emissive={on ? "#ffb347" : "#000000"}
      glow={on ? 0.9 : 0}
    />
  );
};

/** On the door wall, facing into the car (-z). */
const ButtonPanel: React.FC<{ readonly lit: number | null; readonly floor: string; readonly moving: boolean }> = ({ lit, floor, moving }) => (
  <group position={PANEL}>
    <Block pos={[0, 0, 0]} size={[0.26, 0.78, 0.02]} color={BRASS} ink={0.005} metalness={0.3} roughness={0.35} />
    <PanelDisplay floor={floor} arrow={moving} />
    {[1, 2, 3, 4, 5, 6].map((n, i) => (
      <ButtonFace key={n} n={n} on={lit === n} pos={[i % 2 === 0 ? 0.055 : -0.055, -0.22 + Math.floor(i / 2) * 0.11, -0.014]} />
    ))}
  </group>
);

const GroceryBag: React.FC<{ readonly pos: Vec3Tuple }> = ({ pos }) => (
  <group position={pos}>
    <Block pos={[0, 0.16, 0]} size={[0.24, 0.32, 0.14]} color="#c99a63" ink={0.006} />
    <Tube points={[[-0.06, 0.32, 0.0], [-0.03, 0.4, 0.0], [0.03, 0.4, 0.0], [0.06, 0.32, 0.0]]} radius={0.008} color="#8a6239" />
    {/* spring onions and a baguette poking out */}
    <Tube points={[[0.05, 0.28, 0.02], [0.08, 0.48, 0.03], [0.1, 0.56, 0.02]]} radius={0.012} color="#5aa65a" lit />
    <Tube points={[[-0.05, 0.28, -0.01], [-0.07, 0.52, -0.02]]} radius={0.028} color="#d9a35a" lit />
  </group>
);

const LiftSet: React.FC<{ readonly floor: string; readonly moving: boolean; readonly lit: number | null }> = ({ floor, moving, lit }) => {
  const upper = useDisposable(upperWallTex);
  const wood = useDisposable(woodTex);
  const tiles = useDisposable(floorTex);
  const mirror = useDisposable(mirrorTex);
  const upperH = H - WAINSCOT;
  const upperY = WAINSCOT + upperH / 2;
  return (
    <>
      {/* floor and ceiling */}
      <Block pos={[0, -0.03, 0]} size={[W * 2, 0.06, D * 2]} color="#ffffff" map={tiles} />
      <Block pos={[0, H + 0.03, 0]} size={[W * 2, 0.06, D * 2]} color="#3b3340" />
      {[
        [-0.55, -0.7],
        [0.55, -0.7],
        [-0.55, 0.7],
        [0.55, 0.7],
      ].map(([x, z]) => (
        <Inked key={`${x}${z}`} make={() => new THREE.CylinderGeometry(0.07, 0.07, 0.02, 24)} pos={[x, H - 0.005, z]} color="#fff3d6" emissive="#ffe9b8" glow={2.2} ink={0.004} />
      ))}
      {/* CCTV dome in the back-left corner */}
      <Inked make={() => new THREE.SphereGeometry(0.07, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2).rotateX(Math.PI)} pos={[-W + 0.12, H, -D + 0.12]} color="#1f1c24" metalness={0.2} roughness={0.25} ink={0.004} />

      {/* walls: wood below, mustard above, brass rail between */}
      {[
        { pos: [0, 0, -D] as Vec3Tuple, len: W * 2, rot: 0 },
        { pos: [-W, 0, 0] as Vec3Tuple, len: D * 2, rot: Math.PI / 2 },
        { pos: [W, 0, 0] as Vec3Tuple, len: D * 2, rot: -Math.PI / 2 },
        { pos: [0, 0, D] as Vec3Tuple, len: W * 2, rot: Math.PI },
      ].map((w, i) => (
        <group key={i} position={w.pos} rotation={[0, w.rot, 0]}>
          <Block pos={[0, WAINSCOT / 2, 0]} size={[w.len, WAINSCOT, 0.05]} color="#ffffff" map={wood} />
          <Block pos={[0, upperY, 0]} size={[w.len, upperH, 0.05]} color="#ffffff" map={upper} />
          <Block pos={[0, WAINSCOT, 0.05]} size={[w.len - 0.1, 0.05, 0.05]} color={BRASS} metalness={0.4} roughness={0.3} ink={0.005} />
        </group>
      ))}

      {/* back wall: mirror in a brass frame, handrail, and the planted sticker */}
      <Block pos={[0, 1.78, -D + 0.035]} size={[1.84, 1.14, 0.02]} color={BRASS} />
      <Block pos={[0, 1.78, -D + 0.05]} size={[1.76, 1.06, 0.012]} color="#ffffff" map={mirror} ink={0.003} />
      <Tube points={[[-W + 0.08, 0.86, -D + 0.1], [0, 0.86, -D + 0.1], [W - 0.08, 0.86, -D + 0.1]]} radius={0.02} color={BRASS} lit />
      <Board
        make={signTex(["อย่าลืมกดชั้นนะคะ :)", "ขอบคุณค่ะ"], "#fff6d8", "#c0392b", 52, "#c0392b")}
        pos={[0.66, 1.28, -D + 0.07]}
        rotY={0}
        roll={-0.06}
        size={[0.4, 0.28]}
      />

      {/* left wall: notice; right wall: coffee poster */}
      <Board make={signTex(["ประกาศ", "ลิฟต์ซ่อมเสร็จแล้ว", "ใช้งานได้ปกติ"], "#ffffff", "#2b2633", 72, "#2b2633")} pos={[-W + 0.035, 1.62, -0.55]} rotY={Math.PI / 2} size={[0.42, 0.3]} roll={0.03} />
      <Board make={coffeeTex} pos={[W - 0.035, 1.6, -0.5]} rotY={-Math.PI / 2} size={[0.36, 0.51]} />

      {/* door wall: steel doors, brass frame, button panel */}
      <Block pos={[-0.26, 1.08, D - 0.035]} size={[0.52, 2.16, 0.02]} color="#b8bec6" metalness={0.45} roughness={0.32} ink={0.005} />
      <Block pos={[0.26, 1.08, D - 0.035]} size={[0.52, 2.16, 0.02]} color="#aab1ba" metalness={0.45} roughness={0.32} ink={0.005} />
      <Block pos={[0, 2.19, D - 0.04]} size={[1.16, 0.06, 0.03]} color={BRASS} />
      <ButtonPanel lit={lit} floor={floor} moving={moving} />

      <GroceryBag pos={[-0.95, 0, -0.95]} />
    </>
  );
};

// ---------------------------------------------------------------- acting
type Mood = { readonly at: number; readonly face: EmotionName };

/** Blends to each mood over 8 frames and blinks on its own. */
function moodFace(moods: readonly Mood[], frame: number, blinks: readonly number[]): FaceParams {
  let face = EMOTION_PRESETS[moods[0].face];
  for (let i = 1; i < moods.length; i++) {
    const k = clamp((frame - moods[i].at) / 8, 0, 1);
    if (k > 0) face = blendFace(face, EMOTION_PRESETS[moods[i].face], k);
  }
  return applyIdleBlink(face, frame, blinks);
}

interface Pose {
  readonly hip: Vec3Tuple;
  readonly yaw: number;
  readonly headYaw: number;
  readonly headPitch: number;
  readonly handL: Vec3Tuple;
  readonly handR: Vec3Tuple;
  readonly bob: number;
}

function solve(p: Pose) {
  const [x, y, z] = p.hip;
  const c = Math.cos(p.yaw);
  const s = Math.sin(p.yaw);
  // feet under the hips, turned with the body
  const foot = (side: number): Vec3Tuple => [x + side * 0.085 * c, 0.03, z - side * 0.085 * s];
  return solveCharacterSkeleton({
    hipWorld: [x, y + p.bob, z],
    bodyYaw: p.yaw,
    spinePitch: 0.03,
    headYaw: p.headYaw,
    headPitch: p.headPitch,
    footLWorld: foot(1),
    footRWorld: foot(-1),
    footLYaw: p.yaw,
    footRYaw: p.yaw,
    handLWorld: p.handL,
    handRWorld: p.handR,
    proportions: BODY,
  });
}

/** A hand position from the hips: side +1 is the body's left (+x when facing the doors). */
function hand(hip: Vec3Tuple, yaw: number, side: number, up: number, out: number, fwd: number): Vec3Tuple {
  const c = Math.cos(yaw);
  const s = Math.sin(yaw);
  const lx = side * out;
  return [hip[0] + lx * c + fwd * s, hip[1] + up, hip[2] - lx * s + fwd * c];
}

const PON_HIP: Vec3Tuple = [-0.36, HIP_Y, -0.85];
const MIN_HIP: Vec3Tuple = [0.36, HIP_Y, -0.82];

function ponPose(f: number): Pose {
  const turn = smoothstep(146, 160, f) * (1 - smoothstep(470, 485, f)); // faces Min while they confess
  const watch = smoothstep(8, 16, f) * (1 - smoothstep(40, 48, f));
  const panic = smoothstep(60, 68, f) * (1 - smoothstep(138, 150, f));
  const laugh = smoothstep(586, 594, f);
  const yaw = lerp(0, 0.8, turn);
  let handL = hand(PON_HIP, yaw, 1, -0.1, 0.18, 0.02);
  let handR = hand(PON_HIP, yaw, -1, -0.1, 0.18, 0.02);
  handR = lerpVec3(handR, hand(PON_HIP, yaw, -1, 0.28, 0.04, 0.2), watch);
  handL = lerpVec3(handL, hand(PON_HIP, yaw, 1, 0.3, -0.03, 0.14), panic);
  handR = lerpVec3(handR, hand(PON_HIP, yaw, -1, 0.64, 0.26, 0.06), panic);
  handR = lerpVec3(handR, hand(PON_HIP, yaw, -1, 0.66, 0.16, -0.04), laugh); // scratches the back of his head
  return {
    hip: PON_HIP,
    yaw,
    headYaw: lerp(0, 0.35, turn) + 0.5 * smoothstep(485, 500, f) * (1 - laugh),
    headPitch: watch * 0.25 - smoothstep(26, 32, f) * (1 - smoothstep(52, 58, f)) * 0.35,
    handL,
    handR,
    bob: Math.sin(f * 0.06) * 0.004 + laugh * Math.abs(Math.sin(f * 0.5)) * 0.014,
  };
}

function minPose(f: number): Pose {
  const turn = smoothstep(146, 160, f) * (1 - smoothstep(430, 445, f));
  const step = smoothstep(536, 556, f); // walks to the panel
  const press = smoothstep(556, 564, f) * (1 - smoothstep(570, 578, f));
  const panic = smoothstep(66, 74, f) * (1 - smoothstep(138, 150, f));
  const laugh = smoothstep(588, 596, f);
  const hip = lerpVec3(MIN_HIP, [0.52, HIP_Y, 1.24], step);
  const yaw = lerp(lerp(0, -0.8, turn), 0.6, step) * (1 - laugh) + laugh * -0.5;
  let handL = hand(hip, yaw, 1, -0.1, 0.18, 0.02);
  let handR = hand(hip, yaw, -1, -0.1, 0.18, 0.02);
  handL = lerpVec3(handL, hand(hip, yaw, 1, 0.64, 0.26, 0.06), panic);
  handR = lerpVec3(handR, hand(hip, yaw, -1, 0.3, -0.03, 0.14), panic);
  // pleading hands while confessing
  const plead = smoothstep(160, 172, f) * (1 - smoothstep(255, 265, f));
  handL = lerpVec3(handL, hand(hip, yaw, 1, 0.26, 0.06, 0.18), plead);
  handR = lerpVec3(handR, hand(hip, yaw, -1, 0.26, 0.06, 0.18), plead);
  // arms folded while Pon confesses
  const fold = smoothstep(380, 390, f) * (1 - smoothstep(480, 490, f));
  handL = lerpVec3(handL, hand(hip, yaw, -1, 0.24, 0.08, 0.12), fold);
  handR = lerpVec3(handR, hand(hip, yaw, 1, 0.22, 0.08, 0.13), fold);
  // the press: button 5 (left column, top row)
  const button5: Vec3Tuple = [PANEL[0] + 0.055, PANEL[1] - 0.22 + 0.22, PANEL[2] - 0.03];
  handL = lerpVec3(handL, button5, press);
  return {
    hip,
    yaw,
    headYaw: -0.5 * smoothstep(485, 500, f) * (1 - step),
    headPitch: 0,
    handL,
    handR,
    bob:
      Math.sin(f * 0.05 + 1) * 0.004 +
      Math.abs(Math.sin((f - 536) * 0.45)) * 0.018 * Math.sin(step * Math.PI) +
      laugh * Math.abs(Math.sin(f * 0.5)) * 0.014,
  };
}

const PON_MOODS: readonly Mood[] = [
  { at: 0, face: "neutral" },
  { at: 18, face: "skeptical" },
  { at: 60, face: "surprised" },
  { at: 150, face: "worried" },
  { at: 485, face: "skeptical" },
  { at: 586, face: "happy" },
];
const MIN_MOODS: readonly Mood[] = [
  { at: 0, face: "neutral" },
  { at: 28, face: "curious" },
  { at: 66, face: "surprised" },
  { at: 154, face: "worried" },
  { at: 380, face: "angry" },
  { at: 485, face: "skeptical" },
  { at: 588, face: "happy" },
];

// ---------------------------------------------------------------- camera
// The camera stands inside the car by the doors and looks back at the cast and the mirror.
const TWO: () => { pos: Vec3Tuple; look: Vec3Tuple; fov: number } = () => ({ pos: [0.18, 1.42, 1.44], look: [0.0, 1.12, -0.85], fov: 60 });
const CAMERA: readonly CameraKeyframe[] = [
  { frame: 0, holdPushRate: 0.0011, state: TWO },
  // tighter two-shot as the panic starts
  { frame: 60, glideFrames: 24, holdPushRate: 0.0008, state: () => ({ pos: [0.04, 1.4, 1.3], look: [0.0, 1.2, -0.85], fov: 56 }) },
  // past Pon's shoulder onto Min
  { frame: 150, cut: true, holdPushRate: 0.0012, state: () => ({ pos: [-0.95, 1.38, 0.35], look: [0.36, 1.18, -0.82], fov: 48 }) },
  // past Min's shoulder onto Pon
  { frame: 270, cut: true, holdPushRate: 0.0012, state: () => ({ pos: [0.98, 1.38, 0.38], look: [-0.36, 1.18, -0.85], fov: 48 }) },
  // the reveal: the display still says 1 and no button is lit
  { frame: 390, cut: true, holdPushRate: 0.004, state: () => ({ pos: [0.42, 1.36, 0.42], look: [PANEL[0], PANEL[1] + 0.06, PANEL[2]], fov: 46 }) },
  // both stare at the panel
  { frame: 480, cut: true, holdPushRate: 0.0008, state: TWO },
  // Min walks over and presses 5
  { frame: 540, cut: true, holdPushRate: 0.0012, state: () => ({ pos: [1.08, 1.4, 0.42], look: [0.74, 1.32, 1.46], fov: 50 }) },
  // ding: both laugh, then the camera finds the sticker
  { frame: 584, cut: true, holdPushRate: 0.0006, state: () => ({ pos: [0.1, 1.38, 1.1], look: [0.05, 1.14, -0.8], fov: 54 }) },
  { frame: 622, glideFrames: 22, state: () => ({ pos: [0.62, 1.32, -0.55], look: [0.66, 1.28, -1.5], fov: 46 }) },
];

// ---------------------------------------------------------------- speech bubbles
interface Bubble {
  readonly at: number;
  readonly out: number;
  readonly text: string;
  readonly x: number;
  readonly y: number;
  readonly tailX: number;
}
const BUBBLES: readonly Bubble[] = [
  { at: 66, out: 142, text: "เอ๊ะ… ลิฟต์ค้างเหรอ!?", x: 90, y: 170, tailX: 330 },
  { at: 160, out: 262, text: "ถ้าเราไม่รอด…\nข้าวกล่องในตู้เย็น ฉันกินเองนะ", x: 160, y: 150, tailX: 600 },
  { at: 278, out: 382, text: "ฉันก็ยืมร่มเธอไป…\nแล้วไม่ได้คืน", x: 280, y: 150, tailX: 480 },
  { at: 482, out: 540, text: "…ยังไม่มีใครกดชั้นเลยนี่", x: 300, y: 170, tailX: 720 },
  { at: 588, out: 646, text: "เรื่องเมื่อกี้ ลืมๆ ไปนะ", x: 90, y: 170, tailX: 330 },
];

const Bubbles: React.FC<{ readonly frame: number }> = ({ frame }) => (
  <>
    {BUBBLES.filter((b) => frame >= b.at && frame < b.out).map((b) => {
      const pop = interpolate(frame, [b.at, b.at + 5], [0.85, 1], { extrapolateRight: "clamp" });
      const fade = interpolate(frame, [b.out - 4, b.out], [1, 0], { extrapolateLeft: "clamp" });
      return (
        <div
          key={b.at}
          style={{
            position: "absolute",
            left: b.x,
            top: b.y,
            transform: `scale(${pop}) rotate(-1deg)`,
            transformOrigin: `${b.tailX - b.x}px 100%`,
            opacity: fade,
            background: "#fffdf7",
            border: "7px solid #241620",
            borderRadius: 46,
            padding: "26px 42px",
            boxShadow: "8px 10px 0 rgba(36,22,32,0.35)",
            fontFamily: THAI_FONT,
            fontWeight: 700,
            fontSize: 56,
            lineHeight: 1.35,
            color: "#241620",
            whiteSpace: "pre",
          }}
        >
          {b.text}
          <div
            style={{
              position: "absolute",
              left: b.tailX - b.x - 24,
              bottom: -44,
              width: 0,
              height: 0,
              borderLeft: "24px solid transparent",
              borderRight: "24px solid transparent",
              borderTop: "44px solid #241620",
            }}
          />
        </div>
      );
    })}
  </>
);

/**
 * Spoken lines come from voice/lift.voice.json, written by `npm run voice -- voice/lift.story.json --yes`
 * (free Edge voices by default). Until you make the voice, the file has no lines and the clip is silent.
 */
const VOICE: readonly { readonly at: number; readonly file: string }[] = track.lines;

// ---------------------------------------------------------------- render
/** Draws the scene twice before the frame is taken, so stills and renders are never blank. */
const FrameReady: React.FC<{ readonly frame: number; readonly cam: EvaluatedCameraState; readonly aspect: number }> = ({ frame, cam, aspect }) => {
  const { advance, gl, camera } = useThree();
  useEffect(() => {
    const handle = delayRender(`Lift f${frame}`);
    let tries = 0;
    let done = false;
    let raf = 0;
    const ctx = gl.getContext();
    const px = new Uint8Array(4);
    const step = () => {
      syncEvaluatedCamera(camera, cam, aspect);
      advance(performance.now());
      tries += 1;
      if (tries >= 2) {
        ctx.readPixels(Math.floor(ctx.drawingBufferWidth / 2), Math.floor(ctx.drawingBufferHeight / 2), 1, 1, ctx.RGBA, ctx.UNSIGNED_BYTE, px);
      }
      if ((tries >= 2 && px[3] > 0) || tries > 55) {
        done = true;
        continueRender(handle);
      } else {
        raf = requestAnimationFrame(step);
      }
    };
    step();
    return () => {
      cancelAnimationFrame(raf);
      if (!done) continueRender(handle);
    };
  }, [frame, cam, aspect, advance, gl, camera]);
  return null;
};

const Inner: React.FC<{ readonly frame: number; readonly aspect: number }> = ({ frame, aspect }) => {
  const { camera } = useThree();
  const cam = evaluateCameraTimeline(CAMERA, frame);
  syncEvaluatedCamera(camera, cam, aspect);
  const lit = frame >= 562 ? 5 : null;
  const floor = frame >= 610 ? "2" : "1";
  // focus on whoever the shot is about
  const focus: Vec3Tuple = frame >= 390 && frame < 480 ? PANEL : frame >= 150 && frame < 270 ? [0.36, 1.2, -0.82] : frame >= 270 && frame < 390 ? [-0.36, 1.2, -0.85] : frame >= 540 && frame < 584 ? PANEL : frame >= 622 ? [0.66, 1.28, -1.45] : [0, 1.2, -0.84];
  return (
    <>
      <color attach="background" args={["#2a2430"]} />
      <ambientLight intensity={1.05} color="#fff4e2" />
      <hemisphereLight args={["#fff1d6", "#5b6b84", 0.55]} />
      <pointLight position={[0, H - 0.25, 0]} color="#ffe7bf" intensity={2.2} distance={5} decay={1.3} castShadow shadow-mapSize={[1024, 1024]} shadow-bias={-0.002} />
      <directionalLight position={[0.6, 3.2, 2.4]} intensity={0.9} color="#fff2dc" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-camera-left={-3} shadow-camera-right={3} shadow-camera-top={3} shadow-camera-bottom={-3} />
      <LiftSet floor={floor} moving={frame >= 572} lit={lit} />
      <Character2D3D skeleton={solve(ponPose(frame))} face={moodFace(PON_MOODS, frame, [6, 210, 430])} style={PON} sunDirectionWorld={SUN} frameKey={frame} />
      <Character2D3D skeleton={solve(minPose(frame))} face={moodFace(MIN_MOODS, frame, [12, 110, 340, 520])} style={MIN} sunDirectionWorld={SUN} frameKey={frame} />
      <EffectComposer multisampling={4} frameBufferType={THREE.HalfFloatType}>
        <DepthOfField target={focus} worldFocusRange={1.4} bokehScale={1.6} resolutionScale={0.5} />
        <Bloom luminanceThreshold={1.0} luminanceSmoothing={0.15} intensity={0.5} mipmapBlur radius={0.6} />
        <HueSaturation saturation={-0.04} />
        <ToneMapping mode={ToneMappingMode.NEUTRAL} />
        <Vignette offset={0.32} darkness={0.26} />
      </EffectComposer>
      <FrameReady frame={frame} cam={cam} aspect={aspect} />
    </>
  );
};

export const LiftScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const aspect = width / Math.max(1, height);
  return (
    <AbsoluteFill style={{ backgroundColor: "#2a2430" }}>
      <ThreeCanvas
        width={width}
        height={height}
        shadows="percentage"
        dpr={1}
        gl={{ antialias: true, toneMapping: THREE.NoToneMapping, outputColorSpace: THREE.SRGBColorSpace }}
        camera={{ fov: 50, near: 0.05, far: 60 }}
      >
        <Inner frame={frame} aspect={aspect} />
      </ThreeCanvas>
      <Bubbles frame={frame} />
      {VOICE.map((v) => (
        <Sequence key={v.file} from={v.at} layout="none">
          {/* Edge voices come out near -19 LUFS; 1.4x brings them to about -16 */}
          <Audio src={staticFile(v.file)} volume={1.4} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
