import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { Bloom, DepthOfField, EffectComposer, HueSaturation, ToneMapping, Vignette } from "@react-three/postprocessing";
import { ToneMappingMode } from "postprocessing";
import { AbsoluteFill, Audio, continueRender, delayRender, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import story from "../../voice/badday.story.json";
import { CameraKeyframe, EvaluatedCameraState, evaluateCameraTimeline, syncEvaluatedCamera } from "../engine/cameraRig";
import { Character2D3D, CharacterStyle, HairDrawer } from "../engine/char2d3d";
import { applyIdleBlink, blendFace, EMOTION_PRESETS, EmotionName, FaceParams } from "../engine/expressions";
import { Block, canvasTex, Inked, Tube, useDisposable } from "../engine/shapes";
import { CharacterProportions, clamp, DEFAULT_PROPORTIONS, lerp, lerpVec3, smoothstep, solveCharacterSkeleton, Vec3Tuple } from "../engine/skeleton3d";

/**
 * Diary Planner, 8 Dec 2026: "วันแย่ๆ ทุกคนก็เจอ พรุ่งนี้คือวันใหม่" (63.6 s, 1080x1920, 30 fps).
 * Narrated (no dialogue): it plays the finished Dec 8 voice + music + SFX mix (public/dp/mix08.wav) and acts to the
 * line timings in voice/badday.story.json. One room: a desk in front of a window (rain at night, sun in the morning),
 * a bed on the left, a neighbour's window across the street. Script table: story/badday.md.
 * Subtitles are burned in afterwards (see story/badday.md), so nothing here sits in the bottom subtitle band.
 */
export const BADDAY_FRAMES = 1908;

const S = (s: number) => Math.round(s * 30);
const UI_FONT = "'LINE Seed Sans TH', 'Loma', sans-serif";
const HAND_FONT = "'Kaitoon', 'LINE Seed Sans TH', 'Loma', sans-serif";

// shots (first frame of each)
const SH = {
  window: 0,
  desk: 90,
  bed: 226,
  bubble: 309,
  neighbour: 434,
  floor: 552,
  letGo: 642,
  notes: 732,
  nine: 930,
  jar: 1041,
  write: 1158,
  goodPage: 1265,
  dinner: 1371,
  close: 1482,
  sleep: 1518,
  morning: 1554,
  card: 1608,
  logo: 1722,
} as const;
const MORNING = SH.morning;
const LAMP_OFF = 1508;

// ---------------------------------------------------------------- palette (Diary Planner: cream, mustard, navy)
const CREAM = "#f6ead0";
const MUSTARD = "#e2ad48";
const NAVY = "#2c3a5e";
const INKC = "#241620";

// ---------------------------------------------------------------- cast
const BODY: CharacterProportions = {
  ...DEFAULT_PROPORTIONS,
  hipHeight: 0.56,
  thighLength: 0.28,
  shinLength: 0.27,
  upperArmLength: 0.3,
  foreArmLength: 0.29,
};
const HIP_Y = 0.56;

/** Shoulder-length bob with a side-swept fringe. */
const bobHair: HairDrawer = (pen) => {
  const { ctx, cx, cy, rx, ry, faceX, back, ink } = pen;
  const col = pen.style.hatColor ?? pen.hairColour;
  ctx.fillStyle = col;
  ctx.strokeStyle = ink;
  ctx.lineWidth = 10;
  ctx.lineJoin = "round";
  if (back) {
    ctx.beginPath();
    ctx.moveTo(cx - rx * 1.02, cy - ry * 0.1);
    ctx.quadraticCurveTo(cx - rx * 1.1, cy + ry * 0.75, cx - rx * 0.6, cy + ry * 0.82);
    ctx.lineTo(cx + rx * 0.6, cy + ry * 0.82);
    ctx.quadraticCurveTo(cx + rx * 1.1, cy + ry * 0.75, cx + rx * 1.02, cy - ry * 0.1);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    return;
  }
  const off = (faceX - cx) / rx; // -1..1 how far the face is turned
  const inL = faceX - rx * (0.78 - 0.25 * Math.max(0, off)); // inner edges follow the face
  const inR = faceX + rx * (0.78 - 0.25 * Math.max(0, -off));
  ctx.beginPath();
  ctx.moveTo(cx - rx * 1.06, cy + ry * 0.58);
  ctx.bezierCurveTo(cx - rx * 1.2, cy - ry * 0.2, cx - rx * 1.12, cy - ry * 1.22, cx, cy - ry * 1.12);
  ctx.bezierCurveTo(cx + rx * 1.12, cy - ry * 1.22, cx + rx * 1.2, cy - ry * 0.2, cx + rx * 1.06, cy + ry * 0.58);
  ctx.quadraticCurveTo(cx + rx * 0.95, cy + ry * 0.66, Math.min(inR + rx * 0.08, cx + rx * 0.9), cy + ry * 0.56);
  ctx.quadraticCurveTo(inR + rx * 0.02, cy, inR - rx * 0.04, cy - ry * 0.42);
  // fringe swept to one side
  ctx.quadraticCurveTo(faceX + rx * 0.35, cy - ry * 0.58, faceX - rx * 0.05, cy - ry * 0.46);
  ctx.quadraticCurveTo(faceX - rx * 0.4, cy - ry * 0.4, inL + rx * 0.04, cy - ry * 0.56);
  ctx.quadraticCurveTo(inL - rx * 0.02, cy, Math.max(inL - rx * 0.08, cx - rx * 0.9), cy + ry * 0.56);
  ctx.quadraticCurveTo(cx - rx * 0.95, cy + ry * 0.66, cx - rx * 1.06, cy + ry * 0.58);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
  // a mustard clip
  ctx.fillStyle = MUSTARD;
  ctx.lineWidth = 6;
  ctx.beginPath();
  ctx.ellipse(faceX + rx * 0.5, cy - ry * 0.62, 26, 12, 0.5, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();
};

/** Short tousled crop for the neighbour. */
const cropHair: HairDrawer = (pen) => {
  const { ctx, cx, cy, rx, ry, faceX, back, ink } = pen;
  if (back) return;
  ctx.fillStyle = pen.hairColour;
  ctx.strokeStyle = ink;
  ctx.lineWidth = 10;
  ctx.lineJoin = "round";
  ctx.beginPath();
  ctx.moveTo(cx - rx * 1.0, cy - ry * 0.2);
  ctx.bezierCurveTo(cx - rx * 1.06, cy - ry * 1.2, cx + rx * 1.06, cy - ry * 1.2, cx + rx * 1.0, cy - ry * 0.2);
  for (let i = 0; i <= 5; i++) {
    const x = cx + rx * 0.95 - (i * rx * 1.9) / 5 + (faceX - cx) * 0.3;
    ctx.lineTo(x, cy - ry * (i % 2 === 0 ? 0.62 : 0.48));
  }
  ctx.closePath();
  ctx.fill();
  ctx.stroke();
};

const MAY: CharacterStyle = {
  outfit: "plainTee",
  shirtColor: MUSTARD,
  hat: bobHair,
  hatColor: "#2a2340",
  hairTone: "dark",
  hasMoustache: false,
  headShape: "round",
  headScale: 1.12,
};
const NEIGHBOUR: CharacterStyle = {
  outfit: "plainTee",
  shirtColor: "#4f6fa8",
  hat: cropHair,
  hairTone: "chestnut",
  hasMoustache: false,
  headShape: "square",
  headScale: 1.1,
};

// ---------------------------------------------------------------- set
const RW = 2.2; // half width of the room
const RD = 1.6; // half depth; the window wall is z = -RD
const RH = 2.8;
const WIN = { x0: -0.78, x1: 0.78, y0: 1.0, y1: 2.32 };
const DESK = { x0: -0.72, x1: 0.72, z0: -0.62, z1: 0.04, top: 0.74 };
const BED = { x0: -2.15, x1: -1.0, z0: -1.6, z1: 0.45, top: 0.46 };
const LAMP: Vec3Tuple = [0.5, 1.18, -0.42];
const NOTE: Vec3Tuple = [-0.02, DESK.top + 0.012, -0.24];
const STREET = -5.2; // the building across the street

const wallTex = (): THREE.CanvasTexture =>
  canvasTex(512, 512, (g) => {
    g.fillStyle = CREAM;
    g.fillRect(0, 0, 512, 512);
    g.fillStyle = "rgba(226,173,72,0.18)";
    for (let x = 0; x < 512; x += 64) g.fillRect(x, 0, 22, 512);
  });

const floorTex = (): THREE.CanvasTexture => {
  const t = canvasTex(256, 256, (g) => {
    g.fillStyle = "#c99a68";
    g.fillRect(0, 0, 256, 256);
    g.strokeStyle = "#a87a4e";
    g.lineWidth = 4;
    for (let y = 0; y <= 256; y += 32) {
      g.beginPath();
      g.moveTo(0, y);
      g.lineTo(256, y);
      g.stroke();
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(3, 3);
  return t;
};

const rugTex = (): THREE.CanvasTexture =>
  canvasTex(256, 256, (g) => {
    g.fillStyle = MUSTARD;
    g.fillRect(0, 0, 256, 256);
    g.strokeStyle = CREAM;
    g.lineWidth = 10;
    g.strokeRect(18, 18, 220, 220);
    g.strokeStyle = NAVY;
    g.lineWidth = 6;
    g.strokeRect(40, 40, 176, 176);
  });

const skyTex = (morning: boolean) => (): THREE.CanvasTexture =>
  canvasTex(512, 512, (g) => {
    const grad = g.createLinearGradient(0, 0, 0, 512);
    if (morning) {
      grad.addColorStop(0, "#9fd0ee");
      grad.addColorStop(0.7, "#f8dca6");
      grad.addColorStop(1, "#fbe9c4");
    } else {
      grad.addColorStop(0, "#141c33");
      grad.addColorStop(1, "#2d3a5c");
    }
    g.fillStyle = grad;
    g.fillRect(0, 0, 512, 512);
    g.fillStyle = morning ? "#fff3cf" : "#f1e6c4";
    g.beginPath();
    g.arc(390, 120, morning ? 54 : 34, 0, Math.PI * 2);
    g.fill();
    if (!morning) {
      g.fillStyle = "#141c33";
      g.beginPath();
      g.arc(404, 110, 30, 0, Math.PI * 2);
      g.fill();
    }
  });

const rainTex = (): THREE.CanvasTexture => {
  const t = canvasTex(256, 512, (g) => {
    g.clearRect(0, 0, 256, 512);
    g.strokeStyle = "rgba(205,220,245,0.7)";
    g.lineWidth = 3;
    let s = 7;
    const r = () => {
      s = (s * 9301 + 49297) % 233280;
      return s / 233280;
    };
    for (let i = 0; i < 70; i++) {
      const x = r() * 256;
      const y = r() * 512;
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x - 6, y + 34 + r() * 30);
      g.stroke();
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
};

/** Grey scribbled worry cloud with an ink rim (transparent). */
const cloudTex = (seed: number) => (): THREE.CanvasTexture =>
  canvasTex(512, 360, (g) => {
    g.clearRect(0, 0, 512, 360);
    const bumps: [number, number, number][] = [
      [140, 210, 90],
      [250, 160, 115],
      [370, 205, 92],
      [200, 250, 80],
      [320, 255, 82],
    ];
    const path = () => {
      g.beginPath();
      for (const [x, y, r] of bumps) {
        g.moveTo(x + r, y);
        g.arc(x, y, r, 0, Math.PI * 2);
      }
    };
    g.lineWidth = 22;
    g.strokeStyle = INKC;
    path();
    g.stroke();
    g.fillStyle = "#8d8f9e";
    path();
    g.fill();
    // scribble inside
    g.save();
    path();
    g.clip();
    g.strokeStyle = "rgba(60,58,76,0.55)";
    g.lineWidth = 6;
    let s = seed;
    const r = () => {
      s = (s * 9301 + 49297) % 233280;
      return s / 233280;
    };
    g.beginPath();
    g.moveTo(120, 200);
    for (let i = 0; i < 26; i++) g.lineTo(90 + r() * 330, 120 + r() * 200);
    g.stroke();
    g.restore();
  });

const heartTex = (): THREE.CanvasTexture =>
  canvasTex(256, 256, (g) => {
    g.clearRect(0, 0, 256, 256);
    g.beginPath();
    g.moveTo(128, 214);
    g.bezierCurveTo(20, 140, 30, 40, 128, 84);
    g.bezierCurveTo(226, 40, 236, 140, 128, 214);
    g.closePath();
    g.lineWidth = 16;
    g.strokeStyle = INKC;
    g.stroke();
    g.fillStyle = "#f2a64b";
    g.fill();
  });

const steamTex = (): THREE.CanvasTexture =>
  canvasTex(128, 256, (g) => {
    g.clearRect(0, 0, 128, 256);
    g.strokeStyle = "rgba(255,255,255,0.85)";
    g.lineWidth = 10;
    g.lineCap = "round";
    for (const x of [40, 88]) {
      g.beginPath();
      g.moveTo(x, 240);
      g.bezierCurveTo(x - 30, 180, x + 30, 120, x, 20);
      g.stroke();
    }
  });

const zzzTex = (): THREE.CanvasTexture =>
  canvasTex(256, 256, (g) => {
    g.clearRect(0, 0, 256, 256);
    g.fillStyle = "#f6ead0";
    g.strokeStyle = INKC;
    g.lineWidth = 8;
    g.font = `bold 110px ${UI_FONT}`;
    g.textAlign = "center";
    g.strokeText("z", 90, 190);
    g.fillText("z", 90, 190);
    g.font = `bold 76px ${UI_FONT}`;
    g.strokeText("z", 180, 100);
    g.fillText("z", 180, 100);
  });

/** A picture that always faces the camera. */
const Sticker: React.FC<{ readonly make: () => THREE.CanvasTexture; readonly pos: Vec3Tuple; readonly scale: readonly [number, number]; readonly opacity?: number }> = ({
  make,
  pos,
  scale,
  opacity = 1,
}) => {
  const tex = useDisposable(make);
  if (opacity <= 0.001) return null;
  return (
    <sprite position={pos as unknown as THREE.Vector3Tuple} scale={[scale[0], scale[1], 1]}>
      <spriteMaterial map={tex} transparent opacity={opacity} depthWrite={false} toneMapped={false} />
    </sprite>
  );
};

/** A flat textured board with an ink rim. */
const Board: React.FC<{
  readonly tex: THREE.Texture;
  readonly pos: Vec3Tuple;
  readonly rot?: Vec3Tuple;
  readonly size: readonly [number, number];
  readonly glow?: number;
}> = ({ tex, pos, rot = [0, 0, 0], size, glow = 0 }) => (
  <Block pos={pos} rot={rot} size={[size[0], size[1], 0.012]} color="#ffffff" map={tex} emissive={glow ? "#ffffff" : undefined} glow={glow} ink={0.004} />
);

/** A texture that is redrawn whenever `key` changes (for notebook pages and screens). */
function useLiveTex(w: number, h: number, key: string, draw: (g: CanvasRenderingContext2D) => void): THREE.CanvasTexture {
  const tex = useMemo(() => canvasTex(w, h, draw), [key]);
  useEffect(() => () => tex.dispose(), [tex]);
  return tex;
}

// ---- notebook pages
const WORRIES = ["งานส่งไม่ทัน", "แผนพังหมดเลย", "เขาไม่เข้าใจเรา", "พรุ่งนี้แย่อีกไหม"];
const GOOD = ["ข้าวเย็นอร่อย", "เพื่อนทักมาถาม"];

function drawPage(g: CanvasRenderingContext2D, worries: number, ticks: number, good: number, underline: number) {
  g.fillStyle = "#fffaf0";
  g.fillRect(0, 0, 1024, 720);
  g.strokeStyle = "#b9cfe6";
  g.lineWidth = 3;
  for (let y = 120; y < 720; y += 74) {
    g.beginPath();
    g.moveTo(40, y);
    g.lineTo(984, y);
    g.stroke();
  }
  g.strokeStyle = "#e3a1a1";
  g.beginPath();
  g.moveTo(110, 0);
  g.lineTo(110, 720);
  g.stroke();
  // spine shadow in the middle
  const sp = g.createLinearGradient(480, 0, 544, 0);
  sp.addColorStop(0, "rgba(0,0,0,0)");
  sp.addColorStop(0.5, "rgba(80,60,40,0.22)");
  sp.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = sp;
  g.fillRect(480, 0, 64, 720);
  g.fillStyle = "#3a2b4a";
  g.textBaseline = "alphabetic";
  g.font = `bold 46px ${HAND_FONT}`;
  g.fillText("เรื่องที่กังวล", 130, 100);
  g.font = `44px ${HAND_FONT}`;
  for (let i = 0; i < Math.min(worries, WORRIES.length); i++) g.fillText(WORRIES[i], 130, 180 + i * 74);
  // ticks: drawn check marks with a short note
  g.strokeStyle = "#2f8f6a";
  g.lineWidth = 7;
  g.lineCap = "round";
  for (let i = 0; i < Math.min(ticks, WORRIES.length); i++) {
    const y = 166 + i * 74;
    g.beginPath();
    g.moveTo(420, y - 10);
    g.lineTo(436, y + 6);
    g.lineTo(466, y - 30);
    g.stroke();
  }
  // right page: the good thing
  if (good > 0) {
    g.fillStyle = "#3a2b4a";
    g.font = `bold 46px ${HAND_FONT}`;
    g.fillText("วันนี้ยังดีอยู่", 580, 100);
    if (underline > 0) {
      g.strokeStyle = MUSTARD;
      g.lineWidth = 12;
      g.beginPath();
      g.moveTo(574, 118);
      g.lineTo(574 + 300 * underline, 114);
      g.stroke();
    }
    g.font = `44px ${HAND_FONT}`;
    for (let i = 0; i < Math.min(good - 1, GOOD.length); i++) g.fillText(GOOD[i], 600, 180 + i * 74);
  }
}

function drawPhone(g: CanvasRenderingContext2D, mode: "off" | "sad" | "friend") {
  g.fillStyle = mode === "off" ? "#1c1b26" : "#f3efe6";
  g.fillRect(0, 0, 256, 512);
  if (mode === "off") return;
  g.fillStyle = mode === "sad" ? "#cfd3dc" : "#ffe1a6";
  g.beginPath();
  g.roundRect(24, 150, 208, 120, 26);
  g.fill();
  g.fillStyle = INKC;
  g.font = `bold 40px ${UI_FONT}`;
  g.fillText(mode === "sad" ? "คิดมากไป" : "เป็นไงบ้าง", 40, 222);
  if (mode === "sad") {
    g.font = `28px ${UI_FONT}`;
    g.fillStyle = "#7a7f8e";
    g.fillText("อ่านแล้ว", 150, 300);
  } else {
    g.fillStyle = "#e86a5a";
    g.beginPath();
    g.moveTo(128, 400);
    g.bezierCurveTo(70, 360, 80, 310, 128, 330);
    g.bezierCurveTo(176, 310, 186, 360, 128, 400);
    g.fill();
  }
}

function drawLaptop(g: CanvasRenderingContext2D, stuck: boolean, f: number) {
  g.fillStyle = "#dfe8f2";
  g.fillRect(0, 0, 512, 320);
  g.fillStyle = "#9fb3c9";
  for (let i = 0; i < 5; i++) g.fillRect(40, 40 + i * 44, 260 - i * 30, 18);
  if (stuck) {
    g.strokeStyle = "#d2544a";
    g.lineWidth = 16;
    g.lineCap = "round";
    const a = (f * 0.25) % (Math.PI * 2);
    g.beginPath();
    g.arc(390, 150, 50, a, a + 4.4);
    g.stroke();
  }
}

/** The big number card May holds up. */
function drawNine(g: CanvasRenderingContext2D, second: boolean) {
  g.fillStyle = "#c8754a";
  g.fillRect(0, 0, 640, 480);
  g.strokeStyle = CREAM;
  g.lineWidth = 12;
  g.strokeRect(18, 18, 604, 444);
  g.fillStyle = "#fff6e3";
  g.textAlign = "center";
  g.font = `bold 190px ${UI_FONT}`;
  g.fillText("9 ใน 10", 320, second ? 236 : 300);
  if (second) {
    g.fillStyle = "#fff6e3";
    g.beginPath();
    g.roundRect(60, 290, 520, 120, 60);
    g.fill();
    g.fillStyle = "#7a3a20";
    g.font = `bold 62px ${UI_FONT}`;
    g.fillText("ไม่ได้เกิดขึ้นจริง", 320, 372);
  }
}

const Lamp: React.FC<{ readonly on: boolean }> = ({ on }) => (
  <group position={[LAMP[0], DESK.top, LAMP[2]]}>
    <Inked make={() => new THREE.CylinderGeometry(0.09, 0.1, 0.03, 24)} pos={[0, 0.015, 0]} color={NAVY} ink={0.004} />
    <Tube points={[[0, 0.02, 0], [0.02, 0.22, 0], [-0.05, 0.38, 0]]} radius={0.012} color={NAVY} lit />
    <Inked
      make={() => new THREE.CylinderGeometry(0.06, 0.13, 0.14, 24, 1, true)}
      pos={[-0.07, 0.41, 0]}
      rot={[0, 0, 0.25]}
      color={MUSTARD}
      emissive={on ? "#ffd27a" : "#000000"}
      glow={on ? 0.35 : 0}
      ink={0.005}
    />
    <Inked make={() => new THREE.SphereGeometry(0.04, 16, 12)} pos={[-0.08, 0.36, 0]} color="#fff3d6" emissive={on ? "#ffe1a0" : "#000000"} glow={on ? 2.4 : 0} ink={0.002} />
  </group>
);

const Window: React.FC<{ readonly frame: number; readonly morning: boolean }> = ({ frame, morning }) => {
  const rain = useDisposable(rainTex);
  rain.offset.set(frame * 0.004, frame * 0.045);
  // rain eases off after "แต่มันจะผ่านไป" and is gone by morning
  const rainK = morning ? 0 : 1 - smoothstep(S(21.9), S(24.3), frame) * 0.85;
  const { x0, x1, y0, y1 } = WIN;
  const cx = (x0 + x1) / 2;
  const cy = (y0 + y1) / 2;
  return (
    <>
      {/* frame and cross bars */}
      <Block pos={[cx, y0 - 0.03, -RD + 0.03]} size={[x1 - x0 + 0.16, 0.06, 0.2]} color="#fffaf0" ink={0.005} />
      <Block pos={[cx, y1 + 0.03, -RD]} size={[x1 - x0 + 0.16, 0.06, 0.1]} color="#fffaf0" ink={0.005} />
      <Block pos={[x0 - 0.04, cy, -RD]} size={[0.08, y1 - y0 + 0.12, 0.1]} color="#fffaf0" ink={0.005} />
      <Block pos={[x1 + 0.04, cy, -RD]} size={[0.08, y1 - y0 + 0.12, 0.1]} color="#fffaf0" ink={0.005} />
      <Block pos={[cx, y1 - 0.28, -RD]} size={[x1 - x0, 0.035, 0.05]} color="#fffaf0" ink={0.004} />
      {rainK > 0.01 ? (
        <mesh position={[cx, cy, -RD - 0.08]}>
          <planeGeometry args={[x1 - x0, y1 - y0]} />
          <meshBasicMaterial map={rain} transparent opacity={0.55 * rainK} depthWrite={false} side={THREE.DoubleSide} toneMapped={false} />
        </mesh>
      ) : null}
      {/* curtains */}
      <Block pos={[x0 - 0.26, 1.55, -RD + 0.12]} size={[0.3, 1.9, 0.06]} color={NAVY} ink={0.006} />
      <Block pos={[x1 + 0.26, 1.55, -RD + 0.12]} size={[0.3, 1.9, 0.06]} color={NAVY} ink={0.006} />
      <Tube points={[[x0 - 0.5, 2.52, -RD + 0.12], [x1 + 0.5, 2.52, -RD + 0.12]]} radius={0.015} color={MUSTARD} lit />
    </>
  );
};

/** The building across the street, with the neighbour's window and windows that light up on "ทุกคนเคยเจอ". */
const Street: React.FC<{ readonly frame: number; readonly morning: boolean }> = ({ frame, morning }) => {
  const nightSky = useDisposable(skyTex(false));
  const daySky = useDisposable(skyTex(true));
  const facade = morning ? "#e9d2b0" : "#3a4566";
  // neighbour's window opening x 0.45..1.35, y 1.15..2.25 on the facade
  const lit = [S(16.15), S(16.6), S(17.07), S(17.5), S(17.9)];
  const winSpots: [number, number][] = [
    [-0.45, 1.7],
    [2.25, 1.7],
    [-0.45, 3.05],
    [0.9, 3.15],
    [2.25, 3.05],
  ];
  return (
    <>
      <Board tex={morning ? daySky : nightSky} pos={[0, 2.6, STREET - 4]} size={[16, 11]} glow={morning ? 0.9 : 0.35} />
      {/* facade made of four blocks around the neighbour's window */}
      <Block pos={[-2.2, 2.0, STREET]} size={[5.3, 6, 0.2]} color={facade} ink={0.008} />
      <Block pos={[3.0, 2.0, STREET]} size={[3.3, 6, 0.2]} color={facade} ink={0.008} />
      <Block pos={[0.9, 0.55, STREET]} size={[0.9, 1.3, 0.2]} color={facade} ink={0.008} />
      <Block pos={[0.9, 3.65, STREET]} size={[0.9, 2.8, 0.2]} color={facade} ink={0.008} />
      {/* the room behind the neighbour */}
      <Block pos={[0.9, 1.7, STREET - 0.9]} size={[1.4, 1.6, 0.05]} color={morning ? "#f2e3c4" : "#f0c27a"} emissive={morning ? undefined : "#ffb85a"} glow={morning ? 0 : 0.55} ink={0.004} />
      <Block pos={[0.9, 1.12, STREET + 0.12]} size={[1.0, 0.06, 0.14]} color="#fffaf0" ink={0.004} />
      {/* other windows */}
      {winSpots.map(([x, y], i) => {
        const on = !morning && frame >= lit[i];
        return (
          <Block
            key={i}
            pos={[x, y, STREET + 0.11]}
            size={[0.7, 0.8, 0.02]}
            color={morning ? "#bcd6e6" : on ? "#ffd28a" : "#25304c"}
            emissive={on ? "#ffb85a" : undefined}
            glow={on ? 0.8 : 0}
            ink={0.005}
          />
        );
      })}
    </>
  );
};

const Room: React.FC<{ readonly frame: number; readonly morning: boolean; readonly lampOn: boolean; readonly frontWall: boolean }> = ({ frame, morning, lampOn, frontWall }) => {
  const wall = useDisposable(wallTex);
  const floor = useDisposable(floorTex);
  const rug = useDisposable(rugTex);
  const { x0, x1, y0, y1 } = WIN;
  // notebook page state
  const worries = frame < S(25.6) ? 0 : frame < S(26.6) ? 1 : frame < S(27.6) ? 2 : frame < S(28.6) ? 3 : 4;
  const ticks = frame < S(30.07) ? 0 : frame < S(30.5) ? 1 : frame < S(30.9) ? 2 : frame < S(31.3) ? 3 : 4;
  const good = frame < S(42.5) ? 0 : frame < S(46.2) ? 1 : frame < S(47.9) ? 2 : 3;
  const under = clamp((frame - S(44.9)) / 10, 0, 1);
  const pageKey = `${worries}-${ticks}-${good}-${Math.round(under * 5)}`;
  const page = useLiveTex(1024, 720, pageKey, (g) => drawPage(g, worries, ticks, good, under));
  const phoneMode = frame >= S(47.9) && frame < SH.close ? "friend" : frame >= S(4.9) && frame < S(9) ? "sad" : "off";
  const phone = useLiveTex(256, 512, phoneMode, (g) => drawPhone(g, phoneMode));
  const stuck = frame >= 96 && frame < SH.bed;
  const lapKey = stuck ? `s${frame % 25}` : "ok";
  const laptop = useLiveTex(512, 320, lapKey, (g) => drawLaptop(g, stuck, frame));
  const closed = frame >= S(49.6);
  const laptopOn = frame < SH.bed;
  // the torn planner page falls off the desk on "แผนพัง"
  const tear = smoothstep(S(3.9), S(4.5), frame);
  const pagePos: Vec3Tuple = [lerp(-0.45, -0.95, tear), lerp(DESK.top + 0.01, 0.01, tear * tear), lerp(-0.25, 0.25, tear)];
  const bowl = frame >= SH.dinner - 10 && frame < SH.close;
  const steamUp = (frame % 40) / 40;
  return (
    <>
      {/* floor, ceiling, rug */}
      <Block pos={[0, -0.03, 0]} size={[RW * 2, 0.06, RD * 2]} color="#ffffff" map={floor} />
      <Block pos={[0, RH + 0.03, 0]} size={[RW * 2, 0.06, RD * 2]} color="#efe2c4" />
      <Block pos={[0.9, 0.006, 0.55]} size={[1.6, 0.012, 1.1]} color="#ffffff" map={rug} ink={0.004} />
      {/* window wall in four pieces around the opening */}
      <Block pos={[(-RW + x0) / 2, RH / 2, -RD]} size={[x0 + RW, RH, 0.05]} color="#ffffff" map={wall} />
      <Block pos={[(RW + x1) / 2, RH / 2, -RD]} size={[RW - x1, RH, 0.05]} color="#ffffff" map={wall} />
      <Block pos={[0, y0 / 2, -RD]} size={[x1 - x0, y0, 0.05]} color="#ffffff" map={wall} />
      <Block pos={[0, (RH + y1) / 2, -RD]} size={[x1 - x0, RH - y1, 0.05]} color="#ffffff" map={wall} />
      {/* outside face of the window wall (seen from the street camera) */}
      <Block pos={[(-RW + x0) / 2 - 0.0, RH / 2, -RD - 0.06]} size={[x0 + RW, RH, 0.04]} color="#d9c19a" ink={0.006} />
      <Block pos={[(RW + x1) / 2, RH / 2, -RD - 0.06]} size={[RW - x1, RH, 0.04]} color="#d9c19a" ink={0.006} />
      <Block pos={[0, y0 / 2, -RD - 0.06]} size={[x1 - x0, y0, 0.04]} color="#d9c19a" ink={0.006} />
      <Block pos={[0, (RH + y1) / 2, -RD - 0.06]} size={[x1 - x0, RH - y1, 0.04]} color="#d9c19a" ink={0.006} />
      {/* side and front walls */}
      <Block pos={[-RW, RH / 2, 0]} rot={[0, Math.PI / 2, 0]} size={[RD * 2, RH, 0.05]} color="#ffffff" map={wall} />
      <Block pos={[RW, RH / 2, 0]} rot={[0, -Math.PI / 2, 0]} size={[RD * 2, RH, 0.05]} color="#ffffff" map={wall} />
      {frontWall ? <Block pos={[0, RH / 2, RD]} rot={[0, Math.PI, 0]} size={[RW * 2, RH, 0.05]} color="#ffffff" map={wall} /> : null}
      {/* skirting */}
      <Block pos={[0, 0.06, -RD + 0.03]} size={[RW * 2, 0.12, 0.03]} color={NAVY} ink={0.004} />
      <Window frame={frame} morning={morning} />
      {/* wall shelf and a small frame on the right */}
      <Block pos={[1.5, 1.75, -RD + 0.12]} size={[0.9, 0.04, 0.2]} color="#b07a4a" ink={0.005} />
      <Block pos={[1.25, 1.88, -RD + 0.12]} size={[0.14, 0.22, 0.12]} color={MUSTARD} ink={0.005} />
      <Block pos={[1.43, 1.86, -RD + 0.12]} size={[0.12, 0.18, 0.12]} color={NAVY} ink={0.005} />
      <Inked make={() => new THREE.CylinderGeometry(0.07, 0.06, 0.16, 18)} pos={[1.75, 1.85, -RD + 0.12]} color="#5f8a6b" ink={0.004} />

      {/* desk with a front panel that hides the legs */}
      <Block pos={[0, DESK.top - 0.02, (DESK.z0 + DESK.z1) / 2]} size={[DESK.x1 - DESK.x0, 0.04, DESK.z1 - DESK.z0]} color="#b98454" ink={0.006} />
      <Block pos={[0, (DESK.top - 0.04) / 2 + 0.06, DESK.z1 - 0.02]} size={[DESK.x1 - DESK.x0 - 0.04, DESK.top - 0.16, 0.03]} color="#a3703f" ink={0.006} />
      <Block pos={[DESK.x0 + 0.03, (DESK.top - 0.04) / 2, (DESK.z0 + DESK.z1) / 2]} size={[0.04, DESK.top - 0.04, DESK.z1 - DESK.z0 - 0.02]} color="#a3703f" ink={0.005} />
      <Block pos={[DESK.x1 - 0.03, (DESK.top - 0.04) / 2, (DESK.z0 + DESK.z1) / 2]} size={[0.04, DESK.top - 0.04, DESK.z1 - DESK.z0 - 0.02]} color="#a3703f" ink={0.005} />
      <Lamp on={lampOn} />
      {/* laptop on the left of the desk; closed after the bad-day shots */}
      {frame < SH.notes ? (
      <group position={[-0.38, DESK.top, -0.3]} rotation={[0, 0.25, 0]}>
        <Block pos={[0, 0.01, 0]} size={[0.34, 0.02, 0.24]} color="#9aa3b2" ink={0.004} />
        {laptopOn ? (
          <group position={[0, 0.02, -0.12]} rotation={[-0.25, 0, 0]}>
            <Block pos={[0, 0.11, 0]} size={[0.34, 0.22, 0.015]} color="#9aa3b2" ink={0.004} />
            <Block pos={[0, 0.11, 0.009]} size={[0.3, 0.18, 0.004]} color="#ffffff" map={laptop} emissive="#ffffff" glow={0.5} ink={0.002} />
          </group>
        ) : null}
      </group>
      ) : null}
      {/* notebook in the middle */}
      <group position={NOTE}>
        {closed ? (
          <Block pos={[0.13, 0.012, 0]} size={[0.26, 0.024, 0.36]} color={NAVY} ink={0.004} />
        ) : (
          <>
            <Block pos={[0, 0.004, 0]} size={[0.54, 0.008, 0.38]} color="#2f3a5e" ink={0.003} />
            <mesh position={[0, 0.0095, 0]} rotation={[-Math.PI / 2, 0, 0]}>
              <planeGeometry args={[0.52, 0.366]} />
              <meshStandardMaterial map={page} roughness={0.9} />
            </mesh>
          </>
        )}
      </group>
      {/* phone on the right */}
      <group position={[0.5, DESK.top + 0.008, -0.08]} rotation={[-Math.PI / 2, 0, -0.3]}>
        <Block pos={[0, 0, 0]} size={[0.08, 0.15, 0.012]} color="#1c1b26" ink={0.003} />
        <mesh position={[0, 0, 0.0065]}>
          <planeGeometry args={[0.07, 0.135]} />
          <meshStandardMaterial map={phone} emissive="#ffffff" emissiveMap={phone} emissiveIntensity={phoneMode === "off" ? 0 : 0.9} />
        </mesh>
      </group>
      {/* torn planner page */}
      {frame >= 90 && frame < SH.notes ? (
        <Block pos={pagePos} rot={[0, tear * 1.4, tear * 0.2]} size={[0.16, 0.004, 0.22]} color="#fffaf0" ink={0.003} />
      ) : null}
      {/* dinner bowl with steam */}
      {bowl ? (
        <group position={[-0.46, DESK.top, -0.28]}>
          <Inked make={() => new THREE.SphereGeometry(0.09, 24, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2)} pos={[0, 0.09, 0]} color="#f6ead0" ink={0.004} />
          <Inked make={() => new THREE.CylinderGeometry(0.085, 0.085, 0.01, 24)} pos={[0, 0.085, 0]} color="#ffffff" ink={0.002} />
          <Sticker make={steamTex} pos={[0, 0.2 + steamUp * 0.04, 0]} scale={[0.09, 0.18]} opacity={0.8 * Math.sin(steamUp * Math.PI)} />
        </group>
      ) : null}
      {/* chair behind the desk */}
      <group position={[0, 0, -0.98]}>
        <Block pos={[0, 0.4, 0]} size={[0.42, 0.05, 0.38]} color={MUSTARD} ink={0.005} />
        <Block pos={[0, 0.74, -0.18]} size={[0.42, 0.5, 0.04]} color={MUSTARD} ink={0.005} />
        {[
          [-0.18, -0.16],
          [0.18, -0.16],
          [-0.18, 0.16],
          [0.18, 0.16],
        ].map(([x, z]) => (
          <Block key={`${x}${z}`} pos={[x, 0.19, z]} size={[0.04, 0.38, 0.04]} color="#8a5a32" ink={0.004} />
        ))}
      </group>
      {/* bed on the left */}
      <Block pos={[(BED.x0 + BED.x1) / 2, BED.top / 2, (BED.z0 + BED.z1) / 2]} size={[BED.x1 - BED.x0, BED.top, BED.z1 - BED.z0]} color="#fffaf0" ink={0.007} />
      <Block pos={[(BED.x0 + BED.x1) / 2, 0.62, BED.z0 + 0.04]} size={[BED.x1 - BED.x0 + 0.06, 1.24, 0.08]} color="#b07a4a" ink={0.007} />
      <Block pos={[(BED.x0 + BED.x1) / 2, BED.top + 0.06, BED.z0 + 0.28]} size={[0.8, 0.12, 0.3]} color={CREAM} ink={0.005} />
      {/* blanket: folded at the foot at night, pulled up while she sleeps */}
      {frame >= SH.sleep && frame < SH.morning ? (
        <Block pos={[(BED.x0 + BED.x1) / 2, BED.top + 0.09, -0.35]} size={[BED.x1 - BED.x0 + 0.04, 0.2, 1.3]} color={NAVY} ink={0.007} />
      ) : (
        <Block pos={[(BED.x0 + BED.x1) / 2, BED.top + 0.03, 0.1]} size={[BED.x1 - BED.x0 + 0.04, 0.08, 0.55]} color={NAVY} ink={0.006} />
      )}
    </>
  );
};

// ---------------------------------------------------------------- acting
type Mood = { readonly at: number; readonly face: EmotionName | "sleep" | "tired" };
const SLEEP: FaceParams = { ...EMOTION_PRESETS.happy, mouthCurve: 0.25, mouthOpen: 0, mouthWidth: 0.5, browRaiseL: 0, browRaiseR: 0 };
const TIRED: FaceParams = { ...EMOTION_PRESETS.worried, eyeStyle: "lidded", eyeOpen: 0.55, mouthOpen: 0, mouthStyle: "line", mouthCurve: -0.3, sweatDrop: 0 };
const face = (n: Mood["face"]): FaceParams => (n === "sleep" ? SLEEP : n === "tired" ? TIRED : EMOTION_PRESETS[n]);

function moodFace(moods: readonly Mood[], frame: number, blinks: readonly number[]): FaceParams {
  let fc = face(moods[0].face);
  for (let i = 1; i < moods.length; i++) {
    const k = clamp((frame - moods[i].at) / 8, 0, 1);
    if (k > 0) fc = blendFace(fc, face(moods[i].face), k);
  }
  return applyIdleBlink(fc, frame, blinks);
}

interface Pose {
  readonly hip: Vec3Tuple;
  readonly yaw: number;
  readonly headYaw: number;
  readonly headPitch: number;
  readonly headRoll?: number;
  readonly spinePitch?: number;
  readonly handL: Vec3Tuple;
  readonly handR: Vec3Tuple;
  readonly feet?: readonly [Vec3Tuple, Vec3Tuple];
  readonly kneeUp?: boolean;
  readonly bob: number;
}

function solve(p: Pose) {
  const [x, y, z] = p.hip;
  const c = Math.cos(p.yaw);
  const s = Math.sin(p.yaw);
  const foot = (side: number): Vec3Tuple => [x + side * 0.085 * c, 0.03, z - side * 0.085 * s];
  const [fl, fr] = p.feet ?? [foot(1), foot(-1)];
  const fwd: Vec3Tuple = [s, 0, c];
  const pole: Vec3Tuple | undefined = p.kneeUp ? [x + fwd[0] * 2, y + 2, z + fwd[2] * 2] : p.feet ? [x + fwd[0] * 2, y + 0.4, z + fwd[2] * 2] : undefined;
  return solveCharacterSkeleton({
    hipWorld: [x, y + p.bob, z],
    bodyYaw: p.yaw,
    spinePitch: p.spinePitch ?? 0.03,
    headYaw: p.headYaw,
    headPitch: p.headPitch,
    headRoll: p.headRoll ?? 0,
    footLWorld: fl,
    footRWorld: fr,
    footLYaw: p.yaw,
    footRYaw: p.yaw,
    kneePoleL: pole,
    kneePoleR: pole,
    handLWorld: p.handL,
    handRWorld: p.handR,
    proportions: BODY,
  });
}

/** A hand position from the hips: side +1 is the body's left. */
function hand(hip: Vec3Tuple, yaw: number, side: number, up: number, out: number, fwd: number): Vec3Tuple {
  const c = Math.cos(yaw);
  const s = Math.sin(yaw);
  const lx = side * out;
  return [hip[0] + lx * c + fwd * s, hip[1] + up, hip[2] - lx * s + fwd * c];
}
const feetAt = (hip: Vec3Tuple, yaw: number, fwd: number, y = 0.03, spread = 0.1): [Vec3Tuple, Vec3Tuple] => [
  [hip[0] + spread * Math.cos(yaw) + fwd * Math.sin(yaw), y, hip[2] - spread * Math.sin(yaw) + fwd * Math.cos(yaw)],
  [hip[0] - spread * Math.cos(yaw) + fwd * Math.sin(yaw), y, hip[2] + spread * Math.sin(yaw) + fwd * Math.cos(yaw)],
];

const AT_WINDOW: Vec3Tuple = [0.05, HIP_Y, -1.24];
const AT_DESK: Vec3Tuple = [0, 0.47, -0.92];
const ON_BED: Vec3Tuple = [-1.55, 0.54, 0.3];
const ON_FLOOR: Vec3Tuple = [1.0, 0.15, 0.35];
const IN_BED: Vec3Tuple = [-1.55, 0.62, -1.05];

function mayPose(f: number): Pose {
  const breathe = Math.sin(f * 0.08) * 0.004;
  if (f < SH.desk || (f >= SH.morning && f < SH.logo)) {
    // at the window, facing out (yaw π). Night: a long sigh, forehead to the glass. Morning: a big stretch.
    const yaw = Math.PI;
    const hip = AT_WINDOW;
    if (f < SH.desk) {
      const sigh = smoothstep(14, 40, f);
      return {
        hip,
        yaw,
        headYaw: Math.PI,
        headPitch: 0.1 + sigh * 0.32,
        spinePitch: 0.05 + sigh * 0.12,
        handL: lerpVec3(hand(hip, yaw, 1, 0.62, 0.3, 0.26), hand(hip, yaw, 1, 0.5, 0.28, 0.3), sigh),
        handR: hand(hip, yaw, -1, -0.12, 0.18, 0.04),
        bob: breathe - sigh * 0.025,
      };
    }
    const stretch = smoothstep(SH.morning + 6, SH.morning + 20, f) * (1 - smoothstep(SH.card + 20, SH.card + 34, f));
    const wave = smoothstep(SH.card + 30, SH.card + 40, f);
    let handL = lerpVec3(hand(hip, yaw, 1, -0.1, 0.18, 0.02), hand(hip, yaw, 1, 0.98, 0.22, 0.02), stretch);
    let handR = lerpVec3(hand(hip, yaw, -1, -0.1, 0.18, 0.02), hand(hip, yaw, -1, 0.98, 0.22, 0.02), stretch);
    handL = lerpVec3(handL, hand(hip, yaw, 1, 0.75 + Math.sin(f * 0.4) * 0.04, 0.36 + Math.sin(f * 0.4) * 0.08, 0.1), wave);
    return { hip, yaw, headYaw: Math.PI + 0.25 * wave, headPitch: -0.12 * stretch, bob: breathe + stretch * 0.02, handL, handR, spinePitch: -0.05 * stretch };
  }
  if (f < SH.bed || (f >= SH.notes && f < SH.sleep)) {
    // at the desk, facing the camera
    const hip = AT_DESK;
    const yaw = 0;
    const feet = feetAt(hip, yaw, 0.32);
    const typing = f < S(3.8);
    const tap = Math.sin(f * 0.9) * 0.012;
    let handL = hand(hip, yaw, 1, 0.3, 0.16, 0.5);
    let handR = hand(hip, yaw, -1, 0.3, 0.16, 0.5);
    let headPitch = 0.12;
    let spinePitch = 0.12;
    let headRoll = 0;
    if (f < SH.bed) {
      // typing, then grabs the planner page, then head in hands
      handL = lerpVec3(hand(hip, yaw, 1, 0.31 + (typing ? tap : 0), 0.22, 0.52), hand(hip, yaw, 1, 0.3, 0.32, 0.52), smoothstep(S(3.7), S(3.95), f));
      handR = hand(hip, yaw, -1, 0.31 + (typing ? -tap : 0), 0.16, 0.5);
      const fling = smoothstep(S(3.85), S(4.1), f) * (1 - smoothstep(S(4.4), S(4.8), f));
      handL = lerpVec3(handL, hand(hip, yaw, 1, 0.45, 0.48, 0.45), fling);
      const look = smoothstep(S(4.9), S(5.2), f) * (1 - smoothstep(S(6.3), S(6.6), f)); // looks at the phone
      handR = lerpVec3(handR, hand(hip, yaw, -1, 0.31, -0.25, 0.68), look * 0);
      const despair = smoothstep(S(6.4), S(6.9), f);
      handL = lerpVec3(handL, hand(hip, yaw, 1, 0.62, 0.12, 0.3), despair);
      handR = lerpVec3(handR, hand(hip, yaw, -1, 0.62, 0.12, 0.3), despair);
      headPitch = 0.12 + look * 0.35 + despair * 0.3;
      return { hip, yaw, headYaw: -look * 0.45, headPitch, spinePitch: 0.12 + despair * 0.12, handL, handR, feet, bob: breathe };
    }
    if (f < SH.nine) {
      // writing worries
      const w = Math.sin(f * 0.7) * 0.02;
      handR = hand(hip, yaw, -1, 0.3, -0.02 + w, 0.62);
      handL = hand(hip, yaw, 1, 0.3, 0.24, 0.6);
      headPitch = 0.4;
    } else if (f < SH.jar) {
      // holds up the "9 ใน 10" card beside her head
      const up = smoothstep(SH.nine, SH.nine + 10, f);
      const card = nineCard(f);
      handR = lerpVec3(hand(hip, yaw, -1, 0.3, 0.2, 0.55), [card[0] + 0.06, card[1] - 0.17, card[2] + 0.02], up);
      handL = lerpVec3(hand(hip, yaw, 1, 0.3, 0.2, 0.55), hand(hip, yaw, 1, 0.66, 0.3, 0.3), smoothstep(S(32.3), S(32.6), f));
      headPitch = -0.05;
      spinePitch = 0.02;
      return { hip, yaw, headYaw: -0.3 * up, headPitch, spinePitch, handL, handR, feet, bob: breathe };
    } else if (f < SH.write) {
      // chin on hands behind the jar
      handL = hand(hip, yaw, 1, 0.55, 0.1, 0.42);
      handR = hand(hip, yaw, -1, 0.55, 0.1, 0.42);
      headPitch = 0.15;
      headRoll = 0.12;
    } else if (f < SH.close) {
      const w = Math.sin(f * 0.6) * 0.02;
      const writing = f < SH.dinner || f < S(46.6);
      handR = writing ? hand(hip, yaw, -1, 0.3, -0.02 + w, 0.62) : hand(hip, yaw, -1, 0.3, 0.2, 0.55);
      handL = hand(hip, yaw, 1, 0.3, 0.24, 0.6);
      headPitch = writing ? 0.38 : 0.05;
      const phone = smoothstep(S(47.95), S(48.3), f);
      handR = lerpVec3(handR, [0.46, DESK.top + 0.06, -0.12], phone * 0.8);
      if (!writing) spinePitch = 0.05;
    } else {
      // closes the notebook, then reaches for the lamp
      const shut = smoothstep(S(49.4), S(49.6), f);
      const reach = smoothstep(S(49.9), S(50.25), f);
      handL = lerpVec3(hand(hip, yaw, 1, 0.3, 0.24, 0.6), [NOTE[0] - 0.2, DESK.top + 0.05 + 0.1 * (1 - shut), NOTE[2]], shut);
      handR = lerpVec3(hand(hip, yaw, -1, 0.3, 0.2, 0.55), [LAMP[0] - 0.05, LAMP[1] + 0.05, LAMP[2] + 0.02], reach);
      headPitch = 0.2;
      return { hip, yaw, headYaw: -0.4 * reach, headPitch, spinePitch: 0.1, handL, handR, feet, bob: breathe };
    }
    return { hip, yaw, headYaw: 0, headPitch, headRoll, spinePitch, handL, handR, feet, bob: breathe };
  }
  if (f < SH.neighbour) {
    // on the edge of the bed: elbows on knees, worries pile up
    const hip = ON_BED;
    const yaw = 0.25;
    const feet = feetAt(hip, yaw, 0.3);
    const brace = smoothstep(S(11.4), S(11.8), f) * (1 - smoothstep(S(12.9), S(13.2), f)); // "เลิกกังวล": fists, chin up
    const slump = smoothstep(S(12.95), S(13.4), f);
    let handL = hand(hip, yaw, 1, 0.2, 0.12, 0.32);
    let handR = hand(hip, yaw, -1, 0.2, 0.12, 0.32);
    handL = lerpVec3(handL, hand(hip, yaw, 1, 0.42, 0.24, 0.24), brace);
    handR = lerpVec3(handR, hand(hip, yaw, -1, 0.42, 0.24, 0.24), brace);
    handL = lerpVec3(handL, hand(hip, yaw, 1, 0.66, 0.16, 0.24), slump);
    handR = lerpVec3(handR, hand(hip, yaw, -1, 0.66, 0.16, 0.24), slump);
    return {
      hip,
      yaw,
      headYaw: yaw,
      headPitch: 0.25 - brace * 0.35 + slump * 0.2 - smoothstep(S(8.5), S(8.9), f) * (1 - smoothstep(S(9.6), S(10), f)) * 0.3,
      spinePitch: 0.22 - brace * 0.15,
      handL,
      handR,
      feet,
      bob: breathe,
    };
  }
  if (f < SH.floor || (f >= SH.letGo && f < SH.notes)) {
    // standing at the window, back to the room
    const hip = AT_WINDOW;
    const yaw = Math.PI;
    const opened = f >= SH.letGo ? smoothstep(SH.letGo + 4, SH.letGo + 20, f) : 0;
    const handL = lerpVec3(hand(hip, yaw, 1, 0.52, 0.32, 0.32), hand(hip, yaw, 1, 0.9, 0.34, 0.3), opened);
    const handR = hand(hip, yaw, -1, f >= SH.letGo ? -0.1 : 0.5, f >= SH.letGo ? 0.18 : 0.32, f >= SH.letGo ? 0.02 : 0.32);
    return { hip, yaw, headYaw: Math.PI + (f >= SH.letGo ? -0.15 : 0.1), headPitch: f >= SH.letGo ? -0.2 : 0.05, handL, handR, bob: breathe };
  }
  if (f < SH.letGo) {
    // sitting on the floor hugging her knees
    const hip = ON_FLOOR;
    const yaw = -0.2;
    const feet = feetAt(hip, yaw, 0.3, 0.03, 0.09);
    const knees: Vec3Tuple = [hip[0] + 0.16 * Math.sin(yaw), 0.48, hip[2] + 0.16 * Math.cos(yaw)];
    const sink = smoothstep(S(19.6), S(20.4), f);
    return {
      hip,
      yaw,
      headYaw: yaw,
      headPitch: 0.15 + sink * 0.3,
      spinePitch: 0.35,
      handL: [knees[0] + 0.12, knees[1] - 0.02, knees[2] + 0.06],
      handR: [knees[0] - 0.12, knees[1] - 0.02, knees[2] + 0.06],
      feet,
      kneeUp: true,
      bob: breathe - sink * 0.01,
    };
  }
  // asleep, sitting up in bed under the blanket
  const hip = IN_BED;
  const yaw = 0;
  const feet = feetAt(hip, yaw, 0.5, 0.5, 0.09);
  return {
    hip,
    yaw,
    headYaw: 0,
    headPitch: 0.1,
    headRoll: 0.35,
    spinePitch: -0.15,
    handL: hand(hip, yaw, 1, 0.12, 0.2, 0.25),
    handR: hand(hip, yaw, -1, 0.12, 0.2, 0.25),
    feet,
    bob: Math.sin(f * 0.1) * 0.008,
  };
}

const MAY_MOODS: readonly Mood[] = [
  { at: 0, face: "tired" },
  { at: SH.desk, face: "worried" },
  { at: S(3.4), face: "determined" },
  { at: S(3.9), face: "angry" },
  { at: S(4.9), face: "worried" },
  { at: SH.bed, face: "worried" },
  { at: S(11.4), face: "determined" },
  { at: S(12.95), face: "worried" },
  { at: SH.neighbour, face: "tired" },
  { at: SH.floor, face: "worried" },
  { at: SH.letGo, face: "curious" },
  { at: S(23.4), face: "neutral" },
  { at: SH.notes, face: "determined" },
  { at: SH.nine, face: "surprised" },
  { at: S(32.3), face: "happy" },
  { at: SH.jar, face: "skeptical" },
  { at: SH.write, face: "determined" },
  { at: S(42.5), face: "neutral" },
  { at: S(44.9), face: "happy" },
  { at: SH.dinner, face: "happy" },
  { at: SH.close, face: "neutral" },
  { at: SH.sleep, face: "sleep" },
  { at: SH.morning, face: "happy" },
];

/** Where the "9 ใน 10" card is (held up beside her head, screen left). */
function nineCard(f: number): Vec3Tuple {
  const up = smoothstep(SH.nine, SH.nine + 10, f);
  return [-0.46, lerp(0.95, 1.5, up), -0.75];
}

// the neighbour across the street: head in hands at the desk by the window, lifts his head as the windows light up
const N_HIP: Vec3Tuple = [0.9, 0.55 + 0.32, STREET - 0.35];
function neighbourPose(f: number): Pose {
  const lift = smoothstep(S(17.1), S(17.6), f);
  const yaw = 0;
  return {
    hip: N_HIP,
    yaw,
    headYaw: lift * -0.3,
    headPitch: 0.35 - lift * 0.4,
    spinePitch: 0.2 - lift * 0.15,
    handL: lerpVec3(hand(N_HIP, yaw, 1, 0.6, 0.12, 0.32), hand(N_HIP, yaw, 1, 0.3, 0.2, 0.35), lift),
    handR: lerpVec3(hand(N_HIP, yaw, -1, 0.6, 0.12, 0.32), hand(N_HIP, yaw, -1, 0.92, 0.32, 0.2), lift),
    bob: Math.sin(f * 0.07) * 0.004,
  };
}
const N_MOODS: readonly Mood[] = [
  { at: 0, face: "tired" },
  { at: S(17.4), face: "happy" },
];

// ---------------------------------------------------------------- worry clouds
interface Cloud {
  readonly seed: number;
  readonly pos: Vec3Tuple;
  readonly size: number;
  readonly opacity: number;
}
function clouds(f: number): Cloud[] {
  const out: Cloud[] = [];
  if (f >= SH.bed && f < SH.neighbour) {
    const base: Vec3Tuple = [ON_BED[0], 1.75, ON_BED[2]];
    const grow = (t0: number) => smoothstep(S(t0), S(t0) + 8, f);
    const more = smoothstep(S(12.95), S(13.3), f);
    const spec: [number, number, number, number, number][] = [
      [8.2, 0, 0, 0.42, 11],
      [8.75, -0.32, 0.12, 0.34, 23],
      [9.2, 0.3, 0.16, 0.36, 37],
      [12.95, -0.1, 0.4, 0.5, 41],
      [13.1, 0.42, 0.42, 0.32, 53],
    ];
    for (const [t, dx, dy, s, seed] of spec) {
      const k = t >= 12.95 ? more : grow(t);
      if (k <= 0) continue;
      const wob = Math.sin(f * 0.12 + seed) * 0.015;
      out.push({ seed, pos: [base[0] + dx, base[1] + dy + wob, base[2]], size: s * (0.6 + 0.4 * k), opacity: k });
    }
  }
  if (f >= SH.floor && f < SH.letGo) {
    const sink = smoothstep(S(19.6), S(20.4), f);
    out.push({ seed: 41, pos: [ON_FLOOR[0], 1.55 - sink * 0.22 + Math.sin(f * 0.1) * 0.01, ON_FLOOR[2] + 0.05], size: 0.55, opacity: 1 });
  }
  if (f >= SH.letGo && f < SH.notes) {
    // drifts out of the window and away into the night
    const k = smoothstep(S(21.9), S(24.0), f);
    out.push({ seed: 41, pos: [lerp(0.05, 0.7, k), lerp(1.95, 2.6, k * k), lerp(-0.95, -4.0, k)], size: lerp(0.62, 0.4, k), opacity: 1 - smoothstep(S(23.6), S(24.3), f) });
  }
  if (f >= SH.jar && f < SH.write) {
    // the jar: packed with small worries
    const J: Vec3Tuple = [0.36, DESK.top, -0.02];
    const spots: [number, number, number][] = [
      [-0.05, 0.07, 0],
      [0.05, 0.08, 0.01],
      [0, 0.15, -0.01],
      [-0.06, 0.2, 0.01],
      [0.06, 0.22, 0],
      [0, 0.28, 0.01],
    ];
    spots.forEach(([dx, dy, dz], i) =>
      out.push({ seed: 11 + i * 12, pos: [J[0] + dx, J[1] + dy + Math.sin(f * 0.1 + i) * 0.004, J[2] + dz + 0.02], size: 0.11, opacity: 1 }),
    );
  }
  return out;
}

const CloudSprite: React.FC<{ readonly c: Cloud }> = ({ c }) => {
  const tex = useMemo(() => cloudTex(c.seed)(), [c.seed]);
  useEffect(() => () => tex.dispose(), [tex]);
  return (
    <sprite position={c.pos as unknown as THREE.Vector3Tuple} scale={[c.size, c.size * 0.7, 1]} renderOrder={3}>
      <spriteMaterial map={tex} transparent opacity={c.opacity} depthWrite={false} toneMapped={false} />
    </sprite>
  );
};

const Jar: React.FC<{ readonly frame: number }> = ({ frame }) => {
  const J: Vec3Tuple = [0.36, DESK.top, -0.02];
  // a small good thing tries to get in and bounces off the full jar
  const t = clamp((frame - S(37.0)) / 22, 0, 1);
  const hop = Math.sin(t * Math.PI) * 0.12;
  const hx = lerp(0.2, -0.12, t);
  return (
    <group>
      <mesh position={[J[0], J[1] + 0.17, J[2]]} renderOrder={4}>
        <cylinderGeometry args={[0.11, 0.11, 0.34, 32, 1, true]} />
        <meshStandardMaterial color="#d8ecf2" transparent opacity={0.28} roughness={0.1} depthWrite={false} side={THREE.DoubleSide} />
      </mesh>
      <Inked make={() => new THREE.CylinderGeometry(0.115, 0.115, 0.04, 32)} pos={[J[0], J[1] + 0.36, J[2]]} color={MUSTARD} ink={0.004} />
      <Sticker make={heartTex} pos={[J[0] + hx, J[1] + 0.06 + hop + (t > 0 ? 0 : 0), J[2] + 0.08]} scale={[0.09, 0.09]} opacity={frame >= S(36.0) ? 1 : 0} />
    </group>
  );
};

// ---------------------------------------------------------------- camera
const C = (pos: Vec3Tuple, look: Vec3Tuple, fov: number) => () => ({ pos, look, fov });
const DESK_FRONT = C([0.05, 1.38, 1.75], [0, 1.0, -0.6], 44);
const CAMERA: readonly CameraKeyframe[] = [
  // S1 from the street: her face through the rainy window
  { frame: SH.window, holdPushRate: 0.0016, state: C([0.05, 1.5, -3.15], [0.05, 1.38, -1.3], 40) },
  // S2 at the desk
  { frame: SH.desk, cut: true, holdPushRate: 0.0012, state: DESK_FRONT },
  { frame: S(6.3), glideFrames: 24, holdPushRate: 0.001, state: C([0.0, 1.3, 1.05], [0, 1.05, -0.8], 42) },
  // S3 on the bed, worries pile up
  { frame: SH.bed, cut: true, holdPushRate: 0.0014, state: C([-1.05, 1.45, 2.55], [-1.5, 1.35, 0.25], 46) },
  { frame: SH.bubble, glideFrames: 30, holdPushRate: 0.0012, state: C([-1.1, 1.5, 2.3], [-1.5, 1.5, 0.25], 48) },
  // S5 over her shoulder to the neighbour's window, the street lights up
  { frame: SH.neighbour, cut: true, holdPushRate: 0.0006, state: C([0.55, 1.62, -0.25], [0.2, 1.5, -1.6], 46) },
  { frame: S(15.6), glideFrames: 40, holdPushRate: 0.0006, state: C([0.6, 1.75, -1.75], [0.85, 1.95, STREET], 50) },
  // S6 high angle on the floor
  { frame: SH.floor, cut: true, holdPushRate: 0.0015, state: C([0.5, 2.05, 2.35], [1.0, 0.8, 0.3], 46) },
  // S7 the cloud drifts out of the window
  { frame: SH.letGo, cut: true, holdPushRate: 0.0006, state: C([-0.75, 1.5, 0.9], [0.1, 1.8, -1.8], 50) },
  // S8 top-down on the notebook
  { frame: SH.notes, cut: true, holdPushRate: 0.0014, state: C([-0.13, 1.42, 0.12], [-0.13, 0.76, -0.24], 46) },
  // S8b the number card
  { frame: SH.nine, cut: true, holdPushRate: 0.0014, state: C([-0.2, 1.38, 1.6], [-0.2, 1.2, -0.7], 46) },
  // S9 the jar, May blurred behind
  { frame: SH.jar, cut: true, holdPushRate: 0.0016, state: C([0.3, 1.12, 1.05], [0.24, 0.98, -0.3], 40) },
  // S10 writing
  { frame: SH.write, cut: true, holdPushRate: 0.0012, state: DESK_FRONT },
  // S10b insert: the good-things page
  { frame: SH.goodPage, cut: true, holdPushRate: 0.0012, state: C([0.13, 1.42, 0.12], [0.13, 0.76, -0.24], 46) },
  // S11 dinner and the friend's message
  { frame: SH.dinner, cut: true, holdPushRate: 0.0012, state: C([-0.22, 1.38, 1.6], [-0.12, 1.0, -0.55], 46) },
  // S12 notebook shut, lamp off, asleep
  { frame: SH.close, cut: true, holdPushRate: 0.001, state: DESK_FRONT },
  { frame: SH.sleep, cut: true, holdPushRate: 0.0014, state: C([-0.85, 1.55, 1.2], [-1.55, 1.0, -1.0], 46) },
  // S13 match cut to S1: morning at the same window
  { frame: SH.morning, cut: true, holdPushRate: 0.0012, state: C([0.05, 1.5, -3.15], [0.05, 1.42, -1.3], 40) },
  // S14 pull back for the closing card
  { frame: SH.card, glideFrames: 40, holdPushRate: 0.0006, state: C([0.05, 1.6, -3.9], [0.05, 1.25, -1.3], 46) },
];

// ---------------------------------------------------------------- 2D overlays
const Bubble: React.FC<{ readonly frame: number }> = ({ frame }) => {
  const a = S(10.75);
  const b = S(12.9);
  if (frame < a || frame >= b + 6) return null;
  const pop = interpolate(frame, [a, a + 5], [0.8, 1], { extrapolateRight: "clamp" });
  const fade = interpolate(frame, [b, b + 6], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div
      style={{
        position: "absolute",
        left: 360,
        top: 170,
        transform: `scale(${pop}) rotate(-2deg)`,
        transformOrigin: "20% 100%",
        opacity: fade,
        background: "#fffdf7",
        border: "7px solid #241620",
        borderRadius: 46,
        padding: "22px 44px 30px",
        boxShadow: "8px 10px 0 rgba(36,22,32,0.35)",
        fontFamily: UI_FONT,
        fontWeight: 800,
        fontSize: 66,
        color: "#241620",
        whiteSpace: "pre",
      }}
    >
      เลิกกังวลเถอะ
      <div style={{ position: "absolute", left: 90, bottom: -44, width: 0, height: 0, borderLeft: "24px solid transparent", borderRight: "24px solid transparent", borderTop: "44px solid #241620" }} />
    </div>
  );
};

/** Closing sentence on torn paper with tape (53.6 to 57.4 s). */
const ClosingCard: React.FC<{ readonly frame: number }> = ({ frame }) => {
  if (frame < SH.card || frame >= SH.logo) return null;
  const k = interpolate(frame, [SH.card, SH.card + 10], [0, 1], { extrapolateRight: "clamp" });
  const second = interpolate(frame, [S(55.1), S(55.1) + 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const torn = "polygon(0% 3%, 6% 0%, 14% 2%, 22% 0%, 31% 3%, 40% 1%, 49% 3%, 58% 0%, 67% 2%, 76% 0%, 85% 3%, 93% 1%, 100% 3%, 99% 25%, 100% 50%, 98% 75%, 100% 97%, 92% 100%, 83% 97%, 74% 100%, 65% 98%, 55% 100%, 46% 97%, 37% 100%, 28% 98%, 19% 100%, 10% 97%, 0% 100%, 2% 75%, 0% 50%, 1% 25%)";
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", paddingTop: 900 }}>
      <div style={{ position: "relative", transform: `translateY(${(1 - k) * 80}px) rotate(-1.5deg)`, opacity: k, filter: "drop-shadow(0 10px 8px rgba(90,50,20,0.3))" }}>
        <div style={{ position: "absolute", inset: 0, background: "#FBF2DF", clipPath: torn }} />
        <div style={{ position: "absolute", top: -18, left: -26, width: 150, height: 46, background: "rgba(150,196,226,0.8)", transform: "rotate(-28deg)" }} />
        <div style={{ position: "relative", padding: "56px 70px 62px", fontFamily: UI_FONT, fontWeight: 800, color: "#3A2418", textAlign: "center", lineHeight: 1.45 }}>
          <div style={{ fontSize: 74 }}>วันแย่ผ่านไปได้</div>
          <div style={{ fontSize: 74, opacity: second }}>
            วันดีๆ <span style={{ background: "linear-gradient(transparent 55%, rgba(245,205,90,0.9) 55%, rgba(245,205,90,0.9) 92%, transparent 92%)" }}>กำลังรอเราอยู่</span>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Logo card with the slogan (57.4 s to the end). */
const LogoCard: React.FC<{ readonly frame: number }> = ({ frame }) => {
  if (frame < SH.logo) return null;
  const k = interpolate(frame, [SH.logo, SH.logo + 8], [0, 1], { extrapolateRight: "clamp" });
  const logoK = interpolate(frame, [SH.logo + 4, SH.logo + 16], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const words = ["ทุกความตั้งใจ", "คือเส้นทางของคุณ"];
  const wordAt = [S(58.73), S(59.75)];
  return (
    <AbsoluteFill style={{ background: "#FBF2DF", opacity: k, alignItems: "center", justifyContent: "center" }}>
      <div style={{ transform: `translateY(${(1 - logoK) * 30}px)`, opacity: logoK }}>
        <Img src={staticFile("dp/logo.svg")} style={{ width: 760 }} />
      </div>
      <div style={{ marginTop: 70, fontFamily: UI_FONT, fontWeight: 700, fontSize: 64, color: "#3A2418", display: "flex", gap: 22 }}>
        {words.map((w, i) => (
          <span
            key={w}
            style={{
              opacity: interpolate(frame, [wordAt[i], wordAt[i] + 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
              transform: `translateY(${interpolate(frame, [wordAt[i], wordAt[i] + 8], [18, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}px)`,
            }}
          >
            {w}
          </span>
        ))}
      </div>
      <div style={{ width: 120, height: 10, borderRadius: 5, background: MUSTARD, marginTop: 40, opacity: logoK }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- render
const FrameReady: React.FC<{ readonly frame: number; readonly cam: EvaluatedCameraState; readonly aspect: number }> = ({ frame, cam, aspect }) => {
  const { advance, gl, camera } = useThree();
  useEffect(() => {
    const handle = delayRender(`BadDay f${frame}`);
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
  const morning = frame >= MORNING;
  const lampOn = !morning && frame < LAMP_OFF;
  const night = !morning;
  const sun: Vec3Tuple = morning ? [0.3, 2.2, -3] : [0.6, 3.2, 2.4];
  const focus: Vec3Tuple =
    frame >= SH.jar && frame < SH.write
      ? [0.36, 0.92, -0.02]
      : frame >= SH.neighbour && frame < SH.floor
        ? [0.9, 1.6, STREET]
        : frame >= SH.notes && frame < SH.nine
          ? NOTE
          : frame >= SH.goodPage && frame < SH.dinner
            ? NOTE
            : frame >= SH.letGo && frame < SH.notes
              ? [0.2, 2.0, -1.8]
              : [0, 1.2, -0.9];
  const dofRange = frame >= SH.neighbour && frame < SH.floor ? 6 : frame >= SH.letGo && frame < SH.notes ? 4 : 1.4;
  return (
    <>
      <color attach="background" args={[morning ? "#cfe6f2" : "#141c33"]} />
      <ambientLight intensity={morning ? 1.25 : lampOn ? 0.62 : 0.4} color={morning ? "#fff6e6" : "#c9d3ff"} />
      <hemisphereLight args={[morning ? "#fff1d6" : "#9fb0e0", morning ? "#c9a77c" : "#2c3354", 0.55]} />
      {lampOn ? <pointLight position={[LAMP[0] - 0.08, LAMP[1] + 0.1, LAMP[2] + 0.1]} color="#ffcf8a" intensity={3.2} distance={4.5} decay={1.2} castShadow shadow-mapSize={[1024, 1024]} shadow-bias={-0.002} /> : null}
      <pointLight position={[-0.9, 2.5, 0.4]} color={morning ? "#fff3dc" : "#ffe2b0"} intensity={night ? (lampOn ? 1.1 : 0.2) : 1.4} distance={6} decay={1.2} />
      <directionalLight
        position={morning ? [0.6, 3.0, -5] : [0.8, 3.0, -4]}
        intensity={morning ? 1.5 : 0.55}
        color={morning ? "#ffe6b5" : "#9fb4ff"}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.0004}
        shadow-camera-left={-4}
        shadow-camera-right={4}
        shadow-camera-top={4}
        shadow-camera-bottom={-4}
      />
      <directionalLight position={[0.5, 2.5, 3]} intensity={morning ? 0.6 : 0.35} color="#fff2dc" />
      <Room frame={frame} morning={morning} lampOn={lampOn} frontWall={cam.pos[2] < -RD} />
      <Street frame={frame} morning={morning} />
      {frame >= SH.jar && frame < SH.write ? <Jar frame={frame} /> : null}
      {clouds(frame).map((c, i) => (
        <CloudSprite key={`${c.seed}-${i}`} c={c} />
      ))}
      {frame >= SH.sleep + 8 && frame < SH.morning ? <Sticker make={zzzTex} pos={[-1.25, 1.62 + ((frame - SH.sleep) % 30) * 0.003, -0.95]} scale={[0.22, 0.22]} /> : null}
      {frame >= SH.nine && frame < SH.jar ? <NineCard frame={frame} /> : null}
      {topDown(frame) ? <Pencil frame={frame} /> : null}
      {topDown(frame) ? null : <Character2D3D skeleton={solve(mayPose(frame))} face={moodFace(MAY_MOODS, frame, [44, 200, 330, 470, 610, 760, 990, 1200, 1420, 1590])} style={MAY} sunDirectionWorld={sun} frameKey={frame} nightMode={night} />}
      <Character2D3D skeleton={solve(neighbourPose(frame))} face={moodFace(N_MOODS, frame, [470, 520])} style={NEIGHBOUR} sunDirectionWorld={sun} frameKey={frame} nightMode={night} />
      <EffectComposer multisampling={4} frameBufferType={THREE.HalfFloatType}>
        <DepthOfField target={focus} worldFocusRange={dofRange} bokehScale={1.5} resolutionScale={0.5} />
        <Bloom luminanceThreshold={1.0} luminanceSmoothing={0.15} intensity={0.5} mipmapBlur radius={0.6} />
        <HueSaturation saturation={night ? -0.08 : 0.02} />
        <ToneMapping mode={ToneMappingMode.NEUTRAL} />
        <Vignette offset={0.32} darkness={night ? 0.34 : 0.2} />
      </EffectComposer>
      <FrameReady frame={frame} cam={cam} aspect={aspect} />
    </>
  );
};

const topDown = (f: number) => (f >= SH.notes && f < SH.nine) || (f >= SH.goodPage && f < SH.dinner);

/** The pencil that writes in the top-down notebook shots: it follows the line being written. */
const Pencil: React.FC<{ readonly frame: number }> = ({ frame }) => {
  // page is 0.52 x 0.366 m centred on NOTE; canvas 1024 x 720
  const at = (px: number, py: number): Vec3Tuple => [NOTE[0] - 0.26 + (px / 1024) * 0.52, NOTE[1] + 0.012, NOTE[2] - 0.183 + (py / 720) * 0.366];
  const left = frame < SH.nine;
  const row = left ? clamp(Math.floor((frame - S(25.0)) / 30), 0, 3) : clamp(Math.floor((frame - S(42.5)) / 55), 0, 2);
  const ticking = left && frame >= S(30.0);
  const k = ((frame % 30) / 30) * 2 * Math.PI;
  const x = ticking ? 440 : left ? 160 + ((frame * 9) % 260) : 610 + ((frame * 8) % 260);
  const y = ticking ? 160 + clamp(Math.floor((frame - S(30.0)) / 13), 0, 3) * 74 : (left ? 170 : 95) + row * 74 + Math.sin(k * 3) * 6;
  const tip = at(x, y);
  const end: Vec3Tuple = [tip[0] + 0.07, tip[1] + 0.12, tip[2] + 0.1];
  return (
    <>
      <Tube points={[tip, end]} radius={0.007} color={MUSTARD} lit />
      <Tube points={[tip, [tip[0] + 0.008, tip[1] + 0.014, tip[2] + 0.012]]} radius={0.004} color={INKC} />
    </>
  );
};

const NineCard: React.FC<{ readonly frame: number }> = ({ frame }) => {
  const second = frame >= S(34.0);
  const tex = useLiveTex(640, 480, second ? "b" : "a", (g) => drawNine(g, second));
  const pos = nineCard(frame);
  const pop = 1 + 0.08 * Math.sin(clamp((frame - S(32.3)) / 8, 0, 1) * Math.PI);
  return (
    <group position={pos as unknown as THREE.Vector3Tuple} rotation={[0, 0.12, 0.04]} scale={[pop, pop, 1]}>
      <Block pos={[0, 0, 0]} size={[0.44, 0.33, 0.012]} color="#ffffff" map={tex} ink={0.004} />
    </group>
  );
};

/** Loads the page fonts once before the first frame (canvas textures draw Thai text with them). */
function useFonts(): boolean {
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    const faces = [
      new FontFace("LINE Seed Sans TH", `url(${staticFile("dp/LINESeedSansTH_Bd.ttf")})`, { weight: "700" }),
      new FontFace("LINE Seed Sans TH", `url(${staticFile("dp/LINESeedSansTH_XBd.ttf")})`, { weight: "800" }),
      new FontFace("LINE Seed Sans TH", `url(${staticFile("dp/LINESeedSansTH_Bd.ttf")})`, { weight: "400" }),
      new FontFace("Kaitoon", `url(${staticFile("dp/Kaitoon.ttf")})`),
    ];
    Promise.all(faces.map((f) => f.load().then((x) => document.fonts.add(x))))
      .catch((e) => console.warn("font load failed", e))
      .finally(() => {
        setReady(true);
        continueRender(handle);
      });
  }, [handle]);
  return ready;
}

export const BadDayScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const aspect = width / Math.max(1, height);
  const ready = useFonts();
  return (
    <AbsoluteFill style={{ backgroundColor: "#141c33" }}>
      {ready && frame < SH.logo + 10 ? (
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
      ) : null}
      <Bubble frame={frame} />
      <ClosingCard frame={frame} />
      <LogoCard frame={frame} />
      {/* the finished Dec 8 mix: voice (ElevenLabs Thrisha) + music bed + SFX */}
      <Audio src={staticFile("dp/mix08.wav")} />
    </AbsoluteFill>
  );
};
