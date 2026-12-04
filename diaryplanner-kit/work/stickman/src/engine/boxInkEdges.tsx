import React from "react";

const WORLD_INK = "#22151e";

/**
 * 12 crisp 3D dark-plum ink edge bars around a box [w, h, d].
 * Renders true ~3px ink creases & silhouettes on Windows ANGLE WebGL (never 1px capped)
 * and blurs naturally inside thin-lens DepthOfField!
 */
export const BoxInkEdges: React.FC<{
  readonly size: readonly [number, number, number];
  readonly thickness?: number;
}> = ({ size, thickness = 0.011 }) => {
  const [w, h, d] = size;
  const hw = w * 0.5;
  const hh = h * 0.5;
  const hd = d * 0.5;
  const t = thickness;

  return (
    <group>
      {/* 4 X-aligned edges */}
      {([-1, 1] as const).map((sy) =>
        ([-1, 1] as const).map((sz) => (
          <mesh key={`x-${sy}-${sz}`} position={[0, sy * hh, sz * hd]}>
            <boxGeometry args={[w + t, t, t]} />
            <meshBasicMaterial color={WORLD_INK} toneMapped={false} />
          </mesh>
        )),
      )}
      {/* 4 Y-aligned edges */}
      {([-1, 1] as const).map((sx) =>
        ([-1, 1] as const).map((sz) => (
          <mesh key={`y-${sx}-${sz}`} position={[sx * hw, 0, sz * hd]}>
            <boxGeometry args={[t, h + t, t]} />
            <meshBasicMaterial color={WORLD_INK} toneMapped={false} />
          </mesh>
        )),
      )}
      {/* 4 Z-aligned edges */}
      {([-1, 1] as const).map((sx) =>
        ([-1, 1] as const).map((sy) => (
          <mesh key={`z-${sx}-${sy}`} position={[sx * hw, sy * hh, 0]}>
            <boxGeometry args={[t, t, d + t]} />
            <meshBasicMaterial color={WORLD_INK} toneMapped={false} />
          </mesh>
        )),
      )}
    </group>
  );
};
