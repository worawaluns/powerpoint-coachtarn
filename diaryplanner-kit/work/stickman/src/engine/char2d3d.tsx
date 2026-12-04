import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { FaceParams } from "./expressions";
import { drawFaceV2, faceCentreX, headDrop, HeadShape, shadeHeadV2, traceHeadV2 } from "./faceV2";
import { clamp, SolvedSkeleton3D, Vec3Tuple } from "./skeleton3d";

/**
 * What an outfit drawer gets. The engine has already filled the body's ink outline and clips everything you draw to the
 * body; after you return it adds the shading and the inner outline, so draw only flat colour and flat details.
 */
export interface OutfitPen {
  /** The body canvas, already clipped to the body outline. Draw with it; save/restore is done for you. */
  readonly ctx: CanvasRenderingContext2D;
  /** Body centre x, top of the body and its height, in canvas pixels (the body is 520 px tall; its top ~16% sits under
   * the chin, and it is about 290 px wide at its widest). */
  readonly cx: number;
  readonly topY: number;
  readonly bodyH: number;
  /** How far the body is turned from the camera, in radians: 0 = chest to camera, about ±π = back to camera. */
  readonly yaw: number;
  /** Camera pitch: positive when the camera looks down on the person. Bend horizontal lines with it. */
  readonly pitch: number;
  /** The character's style, for `shirtColor`, `accentColor` and `hatColor`. */
  readonly style: CharacterStyle;
  /** The outline colour every line in the kit uses. */
  readonly ink: string;
  /** Fills the whole body with one colour (the base of most outfits). */
  fill(colour: string): void;
  /**
   * A point on the body's surface. `angle` goes round the body: 0 = middle of the chest, positive towards the person's
   * left (screen right when they face the camera), ±π = middle of the back. `t` is the height, 0 = neck, 1 = hem.
   * `facing` is above 0 when that point faces the camera: draw a detail only while it is.
   */
  at(angle: number, t: number): { readonly x: number; readonly y: number; readonly facing: number };
  /**
   * Starts a path round the part of a cloth panel the camera sees: the band between angles `from` and `to` (`to` above
   * `from`, less than π apart; split a wider panel in two), from height `t0` down to `t1`. Its sides follow the body's
   * curve. Returns false when none of it faces the camera. Then `ctx.fill()` / `ctx.stroke()` it.
   */
  patch(from: number, to: number, t0: number, t1: number): boolean;
}

/** Draws an outfit on the body: see `OutfitPen`. Keep it a pure function of the pen, so every frame draws the same. */
export type OutfitDrawer = (pen: OutfitPen) => void;

/** `"plainTee"` (the default): one flat colour, `shirtColor`. Anything else is a drawer you write for the story. */
export type OutfitKind = "plainTee" | OutfitDrawer;

/** What a hair or hat drawer gets. */
export interface HairPen {
  /** The head canvas. Hair and hats may reach outside the head; save/restore is done for you. */
  readonly ctx: CanvasRenderingContext2D;
  /** Head centre and its half width and half height, in canvas pixels (rx about 210, ry about 190 at headScale 1.12).
   * The top of the head is `cy - ry`. */
  readonly cx: number;
  readonly cy: number;
  readonly rx: number;
  readonly ry: number;
  /** Head turn from the camera in radians (0 = face to camera) and the head's own pitch (positive = looking down). */
  readonly yaw: number;
  readonly pitch: number;
  /** Camera pitch: positive when the camera looks down on the person (from above, more of the top of the head shows). */
  readonly cameraPitch: number;
  /** Where the middle of the face is in x right now: partings, fringes and peaks follow it. */
  readonly faceX: number;
  /**
   * True when the back of the head faces the camera (a turn past about 105°). The engine has already filled the whole
   * head with the hair colour: draw only what shows from behind (a tail, a bun, the back of a hat), or nothing.
   */
  readonly back: boolean;
  /** The colour for `hairTone`. */
  readonly hairColour: string;
  readonly style: CharacterStyle;
  readonly ink: string;
}

/** Draws hair or a hat over the head: see `HairPen`. It is called for the front, three-quarter and back views. */
export type HairDrawer = (pen: HairPen) => void;

/** `"none"` (the default): no hair drawn on top of the head. Anything else is a drawer you write for the story. */
export type HatKind = "none" | HairDrawer;

export type HairTone = "brown" | "dark" | "chestnut";

export interface CharacterStyle {
  /** Leave it out, or "plainTee", for one flat colour; or your own drawer (see `OutfitPen`). */
  readonly outfit?: OutfitKind;
  /** Leave it out, or "none", for no hair on top; or your own drawer (see `HairPen`). */
  readonly hat?: HatKind;
  readonly hairTone: HairTone;
  readonly hasMoustache: boolean;
  readonly hasGoatee?: boolean;
  readonly hasGlasses?: boolean;
  readonly limbRadius?: number;
  readonly headScale?: number;
  readonly torsoWidthScale?: number;
  readonly hideHead?: boolean;
  /** Turns on face look v2 and picks the character's own head shape. */
  readonly headShape?: HeadShape;
  /** Main colour of the outfit: the plain top, or whatever your drawer uses it for. */
  readonly shirtColor?: string;
  /** Second colour, for your drawers (a tie, an inner top, stripes). */
  readonly accentColor?: string;
  /** Colour for your hair or hat drawer (a cap, a helmet, a hair tie). */
  readonly hatColor?: string;
  /** How far a hat's brim pushes the eyes and brows down, in canvas pixels (default 4; a deep brim about 14-18). */
  readonly hatDrop?: number;
}

export interface Character2D3DProps {
  readonly skeleton: SolvedSkeleton3D;
  readonly face: FaceParams;
  readonly style: CharacterStyle;
  readonly sunDirectionWorld: Vec3Tuple;
  readonly frameKey: number;
  readonly nightMode?: boolean;
  /**
   * Rotate the body to the spine's real direction on screen. The default rotates it the mirrored way, which only
   * shows on strong sideways leans (a lying pose); the standing shots were posed with that default, so it is opt-in.
   */
  readonly alignToSpine?: boolean;
  /**
   * Match torso cylindrical yaw & sideburns to the same right-hand 3D yaw sign as faceV2, hats, and 3D shoulders
   * (+yaw = screen-right when facing +Z). Opt-in so older compositions keep 0.0 pixel diff.
   */
  readonly alignYaw?: boolean;
  /** The person's name in set-check reports (../check.tsx). */
  readonly name?: string;
}

