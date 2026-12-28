import * as THREE from 'three';
import { loadArt, makeCells, makeNoise } from './art.js';
import { loadInWorker } from './city.js';
import { loadLight } from './light.js';
import { PLAN, SPOTS, areaAt } from './places.js';
import { materialTable } from './stone.js';
import { View } from './view.js';
import { EYE, Walker } from './walk.js';

const $ = id => document.getElementById(id), data = new URL('../data/', import.meta.url).href, keyOf = i => i < 10 ? String((i + 1) % 10) : '';
const canvas = $('view'), held = new Set(), WALK = 2.1, RUN = 6;
let view, walker, yaw = 0, pitch = 0, eye = 0, pace = new THREE.Vector2(), here = 0, last = 0, stale = 0, dragging = false, fade = 1;

// The panel is the start screen, the pause screen and the map in one.
document.body.classList.add('open');
SPOTS.forEach((s, i) => {
  const b = document.createElement('button'), n = document.createElement('b'), li = document.createElement('li'), pin = document.createElement('button');
  n.textContent = keyOf(i); b.append(n, s.name); b.title = pin.title = s.note; li.append(b); $('spots').append(li);
  pin.textContent = keyOf(i) || '•'; pin.setAttribute('aria-label', s.name); pin.style.left = (s.at[0] - PLAN[0]) / (PLAN[2] - PLAN[0]) * 100 + '%'; pin.style.top = (PLAN[3] - s.at[1]) / (PLAN[3] - PLAN[1]) * 100 + '%'; $('plan').append(pin);
  for (const e of [b, pin]) { e.disabled = true; e.dataset.i = i; e.onclick = () => { go(i); start(); }; }
});
const buttons = document.querySelectorAll('#spots button, #plan button'), mark = () => buttons.forEach(b => b.classList.toggle('on', +b.dataset.i === here));

function go(i) {
  const s = SPOTS[here = i]; walker.place(...s.at); yaw = s.yaw * Math.PI / 180; pitch = 0; eye = walker.feet.z + EYE; pace.set(0, 0); fade = 0; mark(); stale = 2;
}
const startup = new AbortController();
let failed = false;
function start() {
  if (failed) return;
  document.body.classList.remove('open'); canvas.focus(); held.clear();
  canvas.requestPointerLock?.({ unadjustedMovement: true })?.catch?.(() => canvas.requestPointerLock()?.catch?.(() => {}));   // where the mouse cannot be held, dragging looks around
  setTimeout(() => { if (!open() && !document.pointerLockElement) canvas.requestPointerLock?.()?.catch?.(() => {}); }, 1300);   // browsers refuse for about a second after Esc
}
function pause() {
  document.body.classList.add('open'); held.clear(); document.exitPointerLock?.(); $('go').textContent = 'Keep walking';
  const p = walker.feet, you = $('you'), on = v => Math.max(0, Math.min(100, v * 100)); you.hidden = false;   // beyond the plan, the arrow waits at its edge
  you.style.left = `calc(${on((p.x - PLAN[0]) / (PLAN[2] - PLAN[0]))}% - 7px)`; you.style.top = `calc(${on((PLAN[3] - p.y) / (PLAN[3] - PLAN[1]))}% - 9px)`; you.style.transform = `rotate(${-yaw}rad)`;
}
const open = () => document.body.classList.contains('open'), turn = e => { const k = .0021; yaw -= e.movementX * k; pitch = Math.max(-1.45, Math.min(1.45, pitch - e.movementY * k)); };

