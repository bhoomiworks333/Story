// Captures the nestiq.si "Row by row -> NestIQ nest" demo frame by frame under a controlled clock,
// with the part greys recoloured to coral (hole-nested parts stay green). Output: cap/00000.png ...
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'node:fs';
const SLOW = 2, FRAMES = 175;
const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 3 });
const p = await ctx.newPage();
await p.addInitScript(() => {
  const FILL = { '#edeae3': '#f2906f', '#e4e1d9': '#ec8261', '#e7e4dc': '#ef8866', '#efece6': '#f4977a', '#ebe8e1': '#f08c6b', '#e1ded6': '#ea7c5a' };
  const STROKE = { '#959086': '#b4482b', '#858075': '#a8412a', '#8b867c': '#ad4429', '#9a958b': '#b84c2e', '#8f8a80': '#b0462a', '#807b71': '#a33e27' };
  const P = CanvasRenderingContext2D.prototype;
  const f = Object.getOwnPropertyDescriptor(P, 'fillStyle'), s = Object.getOwnPropertyDescriptor(P, 'strokeStyle');
  Object.defineProperty(P, 'fillStyle', { get() { return f.get.call(this); }, set(v) { f.set.call(this, FILL[v] || v); } });
  Object.defineProperty(P, 'strokeStyle', { get() { return s.get.call(this); }, set(v) { s.set.call(this, STROKE[v] || v); } });
});
await p.goto('https://nestiq.si/', { waitUntil: 'load', timeout: 60000 }); await p.waitForTimeout(1500);
const stage = p.locator('.nc-stage').first(); await stage.scrollIntoViewIfNeeded(); await p.waitForTimeout(800);
await p.getByRole('button', { name: /Row by row/i }).first().click(); await p.waitForTimeout(2500);
await p.evaluate(() => {
  let vt = performance.now(); const q = []; const base = Date.now() - vt;
  performance.now = () => vt; Date.now = () => base + vt;
  window.requestAnimationFrame = cb => { q.push(cb); return q.length; };
  window.__step = ms => { vt += ms; q.splice(0).forEach(cb => { try { cb(vt); } catch (e) {} }); };
});
const box = stage.locator('xpath=ancestor::*[.//button[contains(., "Row by row")]][1]');
fs.rmSync('cap', { recursive: true, force: true }); fs.mkdirSync('cap');
await p.evaluate(() => [...document.querySelectorAll('button')].find(b => /NestIQ nest/i.test(b.textContent)).click());
for (let k = 0; k < FRAMES; k++) { await box.screenshot({ path: `cap/${String(k).padStart(5, '0')}.png` }); await p.evaluate(ms => window.__step(ms), 1000 / 30 / SLOW); }
for (let k = 0; k < 200; k++) await p.evaluate(ms => window.__step(ms), 50);
await box.screenshot({ path: 'cap/final.png' });
await b.close();
