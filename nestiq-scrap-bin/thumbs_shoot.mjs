import path from 'node:path'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const dir = path.dirname(fileURLToPath(import.meta.url));
const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
const p = await b.newPage({ viewport: { width: 1300, height: 2700 }, deviceScaleFactor: 1 });
await p.goto('file://' + path.join(dir, 'thumbs', 'thumbs.html')); await p.evaluate(() => document.fonts.ready);
await (await p.$('#ig')).screenshot({ path: path.join(dir, '..', 'output', 'nestiq_scrap_bin_ig_cover.jpg'), type: 'jpeg', quality: 92 });
await (await p.$('#yt')).screenshot({ path: path.join(dir, '..', 'output', 'nestiq_scrap_bin_yt_thumb.jpg'), type: 'jpeg', quality: 92 });
await b.close();
