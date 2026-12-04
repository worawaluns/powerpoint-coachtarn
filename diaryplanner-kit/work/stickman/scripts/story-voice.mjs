// Thai voice-over for story episodes: one mp3 per line plus a timing JSON the episode reads to place lines and
// time subtitles.
//
// Usage:  node scripts/story-voice.mjs voice/<ep>.story.json --yes --respace                         free Edge voices
//         node scripts/story-voice.mjs voice/<ep>.story.json --provider=elevenlabs                   dry run (chars = credits)
//         node scripts/story-voice.mjs voice/<ep>.story.json --provider=elevenlabs --yes --respace   ElevenLabs voices
// Needs:  edge: Python + `pip install edge-tts` (free, no key).
//         elevenlabs: ELEVENLABS_API_KEY in .env (the free plan works: 10,000 characters a month, but the free plan
//         is for non-commercial use and needs a credit to ElevenLabs in the post; monetized clips need a paid plan).
// Input   { "speakers": { "narrator": { "edge": "th-TH-NiwatNeural", "elevenlabs": "<voice id>", "rate": 1.05 } },
//           "pronounce": { "BTS": "บีทีเอส" }, "lines": [{ "id", "speaker", "at" (frame), "gap"?, "text", "th", "en" }] }
// --respace rewrites every line's "at" from the real voice lengths: each line starts after the previous one ends
//           (played at its speaker's "rate", default 1.05) plus "gap" frames (default 14). Use bigger gaps before reveals.
// Output  public/voice/<ep>-<provider>/<id>.mp3, voice/<ep>.<provider>.json and voice/<ep>.voice.json (the track the
//         episode plays: always the last provider you ran), each { lines: [{ id, speaker, at, file, duration }] }
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { execFileSync } from "node:child_process";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const envFile = path.join(root, ".env");
if (fs.existsSync(envFile)) {
  for (const line of fs.readFileSync(envFile, "utf8").split(/\r?\n/)) {
    const m = line.match(/^\s*(ELEVENLABS_[A-Z_]+)\s*=\s*"?([^"\r\n]*)"?\s*$/);
    if (m && m[2] && !process.env[m[1]]) process.env[m[1]] = m[2];
  }
}
const args = process.argv.slice(2);
const provider = (args.find((a) => a.startsWith("--provider=")) ?? "--provider=edge").split("=")[1];
if (!["edge", "elevenlabs"].includes(provider)) throw new Error(`Unknown provider "${provider}" (use edge or elevenlabs)`);
const yes = args.includes("--yes");
const respace = args.includes("--respace");
const win = process.platform === "win32";
const elevenKey = () => {
  if (!process.env.ELEVENLABS_API_KEY) throw new Error("ELEVENLABS_API_KEY missing: copy .env.example to .env and paste your key, or use the free Edge voice");
  return process.env.ELEVENLABS_API_KEY;
};

if (args.includes("--list-voices")) {
  // Voices your ElevenLabs account can use (add Thai voices from the Voice Library first). No credits used.
  const r = await fetch("https://api.elevenlabs.io/v2/voices?page_size=100", { headers: { "xi-api-key": elevenKey() } });
  const j = await r.json();
  if (!j.voices) throw new Error(`ElevenLabs: ${JSON.stringify(j).slice(0, 200)}`);
  for (const v of j.voices) console.log(`${v.voice_id}  ${v.name}  ${JSON.stringify(v.labels ?? {})}`);
  process.exit(0);
}

const scriptPath = path.resolve(root, args.find((a) => !a.startsWith("--")));
const ep = path.basename(scriptPath).replace(/\.story\.json$/, "");
const script = JSON.parse(fs.readFileSync(scriptPath, "utf8"));
const pron = Object.entries(script.pronounce ?? {}).sort((a, b) => b[0].length - a[0].length);
const spoken = (t) => pron.reduce((s, [k, v]) => s.split(k).join(v), t);

const chars = script.lines.reduce((n, l) => n + spoken(l.text).length, 0);
console.log(`${ep} via ${provider}: ${script.lines.length} lines, ${chars} chars${provider === "elevenlabs" ? ` (≈ ${chars} ElevenLabs credits)` : " (free)"}`);
if (!yes) {
  console.log("Dry run. Add --yes to make the audio.");
  process.exit(0);
}

const outDir = path.join(root, "public", "voice", `${ep}-${provider}`);
fs.mkdirSync(outDir, { recursive: true });

