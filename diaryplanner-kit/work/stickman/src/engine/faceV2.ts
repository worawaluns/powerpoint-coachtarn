import { FaceParams } from "./expressions";
import { clamp, lerp } from "./skeleton3d";

/**
 * Face look v2: wide smiles, a soft shadow on the face and several head shapes.
 * Our own head shapes per character, layered face shadow and features that fill the face. Opt-in via style.headShape.
 */
export type HeadShape = "wedge" | "square" | "round" | "long";

interface ShapeSpec {
  /** Lower-half corner: 2 is an ellipse, higher is squarer. */
  readonly n: number;
  /** How much the chin narrows. */
  readonly taper: number;
  /** Lower-half height. */
  readonly drop: number;
  readonly cheek: number;
  readonly cheekAt: number;
}

const SHAPES: Record<HeadShape, ShapeSpec> = {
  wedge: { n: 2.55, taper: 0.3, drop: 1.08, cheek: 0.05, cheekAt: 0.36 },
  square: { n: 3.3, taper: 0.12, drop: 1.07, cheek: 0.0, cheekAt: 0.5 },
  round: { n: 2.5, taper: 0.02, drop: 1.0, cheek: 0.07, cheekAt: 0.52 },
  long: { n: 2.7, taper: 0.2, drop: 1.22, cheek: 0.0, cheekAt: 0.3 },
};

export const headDrop = (shape: HeadShape | undefined): number => (shape ? SHAPES[shape].drop : 1);

/** Eases in, so cheeks join the crown without a corner. */
const smooth = (t: number): number => {
  const x = clamp(t, 0, 1);
  return x * x * (3 - 2 * x);
};

const INK = "#241620";
const FEATURE = "#2e242f";

