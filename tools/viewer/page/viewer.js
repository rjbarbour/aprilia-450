// The V-twin viewer. data.json is written by tools/viewer/export.py.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const $ = (id) => document.getElementById(id);
const SPIN = 45; // crank degrees a second
const SOURCES = [
  ['xv', 'Standard XV part'], ['aprilia-bin', 'Aprilia parts bin'], ['global-bin', 'Global parts bin'],
  ['off-the-shelf', 'Off the shelf'], ['custom', 'Custom'], ['not-listed', 'Not in the parts list'],
];

const state = {
  group: 'all', explode: 0, layout: '', section: null, offset: 0, flip: false,
  angle: 0, playing: !matchMedia('(prefers-reduced-motion: reduce)').matches,
  selected: null, flashFrom: 0, trayMix: 0,
};

const renderer = new THREE.WebGLRenderer({ canvas: $('view'), antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.localClippingEnabled = true;
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x14171b);
const camera = new THREE.PerspectiveCamera(30, 1, 5, 20000);
camera.up.set(0, 0, 1);
const controls = new OrbitControls(camera, renderer.domElement);
scene.add(new THREE.HemisphereLight(0xffffff, 0x30343a, 1.6));
const lamp = new THREE.DirectionalLight(0xffffff, 1.6);
camera.add(lamp);
lamp.position.set(200, 300, 100);
scene.add(camera);

const plane = new THREE.Plane(new THREE.Vector3(1, 0, 0), 0);
const clip = [];
let data, parts = [], trayLabels = [];

function bytes(text) {
  const raw = atob(text);
  const out = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
  return out;
}

async function load() {
  const packed = await (await fetch('data.json')).json();
  const stream = new Blob([bytes(packed.gzip)]).stream().pipeThrough(new DecompressionStream('gzip'));
  return JSON.parse(await new Response(stream).text());
}

function geometry(shape) {
  const q = new Uint16Array(bytes(shape.p).buffer);
  const position = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) position[i] = shape.low[i % 3] + q[i] / 65535 * shape.size[i % 3];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(position, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(bytes(shape.n).buffer), 3, true));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(bytes(shape.i).buffer), 1));
  g.computeBoundingBox();
  return g;
}

function material(color) {
  const m = new THREE.MeshStandardMaterial({
    color, metalness: 0.35, roughness: 0.55, side: THREE.DoubleSide, clippingPlanes: clip,
  });
  // Inside faces are only seen through a cut, so paint them flat: they read as the cut face.
  const cut = new THREE.Color(color).lerp(new THREE.Color(0xd9534f), 0.6);
  m.onBeforeCompile = (shader) => {
    shader.uniforms.cutColor = { value: cut };
    shader.fragmentShader = 'uniform vec3 cutColor;\n' + shader.fragmentShader.replace(
      '#include <dithering_fragment>',
      '#include <dithering_fragment>\nif (!gl_FrontFacing) gl_FragColor = vec4(cutColor, 1.0);');
  };
  return m;
}

function build() {
  const shapes = data.shapes.map(geometry);
  parts = data.bodies.map((body) => {
    const mesh = new THREE.Mesh(shapes[body.shape], material(body.color));
    mesh.matrixAutoUpdate = false;
    scene.add(mesh);
    const home = new THREE.Matrix4().fromArray(body.matrix);
    const box = shapes[body.shape].boundingBox.clone().applyMatrix4(home);
    const part = { body, mesh, home, box, offset: new THREE.Vector3(), slot: new THREE.Vector3(), hidden: false };
    mesh.userData.part = part;
    return part;
  });
}

// ---- motion ------------------------------------------------------------

const spinAxis = new THREE.Vector3(), spinPoint = new THREE.Vector3();
const qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
const pa = new THREE.Vector3(), pb = new THREE.Vector3();
const one = new THREE.Vector3(1, 1, 1);
const step = new THREE.Matrix4(), back = new THREE.Matrix4();

