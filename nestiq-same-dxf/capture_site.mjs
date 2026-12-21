import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'node:fs';
const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
const p = await ctx.newPage();
await p.goto('https://nestiq.si/', { waitUntil: 'load', timeout: 60000 }); await p.waitForTimeout(1500);
const stage = p.locator('.nc-stage').first(); await stage.scrollIntoViewIfNeeded(); await p.waitForTimeout(800);
await p.getByRole('button', { name: /Row by row/i }).first().click(); await p.waitForTimeout(2500);
// take over time for the page: virtual clock + manual rAF
await p.evaluate(() => {
  let vt = performance.now(); const q = []; const realNow = performance.now.bind(performance), base = Date.now() - vt;
  performance.now = () => vt; Date.now = () => base + vt;
  window.requestAnimationFrame = cb => { q.push(cb); return q.length; };
  window.__step = ms => { vt += ms; const run = q.splice(0); run.forEach(cb => { try { cb(vt); } catch (e) {} }); return run.length; };
});
const box = stage.locator('xpath=ancestor::*[.//button[contains(., "Row by row")]][1]');
fs.rmSync('f_insp5', { recursive: true, force: true }); fs.mkdirSync('f_insp5', { recursive: true });
await p.evaluate(() => [...document.querySelectorAll('button')].find(b => /NestIQ nest/i.test(b.textContent)).click());
const SLOW = 3; let runs = [];
for (let k = 0; k < 700; k++) {
  await box.screenshot({ path: `f_insp5/${String(k).padStart(5, '0')}.png` });
  runs.push(await p.evaluate(ms => window.__step(ms), 1000 / 30 / SLOW));
  if (k % 50 === 0) process.stdout.write(k + ' ');
}
console.log(runs.join(','));
await b.close();
