import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { Vec3Tuple } from "./skeleton3d";

export type TimeOfDay = "day" | "sunset" | "night";

export interface ToonSunAndSkyProps {
  readonly sunDirection: Vec3Tuple;
  readonly timeOfDay?: TimeOfDay;
  readonly cloudDriftOffset?: number;
}

function createSkyGradientTexture(timeOfDay: TimeOfDay): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 64;
  c.height = 512;
  const ctx = c.getContext("2d");
  if (ctx) {
    const g = ctx.createLinearGradient(0, 0, 0, c.height);
    if (timeOfDay === "day") {
      g.addColorStop(0.0, "#7fa4d4");
      g.addColorStop(0.32, "#a9c2e2");
      g.addColorStop(0.52, "#d8e1ea");
      g.addColorStop(0.62, "#e8e7e0");
      g.addColorStop(1.0, "#d9d4c7");
    } else if (timeOfDay === "sunset") {
      g.addColorStop(0.0, "#4c5f8c");
      g.addColorStop(0.35, "#9c7b8e");
      g.addColorStop(0.54, "#e6a173");
      g.addColorStop(1.0, "#c98b5b");
    } else {
      g.addColorStop(0.0, "#141d30");
      g.addColorStop(0.45, "#23324d");
      g.addColorStop(0.62, "#2f3f5c");
      g.addColorStop(1.0, "#1b2436");
    }
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, c.width, c.height);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createSoftCloudTexture(): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 256;
  const ctx = c.getContext("2d");
  if (ctx) {
    ctx.clearRect(0, 0, c.width, c.height);
    const puffs: ReadonlyArray<readonly [number, number, number, number]> = [
      [150, 145, 95, 0.72],
      [235, 118, 115, 0.85],
      [330, 138, 100, 0.78],
      [405, 160, 72, 0.62],
      [95, 165, 68, 0.58],
    ];
    for (const [px, py, pr, alpha] of puffs) {
      const g = ctx.createRadialGradient(px, py - pr * 0.15, pr * 0.12, px, py, pr);
      g.addColorStop(0, `rgba(252, 252, 250, ${alpha})`);
      g.addColorStop(0.58, `rgba(242, 244, 248, ${alpha * 0.62})`);
      g.addColorStop(1, "rgba(242, 244, 248, 0)");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(px, py, pr, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export const ToonSunAndSky: React.FC<ToonSunAndSkyProps> = ({
  sunDirection,
  timeOfDay = "day",
  cloudDriftOffset = 0,
}) => {
  const skyTex = useMemo(() => createSkyGradientTexture(timeOfDay), [timeOfDay]);
  const cloudTex = useMemo(() => createSoftCloudTexture(), []);

  useEffect(() => {
    return () => {
      skyTex.dispose();
      cloudTex.dispose();
    };
  }, [skyTex, cloudTex]);

  const sunVec = useMemo(() => {
    return new THREE.Vector3(sunDirection[0], sunDirection[1], sunDirection[2])
      .normalize()
      .multiplyScalar(18);
  }, [sunDirection]);

  const isNight = timeOfDay === "night";
  const isSunset = timeOfDay === "sunset";

  const sunColor = isNight ? "#6d84b8" : isSunset ? "#ffb87a" : "#fffaf0";
  const sunIntensity = isNight ? 0.35 : isSunset ? 1.85 : 2.15;
  const ambientIntensity = isNight ? 0.28 : isSunset ? 0.65 : 0.85;
  const hemiSky = isNight ? "#2a3b5e" : isSunset ? "#f2b894" : "#dce9fa";
  const hemiGround = isNight ? "#141824" : "#b8a58a";

  return (
    <group>
      {/* Sky Dome */}
      <mesh renderOrder={-10}>
        <sphereGeometry args={[95, 32, 24]} />
        <meshBasicMaterial map={skyTex} side={THREE.BackSide} depthWrite={false} toneMapped={false} />
      </mesh>

      {/* Soft Cumulus Clouds in Sky */}
      {!isNight && (
        <group position={[cloudDriftOffset * 0.4, 0, 0]}>
          <mesh position={[-14, 11.5, -42]}>
            <planeGeometry args={[22, 11]} />
            <meshBasicMaterial
              map={cloudTex}
              transparent
              opacity={0.86}
              depthWrite={false}
              toneMapped={false}
            />
          </mesh>
          <mesh position={[16, 8.8, -44]} scale={[-1, 1, 1]}>
            <planeGeometry args={[20, 10]} />
            <meshBasicMaterial
              map={cloudTex}
              transparent
              opacity={0.82}
              depthWrite={false}
              toneMapped={false}
            />
          </mesh>
          <mesh position={[2, 14.5, -48]}>
            <planeGeometry args={[16, 8]} />
            <meshBasicMaterial
              map={cloudTex}
              transparent
              opacity={0.55}
              depthWrite={false}
              toneMapped={false}
            />
          </mesh>
        </group>
      )}

      {/* Ambient & Sky-Ground Bounce */}
      <ambientLight intensity={ambientIntensity} color="#f6f8fc" />
      <hemisphereLight args={[hemiSky, hemiGround, isNight ? 0.35 : 0.72]} />

      {/* Real Directional Sun Casting Crisp Soft-Edge World Shadows */}
      <directionalLight
        position={[sunVec.x, sunVec.y, sunVec.z]}
        intensity={sunIntensity}
        color={sunColor}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.00035}
        shadow-normalBias={0.015}
        shadow-camera-near={1}
        shadow-camera-far={48}
        shadow-camera-left={-9}
        shadow-camera-right={9}
        shadow-camera-top={9}
        shadow-camera-bottom={-9}
      />
    </group>
  );
};