function movement(motion, angle, out) {
  if (!motion) return out.identity();
  if (motion.spin) {
    spinAxis.fromArray(motion.spin.axis).normalize();
    spinPoint.fromArray(motion.spin.point);
    out.makeRotationAxis(spinAxis, THREE.MathUtils.degToRad(angle * motion.spin.ratio));
    out.premultiply(step.makeTranslation(spinPoint.x, spinPoint.y, spinPoint.z));
    return out.multiply(back.makeTranslation(-spinPoint.x, -spinPoint.y, -spinPoint.z));
  }
  const rows = motion.samples;
  const at = (((angle % 720) + 720) % 720) / data.step;
  const i = Math.floor(at) % rows.length, j = (i + 1) % rows.length, f = at - Math.floor(at);
  pa.fromArray(rows[i]).lerp(pb.fromArray(rows[j]), f);
  qa.fromArray(rows[i], 3).slerp(qb.fromArray(rows[j], 3), f);
  return out.compose(pa, qa, one);
}

// ---- taking apart and laying out ---------------------------------------

function plan() { return data.plans[state.group]; }

function explodeOffsets() {
  for (const p of parts) p.offset.set(0, 0, 0);
  const { units } = plan();
  const at = state.explode * units.length;
  const byName = new Map(parts.map((p) => [p.body.name, p]));
  units.forEach((unit, k) => {
    // One move at a time, in the planned order: that is what was checked for clashes.
    const f = Math.min(Math.max(at - k, 0), 1);
    if (f) for (const name of unit.parts) byName.get(name).offset.addScaledVector(pa.fromArray(unit.by), f);
  });
  const k = Math.min(Math.floor(at), units.length - 1);
  $('explodeText').textContent = state.explode === 0 ? 'together' : `${Math.min(Math.ceil(at), units.length)} of ${units.length}`;
  $('explodeStep').textContent = state.explode === 0 ? ''
    : `Crank held at 0°. Off: ${units[k].parts.slice(0, 3).map((n) => byName.get(n).body.label).join(', ')}${units[k].parts.length > 3 ? ' and more' : ''}`;
}

function shown(part) {
  return !part.hidden && (state.group === 'all' || part.body.group === state.group);
}

function layTray() {
  for (const l of trayLabels) l.el.remove();
  trayLabels = [];
  if (!state.layout) return;
  const list = parts.filter(shown);
  const rows = state.layout === 'source'
    ? SOURCES.map(([key, title]) => [title, list.filter((p) => p.body.source === key)])
    : [...new Set([...list].sort((a, b) => a.body.order - b.body.order).map((p) => p.body.stepTitle))]
      .map((title, k) => [`${k + 1}. ${title}`,
        list.filter((p) => p.body.stepTitle === title).sort((a, b) => a.body.order - b.body.order)]);
  const width = state.layout === 'source' ? 1500 : 700, gap = 18;
  const size = new THREE.Vector3(), centre = new THREE.Vector3();
  // The rows run down two or three columns so the tray stays roughly screen-shaped.
  const full = rows.filter(([, r]) => r.length);
  const blocks = full.map(([title, row]) => {
    let x = 0, y = 0, deep = 0;
    const at = row.map((p) => {
      p.box.getSize(size);
      if (x && x + size.x > width) { x = 0; y += deep + gap; deep = 0; }
      const spot = { p, x: x + size.x / 2, y: y + size.y / 2 };
      x += size.x + gap;
      deep = Math.max(deep, size.y);
      return spot;
    });
    return { title, at, height: y + deep + 90 };
  });
  const total = blocks.reduce((sum, b) => sum + b.height, 0);
  const columns = Math.max(1, Math.round(Math.sqrt(total / (width * 1.6))));
  let column = 0, top = 0;
  for (const block of blocks) {
    if (top > total / columns && column < columns - 1) { column++; top = 0; }
    const left = column * (width + 420);
    for (const { p, x, y } of block.at) {
      p.box.getCenter(centre);
      p.box.getSize(size);
      p.slot.set(left + x - centre.x, -(top + 60 + y) - centre.y, size.z / 2 - centre.z);
    }
    const el = document.createElement('span');
    el.textContent = block.title;
    $('labels').append(el);
    trayLabels.push({ el, at: new THREE.Vector3(left + Math.min(width, 260) / 2, -(top + 25), 0) });
    top += block.height;
  }
  // Centre the tray on the origin.
  const box = new THREE.Box3();
  for (const p of list) box.union(p.box.clone().translate(p.slot));
  box.getCenter(centre);
  for (const p of list) p.slot.sub(pa.set(centre.x, centre.y, 0));
  for (const l of trayLabels) l.at.sub(pa.set(centre.x, centre.y, 0));
}

