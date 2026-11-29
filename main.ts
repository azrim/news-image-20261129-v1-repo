// news-image-20261129 entry: copies the pre-rendered entry.png beside this
// file into the grader's output directory. It draws nothing and writes
// nothing into the repository itself, so it is safe on a read-only mount.
//
// Run locally as:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

const bytes = readFileSync(source);
const problems = checkPicture(bytes);
if (problems.length > 0) {
  for (const p of problems) console.error(`main.ts: ${p}`);
  process.exit(1);
}
mkdirSync(outDir, { recursive: true });
writeFileSync(target, bytes);
console.error(`main.ts: copied entry.png (${bytes.length} bytes) to ${target}`);

/** Gate limits from the kit (RULES.txt): at most 1 MiB, at most 1024x1024. */
function checkPicture(b: Buffer): string[] {
  const found: string[] = [];
  if (b.length > 1048576) found.push(`entry.png is ${b.length} bytes (max 1048576)`);
  const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng = b.length >= 24 && pngSig.every((v, i) => b[i] === v);
  if (!isPng) {
    found.push("entry.png is not a PNG (bad signature)");
    return found;
  }
  const w = b.readUInt32BE(16);
  const h = b.readUInt32BE(20);
  if (w > 1024 || h > 1024) found.push(`entry.png is ${w}x${h} pixels (max 1024x1024)`);
  if (w < 1 || h < 1) found.push(`entry.png is ${w}x${h} pixels (min 1x1)`);
  return found;
}
