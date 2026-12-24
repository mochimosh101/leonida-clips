// Render 3D skit frames in headless Chromium (three.js) and pipe them into ffmpeg.
// usage: node skits/render3d.mjs states.jsonl
//   first line: {"fps":30,"ffmpeg_out":[...ffmpeg output args...],"transparent":false,"anchors":"path.json"}
//   each next line: one frame state for window.renderFrame()
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { fileURLToPath } from "node:url";

const { chromium } = createRequire(import.meta.url)("playwright");
const here = path.dirname(fileURLToPath(import.meta.url));
const web = path.join(here, "web");
const [statesPath] = process.argv.slice(2);
const lines = fs.readFileSync(statesPath, "utf8").split("\n").filter((l) => l.trim());
const header = JSON.parse(lines[0]);
let states = lines.slice(1);
// SKIT_RANGE="i/N": render only slice i of N (long stories are split across several GitHub machines).
const range = process.env.SKIT_RANGE ? process.env.SKIT_RANGE.split("/").map(Number) : null;
if (range) {
  const per = Math.ceil(states.length / range[1]);
  states = states.slice(range[0] * per, Math.min(states.length, (range[0] + 1) * per));
  if (!states.length) { console.error("3d: empty slice"); process.exit(0); }
}

const fontCands = [process.env.SKIT_FONT, path.join(process.env.HOME || "", ".fonts/Montserrat-ExtraBold.ttf"),
  "/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf"].filter(Boolean);
const font = fontCands.find((f) => fs.existsSync(f));

// SKIT_GL=gpu uses the machine's real graphics card (Geekom VM after GPU passthrough); default is software GL.
const GL_ARGS = {
  gpu: ["--use-angle=" + (process.platform === "win32" ? "d3d11" : "gl"), "--ignore-gpu-blocklist", "--enable-gpu-rasterization", "--disable-gpu-sandbox"],
  soft: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--disable-gpu-sandbox"],
};
const launch = { args: GL_ARGS[process.env.SKIT_GL === "gpu" ? "gpu" : "soft"] };
if (process.env.CHROMIUM_PATH) launch.executablePath = process.env.CHROMIUM_PATH;

async function renderChunk(idx, from, to, outFile) {
  const browser = await chromium.launch(launch);
  const size = header.size || [1080, 1920];
  const page = await browser.newPage({ viewport: { width: size[0], height: size[1] }, deviceScaleFactor: 1 });
  page.on("pageerror", (e) => console.error("[page error]", e.message));
  await page.route("http://skit.local/**", async (route) => {
    const name = new URL(route.request().url()).pathname.slice(1);
    if (name === "font.ttf") return font ? route.fulfill({ path: font, contentType: "font/ttf" }) : route.fulfill({ status: 404 });
    const f = /^(studio|kenney|blender|anims)\//.test(name) ? path.join(web, "..", "..", "assets", name) : path.join(web, name);
    if (!fs.existsSync(f)) return route.fulfill({ status: 404 });
    const type = name.endsWith(".js") ? "text/javascript" : name.endsWith(".html") ? "text/html" : name.endsWith(".png") ? "image/png"
      : name.endsWith(".json") ? "application/json" : /\.(obj|mtl)$/.test(name) ? "text/plain" : "application/octet-stream";
    return route.fulfill({ path: f, contentType: type });
  });
  await page.goto("http://skit.local/scene.html" + (process.env.SKIT_QS || ""));
  await page.waitForFunction(() => window.ready === true, null, { timeout: 60000 });
  if (header.size) await page.evaluate((sz) => window.setSize(sz[0], sz[1]), header.size);
  if (header.export_glb) {          // export frames as GLB + camera json instead of rendering video
    for (let i = from; i < to; i++) {
      const r = await page.evaluate((s) => window.exportGLB(JSON.parse(s)), states[i]);
      const base = header.export_glb.replace("%03d", String(i + 1).padStart(3, "0"));
      fs.writeFileSync(base + ".glb", Buffer.from(r.glb, "base64"));
      fs.writeFileSync(base + ".json", JSON.stringify({ cam: r.cam, sun: r.sun }));
    }
    await browser.close();
    return [];
  }
  const codec = header.transparent ? "png" : "mjpeg";
  const out = header.ffmpeg_out.slice(0, -1).concat([outFile]);
  const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-c:v", codec, "-framerate", String(header.fps || 30),
    "-i", "-", ...out], { stdio: ["pipe", "inherit", "inherit"] });
  const anchors = [];
  const t0 = Date.now();
  for (let i = from; i < to; i++) {
    const res = await page.evaluate((s) => window.renderFrame(JSON.parse(s)), states[i]);
    anchors.push(res.anchors);
    if (!ff.stdin.write(Buffer.from(res.img, "base64"))) await new Promise((r) => ff.stdin.once("drain", r));
    const k = i - from + 1;
    if (k % 100 === 0) console.error(`3d[${idx}]: ${k}/${to - from} frames, ${((Date.now() - t0) / k).toFixed(0)} ms/frame`);
  }
  ff.stdin.end();
  const code = await new Promise((r) => ff.on("close", r));
  await browser.close();
  if (code !== 0) throw new Error(`ffmpeg chunk ${idx} failed`);
  return anchors;
}

const t0 = Date.now();
const finalOut = range ? `${header.ffmpeg_out[header.ffmpeg_out.length - 1]}.slice${String(range[0]).padStart(2, "0")}.mp4`
  : header.ffmpeg_out[header.ffmpeg_out.length - 1];
const workers = Math.max(1, Math.min(Number(process.env.SKIT_WORKERS) || os.cpus().length, Math.ceil(states.length / 60)));
const per = Math.ceil(states.length / workers);
const ext = path.extname(finalOut) || ".mp4";
const jobs = [];
for (let w = 0; w < workers; w++) {
  const from = w * per, to = Math.min(states.length, from + per);
  if (from >= to) break;
  jobs.push({ from, to, file: workers === 1 ? finalOut : `${finalOut}.part${w}${ext}` });
}
const results = await Promise.all(jobs.map((j, i) => renderChunk(i, j.from, j.to, j.file)));
if (jobs.length > 1) {
  const list = `${finalOut}.list.txt`;
  fs.writeFileSync(list, jobs.map((j) => `file '${j.file.replace(/'/g, "'\\''")}'`).join("\n"));
  const r = spawn("ffmpeg", ["-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", list, "-c", "copy", finalOut], { stdio: "inherit" });
  const code = await new Promise((res) => r.on("close", res));
  if (code !== 0) { console.error("concat failed"); process.exit(1); }
  for (const j of jobs) fs.rmSync(j.file, { force: true });
  fs.rmSync(list, { force: true });
}
if (header.anchors && !range) fs.writeFileSync(header.anchors, JSON.stringify(results.flat()));
if (header.anchors && range) fs.writeFileSync(finalOut + ".anchors.json", JSON.stringify(results.flat()));   // split: finish joins them
console.error(`3d: ${states.length} frames with ${jobs.length} workers in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