// ---- view ----------------------------------------------------------------

function fit(top) {
  const box = new THREE.Box3();
  for (const p of parts.filter(shown)) {
    box.union(p.box.clone().translate(state.layout ? p.slot : p.offset));
  }
  const centre = box.getCenter(new THREE.Vector3());
  const radius = box.getSize(new THREE.Vector3()).length() / 2;
  const half = THREE.MathUtils.degToRad(camera.fov / 2);
  const distance = radius / Math.sin(Math.atan(Math.tan(half) * Math.min(1, camera.aspect)));
  const from = top ? new THREE.Vector3(0, -0.02, 1) : new THREE.Vector3(1, -0.75, 0.35);
  controls.target.copy(centre);
  camera.position.copy(from.normalize().multiplyScalar(distance).add(centre));
  camera.far = distance * 4 + radius * 4;
  camera.updateProjectionMatrix();
  controls.update();
}

function setSection() {
  clip.length = 0;
  const value = $('section').value;
  $('sectionControls').hidden = value === '';
  if (value !== '') {
    let normal, point;
    if (value === 'view') {
      normal = camera.getWorldDirection(new THREE.Vector3()).negate();
      point = controls.target.clone();
    } else {
      const s = data.sections[+value];
      normal = new THREE.Vector3(...s.normal);
      point = new THREE.Vector3(...s.point);
    }
    state.section = { normal, point };
    clip.push(plane);
  } else state.section = null;
  placeSection();
  for (const p of parts) p.mesh.material.needsUpdate = true;
}

function placeSection() {
  if (!state.section) return;
  const { normal, point } = state.section;
  const at = point.clone().addScaledVector(normal, state.offset);
  // three.js keeps the side the plane's normal points to; the named normal points at what goes.
  plane.setFromNormalAndCoplanarPoint(normal.clone().multiplyScalar(state.flip ? 1 : -1), at);
  $('offsetText').textContent = `${state.offset} mm`;
}

// ---- picking ---------------------------------------------------------

const ray = new THREE.Raycaster();
let pressed = null, lastPick = null;

renderer.domElement.addEventListener('pointerdown', (e) => { pressed = [e.clientX, e.clientY]; });
renderer.domElement.addEventListener('pointerup', (e) => {
  if (!pressed || Math.hypot(e.clientX - pressed[0], e.clientY - pressed[1]) > 5) return;
  ray.setFromCamera(new THREE.Vector2(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2), camera);
  const hits = [];
  for (const h of ray.intersectObjects(parts.filter((p) => p.mesh.visible).map((p) => p.mesh), false)) {
    const kept = !state.section || plane.distanceToPoint(h.point) >= 0;
    if (kept && !hits.includes(h.object.userData.part)) hits.push(h.object.userData.part);
  }
  if (!hits.length) return select(null);
  // Clicking the same spot again steps to the next part inward.
  const again = lastPick && Math.hypot(e.clientX - lastPick[0], e.clientY - lastPick[1]) < 8;
  const index = again ? (hits.indexOf(state.selected) + 1) % hits.length : 0;
  lastPick = [e.clientX, e.clientY];
  select(hits[index], index, hits.length);
});

