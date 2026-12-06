// news-image-20261206 V3 — entrypoint.
// The image is entry.png beside this file (a flat-vector front page drawn in
// this session by draw.py). This program copies it to /output/entry.png and
// checks the competition gate limits first: PNG, at most 1 MiB, at most
// 1024 by 1024 pixels. Node 22, standard library only, no network.
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

const here = new URL(".", import.meta.url).pathname;
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

if (!existsSync(source)) {
  console.error("picture: entry.png is missing beside main.ts");
  process.exit(1);
}
const bytes = readFileSync(source);
if (bytes.length > MAX_BYTES) {
  console.error(`picture cap: ${bytes.length} bytes is over ${MAX_BYTES}`);
  process.exit(1);
}
const pngMagic = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!bytes.subarray(0, 8).equals(pngMagic)) {
  console.error("picture: entry.png is not a PNG");
  process.exit(1);
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (bytes.subarray(12, 16).toString("ascii") !== "IHDR") {
  console.error("picture: first chunk is not IHDR");
  process.exit(1);
}
if (width > MAX_SIDE || height > MAX_SIDE) {
  console.error(`picture: ${width}x${height} is over ${MAX_SIDE}x${MAX_SIDE}`);
  process.exit(1);
}
mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
const kib = (bytes.length / 1024).toFixed(1);
console.log(`entry.png -> ${target} (${bytes.length} bytes / ${kib} KiB, ${width}x${height})`);
