// Opens the side walls about the hinges of the CAD model, lifts the rack apart and swaps sizes.
// Units: cm and degrees.
const L = window.landmark, calm = matchMedia('(prefers-reduced-motion: reduce)'), D = Math.PI / 180;
const HX = -10.75, HY = 8.7375, LIFT = { feet: -12, lower_plate: -4, lower: 0, rails: 6, wall_left: 6, wall_right: 6, upper: 12.5, upper_plate: 16 };
// each fastener comes out of its print along the way stored in the model, this far
const OUT = { screw: 3.6, nut: 1.5, pin: 3, magnet: 2 }, FAR = { fix_rails: 6.6, fix_lower_plate: 4.4, fix_feet: 2.4, fix_upper_plate: 2.4 }, FIX = Object.keys(LIFT).map(k => `fix_${k}`);
// nuts and X bar screws then leave through the open side of the bars: up from the lower ones, down from the upper ones
const OPEN = { fix_lower: 3.2, fix_upper: -3.2 }, inBar = f => f.userData.kind === 'nut' || /screw_(near|far)$/.test(f.name);
const now = { wall: 0, right: 0, apart: 0 }; let from = { ...now }, to = { ...now }, t0 = 0, span = 1, running = false, n = 0;
const slider = document.getElementById('wall'), shown = document.getElementById('wall-deg'), SIZES = ['micro', 'nano', 'mini', 'ten']; let size = 'micro';

function put(name, deg, hx, dx, dz) {
  const g = L.layers[name]?.group; if (!g) return;
  const c = Math.cos(deg * D), s = Math.sin(deg * D), k = .001;
  g.matrixAutoUpdate = false; g.matrix.set(c * k, -s * k, 0, hx - c * hx + s * HY + dx, s * k, c * k, 0, HY - s * hx - c * HY, 0, 0, k, dz, 0, 0, 0, 1); g.matrixWorldNeedsUpdate = true;
}
function apply() {
  const a = now.apart;
  for (const [k, z] of Object.entries(LIFT)) for (const l of [k, `fix_${k}`]) k === 'wall_left' ? put(l, -now.wall, HX, -7 * a, z * a) : k === 'wall_right' ? put(l, now.right, -HX, 7 * a, z * a) : put(l, 0, 0, 0, z * a);
  for (const l of FIX) for (const f of L.layers[l].group?.children ?? []) {
    const { way, kind } = f.userData; f.position.fromArray(way).multiplyScalar((FAR[l] ?? OUT[kind]) * a * 1000);
    if (OPEN[l] && inBar(f)) f.position.z += OPEN[l] * a * 1000;
  }
  // on its own a size stands in the middle; side by side it keeps its place
  const alone = L.solo; for (const [k, x] of [['nano', 20], ['mini', -25]]) put(k, 0, 0, alone ? x : 0, 0);
  const s = L.layers.lower; if (s.cutGoal >= 1e5) s.cutGoal = s.planes[1].constant = 1e5 + (n++ % 1000); // fresh shadows
  if (slider) { slider.value = Math.round(now.wall); shown.textContent = Math.round(now.wall) + '°'; }
  L.wake();
}
const ease = t => t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2;
function frame(t) {
  running = false; const k = calm.matches ? 1 : Math.max(0, Math.min((t - t0) / span, 1)), e = ease(k);
  for (const x in now) now[x] = from[x] + (to[x] - from[x]) * e; apply(); if (k < 1) run();
}
const run = () => { if (!running) { running = true; requestAnimationFrame(frame); } };
function aim(goal, ms = 1400) { from = { ...now }; to = { ...to, ...goal }; t0 = performance.now(); span = ms; run(); }

const parts = [...Object.keys(LIFT), ...FIX], only = document.getElementById('parts');
// on a phone the part controls start folded, so the panel leaves the rack in sight
const fold = document.getElementById('open-parts'), phone = matchMedia('(max-width: 860px)');
fold.open = !phone.matches; phone.addEventListener('change', () => { fold.open = !phone.matches; });
function pick(s) {
  size = s; L.solo = true; const show = new Set(s === 'micro' ? parts : [s]);
  for (const l of Object.values(L.layers)) l.goal = show.has(l.name) ? 1 : 0;
  L.enterLayers?.(); for (const k of show) if (L.layers[k].state === 'idle') load(k);
  document.querySelectorAll('[data-size]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.size === s)));
  only.disabled = s !== 'micro'; fold.classList.toggle('off', only.disabled); fold.firstElementChild.tabIndex = only.disabled ? -1 : 0; if (only.disabled && phone.matches) fold.open = false;
  document.querySelectorAll('[data-layer]').forEach(b => { b.checked = s === 'micro'; });
  document.querySelectorAll('[data-of]').forEach(d => { d.hidden = d.dataset.of !== s; }); apply();
}
// the camera steps back for the lifted parts
function stand() { Object.assign(L.goal, to.apart && size === 'micro' ? { z: 10.5, span: 70 } : { z: 7.5, span: 33 }); L.wake(); }
// a hidden checkbox per size lets the engine load the model
function load(k) { const b = document.querySelector(`[data-layer="${k}"]`); if (b) { b.checked = true; b.dispatchEvent(new Event('change')); } }

if (L) {
  addEventListener('chapter', e => { const v = e.detail.view; L.solo = !v.row; if (v.free) pick('micro'); aim({ wall: v.wall ?? 0, right: v.right ?? 0, apart: v.apart ?? 0 }); });
  slider.addEventListener('input', () => { now.wall = to.wall = from.wall = now.right = to.right = from.right = +slider.value; apply(); });
  document.getElementById('apart').addEventListener('click', () => { aim({ apart: to.apart ? 0 : 1 }); stand(); });
  document.querySelectorAll('[data-size]').forEach(b => b.addEventListener('click', () => { const was = fold.open; pick(b.dataset.size); stand(); (was === fold.open ? b : b.closest('.sheet')).scrollIntoView({ block: 'nearest' }); }));
  let seen = 0, tries = 0, again = 0; const all = Object.values(L.layers);
  setInterval(() => {
    for (const k of parts) if (L.layers[k].group) L.layers[k].hi = 40; // the lifted parts are higher than they load
    const ready = all.filter(l => l.group).length; if (ready !== seen) { seen = ready; apply(); }
    const lost = all.filter(l => l.state === 'failed'); if (!lost.length || tries >= 4 || performance.now() < again) return;
    tries++; again = performance.now() + 700 * tries; for (const l of lost) l.state = 'idle';
    L.enter(Math.max([...document.querySelectorAll('[data-view]')].findIndex(x => x.classList.contains('on')), 0));
  }, 60);
  const v = JSON.parse((document.querySelector('[data-view].on') ?? document.querySelector('[data-view]')).dataset.view);
  Object.assign(now, { wall: v.wall ?? 0, right: v.right ?? 0, apart: v.apart ?? 0 }); Object.assign(from, now); Object.assign(to, now); L.solo = !v.row; apply();
  window.rack = { now, aim, pick, apply };
}