function select(part, index = 0, count = 0) {
  if (state.selected) state.selected.mesh.material.emissive.set(0x000000);
  state.selected = part;
  state.flashFrom = performance.now();
  $('hide').disabled = !part;
  $('info').hidden = !part;
  if (!part) return;
  const b = part.body;
  const rows = [
    ['Sub-assembly', data.groups[b.group]],
    ['Model name', b.name],
    ['Material', b.material || 'not stated'],
    ['Mass as drawn', b.grams >= 1000 ? `${(b.grams / 1000).toFixed(2)} kg` : `${b.grams} g`],
    ['Made', b.made.replaceAll('_', ' ') || 'not stated'],
    ['Source', SOURCES.find(([key]) => key === b.source)[1]],
    ['Fitted at', b.stepTitle],
  ];
  const stuck = plan().blocked.find((m) => m.parts.includes(b.name));
  if (stuck) {
    const others = stuck.meets.map((n) => parts.find((p) => p.body.name === n).body.label).join(', ');
    rows.push(['Note', `No clear straight path out as drawn: it meets ${others}`]);
  }
  if (data.flexible.includes(b.name)) rows.push(['Note', 'Gives way as it is fitted, so its path out is not checked']);
  const title = document.createElement('h1');
  title.textContent = b.label;
  const list = document.createElement('dl');
  for (const [name, value] of rows) {
    const dt = document.createElement('dt'), dd = document.createElement('dd');
    dt.textContent = name;
    dd.textContent = value;
    list.append(dt, dd);
  }
  const more = document.createElement('p');
  more.className = 'note';
  more.textContent = count > 1 ? `Part ${index + 1} of ${count} under this spot. Click again to go further in.` : '';
  $('info').replaceChildren(title, list, more);
}

// ---- crank dial -------------------------------------------------------

const dial = $('dial');
let drag = null;
function pointerAngle(e) {
  const r = dial.getBoundingClientRect();
  return Math.atan2(e.clientX - r.left - r.width / 2, r.top + r.height / 2 - e.clientY) * 180 / Math.PI;
}
function setPlaying(on) {
  state.playing = on;
  $('play').textContent = on ? 'Pause' : 'Spin';
}
dial.addEventListener('pointerdown', (e) => {
  dial.setPointerCapture(e.pointerId);
  drag = pointerAngle(e);
  setPlaying(false);
});
dial.addEventListener('pointermove', (e) => {
  if (drag === null) return;
  const now = pointerAngle(e);
  state.angle += ((now - drag + 540) % 360) - 180; // one turn of the hand is one turn of the crank
  drag = now;
});
dial.addEventListener('pointerup', () => { drag = null; });
dial.addEventListener('pointercancel', () => { drag = null; });
dial.addEventListener('keydown', (e) => {
  const turn = { ArrowRight: 5, ArrowUp: 5, ArrowLeft: -5, ArrowDown: -5, PageUp: 90, PageDown: -90 }[e.key];
  if (!turn) return;
  e.preventDefault();
  setPlaying(false);
  state.angle += turn;
});
$('play').addEventListener('click', () => setPlaying(!state.playing));
setPlaying(state.playing);

// ---- controls -----------------------------------------------------------

