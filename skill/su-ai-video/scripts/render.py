#!/usr/bin/env python3
"""把 video.html 逐帧渲染成 MP4，并混入配音、音效和背景音乐。

用法:
  python3 render.py out/video.html out/final.mp4 [--sfx-dir assets/sfx] [--music bgm.mp3]
                    [--fps 30] [--size 1920x1080] [--start 0] [--duration 0] [--gsap gsap.min.js]

- 配音：build.py 用 --audio-dir 生成 video.html 时已记下每镜的配音文件，这里自动放到对应时间。
- 音效：页面里每个音效点（whoosh、impact、ding、riser、pop、boing、hit、alert）
        会去 --sfx-dir 里找同名文件（whoosh.wav / whoosh.mp3 …）。没有就跳过。
- 背景音乐：--music，自动循环、压低音量；有配音时会再自动避让人声。
- 试渲染：--start 和 --duration 只渲染一段（秒），先看效果再出全片。
"""
import argparse, asyncio, json, os, shutil, subprocess, sys, tempfile
from playwright.async_api import async_playwright

SFX_EXT = ('.wav', '.mp3', '.ogg', '.m4a', '.flac')


async def frames(a, tmp):
    w, h = map(int, a.size.lower().split('x'))
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': a.chrome} if a.chrome else {}))
        pg = await b.new_page(viewport={'width': w, 'height': h})
        if a.gsap:
            body = open(a.gsap).read()
            await pg.route('**/gsap.min.js', lambda r: r.fulfill(body=body, content_type='application/javascript'))
        await pg.goto('file://' + os.path.abspath(a.html) + '?render=1')
        await pg.wait_for_function('window.__TOTAL!==undefined', timeout=20000)
        await pg.evaluate('document.fonts.ready')
        info = await pg.evaluate('({total:window.__TOTAL,cues:window.__CUES,shots:window.__SHOTS})')
        t0 = a.start
        t1 = info['total'] if a.duration <= 0 else min(info['total'], a.start + a.duration)
        n = int((t1 - t0) * a.fps)
        for i in range(n):
            await pg.evaluate(f'window.__seek({t0 + i / a.fps})')
            await pg.screenshot(path=os.path.join(tmp, f'{i:06d}.jpg'), type='jpeg', quality=92)
            if i % (a.fps * 10) == 0:
                print(f'  帧 {i}/{n}', flush=True)
        await b.close()
    return info, t0, t1


def find_sfx(d, name):
    if not d:
        return None
    for ext in SFX_EXT:
        p = os.path.join(d, name + ext)
        if os.path.exists(p):
            return p
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('html'); ap.add_argument('out')
    ap.add_argument('--sfx-dir'); ap.add_argument('--music')
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--size', default='1920x1080')
    ap.add_argument('--start', type=float, default=0)
    ap.add_argument('--duration', type=float, default=0)
    ap.add_argument('--gsap'); ap.add_argument('--chrome')
    ap.add_argument('--crf', type=int, default=20)
    a = ap.parse_args()
    if not shutil.which('ffmpeg'):
        sys.exit('需要先安装 ffmpeg')

    tmp = tempfile.mkdtemp(prefix='frames_')
    print('1/3 逐帧截图…')
    info, t0, t1 = asyncio.run(frames(a, tmp))
    length = t1 - t0
    html_dir = os.path.dirname(os.path.abspath(a.html))

    print('2/3 编码画面…')
    silent = os.path.join(tmp, 'video.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-i', os.path.join(tmp, '%06d.jpg'),
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(a.crf), '-pix_fmt', 'yuv420p', silent], check=True)

    print('3/3 混音…')
    inputs, chains, voice_labels, other_labels = [], [], [], []
    count = [0]
    def add(path, at, vol, kind):
        if at + 0.01 < t0 or at > t1:
            return False
        idx = count[0]; count[0] += 1
        inputs.extend(['-i', path])
        ms = max(0, int((at - t0) * 1000))
        lab = f'a{idx}'
        chains.append(f'[{idx + 1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[{lab}]')
        (voice_labels if kind == 'voice' else other_labels).append(lab)
        return True
    for s in info['shots']:
        if s.get('audio'):
            add(os.path.join(html_dir, s['audio']), s['voiceAt'], 1.0, 'voice')
    used, skipped = 0, set()
    for c in info['cues']:
        p = find_sfx(a.sfx_dir, c['name'])
        if p:
            used += add(p, c['t'], 0.55, 'sfx')
        else:
            skipped.add(c['name'])
    music_lab = None
    if a.music:
        idx = count[0]; count[0] += 1
        inputs.extend(['-stream_loop', '-1', '-i', a.music])
        chains.append(f'[{idx + 1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{length:.3f},volume=0.16[m0]')
        music_lab = 'm0'
    if not inputs:
        shutil.move(silent, a.out)
        print(f'完成（无声）：{a.out}')
        return
    parts = []
    if voice_labels:
        chains.append(''.join(f'[{l}]' for l in voice_labels) + f'amix=inputs={len(voice_labels)}:normalize=0[voice]')
        if music_lab:
            chains.append('[voice]asplit=2[voice][vkey]')
            chains.append(f'[{music_lab}][vkey]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[mduck]')
            parts.append('[mduck]')
        parts.append('[voice]')
    elif music_lab:
        parts.append(f'[{music_lab}]')
    parts += [f'[{l}]' for l in other_labels]
    chains.append(''.join(parts) + f'amix=inputs={len(parts)}:normalize=0,alimiter=limit=0.9,atrim=0:{length:.3f}[mix]')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', silent] + inputs + [
        '-filter_complex', ';'.join(chains), '-map', '0:v', '-map', '[mix]',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', a.out]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f'完成：{a.out}（{length:.1f} 秒，配音 {len(voice_labels)} 段，音效 {used} 个）')
    if skipped:
        print('这些音效没找到文件，已跳过：' + '、'.join(sorted(skipped)))


if __name__ == '__main__':
    main()