function listen() {
  document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement && !open()) pause(); });
  document.addEventListener('mousemove', e => { if (document.pointerLockElement === canvas || dragging) turn(e); });
  canvas.addEventListener('mousedown', () => { if (!document.pointerLockElement) { dragging = true; canvas.requestPointerLock?.()?.catch?.(() => {}); } });
  addEventListener('mouseup', () => { dragging = false; });
  addEventListener('blur', () => held.clear());
  addEventListener('keyup', e => held.delete(e.code));
  addEventListener('keydown', e => {
    if (failed || e.ctrlKey || e.altKey || e.metaKey) return;
    if (e.repeat && !/Arrow|Space/.test(e.code)) return;
    const n = /^(?:Digit|Numpad)(\d)$/.exec(e.code);
    if (n) { go((+n[1] + 9) % 10); if (open()) start(); } else if (e.code === 'KeyM' || e.code === 'Escape' && !open()) open() ? start() : pause(); else if (!open()) { held.add(e.code); if (/Arrow|Space/.test(e.code)) e.preventDefault(); }
  });
  addEventListener('resize', fit); $('go').onclick = start; $('quality').onchange = () => { view.scale = +$('quality').value || 1; fit(); };
}
function fit() { if (failed) return; const k = Math.min(devicePixelRatio, 1.5); view.size(innerWidth * k, innerHeight * k); stale = 2; }
function fail(text) {
  if (failed) return;
  failed = true; startup.abort();
  held.clear();
  document.body.classList.add('open');
  if (document.pointerLockElement === canvas) document.exitPointerLock();
  if (globalThis.app) app.ready = false;
  buttons.forEach(b => { b.disabled = true; });
  $('quality').disabled = true;
  $('state').hidden = false; $('bar').hidden = true; $('go').hidden = true; $('task').textContent = text;
}

// Holds a steady pace by drawing fewer pixels, and finer detail nearer by, when the graphics card falls behind.
const beat = { n: 0, sum: 0, low: .5, since: 0 };
function steady(frame) {
  const ms = view.clock ? view.cost() : Math.min(frame, 100); if (!ms || +$('quality').value) return;   // where the card's own time is unknown, the pace of the frames has to do
  beat.sum += ms; if (++beat.n < 20) return;
  const mean = beat.sum / beat.n; beat.n = beat.sum = 0; beat.since += mean * 20;
  // A screen that shows 60 pictures a second never reports less than 17 ms, so there a sharper picture is tried now and then instead.
  const more = view.clock ? mean < 12 : mean < 18 && beat.since > 1e4;
  if (mean > 22 && view.scale > beat.low || more && view.scale < 1) { const s = Math.max(beat.low, Math.min(1, view.scale * (more ? 1.15 : Math.max(.75, Math.sqrt(17 / mean))))); if (Math.abs(s - view.scale) > .02) { view.scale = s; beat.since = 0; fit(); } }
}

function tick(now) {
  if (failed) return;
  requestAnimationFrame(tick);
  const ms = now - last, dt = Math.min(ms / 1000, .05); last = now;
  if (open() && stale <= 0) return;
  if (!open()) {
    const on = (...k) => k.some(c => held.has(c)) ? 1 : 0, f = on('KeyW', 'ArrowUp') - on('KeyS', 'ArrowDown'), r = on('KeyD', 'ArrowRight') - on('KeyA', 'ArrowLeft'), l = Math.hypot(f, r) || 1, v = on('ShiftLeft', 'ShiftRight') ? RUN : WALK;
    const c = Math.cos(yaw), s = Math.sin(yaw), k = 1 - Math.exp(-dt * 11); pace.x += ((c * f + s * r) / l * v - pace.x) * k; pace.y += ((s * f - c * r) / l * v - pace.y) * k;
    walker.move(pace.x * dt, pace.y * dt, dt, held.has('Space')); steady(ms); if (walker.fell) { walker.fell = false; pace.set(0, 0); fade = 0; }
    const name = areaAt(walker.feet.x, walker.feet.y, walker.feet.z); if ($('area').textContent !== name) $('area').textContent = name;
  }
  const at = walker.feet.z + EYE; eye = Math.abs(at - eye) > 1.2 ? at : eye + (at - eye) * (1 - Math.exp(-dt * 13));
  fade = Math.min(1, fade + dt * 2.2); view.finish.uniforms.fade.value = fade; if (fade === 1) stale--;
  look(walker.feet.x, walker.feet.y, eye); view.draw(now / 1000);
}
function look(x, y, z) { const c = view.camera; c.position.set(x, y, z); c.rotation.set(Math.PI / 2 + pitch, 0, yaw - Math.PI / 2); }

