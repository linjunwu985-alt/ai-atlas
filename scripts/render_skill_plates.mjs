// Rasterize the hand-drawn skill plates to PNG via headless Chrome.
// Usage: NODE_PATH=/Users/mac/.local/lib/node_modules node scripts/render_skill_plates.mjs
import { createRequire } from "node:module";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const SRC = path.join(ROOT, "assets", "skills", "src");
const OUT = path.join(os.tmpdir(), "atlas-skill-png");
fs.mkdirSync(OUT, { recursive: true });

const requirePlaywright = createRequire(process.env.PLAYWRIGHT_MODULE || "/Users/mac/.local/lib/node_modules/");
const { chromium } = requirePlaywright("playwright");

const files = fs.readdirSync(SRC).filter((f) => f.endsWith(".svg")).sort();
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1 });
for (const file of files) {
  const svg = fs.readFileSync(path.join(SRC, file), "utf8");
  await page.setContent(
    `<!doctype html><html><head><style>html,body{margin:0;background:#0A0C12}svg{display:block;width:1600px;height:1000px}</style></head><body>${svg}</body></html>`,
    { waitUntil: "load" },
  );
  await page.screenshot({ path: path.join(OUT, file.replace(/\.svg$/, ".png")), clip: { x: 0, y: 0, width: 1600, height: 1000 } });
}
await browser.close();
console.log(`rendered ${files.length} plates -> ${OUT}`);