// ffprobe from PATH, else the copy that ships with Remotion (no separate ffmpeg install needed).
const probeArgs = (file) => ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", file];
const duration = (file) => {
  try {
    return Number(execFileSync("ffprobe", probeArgs(file), { stdio: ["ignore", "pipe", "ignore"] }).toString().trim());
  } catch {
    const lines = execFileSync("npx", ["remotion", "ffprobe", ...probeArgs(file)], { shell: win }).toString().trim().split(/\r?\n/);
    return Number(lines[lines.length - 1]);
  }
};

const tts = async (line) => {
  const voice = script.speakers[line.speaker]?.[provider];
  if (!voice) throw new Error(`No ${provider} voice for speaker "${line.speaker}" in ${path.basename(scriptPath)}`);
  if (provider === "elevenlabs") {
    // Optional per-line acting: "tags": ["whispers", "scared"] become ElevenLabs audio tags in front of the line.
    const text = (line.tags ?? []).map((t) => `[${t}] `).join("") + spoken(line.text);
    const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${voice}?output_format=mp3_44100_128`, {
      method: "POST",
      headers: { "xi-api-key": elevenKey(), "Content-Type": "application/json" },
      body: JSON.stringify({ text, model_id: process.env.ELEVENLABS_MODEL_ID || "eleven_v4", language_code: "th", voice_settings: { stability: line.stability ?? 0.5, similarity_boost: 0.75 } }),
    });
    if (!r.ok) throw new Error(`ElevenLabs ${r.status} on ${line.id}: ${(await r.text()).slice(0, 300)}`);
    return Buffer.from(await r.arrayBuffer());
  }
  // Voice may carry a pitch: "th-TH-NiwatNeural|+5Hz" (Edge refuses negative pitches; slow the speaker's "rate" instead).
  // A speaker may name a backup Edge voice ("edgeBackup"), used when the main one returns no audio (Edge sometimes
  // stops serving a voice for days).
  const tmp = path.join(outDir, `${line.id}.tmp.mp3`);
  const py = "import asyncio,sys,edge_tts\nasyncio.run(edge_tts.Communicate(sys.argv[1],sys.argv[2],pitch=sys.argv[3]).save(sys.argv[4]))";
  const backup = script.speakers[line.speaker]?.edgeBackup;
  let lastError = "";
  for (const v of backup ? [voice, backup] : [voice]) {
    const [name, pitch = "+0Hz"] = v.split("|");
    // Edge sometimes drops a request, so retry. "python3" on macOS/Linux, "python" on Windows.
    for (let k = 0; k < 3; k++) {
      try {
        execFileSync(win ? "python" : "python3", ["-c", py, spoken(line.text), name, pitch, tmp], { stdio: ["ignore", "ignore", "pipe"] });
        if (v !== voice) console.log(`  ! ${line.id}: ${voice} gave no audio, used the backup voice ${v}`);
        const buf = fs.readFileSync(tmp);
        fs.unlinkSync(tmp);
        return buf;
      } catch (e) {
        lastError = String(e.stderr ?? e).slice(-300);
      }
    }
  }
  throw new Error(`Edge TTS failed for ${line.id}: ${lastError}`);
};

const out = [];
for (const line of script.lines) {
  const file = path.join(outDir, `${line.id}.mp3`);
  if (!fs.existsSync(file)) fs.writeFileSync(file, await tts(line));
  const d = duration(file);
  out.push({ id: line.id, speaker: line.speaker, at: line.at, file: `voice/${ep}-${provider}/${line.id}.mp3`, duration: d });
  console.log(`  ${line.id} (${line.speaker}) ${d.toFixed(2)}s`);
}

if (respace) {
  let prev = null;
  for (const [i, o] of out.entries()) {
    if (prev) {
      const rate = script.speakers[prev.speaker]?.rate ?? 1.05;
      o.at = prev.at + Math.round((prev.duration / rate) * 30) + (script.lines[i].gap ?? 14);
    }
    script.lines[i].at = o.at;
    prev = o;
  }
  fs.writeFileSync(scriptPath, JSON.stringify(script, null, 2) + "\n");
  const last = out[out.length - 1];
  const end = last.at + Math.round((last.duration / (script.speakers[last.speaker]?.rate ?? 1.05)) * 30);
  console.log("line starts (frames): " + out.map((o) => `${o.id}=${o.at}`).join(" "));
  console.log(`voice ends at frame ${end} (${(end / 30).toFixed(1)}s)`);
}

const timing = JSON.stringify({ provider, lines: out }, null, 2) + "\n";
fs.writeFileSync(path.join(root, "voice", `${ep}.${provider}.json`), timing);
fs.writeFileSync(path.join(root, "voice", `${ep}.voice.json`), timing);
console.log(`wrote voice/${ep}.${provider}.json and voice/${ep}.voice.json (the episode now plays the ${provider} voice)`);
