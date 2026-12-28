/* The slow half of loading the baked light: unpacking the grids and laying them out for the graphics card. light.js gives each
   texture a worker of its own, and runs the very same function on the page where a worker is not to be had. */

const read = async url => { const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`); return new Uint32Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); };

/** One block of samples: the host's six sides stacked upwards, and on top of them the guest's, `row` sides to a floor. */
export async function stack(url, host, guest, row) {
  const [w0, d0, h] = host.dim, high = h * 6, [sw, sd, sh] = guest ? guest.dim : [0, 0, 0], w = Math.max(w0, sw), d = Math.max(d0, sd * row), tall = high + sh * 6 / row, data = new Uint32Array(w * d * tall);
  const lay = async (box, at) => { const raw = await read(url + box.file), [bw, bd, bh] = box.dim; for (let side = 0, from = 0; side < 6; side++) for (let z = 0; z < bh; z++) for (let y = 0; y < bd; y++, from += bw) { const [Y, Z] = at(side, y, z); data.set(raw.subarray(from, from + bw), (Z * d + Y) * w); } };
  await Promise.all([lay(host, (side, y, z) => [y, side * h + z]), guest && lay(guest, (side, y, z) => [side % row * sd + y, high + (side / row | 0) * sh + z])]);
  return { data, w, d, tall };
}

if (typeof WorkerGlobalScope !== 'undefined') onmessage = async ({ data: task }) => {
  try { const out = await stack(...task); postMessage(out, [out.data.buffer]); } catch { postMessage(null); }   // the page then tries for itself, and reports what is wrong
};
