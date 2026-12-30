// node render.mjs --stills 1,3,5   |   node render.mjs   (frames -> video.mp4 with mix.wav)
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const dir = path.dirname(fileURLToPath(import.meta.url)); const args = process.argv.slice(2);
const range = args.includes('--range') ? args[args.indexOf('--range') + 1].split(',').map(Number) : null;
const stills = args.includes('--stills') ? args[args.indexOf('--stills') + 1] : null;
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files', '--force-color-profile=srgb'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
const errors = []; page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
await page.goto('file://' + path.join(dir, 'index.html') + '?render', { waitUntil: 'load' });
await page.waitForFunction(() => window.READY, null, { timeout: 60000 }); await page.evaluate(() => document.fonts.ready);
const dur = await page.evaluate(() => DURATION), fps = 30;
if (stills) {
  fs.mkdirSync(path.join(dir, 'stills'), { recursive: true });
  for (const t of stills.split(',').map(Number)) { await page.evaluate(t => seek(t), t); await page.screenshot({ path: path.join(dir, 'stills', `s-${t}.jpg`), type: 'jpeg', quality: 85 }); }
} else {
  const out = path.join(dir, 'frames'); fs.mkdirSync(out, { recursive: true });
  const total = Math.round(dur * fps);
  for (let i = range ? range[0] : 0; i < (range ? range[1] : total); i++) { await page.evaluate(t => seek(t), i / fps); await page.screenshot({ path: path.join(out, String(i).padStart(6, '0') + '.jpg'), type: 'jpeg', quality: 95 }); if (i % 60 === 0) process.stdout.write(`\r${i}/${total}`); }
}
await browser.close();
if (errors.length) { console.error([...new Set(errors)].join('\n')); }
if (!stills) execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(fps), '-i', path.join(dir, 'frames', '%06d.jpg'), '-i', path.join(dir, 'mix.wav'),
  '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-crf', '18', '-pix_fmt', 'yuv420p',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
  '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', path.join(dir, 'video.mp4')], { stdio: 'inherit' });
console.log('\ndone');
