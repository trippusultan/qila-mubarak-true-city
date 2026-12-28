import { prepareCity } from './city.js';

self.onmessage = async ({ data: url }) => {
  let transferring = false;
  try {
    postMessage({ started: true });
    let last = 0;
    const result = await prepareCity(url, (got, total) => {
      if (got === total || got - last >= 4e6) {
        postMessage({ progress: [got, total] });
        last = got;
      }
    });
    transferring = true;
    // WebAssembly.Memory itself cannot be transferred. Copy each finished
    // attribute once. The JS fallback already owns transferable arrays.
    if (result.mergeEngine === 'wasm') {
      for (const name of ['at', 'nor', 'st', 'index']) result[name] = result[name].slice();
    }
    const arrays = [...result.terrain, ...Object.values(result).filter(ArrayBuffer.isView)];
    postMessage(result, arrays.map(a => a.buffer));
  } catch (e) {
    postMessage({ error: e.message, retry: transferring || e instanceof RangeError });
  }
};