// Warm dark-plum ink (#241620), never cold crushed black
const INK_PLUM = "#241620";

function normalizeAngle(rad: number): number {
  let a = rad;
  while (a > Math.PI) a -= Math.PI * 2;
  while (a < -Math.PI) a += Math.PI * 2;
  return a;
}

function torsoHalfWidthAt(tNorm: number, widthScale: number): number {
  // Bean/capsule torso: smoothly rounded top hidden under head, widest at 62% height, rounded bottom
  const u = clamp(tNorm, 0, 1);
  if (u < 0.12) {
    const k = u / 0.12;
    return (62 + 36 * Math.sqrt(k)) * widthScale;
  }
  const bodyU = (u - 0.12) / 0.88;
  const topW = 98;
  const bellyW = 144;
  const bellCurve = Math.sin(bodyU * Math.PI * 0.76);
  let w = topW + (bellyW - topW) * Math.pow(bellCurve, 0.85);
  if (bodyU > 0.78) {
    const tail = (bodyU - 0.78) / 0.22;
    w *= Math.sqrt(Math.max(0.04, 1 - tail * tail * 0.92));
  }
  return w * widthScale;
}

function traceBeanTorsoPath(
  ctx: CanvasRenderingContext2D,
  cx: number,
  topY: number,
  height: number,
  widthScale: number,
): void {
  const steps = 40;
  ctx.beginPath();
  const w0 = torsoHalfWidthAt(0, widthScale);
  ctx.moveTo(cx - w0, topY + 14);
  // Smooth rounded upper dome that tucks deep underneath the head jaw (zero flat gap!)
  ctx.quadraticCurveTo(cx, topY - 18, cx + w0, topY + 14);

  for (let i = 1; i <= steps; i++) {
    const t = i / steps;
    const y = topY + t * height;
    const w = torsoHalfWidthAt(t, widthScale);
    ctx.lineTo(cx + w, y);
  }
  ctx.quadraticCurveTo(
    cx,
    topY + height + 12,
    cx - torsoHalfWidthAt(1, widthScale),
    topY + height,
  );
  for (let i = steps - 1; i >= 1; i--) {
    const t = i / steps;
    const y = topY + t * height;
    const w = torsoHalfWidthAt(t, widthScale);
    ctx.lineTo(cx - w, y);
  }
  ctx.closePath();
}

/**
 * Superellipse head contour (H/W ~ 0.93, chin taper egg = -0.10, slight facing-side cheek bulge)
 * tuned by eye.
 */
