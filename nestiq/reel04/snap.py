# Screenshot single moments: python3 snap.py OUTDIR t1 t2 ...  (also writes a contact sheet)
import sys, os, asyncio
from playwright.async_api import async_playwright
from PIL import Image
out = sys.argv[1]; ts = [float(x) for x in sys.argv[2:]]; os.makedirs(out, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + os.path.abspath('index.html')); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
        for t in ts:
            await pg.evaluate(f'renderAt({t})'); await pg.wait_for_timeout(30); await pg.screenshot(path=f'{out}/s_{t:06.2f}.png')
        await b.close(); print('errors:', errs)
asyncio.run(main())
ims = [Image.open(f'{out}/s_{t:06.2f}.png').resize((360, 640)) for t in ts]
cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
W = Image.new('RGB', (360 * cols, 640 * rows), 'black')
for i, im in enumerate(ims): W.paste(im, (360 * (i % cols), 640 * (i // cols)))
W.save(f'{out}/sheet.png')