/** The shaders do not depend on the city, so the graphics card prepares them while it downloads. A stand-in is built from nothing;
    the real city then finds the same programs waiting. Call it before the real `view.build`. */
function warm() {
  const r = view.renderer, bare = () => new THREE.Mesh(new THREE.BufferGeometry()), mesh = Object.assign(bare(), { isBatchedMesh: true, _colorsTexture: null });
  view.build({ city: { mesh, ground: [bare()], info: { sun: { to: [0, 0, 1], power: 1, colour: [1, 1, 1] } } }, table: null, art: {}, noise: null, cells: null, light: [{}, {}] });
  r.compile(view.shadePass.mesh, view.camera);
  for (const how of ['cards', 'depth']) { view.dress(how); r.compile(view.scene, view.camera); }
  for (const p of [view.finish, view.blendPass, view.closePass, view.smoothPass, view.glarePass]) r.compile(p.mesh, view.camera);
  r.compile(new THREE.Mesh(view.hidden.box, view.hidden.skin), view.camera); view.scene.clear();
}

async function boot() {
  canvas.addEventListener('webglcontextlost', () => fail('The graphics card stopped responding. Reload the page to carry on.'));
  const mb = n => Math.round(n / 1e6), said = (got, all) => { if (failed) return; $('bar').value = got / all * .9; $('task').textContent = `Loading the city, ${mb(got)} of ${mb(all)} MB`; };
  // Let the city worker start fetching before WebGL creation blocks the page.
  let started;
  const running = new Promise(resolve => { started = resolve; });
  const prepared = loadInWorker(data, said, startup.signal, started);
  const rows = fetch(data + 'art.json').then(r => r.json());
  const paintings = rows.then(info => loadArt(data, info));
  const lighting = loadLight(data);
  const graphics = Promise.all([running, rows]).then(() => {
    startup.signal.throwIfAborted();
    view = new View(canvas);
    view.camera.rotation.order = 'ZXY';
    warm();
  });
  // Compile the two procedural textures while the other textures upload.
  const volumes = graphics.then(() => Promise.all([makeNoise(view.renderer), makeCells(view.renderer)]));
  async function upload(source, textures) {
    const [value] = await Promise.all([source, graphics]);
    startup.signal.throwIfAborted();
    for (const texture of textures(value)) if (texture) view.renderer.initTexture(texture);
    return value;
  }
  const [city, artInfo, art, light, [noise, cells]] = await Promise.all([
    prepared, rows, upload(paintings, Object.values), upload(lighting, boxes => boxes.map(b => b.texture)), volumes,
  ]);
  if (failed) return;
  $('task').textContent = 'Preparing stone, light and water'; $('bar').value = .93;
  await new Promise(resolve => requestAnimationFrame(() => setTimeout(resolve, 0)));
  if (failed) return;
  view.build({ city, table: materialTable(city.info.materials, artInfo), art, noise, cells, light });
  walker = new Walker(city); globalThis.app = { view, city, walker, go, start, pause, held, face(a, b = 0) { yaw = a * Math.PI / 180; pitch = b * Math.PI / 180; stale = 2; } };
  view.scale = +$('quality').value || 1; fit(); listen(); go(1);
  // Submit the actual starting view before enabling controls. Let temporal
  // antialiasing settle behind the open panel, even without a camera move.
  look(walker.feet.x, walker.feet.y, eye);
  fade = 1; stale = 32;
  view.draw(0);
  if (failed) return;
  $('state').hidden = true; $('go').hidden = false; $('go').focus(); buttons.forEach(b => { b.disabled = false; }); document.body.classList.add('ready'); app.ready = true; requestAnimationFrame(tick); walker.ready(true);
}
boot().catch(e => { console.error(e); fail(/webgl/i.test(e.message) ? 'This browser cannot draw the city. It needs WebGL 2, as in a current Chrome, Edge or Firefox.' : `The city did not load: ${e.message}`); });