function wire() {
  const all = new Option('Whole engine', 'all');
  $('group').replaceChildren(all, ...Object.entries(data.groups).map(([k, v]) => new Option(v, k)));
  $('section').replaceChildren(new Option('Off', ''), new Option('Across the current view', 'view'),
    ...data.sections.map((s, i) => new Option(s.name, i)));
  const reset = () => { $('explode').value = 0; state.explode = 0; explodeOffsets(); };
  $('group').addEventListener('change', () => {
    state.group = $('group').value;
    select(null);
    reset();
    layTray();
    fit(!!state.layout);
  });
  $('explode').addEventListener('input', () => {
    if (state.layout) { $('layout').value = ''; state.layout = ''; layTray(); }
    state.explode = $('explode').value / 1000;
    explodeOffsets();
  });
  $('explode').addEventListener('change', () => fit(false));
  $('layout').addEventListener('change', () => {
    state.layout = $('layout').value;
    state.trayMix = 0;
    reset();
    layTray();
    fit(!!state.layout);
  });
  $('section').addEventListener('change', () => {
    state.offset = 0;
    $('offset').value = 0;
    setSection();
  });
  $('offset').addEventListener('input', () => { state.offset = +$('offset').value; placeSection(); });
  $('flip').addEventListener('change', () => { state.flip = $('flip').checked; placeSection(); });
  $('hide').addEventListener('click', () => { state.selected.hidden = true; select(null); });
  $('showAll').addEventListener('click', () => { for (const p of parts) p.hidden = false; layTray(); });
  $('fit').addEventListener('click', () => fit(!!state.layout));
  $('menu').addEventListener('click', () => {
    const closed = $('panel').classList.toggle('closed');
    $('menu').setAttribute('aria-expanded', String(!closed));
  });
  if (innerWidth <= 700) $('menu').click();
}

function resize() {
  renderer.setSize(innerWidth, innerHeight, false);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
}
addEventListener('resize', resize);

const moved = new THREE.Matrix4(), shift = new THREE.Matrix4();

function frame(now, seconds) {
  if (state.playing) state.angle += SPIN * seconds;
  state.trayMix = state.layout ? Math.min(state.trayMix + seconds * 2, 1) : 0;
  // The ways out were only checked at 0 degrees, so the crank is held there while parts are off.
  const angle = state.explode ? 0 : state.angle;
  for (const p of parts) {
    p.mesh.visible = shown(p);
    if (!p.mesh.visible) continue;
    if (state.layout) {
      // Parts in a tray lie still, in the position they were drawn in.
      pa.copy(p.slot).multiplyScalar(state.trayMix);
      p.mesh.matrix.makeTranslation(pa.x, pa.y, pa.z).multiply(p.home);
    } else {
      movement(p.body.motion, angle, moved);
      p.mesh.matrix.makeTranslation(p.offset.x, p.offset.y, p.offset.z).multiply(moved).multiply(p.home);
    }
    p.mesh.matrixWorldNeedsUpdate = true;
  }
  if (state.selected) {
    const since = (now - state.flashFrom) / 1000;
    const glow = since < 1.2 ? 0.25 + 0.55 * Math.abs(Math.sin(since * Math.PI * 2.5)) : 0.3;
    state.selected.mesh.material.emissive.setRGB(glow, glow * 0.6, 0);
  }
  const turn = ((angle % 720) + 720) % 720;
  $('angle').textContent = `${Math.round(turn) % 720}°`;
  $('hand').setAttribute('transform', `rotate(${turn % 360} 50 50)`);
  dial.setAttribute('aria-valuenow', Math.round(turn));
  renderer.render(scene, camera);
  for (const { el, at } of trayLabels) {
    pa.copy(at).project(camera);
    el.style.display = pa.z < 1 ? '' : 'none';
    el.style.left = `${(pa.x + 1) / 2 * innerWidth}px`;
    el.style.top = `${(1 - pa.y) / 2 * innerHeight}px`;
  }
}

try {
  data = await load();
  build();
  wire();
  resize();
  explodeOffsets();
  fit(false);
  $('status').textContent = '';
  let last = performance.now();
  renderer.setAnimationLoop((now) => {
    frame(now, Math.min((now - last) / 1000, 0.1));
    last = now;
  });
  // For the browser check in tools/viewer/check_page.mjs.
  window.viewer = { state, data: () => data, parts: () => parts, frame, renderer };
} catch (error) {
  console.error(error);
  $('status').textContent = `The model could not be loaded: ${error.message}`;
}
