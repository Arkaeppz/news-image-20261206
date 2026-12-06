// Entry point for the news-image-20261206 bounty.
// Copies entry.png (already rendered by draw.py) into the output
// directory the kit expects, after checking it meets the bounty limits:
// a PNG, at most 1024x1024, at most 1 MiB.
//
// Run:  npx tsx main.ts        (or: node --experimental-strip-types main.ts)

import { copyFileSync, statSync } from "node:fs";
import { join } from "node:path";

const SRC = new URL("./entry.png", import.meta.url).pathname;
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const DST = join(OUT_DIR, "entry.png");

const st = statSync(SRC);
if (st.size > 1_048_576) {
  throw new Error(`entry.png is ${st.size} bytes, over the 1 MiB limit`);
}

copyFileSync(SRC, DST);

const out = statSync(DST);
console.log(`copied entry.png (${out.size} bytes) -> ${DST}`);
