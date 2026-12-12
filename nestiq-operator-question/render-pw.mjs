// Same as render.mjs, but driven by the pre-installed Playwright Chromium.
//   node render-pw.mjs --stills 1,5,11.4   |   node render-pw.mjs
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const dir = path.dirname(fileURLToPath(import.meta.url)); const args = process.argv.slice(2);
const stills = args.includes('--stills') ? args[args.indexOf('--stills') + 1] : null;
const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--force-color-profile=srgb'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
const errors = []; page.on('pageerror', e => errors.push(e.message));
await page.goto('file://' + path.join(dir, 'index.html') + '?render', { waitUntil: 'load' }); await page.waitForFunction(() => document.readyState === 'complete');
await page.evaluate(() => document.fonts.ready);
const { fps, duration } = await page.evaluate(() => ({ fps: VIDEO.fps, duration: VIDEO.duration }));
if (stills) {
  for (const t of stills.split(',').map(Number)) { await page.evaluate(t => seek(t), t); await page.screenshot({ path: path.join(dir, 'stills', `still-${t}.jpg`), type: 'jpeg', quality: 85 }); }
} else {
  const out = path.join(dir, 'frames'); fs.mkdirSync(out, { recursive: true });
  const total = Math.round(duration * fps);
  for (let i = 0; i < total; i++) { await page.evaluate(t => seek(t), i / fps); await page.screenshot({ path: path.join(out, String(i).padStart(6, '0') + '.png') }); if (i % 30 === 0) process.stdout.write(`\r${i}/${total}`); }
}
await browser.close();
if (errors.length) { console.error(errors.join('\n')); process.exit(2); }
if (!stills) execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(fps), '-i', path.join(dir, 'frames', '%06d.png'), '-i', path.join(dir, 'cut-audio.wav'),
  '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-profile:v', 'high', '-crf', '18', '-pix_fmt', 'yuv420p',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
  '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', path.join(dir, 'video.mp4')], { stdio: 'inherit' });
console.log('\ndone');
