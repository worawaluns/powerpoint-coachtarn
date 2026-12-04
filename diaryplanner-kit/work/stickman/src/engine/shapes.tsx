import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { Vec3Tuple } from "./skeleton3d";
/** Inked solids for building sets: boxes, tubes and any geometry with crease lines drawn in ink. */
export const INK = "#22151e";

export function rand(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const g = c.getContext("2d");
  if (g) draw(g);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

/** Memoised geometry / texture that is disposed on unmount. */
export function useDisposable<T extends { dispose: () => void }>(make: () => T): T {
  const value = useMemo(make, []);
  useEffect(() => () => value.dispose(), [value]);
  return value;
}

/** Real-thickness ink along every crease sharper than `angle` degrees (WebGL lines are capped at 1px on ANGLE). */
function inkEdges(geo: THREE.BufferGeometry, thickness: number, angle: number): THREE.BufferGeometry {
  const eg = new THREE.EdgesGeometry(geo, angle);
  const p = eg.getAttribute("position");
  const parts: THREE.BufferGeometry[] = [];
  const a = new THREE.Vector3();
  const b = new THREE.Vector3();
  const up = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < p.count; i += 2) {
    a.fromBufferAttribute(p, i);
    b.fromBufferAttribute(p, i + 1);
    const dir = b.clone().sub(a);
    const len = dir.length();
    if (len < 1e-4) continue;
    const seg = new THREE.CylinderGeometry(thickness, thickness, len + thickness, 6, 1);
    seg.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(up, dir.normalize()));
    seg.translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2);
    parts.push(seg);
  }
  eg.dispose();
  const merged = parts.length > 0 ? mergeGeometries(parts, false) : null;
  parts.forEach((g) => g.dispose());
  return merged ?? new THREE.BufferGeometry();
}

/** Side profile drawn in (z, y), extruded across x and centred. */
function sideProfile(shape: THREE.Shape, width: number, bevel: number, curveSegments = 18): THREE.BufferGeometry {
  const depth = Math.max(0.001, width - bevel * 2);
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: bevel > 0,
    bevelSize: bevel,
    bevelThickness: bevel,
    bevelSegments: 4,
    curveSegments,
  });
  geo.rotateY(-Math.PI / 2);
  geo.translate(depth / 2, 0, 0);
  return geo;
}

/** Narrows a geometry towards +z so noses and cabins are rounded in plan view. */
function taper(geo: THREE.BufferGeometry, z0: number, z1: number, amount: number, power = 2): THREE.BufferGeometry {
  const p = geo.getAttribute("position");
  for (let i = 0; i < p.count; i++) {
    const u = Math.min(1, Math.max(0, (p.getZ(i) - z0) / (z1 - z0)));
    p.setX(i, p.getX(i) * (1 - amount * Math.pow(u, power)));
  }
  geo.computeVertexNormals();
  return geo;
}

function polygon(points: ReadonlyArray<readonly [number, number]>): THREE.Shape {
  const s = new THREE.Shape();
  points.forEach(([x, y], i) => (i === 0 ? s.moveTo(x, y) : s.lineTo(x, y)));
  s.closePath();
  return s;
}

function tube(points: ReadonlyArray<Vec3Tuple>, radius: number, segments = 40): THREE.TubeGeometry {
  const curve = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(p[0], p[1], p[2])));
  return new THREE.TubeGeometry(curve, segments, radius, 8, false);
}

export const Flat: React.FC<{ readonly color: string; readonly opacity?: number }> = ({ color, opacity = 1 }) => (
  <meshBasicMaterial
    color={color}
    transparent={opacity < 1}
    opacity={opacity}
    depthWrite={opacity >= 1}
    toneMapped={false}
  />
);

export const Inked: React.FC<{
  readonly make: () => THREE.BufferGeometry;
  /** Applied to both the solid and its ink, after creases are found. */
  readonly warp?: (g: THREE.BufferGeometry) => THREE.BufferGeometry;
  readonly color: string;
  readonly map?: THREE.Texture;
  readonly ink?: number;
  readonly angle?: number;
  readonly roughness?: number;
  readonly metalness?: number;
  readonly emissive?: string;
  readonly emissiveMap?: THREE.Texture;
  readonly glow?: number;
  readonly pos?: Vec3Tuple;
  readonly rot?: Vec3Tuple;
}> = ({
  make,
  warp,
  color,
  map,
  ink = 0.009,
  angle = 32,
  roughness = 0.6,
  metalness = 0,
  emissive = "#000000",
  emissiveMap,
  glow = 0,
  pos = [0, 0, 0],
  rot = [0, 0, 0],
}) => {
  const { geo, edges } = useMemo(() => {
    const solid = make();
    const lines = inkEdges(solid, ink, angle);
    if (warp) {
      warp(solid);
      if (lines.getAttribute("position")) warp(lines);
    }
    return { geo: solid, edges: lines };
  }, []);
  useEffect(
    () => () => {
      geo.dispose();
      edges.dispose();
    },
    [geo, edges],
  );
  return (
    <group position={pos} rotation={rot}>
      <mesh geometry={geo} castShadow receiveShadow>
        <meshStandardMaterial
          color={color}
          map={map}
          roughness={roughness}
          metalness={metalness}
          emissive={emissive}
          emissiveMap={emissiveMap}
          emissiveIntensity={glow}
        />
      </mesh>
      <mesh geometry={edges}>
        <Flat color={INK} />
      </mesh>
    </group>
  );
};

export const Block: React.FC<{
  readonly size: Vec3Tuple;
  readonly color: string;
  readonly pos?: Vec3Tuple;
  readonly rot?: Vec3Tuple;
  readonly ink?: number;
  readonly map?: THREE.Texture;
  readonly glow?: number;
  readonly emissive?: string;
  readonly metalness?: number;
  readonly roughness?: number;
}> = ({ size, ...rest }) => (
  <Inked make={() => new THREE.BoxGeometry(size[0], size[1], size[2])} {...rest} />
);

export const Tube: React.FC<{
  readonly points: ReadonlyArray<Vec3Tuple>;
  readonly radius: number;
  readonly color: string;
  readonly lit?: boolean;
  readonly opacity?: number;
}> = ({ points, radius, color, lit = false, opacity = 1 }) => {
  const geo = useDisposable(() => tube(points, radius));
  return (
    <mesh geometry={geo} castShadow={lit}>
      {lit ? <meshStandardMaterial color={color} roughness={0.35} metalness={0.25} /> : <Flat color={color} opacity={opacity} />}
    </mesh>
  );
};

/** Straight square bar between two points (pillars, posts). */
const Bar: React.FC<{
  readonly a: Vec3Tuple;
  readonly b: Vec3Tuple;
  readonly w: number;
  readonly color: string;
  readonly ink?: number;
}> = ({ a, b, w, color, ink = 0.007 }) => (
  <Inked
    color={color}
    ink={ink}
    make={() => {
      const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      const g = new THREE.BoxGeometry(w, d.length(), w);
      g.applyQuaternion(
        new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize()),
      );
      g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2);
      return g;
    }}
  />
);

/* ============================================================================
 * YACHT
 * ========================================================================== */

