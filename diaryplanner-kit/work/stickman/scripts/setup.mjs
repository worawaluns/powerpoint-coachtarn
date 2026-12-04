// One-step setup; an AI agent runs it when the user says "ติดตั้ง" / "ทำตัวอย่างให้ดู".
//   node scripts/setup.mjs           npm install + pip install edge-tts (free Thai voices, no key)
//   node scripts/setup.mjs --demo    the same, then the example voice + render -> out/lift.mp4
// Needs Node 18+ and Python 3 already installed; prints how to get them when missing.
import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const win = process.platform === "win32";
const py = win ? "python" : "python3";
const demo = process.argv.includes("--demo");

const step = (label, cmd, args, { optional = false } = {}) => {
  console.log(`\n▶ ${label}\n  $ ${cmd} ${args.join(" ")}`);
  const r = spawnSync(cmd, args, { cwd: root, stdio: "inherit", shell: win && cmd !== py });
  if (r.status !== 0 && !optional) {
    console.error(`\n✗ หยุดที่ขั้น "${label}" แก้ตามข้อความด้านบนแล้วรัน node scripts/setup.mjs${demo ? " --demo" : ""} ใหม่`);
    process.exit(1);
  }
  return r.status === 0;
};
const has = (cmd, args) => {
  try {
    execFileSync(cmd, args, { stdio: "ignore" });
    return true;
  } catch {
    return false;
  }
};

if (Number(process.versions.node.split(".")[0]) < 18) {
  console.error("ต้องใช้ Node.js 18 ขึ้นไป: ดาวน์โหลดที่ https://nodejs.org แล้วรันใหม่");
  process.exit(1);
}
if (!has(py, ["--version"])) {
  console.error(`ไม่พบ Python: ติดตั้ง Python 3 จาก https://python.org${win ? " (ติ๊ก Add python.exe to PATH)" : ""} แล้วรันใหม่`);
  process.exit(1);
}

if (!fs.existsSync(path.join(root, "node_modules", "remotion"))) step("ติดตั้ง Remotion และ three.js (ครั้งแรก 1–3 นาที)", "npm", ["install", "--no-audit", "--no-fund"]);
if (!has(py, ["-c", "import edge_tts"])) {
  // Homebrew / Debian Pythons refuse plain pip (PEP 668); a --user install with the override is still safe.
  if (!step("ติดตั้ง edge-tts (เสียงพูดไทยฟรี ไม่ต้องมีคีย์)", py, ["-m", "pip", "install", "--user", "-U", "edge-tts"], { optional: true }))
    step("ติดตั้งอีกครั้ง", py, ["-m", "pip", "install", "--user", "-U", "--break-system-packages", "edge-tts"]);
}

if (demo) {
  step("ทำเสียงพูดเรื่องตัวอย่าง (ต้องต่อเน็ต)", "node", ["scripts/story-voice.mjs", "voice/lift.story.json", "--yes"]);
  step("เรนเดอร์เรื่องตัวอย่าง (1–5 นาที)", "npx", ["remotion", "render", "Short", "out/lift.mp4"]);
  console.log(`\n✓ เสร็จแล้ว: ${path.join(root, "out", "lift.mp4")}`);
}
console.log('\nพร้อมใช้แล้ว ลองพิมพ์ เช่น "ขอคลิป stickman เรื่องลืมกุญแจไว้ในรถ"');
