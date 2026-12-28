/* The slow half of loading the art: unpacking the sheets, cutting them into tiles and converting the sky. art.js gives each
   job a worker of its own, and runs the very same functions on the page where a worker is not to be had. */

const get = async url => { const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`); return r; };

/** A picture as one whole number per pixel, red in the lowest byte. */
async function sheet(url) {
  const im = await createImageBitmap(await (await get(url)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), { width, height } = im;
  const g = new OffscreenCanvas(width, height).getContext('2d', { willReadFrequently: true });
  g.drawImage(im, 0, 0); im.close();
  return { width, height, data: new Uint32Array(g.getImageData(0, 0, width, height).data.buffer) };
}
const pair = (url, name) => Promise.all([sheet(`${url}${name}.webp`), sheet(`${url}${name}_more.webp`)]);

/** Goes through a sheet of square tiles row by row: where each row starts in the sheet, and where in the pile. Tile 0 sits bottom left. */
function cut({ width, height }, px, count, row) {
  const across = width / px;
  for (let k = 0; k < count; k++) for (let y = 0; y < px; y++) row((height - 1 - Math.floor(k / across) * px - y) * width + k % across * px, (k * px + y) * px);
}

/** Every job answers with a list of arrays. */
export const jobs = {
  /** Colour with the second sheet's red as its alpha; and that sheet's blue and green on their own. */
  async plain(url, count) {
    const px = 256, [a, b] = await pair(url, 'plain'), colour = new Uint32Array(px * px * count), relief = new Uint16Array(px * px * count);
    cut(a, px, count, (from, to) => { for (let x = 0; x < px; x++) { const q = b.data[from + x]; colour[to + x] = a.data[from + x] & 0xffffff | q << 24; relief[to + x] = q >>> 16 & 255 | q & 0xff00; } });
    return [colour, relief];
  },
  async pictures(url, count) {
    const px = 1024, [a, b] = await pair(url, 'pictures'), colour = new Uint32Array(px * px * count);
    cut(a, px, count, (from, to) => { for (let x = 0; x < px; x++) colour[to + x] = a.data[from + x] & 0xffffff | b.data[from + x] << 24; });
    return [colour];
  },
  /** Shared exponents to half floats. `halves` holds the answer for every exponent and byte. */
  async sky(url, halves) {
    const e = new Uint8Array(await (await get(url + 'sky.bin')).arrayBuffer()), out = new Uint16Array(e.length);
    for (let i = 0; i < e.length; i += 4) { const row = e[i + 3] << 8; out[i] = halves[row | e[i]]; out[i + 1] = halves[row | e[i + 1]]; out[i + 2] = halves[row | e[i + 2]]; out[i + 3] = 15360; }
    return [out];
  },
};

if (typeof WorkerGlobalScope !== 'undefined') onmessage = async ({ data: [job, ...about] }) => {
  try { const out = await jobs[job](...about); postMessage(out, out.map(a => a.buffer)); } catch { postMessage(null); }   // the page then tries for itself, and reports what is wrong
};
