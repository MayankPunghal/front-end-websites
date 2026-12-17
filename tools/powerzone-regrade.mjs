import sharp from 'sharp';
const [src, out, slope = '2.2', top = '.32', bot = '.38'] = process.argv.slice(2);
const m = await sharp(src).metadata();
const W = m.width, H = m.height;
// light falls from above: soft-light lift on the head and shoulders, falling off to a darker floor
const grad = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><defs>
<radialGradient id="l" cx="50%" cy="-8%" r="75%"><stop offset="0" stop-color="#fff" stop-opacity="${top}"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/></radialGradient>
<linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="${bot}"/></linearGradient><radialGradient id="v" cx="50%" cy="40%" r="70%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="${bot}"/></radialGradient></defs>
<rect width="100%" height="100%" fill="url(#l)"/><rect width="100%" height="100%" fill="url(#d)"/><rect width="100%" height="100%" fill="url(#v)"/></svg>`);
await sharp(src)
  .clahe({ width: Math.round(W / 8), height: Math.round(H / 8), maxSlope: Number(slope) })
  .linear(1.06, -6)
  .sharpen({ sigma: 1.1, m1: 0.6, m2: 1.4 })
  .composite([{ input: grad, blend: 'soft-light' }])
  .jpeg({ quality: 92 }).toFile(out);
