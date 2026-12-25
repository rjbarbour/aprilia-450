// Open the built page in a headless browser, work its controls and save pictures.
//   node tools/viewer/check_page.mjs SITE_DIR PICTURE_DIR
// Needs puppeteer and three@0.170.0 (served in place of the CDN copy).
import http from 'node:http';
import { readFile, mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';

const require = createRequire(path.join(process.cwd(), 'x.js'));
const puppeteer = require('puppeteer');
const three = path.dirname(path.dirname(require.resolve('three')));
const [site, pictures] = process.argv.slice(2);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' };

const server = http.createServer(async (req, res) => {
  if (req.url === '/favicon.ico') { res.writeHead(204); return res.end(); }
  const name = req.url === '/' ? 'index.html' : path.basename(req.url);
  // Read first: once the 200 header has gone, a missing file cannot be reported.
  let body;
  try { body = await readFile(path.join(site, name)); } catch { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(name)] });
  res.end(body);
});
await new Promise((r) => server.listen(0, r));
await mkdir(pictures, { recursive: true });

const browser = await puppeteer.launch({ headless: 'shell', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage();
await page.setViewport({ width: 1280, height: 800 });
const errors = [];
page.on('pageerror', (e) => errors.push(e.message));
page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(m.text()); });
await page.setRequestInterception(true);
page.on('request', async (req) => {
  const found = req.url().match(/cdn\.jsdelivr\.net\/npm\/three@[\d.]+\/(.*)$/);
  if (!found) return req.continue();
  req.respond({ contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' }, body: await readFile(path.join(three, found[1])) });
});
await page.goto(`http://localhost:${server.address().port}/`);
await page.waitForFunction('window.viewer', { timeout: 120000 });
// Stop the draw loop; draw only the frames that get a picture.
await page.evaluate(() => { window.viewer.renderer.setAnimationLoop(null); window.viewer.state.playing = false; });

const shot = async (name) => {
  await page.evaluate(() => window.viewer.frame(performance.now() + 2000, 1));
  await page.screenshot({ path: path.join(pictures, `${name}.jpg`), type: 'jpeg', quality: 80 });
};
const set = (id, value, event = 'change') => page.evaluate((i, v, e) => {
  const el = document.getElementById(i);
  el.value = v;
  el.dispatchEvent(new Event(e));
}, id, value, event);
const must = (ok, what) => { if (!ok) errors.push(`failed: ${what}`); };

await shot('1-assembled');
await page.mouse.click(620, 380);
const first = await page.evaluate(() => window.viewer.state.selected?.body.name);
await page.mouse.click(620, 380);
const second = await page.evaluate(() => window.viewer.state.selected?.body.name);
must(first && second && first !== second, `clicking again goes further in (${first}, ${second})`);
await shot('2-selected');
await page.mouse.click(5, 790);

const names = await page.evaluate(() => window.viewer.data().sections.map((s) => s.name));
await set('section', String(names.indexOf('Front bore centre plane')));
await shot('3-front-bore');
await set('section', String(names.indexOf('Crank centre plane')));
await shot('4-crank-centre');
await set('section', '');

for (const [group, name] of [['all', '5-apart'], ['front', '6-front-apart'], ['gearbox', '7-gearbox-apart']]) {
  await set('group', group);
  await set('explode', '1000', 'input');
  await set('explode', '1000', 'change');
  await shot(name);
}
await set('group', 'all');
await set('layout', 'source');
await shot('8-tray-source');
await set('layout', 'order');
await shot('9-tray-order');
await set('layout', '');

// The crank turns, and 720 degrees brings every part back.
const places = (angle) => page.evaluate((a) => {
  window.viewer.state.angle = a;
  window.viewer.frame(performance.now(), 0);
  return window.viewer.parts().map((p) => [p.body.name, p.mesh.matrix.elements.slice(), !!p.body.motion?.samples]);
}, angle);
const [at0, at90, at720] = [await places(0), await places(90), await places(720)];
const apart = (a, b) => Math.max(...a.map((v, i) => Math.abs(v - b[i])));
must(at0.filter((p, i) => apart(p[1], at90[i][1]) > 0.1).length > 30, 'the parts move with the crank');
must(at0.every((p, i) => !p[2] || apart(p[1], at720[i][1]) < 0.02), '720 degrees returns the reciprocating parts');
await set('explode', '500', 'input');
const [held0, held90] = [await places(0), await places(90)];
must(held0.every((p, i) => apart(p[1], held90[i][1]) === 0), 'the crank is held while parts are off');
await set('explode', '0', 'input');
await set('section', String(names.indexOf('Front inlet valve plane')));
await places(200);
await shot('10-valve-plane-200');
await set('section', '');

await page.setViewport({ width: 390, height: 800 });
await page.evaluate(() => { dispatchEvent(new Event('resize')); document.getElementById('fit').click(); });
await page.evaluate(() => document.getElementById('menu').click());
await shot('11-phone');

await browser.close();
server.close();
if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
console.log('page check passed');
