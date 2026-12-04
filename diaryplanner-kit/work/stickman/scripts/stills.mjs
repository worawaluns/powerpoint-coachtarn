// npm run stills -- 60 340 1250   -> out/stills/60.png ... (bundles once; half size)
import { mkdirSync } from "node:fs";
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";

const frames = process.argv.slice(2).map(Number);
if (!frames.length || frames.some((f) => !Number.isInteger(f) || f < 0)) {
  console.error("Give one or more frame numbers, for example: npm run stills -- 60 340 1250");
  process.exit(1);
}
mkdirSync("out/stills", { recursive: true });
const chromiumOptions = { gl: process.env.REMOTION_GL || "angle" };
const browserExecutable = process.env.REMOTION_BROWSER || null;
const inputProps = { voice: "" };
const serveUrl = await bundle({ entryPoint: "src/index.tsx" });
const composition = await selectComposition({ serveUrl, id: process.env.COMP || "Short", inputProps, chromiumOptions, browserExecutable });
for (const frame of frames) {
  await renderStill({ composition, serveUrl, inputProps, frame, output: `out/stills/${frame}.png`, scale: Number(process.env.SCALE || 0.5), chromiumOptions, browserExecutable, timeoutInMilliseconds: 180000 });
  console.log("still", frame);
}
