// grabs clean 3D frames (no captions/overlays) for the thumbnails
import path from 'node:path'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const dir = path.dirname(fileURLToPath(import.meta.url));
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto('file://' + path.join(dir, 'index.html') + '?render'); await p.waitForFunction(() => window.READY);
for (const t of [2.6, 10.8, 16.4]) {
  await p.evaluate(t => seek(t), t);
  await p.addStyleTag({ content: '#cap,.o,.tag,.chip{display:none!important}' });
  await p.evaluate(t => seek(t), t);
  await p.screenshot({ path: path.join(dir, 'thumbs', `bg-${t}.png`) });
}
await b.close();