/** Crown matches the old head (so every hat still fits); cheeks, jaw and chin come from the character's shape. */
export function traceHeadV2(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  rx: number,
  ry: number,
  facingAsym: number,
  shape: HeadShape,
): void {
  const p = SHAPES[shape];
  const N = 96;
  ctx.beginPath();
  for (let i = 0; i <= N; i++) {
    const a = (i / N) * Math.PI * 2;
    const c = Math.cos(a);
    const s = Math.sin(a);
    const n = s < 0 ? 1.82 : p.n;
    const sx = Math.sign(c) * Math.pow(Math.abs(c), 2 / n);
    const sy = Math.sign(s) * Math.pow(Math.abs(s), 2 / n);
    const v = Math.max(0, sy);
    const width =
      sy < 0
        ? 1 - 0.1 * sy
        : 1 - p.taper * Math.pow(v, 2.1) + p.cheek * Math.exp(-Math.pow((v - p.cheekAt) / 0.3, 2)) * smooth(v / 0.34);
    // the cheek on the far side of a turned head is flatter, the near jaw fuller
    const turn = 1 + facingAsym * 1.5 * Math.sign(c) * (0.35 + 0.65 * v);
    const px = cx + rx * sx * width * turn + facingAsym * rx * 0.7 * v * v;
    const py = cy + ry * sy * (sy < 0 ? 1 : p.drop);
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.closePath();
}

let scratch: HTMLCanvasElement | null = null;

/** Three layers: turned-away side and chin, the shadow the hair or hat casts, and soft cheeks. */
export function shadeHeadV2(
  ctx: CanvasRenderingContext2D,
  box: { readonly cx: number; readonly cy: number; readonly rx: number; readonly ry: number; readonly asym: number },
  shape: HeadShape,
  light: { readonly ux: number; readonly uy: number },
  faceX: number,
  nightMode: boolean,
  drawHat: (target: CanvasRenderingContext2D) => void,
): void {
  const { cx, cy, rx, ry, asym } = box;
  const trace = (dx = 0, dy = 0, k = 1): void => traceHeadV2(ctx, cx + dx, cy + dy, rx * k, ry * k, asym, shape);
  const side = Math.abs(light.ux) < 0.12 ? -1 : Math.sign(light.ux);
  const reach = 0.12 + 0.11 * Math.min(1, Math.abs(light.ux) * 1.4);

  ctx.save();
  trace();
  const base = ctx.createLinearGradient(cx + side * rx, cy - ry, cx - side * rx, cy + ry);
  base.addColorStop(0, nightMode ? "#f4f2fb" : "#fffefa");
  base.addColorStop(1, nightMode ? "#d9d8ee" : "#f1ebf1");
  ctx.fillStyle = base;
  ctx.fill();
  ctx.clip();

  // soft falloff, then a firmer crescent that shows the cheek and jaw planes
  for (const [k, blur, color] of [
    [1.35, 22, nightMode ? "rgba(128,130,188,.55)" : "rgba(186,172,208,.55)"],
    [0.78, 5, nightMode ? "rgba(98,102,168,.68)" : "rgba(146,130,180,.72)"],
  ] as const) {
    ctx.save();
    ctx.filter = `blur(${blur}px)`;
    trace(side * rx * reach * k, -ry * 0.13 * k, 1.0);
    ctx.rect(cx - rx * 2, cy - ry * 2, rx * 4, ry * 4.4);
    ctx.fillStyle = color;
    ctx.fill("evenodd");
    ctx.restore();
  }

  // cheeks
  for (const s of [-1, 1] as const) {
    const x = faceX + s * rx * 0.56;
    const y = cy + ry * 0.34;
    const g = ctx.createRadialGradient(x, y, 4, x, y, rx * 0.25);
    g.addColorStop(0, nightMode ? "rgba(214,140,170,.16)" : "rgba(240,142,128,.2)");
    g.addColorStop(1, "rgba(240,142,128,0)");
    ctx.fillStyle = g;
    ctx.fillRect(x - rx * 0.3, y - rx * 0.3, rx * 0.6, rx * 0.6);
  }

  // real cast shadow: the hat's own silhouette, dropped onto the face
  const canvas = ctx.canvas;
  scratch = scratch ?? document.createElement("canvas");
  scratch.width = canvas.width;
  scratch.height = canvas.height;
  const q = scratch.getContext("2d");
  if (q) {
    q.setTransform(ctx.getTransform());
    drawHat(q);
    q.setTransform(1, 0, 0, 1, 0, 0);
    q.globalCompositeOperation = "source-in";
    q.fillStyle = nightMode ? "#5d5f9c" : "#86719f";
    q.fillRect(0, 0, scratch.width, scratch.height);
    q.globalCompositeOperation = "source-over";
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 0.5;
    ctx.filter = "blur(4px)";
    ctx.drawImage(scratch, -side * 9, 21);
    ctx.restore();
  }
  ctx.restore();
}

export interface FaceV2Options {
  readonly cx: number;
  readonly cy: number;
  readonly ry: number;
  readonly yaw: number;
  readonly pitch: number;
  readonly scale: number;
  readonly shape: HeadShape;
  /** Low brims need the face moved down. */
  readonly hatDrop: number;
  readonly moustache: boolean;
  readonly goatee: boolean;
  readonly glasses: boolean;
}

/** Strong turns push the features further round instead of squeezing them in the middle. */
export const faceCentreX = (cx: number, yaw: number): number => {
  const s = clamp(Math.sin(yaw), -0.78, 0.78);
  return cx + s * (58 + 22 * clamp((Math.abs(s) - 0.5) / 0.28, 0, 1));
};

export function drawFaceV2(ctx: CanvasRenderingContext2D, face: FaceParams, o: FaceV2Options): void {
  const k = o.scale;
  const fore = clamp(Math.cos(o.yaw), 0.7, 1);
  const x0 = faceCentreX(o.cx, o.yaw);
  const y0 = o.cy + clamp(Math.sin(o.pitch), -0.65, 0.65) * 34 + o.hatDrop;
  const wide = face.eyeStyle === "wide";
  const span = (wide ? 49 : o.glasses ? 60 : 64) * fore * k;
  const eyeY = y0 - 6 * k;
  const near = Math.sign(Math.sin(o.yaw));
  const size = (side: -1 | 1): number => k * face.eyeScale * (1 + (Math.abs(o.yaw) > 0.1 ? side * near * 0.06 : 0));
  ctx.save();
  ctx.lineJoin = "round";
  ctx.lineCap = "round";

  const eye = (side: -1 | 1): void => {
    const s = size(side);
    ctx.save();
    ctx.translate(x0 + side * span, eyeY);
    ctx.scale(lerp(1, fore, 0.6), 1);
    if (face.eyeOpen <= 0.14) {
      ctx.strokeStyle = FEATURE;
      ctx.lineWidth = 11 * k;
      ctx.beginPath();
      ctx.moveTo(-27 * s, 4);
      ctx.quadraticCurveTo(0, 13 * s, 27 * s, 4);
      ctx.stroke();
    } else if (face.eyeStyle === "dot") {
      ctx.fillStyle = FEATURE;
      ctx.beginPath();
      ctx.ellipse(face.pupilX * 11, -face.pupilY * 5, 18 * s, 25 * s * face.eyeOpen, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "rgba(255,255,255,.92)";
      ctx.beginPath();
      ctx.arc(face.pupilX * 11 - 6 * s, -10 * s * face.eyeOpen, 5 * s, 0, Math.PI * 2);
      ctx.fill();
    } else if (wide) {
      const ex = 38 * s;
      const ey = 42 * s * clamp(face.eyeOpen, 0.25, 1.15);
      ctx.fillStyle = "#ffffff";
      ctx.strokeStyle = FEATURE;
      ctx.lineWidth = 8.5 * k;
      ctx.beginPath();
      ctx.ellipse(0, 0, ex, ey, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.save();
      ctx.clip();
      ctx.fillStyle = "rgba(150,136,184,.42)";
      ctx.fillRect(-ex, -ey, ex * 2, ey * 0.42);
      ctx.restore();
      ctx.beginPath();
      ctx.ellipse(0, 0, ex, ey, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.fillStyle = FEATURE;
      ctx.beginPath();
      ctx.arc(face.pupilX * 13, -face.pupilY * 9, 9 * s, 0, Math.PI * 2);
      ctx.fill();
    } else if (face.eyeStyle === "lidded") {
      const ex = 27 * s;
      const ey = 31 * s * face.eyeOpen;
      const lid = -ey * 0.16;
      ctx.save();
      ctx.beginPath();
      ctx.rect(-ex - 12, lid, (ex + 12) * 2, ey * 1.6);
      ctx.clip();
      ctx.fillStyle = FEATURE;
      ctx.beginPath();
      ctx.ellipse(face.pupilX * 12, 2, ex * 0.8, ey, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "rgba(255,255,255,.85)";
      ctx.beginPath();
      ctx.arc(face.pupilX * 12 - 7 * s, lid + 12 * s, 4.5 * s, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      ctx.strokeStyle = FEATURE;
      ctx.lineWidth = 11 * k;
      ctx.beginPath();
      ctx.moveTo(-ex - 5, lid);
      ctx.lineTo(ex + 5, lid);
      ctx.stroke();
      ctx.strokeStyle = "rgba(96,78,112,.5)";
      ctx.lineWidth = 5 * k;
      ctx.beginPath();
      ctx.moveTo(-ex * 0.72, lid - 14 * s);
      ctx.quadraticCurveTo(0, lid - 21 * s, ex * 0.72, lid - 14 * s);
      ctx.stroke();
    } else {
      ctx.strokeStyle = FEATURE;
      ctx.lineWidth = 12.5 * k;
      ctx.beginPath();
      ctx.moveTo(-28 * s, 13 * s);
      ctx.quadraticCurveTo(0, -34 * s, 28 * s, 13 * s);
      ctx.stroke();
    }
    ctx.restore();
  };
  eye(-1);
  eye(1);

  // brows: thick towards the nose, tapering to a point
  const browGap = wide ? 56 : 44;
  const brow = (side: -1 | 1, angle: number, raise: number): void => {
    ctx.save();
    ctx.translate(x0 + side * (span + 3), eyeY - (browGap + raise * (o.hatDrop > 10 ? 10 : 24)) * k);
    ctx.rotate(-side * angle * 1.2);
    ctx.scale(side * fore, 1);
    ctx.fillStyle = "#33262c";
    ctx.beginPath();
    ctx.moveTo(-36 * k, -3 * k);
    ctx.quadraticCurveTo(-2 * k, -18 * k, 40 * k, 2 * k);
    ctx.quadraticCurveTo(0, 1 * k, -34 * k, 12 * k);
    ctx.quadraticCurveTo(-44 * k, 5 * k, -36 * k, -3 * k);
    ctx.fill();
    ctx.restore();
  };
  brow(-1, face.browAngleL, face.browRaiseL);
  brow(1, face.browAngleR, face.browRaiseR);

  // ---------------------------------------------------------------- mouth
  const open = (face.mouthStyle !== "line" && face.mouthOpen > 0.13) || face.mouthOpen > 0.22;
  const grin = face.mouthStyle === "teethGrin" && face.mouthOpen > 0.1;
  const gasp = open && !grin && (face.mouthRound ?? 0) > 0.04;
  const curve = face.mouthCurve;
  const skew = face.mouthSkew ?? 0;
  const beard = o.moustache || o.goatee;
  const room = o.shape === "wedge" ? 0.94 : 1;
  const halfW =
    (beard ? 60 : 68) * room * face.mouthWidth * fore * k * (gasp ? 0.62 : open && !grin ? lerp(0.78, 0.98, face.mouthOpen) : 1);
  const mh = (grin ? 46 : gasp ? 48 : 46) * clamp(face.mouthOpen, 0.2, 1) * k;
  const mouthY = y0 + (beard ? 88 : wide ? 80 : 74) * k + (gasp ? 8 * k : 0);

  if (o.goatee) {
    ctx.save();
    ctx.translate(x0, mouthY);
    ctx.fillStyle = "#6c4828";
    ctx.strokeStyle = INK;
    ctx.lineWidth = 8 * k;
    ctx.beginPath();
    // chin tuft only: the mouth stays clear, whatever it is doing
    const under = open ? mh * (curve > 0.2 || grin ? 1.12 : 0.86) : 12 * k;
    ctx.moveTo(-26 * k * fore, under + 5 * k);
    ctx.quadraticCurveTo(0, under + 12 * k, 26 * k * fore, under + 5 * k);
    ctx.quadraticCurveTo(22 * k * fore, under + 30 * k, 0, under + 37 * k);
    ctx.quadraticCurveTo(-22 * k * fore, under + 30 * k, -26 * k * fore, under + 5 * k);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }

  ctx.save();
  ctx.translate(x0, mouthY);
  ctx.rotate(-skew * 0.16);
  ctx.strokeStyle = FEATURE;
  const smile = clamp(grin ? Math.max(curve, curve < -0.2 ? curve : 0.6) : curve, -1, 1);
  const lift = smile * 20 * k;

  /** Open shape with real corners: a lifted bowl when smiling, a trapezoid when shouting, an oval when gasping. */
  const traceMouth = (): void => {
    ctx.beginPath();
    if (gasp) {
      ctx.ellipse(0, 0, halfW, mh, 0, 0, Math.PI * 2);
      return;
    }
    const top = -mh * (smile > 0.2 ? 0.42 : 0.78);
    const cornerY = top - Math.max(0, lift) + Math.max(0, -lift) * 1.1;
    const bottom = mh * (smile > 0.2 ? 1.12 : 0.82);
    ctx.moveTo(-halfW, cornerY);
    ctx.quadraticCurveTo(0, top + Math.max(0, lift) * 0.75 + Math.min(0, lift), halfW, cornerY);
    if (smile > 0.2) {
      ctx.bezierCurveTo(halfW * 1.02, bottom * 0.62, halfW * 0.55, bottom, 0, bottom);
      ctx.bezierCurveTo(-halfW * 0.55, bottom, -halfW * 1.02, bottom * 0.62, -halfW, cornerY);
    } else {
      ctx.quadraticCurveTo(halfW * 1.16, bottom, halfW * 0.72, bottom);
      ctx.quadraticCurveTo(0, bottom + 7 * k, -halfW * 0.72, bottom);
      ctx.quadraticCurveTo(-halfW * 1.16, bottom, -halfW, cornerY);
    }
    ctx.closePath();
  };

  if (open) {
    traceMouth();
    ctx.fillStyle = grin ? "#fffdf8" : "#541f2b";
    ctx.fill();
    ctx.save();
    ctx.clip();
    if (grin) {
      const sag = Math.max(0, lift) * 0.9;
      ctx.strokeStyle = "rgba(62,48,66,.85)";
      ctx.lineWidth = 4.5 * k;
      ctx.beginPath();
      ctx.moveTo(-halfW * 1.1, -sag * 0.55);
      ctx.quadraticCurveTo(0, mh * 0.34 + sag, halfW * 1.1, -sag * 0.55);
      for (const t of [-0.72, -0.43, -0.145, 0.145, 0.43, 0.72]) {
        ctx.moveTo(halfW * t, -mh * 1.6);
        ctx.lineTo(halfW * t * 0.9, mh * 1.6);
      }
      ctx.stroke();
      const g = ctx.createLinearGradient(0, -mh, 0, mh * 0.3);
      g.addColorStop(0, "rgba(124,104,150,.55)");
      g.addColorStop(1, "rgba(124,104,150,0)");
      ctx.fillStyle = g;
      ctx.fillRect(-halfW * 1.3, -mh * 2, halfW * 2.6, mh * 4);
    } else {
      if (!gasp) {
        const top = -mh * (smile > 0.2 ? 0.42 : 0.78);
        ctx.fillStyle = "#fffdf8";
        ctx.beginPath();
        ctx.moveTo(-halfW * 1.1, top - 40);
        ctx.lineTo(halfW * 1.1, top - 40);
        ctx.lineTo(halfW * 0.86, top + mh * 0.34);
        ctx.quadraticCurveTo(0, top + mh * 0.46 + Math.max(0, lift) * 0.8, -halfW * 0.86, top + mh * 0.34);
        ctx.closePath();
        ctx.fill();
      }
      ctx.fillStyle = "#ee6f78";
      ctx.beginPath();
      ctx.ellipse(0, mh * 1.02, halfW * 0.7, mh * 0.62, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "rgba(255,190,190,.5)";
      ctx.beginPath();
      ctx.ellipse(-halfW * 0.18, mh * 0.72, halfW * 0.22, mh * 0.13, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
    traceMouth();
    ctx.lineWidth = 10 * k;
    ctx.stroke();
    if (smile > 0.2) {
      // creases push the cheeks up at both corners
      const cy = -mh * 0.42 - lift;
      ctx.lineWidth = 8 * k;
      for (const s of [-1, 1] as const) {
        ctx.beginPath();
        ctx.moveTo(s * (halfW + 2 * k), cy - 10 * k);
        ctx.quadraticCurveTo(s * (halfW + 15 * k), cy + 1 * k, s * (halfW + 7 * k), cy + 13 * k);
        ctx.stroke();
      }
    }
  } else {
    const w = halfW * 0.88;
    const up = skew * 13 * k;
    ctx.lineWidth = 11.5 * k;
    ctx.beginPath();
    ctx.moveTo(-w, -smile * 13 * k + Math.max(0, -up));
    ctx.bezierCurveTo(-w * 0.45, smile * 30 * k, w * 0.35, smile * 30 * k, w, -smile * 13 * k - Math.max(0, up));
    ctx.stroke();
    if (Math.abs(smile) > 0.3 || Math.abs(skew) > 0.2) {
      ctx.lineWidth = 7.5 * k;
      const sides: ReadonlyArray<-1 | 1> = Math.abs(skew) > 0.2 ? [skew > 0 ? 1 : -1] : [-1, 1];
      for (const s of sides) {
        const ey = -smile * 13 * k - (s > 0 ? Math.max(0, up) : 0);
        ctx.beginPath();
        // a dimple clear of the mouth line, so it does not read as an arrowhead
        ctx.moveTo(s * (w + 14 * k), ey - 13 * k);
        ctx.quadraticCurveTo(s * (w + 24 * k), ey - 1 * k, s * (w + 15 * k), ey + 11 * k);
        ctx.stroke();
      }
    }
    // a short shadow gives the closed lower lip some volume
    ctx.strokeStyle = "rgba(112,92,138,.45)";
    ctx.lineWidth = 6 * k;
    ctx.beginPath();
    ctx.moveTo(-w * 0.26, 27 * k + smile * 7 * k);
    ctx.quadraticCurveTo(0, 32 * k + smile * 8 * k, w * 0.26, 27 * k + smile * 7 * k);
    ctx.stroke();
  }
  ctx.restore();

  if (o.moustache) {
    const top = mouthY - mh * (open ? 0.78 : 0.2) - 13 * k;
    ctx.save();
    ctx.translate(x0, Math.min(top, y0 + 50 * k));
    ctx.scale(fore * k, k);
    ctx.fillStyle = "#4b3020";
    ctx.strokeStyle = INK;
    ctx.lineWidth = 8;
    for (const d of [-1, 1] as const) {
      ctx.beginPath();
      ctx.moveTo(0, -7);
      ctx.bezierCurveTo(d * 20, -20, d * 44, -6, d * 64, -13);
      ctx.bezierCurveTo(d * 60, 10, d * 28, 14, 0, 6);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    }
    ctx.restore();
  }

  if (o.glasses) {
    const r = 49 * k;
    ctx.strokeStyle = "#3a2230";
    ctx.lineWidth = 8.5 * k;
    for (const s of [-1, 1] as const) {
      ctx.fillStyle = "rgba(255,255,255,.14)";
      ctx.beginPath();
      ctx.ellipse(x0 + s * span, eyeY + 1, r * fore, r * 0.9, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.save();
      ctx.strokeStyle = "rgba(255,255,255,.85)";
      ctx.lineWidth = 5 * k;
      ctx.beginPath();
      ctx.moveTo(x0 + s * span - 28 * k * fore, eyeY - 8 * k);
      ctx.lineTo(x0 + s * span - 14 * k * fore, eyeY - 25 * k);
      ctx.stroke();
      ctx.restore();
    }
    ctx.beginPath();
    ctx.moveTo(x0 - span + r * fore, eyeY - 4);
    ctx.quadraticCurveTo(x0, eyeY - 12, x0 + span - r * fore, eyeY - 4);
    ctx.stroke();
  }

  if (face.sweatDrop > 0.05) {
    ctx.globalAlpha = clamp(face.sweatDrop, 0, 1);
    const sx = x0 + span + (wide ? 62 : 54) * k;
    const sy = eyeY - 8 * k;
    ctx.fillStyle = "#7ed0ff";
    ctx.strokeStyle = INK;
    ctx.lineWidth = 6 * k;
    ctx.beginPath();
    ctx.moveTo(sx, sy - 27 * k);
    ctx.bezierCurveTo(sx + 20 * k, sy, sx + 17 * k, sy + 22 * k, sx, sy + 22 * k);
    ctx.bezierCurveTo(sx - 17 * k, sy + 22 * k, sx - 20 * k, sy, sx, sy - 27 * k);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "rgba(255,255,255,.85)";
    ctx.beginPath();
    ctx.ellipse(sx - 6 * k, sy + 7 * k, 3.5 * k, 6 * k, 0.3, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}
