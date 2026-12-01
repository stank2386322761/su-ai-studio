#!/usr/bin/env python3
"""自检：给每一镜截一张「快结束时」的画面，拼成几张总览图，方便一眼检查。

用法:
  python3 check.py out/video.html out/check [--gsap path/to/gsap.min.js]

--gsap: 机器上不能联网加载 cdnjs 时，指定本地 gsap.min.js（npm i gsap@3.12.5）。
输出: out/check/shot_XX.png（每镜一张）和 sheet_N.png（每张 12 镜）。
"""
import argparse, asyncio, os
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw


async def run(a):
    os.makedirs(a.outdir, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': a.chrome} if a.chrome else {}))
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        if a.gsap:
            body = open(a.gsap).read()
            await pg.route('**/gsap.min.js', lambda r: r.fulfill(body=body, content_type='application/javascript'))
        await pg.goto('file://' + os.path.abspath(a.html) + '?render=1')
        await pg.wait_for_function('window.__SHOTS!==undefined', timeout=20000)
        await pg.evaluate('document.fonts.ready')
        shots = await pg.evaluate('window.__SHOTS')
        paths = []
        for s in shots:
            t = s['vis'] + (s['end'] - s['vis']) * 0.85
            await pg.evaluate(f'window.__seek({t})')
            await pg.wait_for_timeout(40)
            path = os.path.join(a.outdir, f"shot_{s['i']:02d}.png")
            await pg.screenshot(path=path)
            paths.append(path)
        await b.close()
    per = 12
    for n in range(0, len(paths), per):
        ims = [Image.open(x) for x in paths[n:n + per]]
        W, H = 426, 240
        sheet = Image.new('RGB', (W * 3, H * ((len(ims) + 2) // 3)), 'white')
        for j, im in enumerate(ims):
            t = im.resize((W, H))
            ImageDraw.Draw(t).rectangle([0, 0, 34, 18], fill='black')
            ImageDraw.Draw(t).text((4, 3), f'{n + j + 1:02d}', fill='white')
            sheet.paste(t, ((j % 3) * W, (j // 3) * H))
        sheet.save(os.path.join(a.outdir, f'sheet_{n // per + 1}.png'))
    print(f'已截 {len(paths)} 镜 → {a.outdir}')
    short = [f"{s['i']:02d}（{s['end'] - s['vis']:.1f} 秒）" for s in shots if s['end'] - s['vis'] < 2.5]
    if short:
        print('提醒：这些镜不到 2.5 秒，考虑和前后合并：' + '、'.join(short))
    if errs:
        print('页面报错：', *errs, sep='\n  ')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('html')
    ap.add_argument('outdir')
    ap.add_argument('--gsap')
    ap.add_argument('--chrome', help='可选：指定 Chrome 可执行文件路径')
    asyncio.run(run(ap.parse_args()))