function traceSuperellipseHead(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  rx: number,
  ry: number,
  facingAsym: number,
): void {
  const N = 64;
  ctx.beginPath();
  for (let i = 0; i <= N; i++) {
    const theta = (i / N) * Math.PI * 2;
    const c = Math.cos(theta);
    const s = Math.sin(theta); // +s is downward on canvas
    const nExp = s < 0 ? 1.82 : 2.24; // slightly crowned top, fuller rounded jaw
    const sx = Math.sign(c) * Math.pow(Math.abs(c), 2 / nExp);
    const sy = Math.sign(s) * Math.pow(Math.abs(s), 2 / nExp);
    const chinTaper = 1 - 0.10 * sy;
    const cheekBulge = 1 + facingAsym * Math.sign(c) * (0.5 + 0.5 * Math.max(0, sy));
    const px = cx + rx * sx * chinTaper * cheekBulge;
    const py = cy + ry * sy;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.closePath();
}

function drawTorsoRegion(
  ctx: CanvasRenderingContext2D,
  cx: number,
  topY: number,
  bodyH: number,
  style: CharacterStyle,
  relYaw: number,
  camPitch: number,
  sun2D: readonly [number, number, number],
  widthScale: number,
  nightMode: boolean,
  alignYaw: boolean,
): void {
  const strokeW = 15;
  const lx = clamp(sun2D[0], -1, 1);
  const ly = clamp(sun2D[1], -1, 1);
  const sideSign = lx >= 0 ? 1 : -1;

  // Variable-width dark-plum outer stroke: offset dark-plum backing toward bottom & shadow side!
  ctx.save();
  ctx.translate(-sideSign * 3.5, 4.5);
  traceBeanTorsoPath(ctx, cx, topY, bodyH, widthScale);
  ctx.fillStyle = INK_PLUM;
  ctx.fill();
  ctx.strokeStyle = INK_PLUM;
  ctx.lineWidth = strokeW + 3;
  ctx.lineJoin = "round";
  ctx.stroke();
  ctx.restore();

  ctx.save();
  traceBeanTorsoPath(ctx, cx, topY, bodyH, widthScale);
  ctx.clip();

  const fill = (colour: string): void => {
    ctx.fillStyle = colour;
    ctx.fillRect(cx - 240, topY - 30, 480, bodyH + 60);
  };
  if (typeof style.outfit === "function") {
    // Drawers always get the turn the face uses, with or without alignYaw (the default mirrors the body's yaw).
    const yaw = alignYaw ? relYaw : -relYaw;
    const pen: OutfitPen = {
      ctx,
      cx,
      topY,
      bodyH,
      yaw,
      pitch: camPitch,
      style,
      ink: INK_PLUM,
      fill,
      at: (angle, t) => {
        const d = normalizeAngle(angle - yaw);
        return { x: cx + torsoHalfWidthAt(clamp(t, 0, 1), widthScale) * Math.sin(d), y: topY + t * bodyH, facing: Math.cos(d) };
      },
      patch: (from, to, t0, t1) => {
        let lo = Infinity;
        let hi = -Infinity;
        for (let k = 0; k <= 32; k++) {
          const d = normalizeAngle(from + ((to - from) * k) / 32 - yaw);
          if (Math.cos(d) < 0) continue;
          lo = Math.min(lo, Math.sin(d));
          hi = Math.max(hi, Math.sin(d));
        }
        if (lo > hi) return false;
        const steps = 24;
        const point = (t: number, side: number): [number, number] => [
          cx + torsoHalfWidthAt(clamp(t, 0, 1), widthScale) * side,
          topY + t * bodyH,
        ];
        ctx.beginPath();
        for (let k = 0; k <= steps; k++) {
          const [x, y] = point(t0 + ((t1 - t0) * k) / steps, lo);
          if (k === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        for (let k = steps; k >= 0; k--) {
          const [x, y] = point(t0 + ((t1 - t0) * k) / steps, hi);
          ctx.lineTo(x, y);
        }
        ctx.closePath();
        return true;
      },
    };
    fill(style.shirtColor ?? "#3f8f86");
    ctx.save();
    style.outfit(pen);
    ctx.restore();
  } else {
    // "plainTee", and any outfit name an older version had: one flat colour
    fill(style.shirtColor ?? "#3f8f86");
  }
  // Strong cylindrical torso shading (1.0 -> 0.60 gradient + subtle shadow-edge rim!)
  const grad = ctx.createLinearGradient(
    cx + sideSign * 145 * widthScale,
    topY + 120,
    cx - sideSign * 145 * widthScale,
    topY + 290,
  );
  grad.addColorStop(0, nightMode ? "rgba(190, 210, 255, 0.10)" : "rgba(255, 250, 235, 0.16)");
  grad.addColorStop(0.45, "rgba(0, 0, 0, 0)");
  grad.addColorStop(0.92, nightMode ? "rgba(24, 18, 42, 0.44)" : "rgba(38, 20, 34, 0.34)");
  grad.addColorStop(1, "rgba(255, 245, 240, 0.08)");
  ctx.fillStyle = grad;
  ctx.fillRect(cx - 240, topY - 30, 480, bodyH + 60);

  if (!nightMode) {
    const sheenX = cx + lx * 42 * widthScale;
    const sheenY = topY + 170 - ly * 35;
    const sheen = ctx.createRadialGradient(sheenX, sheenY, 8, sheenX, sheenY, 118);
    sheen.addColorStop(0, "rgba(255, 255, 255, 0.18)");
    sheen.addColorStop(1, "rgba(255, 255, 255, 0)");
    ctx.fillStyle = sheen;
    ctx.fillRect(cx - 240, topY - 30, 480, bodyH + 60);
  }

  // Cast chin drop-shadow at very top of shirt right under the head jaw so neck union looks grounded!
  const chinShade = ctx.createRadialGradient(cx, topY + 58, 12, cx, topY + 58, 92);
  chinShade.addColorStop(0, "rgba(28, 14, 24, 0.34)");
  chinShade.addColorStop(1, "rgba(28, 14, 24, 0)");
  ctx.fillStyle = chinShade;
  ctx.fillRect(cx - 140, topY, 280, 140);

  ctx.restore();

  // Crisp inner dark-plum outline
  ctx.save();
  traceBeanTorsoPath(ctx, cx, topY, bodyH, widthScale);
  ctx.strokeStyle = INK_PLUM;
  ctx.lineWidth = strokeW - 2;
  ctx.lineJoin = "round";
  ctx.stroke();
  ctx.restore();
}

function drawHeadRegion(
  ctx: CanvasRenderingContext2D,
  pivotX: number,
  pivotY: number,
  localHeadTilt: number,
  face: FaceParams,
  style: CharacterStyle,
  relHeadYaw: number,
  relHeadPitch: number,
  camElev: number,
  headSquash: number,
  sun2D: readonly [number, number, number],
  nightMode: boolean,
  alignYaw = false,
): void {
  const headScale = style.headScale ?? 1.0;
  // Head H/W ~ 0.92: wider, rounder jaw overlapping the torso top by ~72px!
  const rx = 188 * headScale * (1 + (1 - headSquash) * 0.42);
  const ry = 172 * headScale * headSquash;
  const isBackView = Math.abs(relHeadYaw) > Math.PI * 0.58;

  const lx = sun2D[0];
  const ly = sun2D[1];
  const lLen = Math.hypot(lx, ly) || 1;
  const ux = lx / lLen;
  const uy = ly / lLen;

  const facingAsym = clamp(Math.sin(relHeadYaw) * 0.11, -0.09, 0.09);

  ctx.save();
  ctx.translate(pivotX, pivotY);
  ctx.rotate(localHeadTilt);

  // Head center sits above neck pivot so bottom jaw sits at +18px BELOW neckPivot (overlapping torso top at -62px by 80px!)
  const cx = 0;
  const cy = -ry * (0.89 + (headDrop(style.headShape) - 1));
  const shape = style.headShape;
  const traceHead = (x: number, y: number, w: number, h: number, asym: number): void =>
    shape ? traceHeadV2(ctx, x, y, w, h, asym, shape) : traceSuperellipseHead(ctx, x, y, w, h, asym);

  // Variable-width dark-plum ink backing: thin ~7px at top/lit edge, ~18px heavy under chin & shadow side!
  ctx.save();
  ctx.translate(-ux * 4.5, 5.5);
  traceHead(cx, cy, rx + 3, ry + 3, facingAsym);
  ctx.fillStyle = INK_PLUM;
  ctx.fill();
  ctx.strokeStyle = INK_PLUM;
  ctx.lineWidth = 14;
  ctx.lineJoin = "round";
  ctx.stroke();
  ctx.restore();

  if (isBackView) {
    // 180° Back-of-head rendering (over-the-shoulder foregrounds, walking away)
    ctx.save();
    traceHead(cx, cy, rx, ry, -facingAsym);
    ctx.fillStyle = style.hairTone === "dark" ? "#2a1e18" : "#4e3422";
    ctx.fill();
    ctx.restore();

    traceHead(cx, cy, rx, ry, -facingAsym);
    ctx.strokeStyle = INK_PLUM;
    ctx.lineWidth = 12;
    ctx.stroke();

    // Hair and hats show from behind too
    drawHairOrHat(ctx, style, cx, cy, rx, ry, relHeadYaw, relHeadPitch, camElev, ux);
    ctx.restore();
    return;
  }

  // Front / 3/4 Pure Warm-White Head + Soft Feathered Radial Crescent Shading
  const v2FaceX = faceCentreX(cx, relHeadYaw);
  if (shape) {
    shadeHeadV2(ctx, { cx, cy, rx, ry, asym: facingAsym }, shape, { ux, uy }, v2FaceX, nightMode, (target) =>
      drawHairOrHat(target, style, cx, cy, rx, ry, relHeadYaw, relHeadPitch, camElev, ux),
    );
  }
  ctx.save();
  traceHead(cx, cy, rx, ry, facingAsym);
  if (!shape) {
  ctx.fillStyle = "#fdfbf8";
  ctx.fill();

  ctx.save();
  ctx.clip();
  // Soft radial gradient shifted toward the lit side so 0..0.62R stays pure white, falling off smoothly to lavender-slate on shadow side
  const litCx = cx + ux * rx * 0.34;
  const litCy = cy - uy * ry * 0.28;
  const softShade = ctx.createRadialGradient(
    litCx,
    litCy,
    rx * 0.56,
    litCx,
    litCy,
    rx * 1.36,
  );
  softShade.addColorStop(0, "rgba(220, 214, 234, 0)");
  softShade.addColorStop(0.55, nightMode ? "rgba(168, 176, 212, 0.42)" : "rgba(210, 206, 226, 0.45)");
  softShade.addColorStop(1, nightMode ? "rgba(138, 148, 192, 0.78)" : "rgba(182, 178, 204, 0.78)");
  ctx.fillStyle = softShade;
  ctx.fillRect(cx - rx - 30, cy - ry - 30, (rx + 30) * 2, (ry + 30) * 2);
  ctx.restore();
  }

  traceHead(cx, cy, rx, ry, facingAsym);
  ctx.strokeStyle = INK_PLUM;
  ctx.lineWidth = 12;
  ctx.stroke();
  ctx.restore();

  // Sideburns (for hats that expose temples)
  {
    const hairFill =
      style.hairTone === "dark"
        ? "#291d17"
        : style.hairTone === "chestnut"
          ? "#693e1e"
          : "#4b3424";
    const drawSideburn = (side: -1 | 1) => {
      const basePhi = side * 1.18;
      const d = normalizeAngle(alignYaw ? basePhi + relHeadYaw : basePhi - relHeadYaw);
      if (alignYaw && Math.cos(d) <= 0.16) {
        return;
      }
      const vis = clamp(Math.cos(d * 0.65), 0.15, 1);
      const sx =
        cx +
        side * (rx - (alignYaw ? 15 : 12) * vis) +
        Math.sin(alignYaw ? relHeadYaw : -relHeadYaw) * (alignYaw ? -12 : 10);
      const sy = cy - ry * 0.34 - Math.sin(relHeadPitch) * 10;

      ctx.save();
      ctx.fillStyle = hairFill;
      ctx.strokeStyle = INK_PLUM;
      ctx.lineJoin = "round";
      if (style.hairTone === "dark") {
        const w = 15 * vis;
        const h = 54;
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.moveTo(sx - side * 14, sy - 20);
        ctx.quadraticCurveTo(sx + side * w, sy + 6, sx + side * (w * 0.4), sy + h);
        ctx.lineTo(sx - side * 12, sy + h - 12);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      } else {
        const w = 30 * vis;
        const h = 62;
        ctx.lineWidth = 10;
        ctx.beginPath();
        ctx.moveTo(sx - side * 16, sy - 14);
        ctx.lineTo(sx + side * (w + 10), sy + 2);
        ctx.lineTo(sx + side * (w - 2), sy + 18);
        ctx.lineTo(sx + side * (w + 12), sy + 30);
        ctx.lineTo(sx + side * (w - 6), sy + h);
        ctx.lineTo(sx - side * 14, sy + h - 8);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }
      ctx.restore();
    };
    drawSideburn(-1);
    drawSideburn(1);
  }

  if (shape) {
    drawFaceV2(ctx, face, {
      cx,
      cy,
      ry,
      yaw: relHeadYaw,
      pitch: relHeadPitch,
      scale: headScale,
      shape,
      hatDrop: style.hatDrop ?? 4,
      moustache: style.hasMoustache,
      goatee: style.hasGoatee ?? false,
      glasses: style.hasGlasses ?? false,
    });
    drawHairOrHat(ctx, style, cx, cy, rx, ry, relHeadYaw, relHeadPitch, camElev, ux);
    ctx.restore();
    return;
  }

  // Facial features shifted toward facing direction (measured +0.08..0.14 W, eye spacing 0.26 W!)
  const faceX = cx + clamp(Math.sin(relHeadYaw), -0.78, 0.78) * 66;
  const faceY = cy + clamp(Math.sin(relHeadPitch), -0.65, 0.65) * 40 + 10;
  const yawForeshorten = clamp(Math.cos(relHeadYaw), 0.52, 1);
  const eyeSpan = (face.eyeStyle === "wide" ? 34 : 44) * yawForeshorten * headScale;
  const eyeY = faceY - 22 * headScale;
  const featureInk = "#3e3740";

  const drawSingleEye = (ex: number, side: -1 | 1) => {
    const s = face.eyeScale * headScale * (side * Math.sin(relHeadYaw) > 0 ? 1.03 : 0.96);
    ctx.save();
    ctx.translate(ex, eyeY);

    if (face.eyeOpen <= 0.14) {
      ctx.strokeStyle = featureInk;
      ctx.lineWidth = 9.5 * headScale;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(-18 * s, 2);
      ctx.quadraticCurveTo(0, 5, 18 * s, 2);
      ctx.stroke();
    } else if (face.eyeStyle === "dot") {
      const erx = 13.5 * s;
      const ery = 18.5 * s * face.eyeOpen;
      ctx.fillStyle = INK_PLUM;
      ctx.beginPath();
      ctx.ellipse(face.pupilX * 5, -face.pupilY * 4, erx, ery, 0, 0, Math.PI * 2);
      ctx.fill();
    } else if (face.eyeStyle === "wide") {
      // Nearly touching shock sclera circles (characters.md §1.4: 0.22 W diameter, small pupil dots)
      const erx = 29 * s;
      const ery = 30 * s * clamp(face.eyeOpen, 0.25, 1.15);
      ctx.fillStyle = "#ffffff";
      ctx.strokeStyle = "#6c6570";
      ctx.lineWidth = 7 * headScale;
      ctx.beginPath();
      ctx.ellipse(0, 0, erx, ery, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = INK_PLUM;
      ctx.beginPath();
      ctx.ellipse(face.pupilX * 8, -face.pupilY * 6, 7.5 * s, 8.5 * s, 0, 0, Math.PI * 2);
      ctx.fill();
    } else if (face.eyeStyle === "lidded") {
      // Deadpan lidded half-disc eye
      const erx = 19 * s;
      const ery = 21 * s * face.eyeOpen;
      ctx.save();
      ctx.beginPath();
      ctx.rect(-erx - 8, -ery * 0.18, (erx + 8) * 2, ery * 1.5);
      ctx.clip();
      ctx.fillStyle = "#4d464f";
      ctx.beginPath();
      ctx.ellipse(face.pupilX * 5, 2, erx, ery, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      ctx.strokeStyle = "#5f5862";
      ctx.lineWidth = 9.5 * headScale;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(-erx - 6, -ery * 0.16);
      ctx.lineTo(erx + 6, -ery * 0.16);
      ctx.stroke();
    } else {
      ctx.strokeStyle = INK_PLUM;
      ctx.lineWidth = 8.5 * headScale;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.arc(0, 6, 15 * s, Math.PI * 1.12, Math.PI * 1.88);
      ctx.stroke();
    }
    ctx.restore();
  };

  drawSingleEye(faceX - eyeSpan, -1);
  drawSingleEye(faceX + eyeSpan, 1);

  // Tapered expressive eyebrows
  const drawBrow = (bx: number, side: -1 | 1, angle: number, raise: number) => {
    const by = eyeY - (34 + raise * 20) * headScale;
    const rot = -side * angle;
    ctx.save();
    ctx.translate(bx, by);
    ctx.rotate(rot);
    ctx.strokeStyle = "#453d47";
    ctx.lineWidth = 11.5 * headScale;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(-22 * yawForeshorten * headScale, 0);
    ctx.quadraticCurveTo(0, -3, 22 * yawForeshorten * headScale, 0);
    ctx.stroke();
    ctx.restore();
  };
  drawBrow(faceX - eyeSpan - 2, -1, face.browAngleL, face.browRaiseL);
  drawBrow(faceX + eyeSpan + 2, 1, face.browAngleR, face.browRaiseR);

  // Optional brown goatee loop around mouth
  const mouthY = faceY + (style.hasMoustache ? 38 : 34) * headScale;
  const mw = 34 * face.mouthWidth * yawForeshorten * headScale;
  if (style.hasGoatee) {
    ctx.save();
    ctx.translate(faceX, mouthY - 2);
    ctx.fillStyle = "#6c4828";
    ctx.strokeStyle = INK_PLUM;
    ctx.lineWidth = 7;
    ctx.beginPath();
    ctx.roundRect(-mw * 1.34, -28, mw * 2.68, 58, 24);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  // Mouth (burgundy interior #54212a + teeth bar + coral tongue)
  ctx.save();
  ctx.translate(faceX, mouthY);
  if (face.mouthStyle === "openOval" || face.mouthOpen > 0.22) {
    const mh = Math.max(10, 25 * face.mouthOpen * headScale);
    if (face.mouthStyle === "teethGrin") {
      ctx.fillStyle = "#ffffff";
      ctx.strokeStyle = "#4d454f";
      ctx.lineWidth = 8 * headScale;
      ctx.beginPath();
      ctx.roundRect(-mw, -mh * 0.58, mw * 2, mh * 1.18, 12);
      ctx.fill();
      ctx.stroke();

      ctx.strokeStyle = "#4d454f";
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(-mw + 5, 0);
      ctx.lineTo(mw - 5, 0);
      for (const tx of [-0.48, 0, 0.48]) {
        ctx.moveTo(mw * tx, -mh * 0.52);
        ctx.lineTo(mw * tx, mh * 0.56);
      }
      ctx.stroke();
    } else {
      ctx.fillStyle = "#4e222b";
      ctx.strokeStyle = INK_PLUM;
      ctx.lineWidth = 8.5 * headScale;
      ctx.beginPath();
      ctx.roundRect(-mw, -mh * 0.72, mw * 2, mh * 1.44, mh * 0.68);
      ctx.fill();
      ctx.save();
      ctx.clip();
      // White upper teeth strip
      ctx.fillStyle = "#fcfbf9";
      ctx.fillRect(-mw, -mh * 0.74, mw * 2, mh * 0.42);
      // Coral-pink tongue at bottom
      ctx.fillStyle = "#eb636b";
      ctx.beginPath();
      ctx.ellipse(0, mh * 0.66, mw * 0.76, mh * 0.48, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      ctx.stroke();
    }
  } else {
    ctx.strokeStyle = "#4e4650";
    ctx.lineWidth = 9.5 * headScale;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(-mw * 0.75, -face.mouthCurve * 5);
    ctx.quadraticCurveTo(0, face.mouthCurve * 15, mw * 0.75, -face.mouthCurve * 5);
    ctx.stroke();
  }
  ctx.restore();

  if (style.hasMoustache) {
    const my = faceY + 12 * headScale;
    const ms = yawForeshorten * headScale;
    ctx.save();
    ctx.translate(faceX, my);
    ctx.fillStyle = "#4b3424";
    ctx.strokeStyle = INK_PLUM;
    ctx.lineWidth = 8;
    ctx.lineJoin = "round";
    for (const dir of [-1, 1] as const) {
      ctx.beginPath();
      ctx.moveTo(0, -3);
      ctx.bezierCurveTo(dir * 16 * ms, -15, dir * 34 * ms, 4, dir * 48 * ms, -8);
      ctx.bezierCurveTo(dir * 46 * ms, 14, dir * 20 * ms, 18, 0, 7);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    }
    ctx.restore();
  }

  // Sweat drop
  if (face.sweatDrop > 0.05) {
    ctx.save();
    ctx.globalAlpha = clamp(face.sweatDrop, 0, 1);
    const sx = faceX + eyeSpan + 38 * headScale;
    const sy = eyeY - 24 * headScale;
    ctx.fillStyle = "#7ed0ff";
    ctx.strokeStyle = INK_PLUM;
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(sx, sy - 17);
    ctx.bezierCurveTo(sx + 13, sy, sx + 11, sy + 15, sx, sy + 15);
    ctx.bezierCurveTo(sx - 11, sy + 15, sx - 13, sy, sx, sy - 17);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  // Anger vein
  if (face.angerVein > 0.05) {
    ctx.save();
    ctx.globalAlpha = clamp(face.angerVein, 0, 1);
    ctx.translate(cx + rx * 0.48, cy - ry * 0.56);
    ctx.strokeStyle = "#d93b3b";
    ctx.lineWidth = 5.5;
    ctx.lineCap = "round";
    for (let q = 0; q < 4; q++) {
      ctx.rotate(Math.PI / 2);
      ctx.beginPath();
      ctx.moveTo(4, 14);
      ctx.quadraticCurveTo(4, 4, 14, 4);
      ctx.stroke();
    }
    ctx.restore();
  }

  // Optional round tortoiseshell glasses + pearl eyeglass chain
  if (style.hasGlasses) {
    ctx.save();
    const gr = 32 * headScale;
    const gSpan = eyeSpan;
    ctx.strokeStyle = "#31242b";
    ctx.lineWidth = 7.5 * headScale;
    ctx.fillStyle = "rgba(215, 244, 255, 0.24)";
    for (const side of [-1, 1] as const) {
      ctx.beginPath();
      ctx.ellipse(faceX + side * gSpan, eyeY + 2, gr * yawForeshorten, gr * 0.9, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
    // Bridge
    ctx.beginPath();
    ctx.moveTo(faceX - gSpan + gr * yawForeshorten, eyeY);
    ctx.quadraticCurveTo(faceX, eyeY - 7, faceX + gSpan - gr * yawForeshorten, eyeY);
    ctx.stroke();
    // Gold beaded eyeglass chains hanging down sides
    ctx.strokeStyle = "#e6be53";
    ctx.lineWidth = 4.5;
    ctx.setLineDash([5, 5]);
    for (const side of [-1, 1] as const) {
      const gx = faceX + side * (gSpan + gr * yawForeshorten);
      ctx.beginPath();
      ctx.moveTo(gx, eyeY + 6);
      ctx.quadraticCurveTo(gx + side * 8, eyeY + 78, gx - side * 12, eyeY + 132);
      ctx.stroke();
    }
    ctx.setLineDash([]);
    ctx.restore();
  }

  drawHairOrHat(ctx, style, cx, cy, rx, ry, relHeadYaw, relHeadPitch, camElev, ux);

  ctx.restore();
}

function drawHairOrHat(
  ctx: CanvasRenderingContext2D,
  style: CharacterStyle,
  cx: number,
  cy: number,
  rx: number,
  ry: number,
  relHeadYaw: number,
  relHeadPitch: number,
  camElev: number,
  _ux: number,
): void {
  if (typeof style.hat !== "function") return;
  const pen: HairPen = {
    ctx,
    cx,
    cy,
    rx,
    ry,
    yaw: relHeadYaw,
    pitch: relHeadPitch,
    cameraPitch: camElev,
    faceX: faceCentreX(cx, relHeadYaw),
    back: Math.abs(relHeadYaw) > Math.PI * 0.58,
    hairColour: hairColour(style),
    style,
    ink: INK_PLUM,
  };
  ctx.save();
  style.hat(pen);
  ctx.restore();
}

function hairColour(style: CharacterStyle): string {
  return style.hairTone === "dark" ? "#291d17" : style.hairTone === "chestnut" ? "#693e1e" : "#4b3424";
}

/**
 * Draws BOTH the cylinder-wrapped bean torso AND the head/hat onto ONE unified 1024x1440 canvas
 * around a shared 2D neck pivot (cx = 512, neckY = 760).
 * Because torso top sits at neckY - 62 and chin sits at neckY + 18 (80px overlap on the same plane!),
 * the head and body are 100% physically welded at every camera angle, tilt, or crouch.
 */
function drawUnifiedUpperBody(
  canvas: HTMLCanvasElement,
  face: FaceParams,
  style: CharacterStyle,
  relTorsoYaw: number,
  relHeadYaw: number,
  relHeadPitch: number,
  localHeadTilt: number,
  camElev: number,
  headSquash: number,
  sunTorso2D: readonly [number, number, number],
  sunHead2D: readonly [number, number, number],
  nightMode: boolean,
  alignYaw = false,
): void {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  const cx = canvas.width * 0.5; // 512
  const neckY = 760;
  const torsoTopY = neckY - 62;
  const torsoBodyH = 520;
  const widthScale = style.torsoWidthScale ?? 1.0;

  // 1. Draw rounded bean torso first (extends 62px up underneath the head!)
  drawTorsoRegion(
    ctx,
    cx,
    torsoTopY,
    torsoBodyH,
    style,
    relTorsoYaw,
    camElev,
    sunTorso2D,
    widthScale,
    nightMode,
    alignYaw,
  );

  // 2. Draw head & hat directly over the shared neck pivot (unless submerged in trash can!)
  if (!style.hideHead) {
    drawHeadRegion(
      ctx,
      cx,
      neckY,
      localHeadTilt,
      face,
      style,
      relHeadYaw,
      relHeadPitch,
      camElev,
      headSquash,
      sunHead2D,
      nightMode,
      alignYaw,
    );
  }
}

function createMaskedShadowMaterial(maskTex: THREE.CanvasTexture, opacity = 0.22): THREE.ShadowMaterial {
  const mat = new THREE.ShadowMaterial({
    color: new THREE.Color("#3b4c73"),
    opacity,
    transparent: true,
    depthWrite: false,
  });
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uAlphaMask = { value: maskTex };
    shader.vertexShader = shader.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec2 vMaskUv;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvMaskUv = uv;");
    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        "#include <common>\nuniform sampler2D uAlphaMask;\nvarying vec2 vMaskUv;",
      )
      .replace(
        "void main() {",
        "void main() {\n  if (texture2D(uAlphaMask, vMaskUv).a < 0.5) discard;",
      );
  };
  mat.customProgramCacheKey = () => "toon-masked-shadow-v2";
  return mat;
}

interface LimbTubeProps {
  readonly start: THREE.Vector3;
  readonly mid: THREE.Vector3;
  readonly end: THREE.Vector3;
  readonly toe?: THREE.Vector3;
  readonly radius: number;
  readonly endCapScale?: number;
  readonly castShadow?: boolean;
}

const LimbTubeMesh: React.FC<LimbTubeProps> = ({
  start,
  mid,
  end,
  toe,
  radius,
  endCapScale = 1.25,
  castShadow = true,
}) => {
  const { tubeGeo, footGeo, footPos, footQuat } = useMemo(() => {
    const midLinear = start.clone().add(end).multiplyScalar(0.5);
    const ctrl = midLinear.clone().addScaledVector(mid.clone().sub(midLinear), 1.75);
    const curve = new THREE.QuadraticBezierCurve3(start.clone(), ctrl, end.clone());
    const tGeo = new THREE.TubeGeometry(curve, 24, radius, 12, false);

    if (!toe) {
      return { tubeGeo: tGeo, footGeo: null, footPos: null, footQuat: null };
    }
    const footVec = toe.clone().sub(end);
    const footLen = Math.max(0.06, footVec.length());
    const fGeo = new THREE.CapsuleGeometry(radius * 1.08, footLen * 0.62, 8, 12);
    const center = end.clone().addScaledVector(footVec, 0.45);
    const q = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0),
      footVec.clone().normalize(),
    );
    return { tubeGeo: tGeo, footGeo: fGeo, footPos: center, footQuat: q };
  }, [start, mid, end, toe, radius]);

  useEffect(() => {
    return () => {
      tubeGeo.dispose();
      footGeo?.dispose();
    };
  }, [tubeGeo, footGeo]);

  return (
    <group>
      <mesh geometry={tubeGeo} castShadow={castShadow}>
        <meshBasicMaterial color={INK_PLUM} toneMapped={false} />
      </mesh>
      <mesh position={[start.x, start.y, start.z]} castShadow={castShadow}>
        <sphereGeometry args={[radius * 0.98, 12, 12]} />
        <meshBasicMaterial color={INK_PLUM} toneMapped={false} />
      </mesh>
      <mesh position={[end.x, end.y, end.z]} castShadow={castShadow}>
        <sphereGeometry args={[radius * endCapScale, 12, 12]} />
        <meshBasicMaterial color={INK_PLUM} toneMapped={false} />
      </mesh>
      {footGeo && footPos && footQuat && (
        <mesh
          geometry={footGeo}
          position={[footPos.x, footPos.y, footPos.z]}
          quaternion={footQuat}
          castShadow={castShadow}
        >
          <meshBasicMaterial color={INK_PLUM} toneMapped={false} />
        </mesh>
      )}
    </group>
  );
};

export const Character2D3D: React.FC<Character2D3DProps> = ({
  skeleton,
  face,
  style,
  sunDirectionWorld,
  frameKey,
  nightMode = false,
  alignToSpine = false,
  alignYaw = false,
  name,
}) => {
  const { camera } = useThree();
  // For the set check (../check.tsx): the joints it tests, read from the solved skeleton. Draws nothing.
  const actor = {
    name: name ?? "person",
    head: skeleton.head,
    neck: skeleton.neck,
    chest: skeleton.chest,
    hips: skeleton.hips,
    arms: [[skeleton.shoulderL, skeleton.elbowL, skeleton.handL], [skeleton.shoulderR, skeleton.elbowR, skeleton.handR]],
    legs: [[skeleton.hipL, skeleton.kneeL, skeleton.footL], [skeleton.hipR, skeleton.kneeR, skeleton.footR]],
  };
  // Thin noodle-ink limbs (~0.055 W, ink-dot hands!)
  const limbRadius = style.limbRadius ?? 0.019;

  const upperCanvas = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 1024;
    c.height = 1440;
    return c;
  }, []);

  const upperTex = useMemo(() => {
    const t = new THREE.CanvasTexture(upperCanvas);
    t.colorSpace = THREE.SRGBColorSpace;
    t.minFilter = THREE.LinearFilter;
    t.magFilter = THREE.LinearFilter;
    return t;
  }, [upperCanvas]);

  const upperShadowMat = useMemo(() => createMaskedShadowMaterial(upperTex, 0.22), [upperTex]);

  useEffect(() => {
    return () => {
      upperTex.dispose();
      upperShadowMat.dispose();
    };
  }, [upperTex, upperShadowMat]);

  const { planePos, planeQuat, planeW, planeH } = useMemo(() => {
    camera.updateMatrixWorld();

    const toCam = camera.position.clone().sub(skeleton.chest);
    const camAzimuth = Math.atan2(toCam.x, toCam.z);
    const camHorizDist = Math.hypot(toCam.x, toCam.z) || 1e-4;
    const camElev = Math.atan2(toCam.y, camHorizDist);

    const rawTorsoYaw = normalizeAngle(skeleton.bodyYaw - camAzimuth);
    const relTorsoYaw = alignYaw ? -rawTorsoYaw : rawTorsoYaw;
    const relHeadYaw = normalizeAngle(skeleton.headYaw - camAzimuth);

    const invCamQuat = camera.quaternion.clone().invert();
    const sunWorld = new THREE.Vector3(
      sunDirectionWorld[0],
      sunDirectionWorld[1],
      sunDirectionWorld[2],
    ).normalize();
    const sunView = sunWorld.clone().applyQuaternion(invCamQuat);

    // Project full 3D spine vector (hips -> neck) into camera view space (supports 360° roll including upside-down trash dive!)
    const spineVecView = skeleton.neck
      .clone()
      .sub(skeleton.hips)
      .applyQuaternion(invCamQuat);
    const rollSign = alignToSpine ? 1 : -1;
    const screenSpineRoll = rollSign * Math.atan2(spineVecView.x, spineVecView.y);

    const headUpWorld = new THREE.Vector3(0, 1, 0).applyEuler(
      new THREE.Euler(skeleton.headPitch, skeleton.headYaw, skeleton.headRoll, "YXZ"),
    );
    const headUpView = headUpWorld.applyQuaternion(invCamQuat);
    const screenHeadRoll = rollSign * Math.atan2(headUpView.x, headUpView.y);
    const localHeadTilt = clamp(normalizeAngle(screenHeadRoll - screenSpineRoll), -0.62, 0.62);

    const rotate2D = (vx: number, vy: number, ang: number): readonly [number, number, number] => {
      const c = Math.cos(ang);
      const s = Math.sin(ang);
      return [vx * c - vy * s, vx * s + vy * c, sunView.z] as const;
    };

    drawUnifiedUpperBody(
      upperCanvas,
      face,
      style,
      relTorsoYaw,
      relHeadYaw,
      skeleton.headPitch * Math.cos(relHeadYaw),
      localHeadTilt,
      camElev + skeleton.spinePitch * Math.cos(relTorsoYaw),
      skeleton.headSquash,
      rotate2D(sunView.x, sunView.y, screenSpineRoll),
      rotate2D(sunView.x, sunView.y, screenHeadRoll),
      nightMode,
      alignYaw,
    );
    upperTex.needsUpdate = true;

    // Map canvas coordinates cleanly to 3D spine:
    // On canvas (H = 1440, y=0 top, y=1440 bottom): neckY = 760, torsoBottomY = 1218 => torsoSpanPx = 458px!
    const spineLen = Math.max(0.38, skeleton.hips.distanceTo(skeleton.neck));
    const worldPerPx = (spineLen * 1.04) / 458;
    const pH = 1440 * worldPerPx;
    const pW = 1024 * worldPerPx;

    // Canvas center is at y = 720, which is 40px ABOVE neckY (760)!
    const spineDirWorld = skeleton.neck.clone().sub(skeleton.hips).normalize();
    const neckOffsetToCanvasCenter = 40 * worldPerPx;
    const pPos = skeleton.neck.clone().addScaledVector(spineDirWorld, neckOffsetToCanvasCenter);

    const pQuat = camera.quaternion
      .clone()
      .multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), -screenSpineRoll));

    void frameKey;
    return { planePos: pPos, planeQuat: pQuat, planeW: pW, planeH: pH };
  }, [
    camera,
    skeleton,
    face,
    style,
    sunDirectionWorld,
    upperCanvas,
    upperTex,
    nightMode,
    alignToSpine,
    alignYaw,
    frameKey,
  ]);

  const softContactTex = useMemo(() => {
    if (!alignYaw) return null;
    const c = document.createElement("canvas");
    c.width = 128;
    c.height = 128;
    const g = c.getContext("2d");
    if (g) {
      const gr = g.createRadialGradient(64, 64, 8, 64, 64, 60);
      gr.addColorStop(0, "rgba(32, 20, 36, 0.42)");
      gr.addColorStop(0.55, "rgba(32, 20, 36, 0.22)");
      gr.addColorStop(1, "rgba(32, 20, 36, 0)");
      g.fillStyle = gr;
      g.fillRect(0, 0, 128, 128);
    }
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, [alignYaw]);

  useEffect(() => () => softContactTex?.dispose(), [softContactTex]);

  const sunNorm = new THREE.Vector3(
    sunDirectionWorld[0],
    Math.max(0.45, sunDirectionWorld[1]),
    sunDirectionWorld[2],
  ).normalize();
  const shadowScale = Math.max(0, skeleton.chest.y) / sunNorm.y;
  const groundShadowX = skeleton.chest.x - sunNorm.x * shadowScale;
  const groundShadowZ = skeleton.chest.z - sunNorm.z * shadowScale;

  // Grounded contact shadow directly beneath feet when alignYaw is enabled (zero floating spider-limb shadows!)
  const footGroundY = Math.max(0.004, Math.min(skeleton.footL.y, skeleton.footR.y) - 0.024);
  const footMidX = (skeleton.footL.x + skeleton.footR.x) * 0.5 - sunNorm.x * 0.06;
  const footMidZ = (skeleton.footL.z + skeleton.footR.z) * 0.5 - sunNorm.z * 0.06;

  return (
    <group userData={{ actor }}>
      {/* Soft Contact Ground Shadow Blob under character & feet (lighting.md §4) */}
      {alignYaw && softContactTex ? (
        <mesh
          rotation={[-Math.PI / 2, 0, 0]}
          position={[footMidX, footGroundY, footMidZ]}
          scale={[1.18, 0.72, 1]}
        >
          <planeGeometry args={[0.76, 0.76]} />
          <meshBasicMaterial
            map={softContactTex}
            transparent
            opacity={nightMode ? 0.65 : 1}
            depthWrite={false}
            toneMapped={false}
          />
        </mesh>
      ) : (
        !nightMode && (
          <mesh
            rotation={[-Math.PI / 2, 0, 0]}
            position={[groundShadowX, 0.003, groundShadowZ]}
          >
            <circleGeometry args={[0.30, 24]} />
            <meshBasicMaterial
              color="#2b2126"
              transparent
              opacity={0.28}
              depthWrite={false}
            />
          </mesh>
        )
      )}

      {/* True 3D Thin-Ink Legs */}
      <LimbTubeMesh
        start={skeleton.hipL}
        mid={skeleton.kneeL}
        end={skeleton.footL}
        toe={skeleton.toeL}
        radius={limbRadius}
        endCapScale={1.08}
        castShadow={!alignYaw}
      />
      <LimbTubeMesh
        start={skeleton.hipR}
        mid={skeleton.kneeR}
        end={skeleton.footR}
        toe={skeleton.toeR}
        radius={limbRadius}
        endCapScale={1.08}
        castShadow={!alignYaw}
      />

      {/* True 3D Thin-Ink Arms with Ink-Dot Hands */}
      <LimbTubeMesh
        start={skeleton.shoulderL}
        mid={skeleton.elbowL}
        end={skeleton.handL}
        radius={limbRadius}
        endCapScale={1.55}
        castShadow={!alignYaw}
      />
      <LimbTubeMesh
        start={skeleton.shoulderR}
        mid={skeleton.elbowR}
        end={skeleton.handR}
        radius={limbRadius}
        endCapScale={1.55}
        castShadow={!alignYaw}
      />

      {/* Unified Welded Head + Cylinder-Wrapped Torso Plane + Real Shadow Receiver */}
      <group position={[planePos.x, planePos.y, planePos.z]} quaternion={planeQuat}>
        <mesh>
          <planeGeometry args={[planeW, planeH]} />
          <meshBasicMaterial
            map={upperTex}
            alphaTest={0.45}
            transparent
            toneMapped={false}
          />
        </mesh>
        <mesh position={[0, 0, 0.003]} receiveShadow material={upperShadowMat}>
          <planeGeometry args={[planeW, planeH]} />
        </mesh>
      </group>
    </group>
  );
};
