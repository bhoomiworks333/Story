# Render reel 04: frames with headless Chromium, then sound, then the MP4.
#   python3 render.py FRAMEDIR [workers]   -> ../../output/nestiq_reel04_offcut.mp4
import sys, os, asyncio, json, subprocess, time
from playwright.async_api import async_playwright
FPS = 30
OUT = sys.argv[1]; WORKERS = int(sys.argv[2]) if len(sys.argv) > 2 else 4
CHROME = '/opt/pw-browsers/chromium'
os.makedirs(OUT, exist_ok=True)
async def page(p):
    b = await p.chromium.launch(executable_path=CHROME)
    pg = await b.new_page(viewport={'width': 1080, 'height': 1920})
    await pg.goto('file://' + os.path.abspath('index.html')); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
    return b, pg
async def worker(p, frames, wid):
    b, pg = await page(p); t0 = time.time()
    for i, f in enumerate(frames):
        if i and i % 200 == 0: await b.close(); b, pg = await page(p)
        await pg.evaluate(f'renderAt({f / FPS})')
        await pg.screenshot(path=f'{OUT}/f{f:05d}.png')
        if i % 100 == 0: print(wid, f, f'{(time.time() - t0) / (i + 1):.3f}s/frame', flush=True)
    await b.close()
async def main():
    async with async_playwright() as p:
        b, pg = await page(p)
        json.dump({'dur': await pg.evaluate('DUR'), 'sfx': await pg.evaluate('SFX')}, open('sfx.json', 'w'), indent=1)
        await b.close()
        n = int(json.load(open('sfx.json'))['dur'] * FPS)
        todo = [f for f in range(n) if not os.path.exists(f'{OUT}/f{f:05d}.png')]
        await asyncio.gather(*[worker(p, todo[i::WORKERS], i) for i in range(WORKERS)])
asyncio.run(main())
subprocess.run(['python3', 'audio.py'], check=True)
os.makedirs('../../output', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{OUT}/f%05d.png', '-i', 'mix.wav',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'slow', '-color_range', 'tv',
    '-af', 'loudnorm=I=-14:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.708:level=false', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', os.environ.get('OUT_MP4', '../../output/nestiq_reel04_offcut.mp4')], check=True)
print('done')
