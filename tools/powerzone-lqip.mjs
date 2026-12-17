// Builds the Power Zone gallery images from the Google Maps photos, then a blurred
// 16px preview of every page image into src/sites/powerzone/lqip.json.
// Run: node tools/powerzone-lqip.mjs
import sharp from 'sharp';
import { readdirSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const pub = 'public/powerzone';
const src = 'artifacts/powerzone/src';
const gallery = [['maps-4.jpg', 'bench', [640, 720]], ['maps-5.jpg', 'dumbbells', [640, 720]]];
for (const [file, name, widths] of gallery) {
  if (!existsSync(join(src, file))) continue;
  for (const w of widths) {
    const out = join(pub, 'img', `${name}-${w}.webp`);
    if (!existsSync(out)) await sharp(join(src, file)).resize(w).webp({ quality: 74 }).toFile(out);
  }
}

const map = {};
for (const dir of ['img', 'ig', 'film', 'clips']) {
  for (const f of readdirSync(join(pub, dir))) {
    if (!/\.webp$/.test(f) || /^logo/.test(f)) continue;
    const key = `${dir}/${f.replace(/-\d+\.webp$|\.webp$/, '')}`;
    if (map[key]) continue;
    const { data, info } = await sharp(join(pub, dir, f)).resize(16).webp({ quality: 50 }).toBuffer({ resolveWithObject: true });
    const svg = `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 ${info.width} ${info.height}' preserveAspectRatio='xMidYMid slice'><filter id='b' color-interpolation-filters='sRGB'><feGaussianBlur stdDeviation='1'/><feComponentTransfer><feFuncA type='discrete' tableValues='1 1'/></feComponentTransfer></filter><image width='100%' height='100%' preserveAspectRatio='none' filter='url(#b)' href='data:image/webp;base64,${data.toString('base64')}'/></svg>`;
    map[key] = `url("data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}")`;
  }
}
writeFileSync('src/sites/powerzone/lqip.json', JSON.stringify(map, null, 1));
console.log(Object.keys(map).length, 'previews');
