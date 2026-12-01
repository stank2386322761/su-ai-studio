#!/usr/bin/env python3
"""把分镜项目（project.json）注入视频引擎，生成可预览、可渲染的 video.html。

用法:
  python3 build.py project.json out/video.html [--audio-dir out/audio]

--audio-dir: 每句配音一个文件，按镜号命名：01.wav、02.mp3 …（两位数，从 01 开始）。
             有配音时，每镜时长按真实音频长度来，字幕和动画会自动对齐。
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, '..', 'assets', 'engine.html')
AUDIO_EXT = ('.wav', '.mp3', '.m4a', '.aac', '.flac', '.ogg')


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                          '-of', 'default=nw=1:nk=1', path], capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        sys.exit(f'读不出音频时长：{path}')


def js_literal(obj):
    # 防止数据里的 "</script>" 提前结束脚本
    return json.dumps(obj, ensure_ascii=False).replace('</', '<\\/')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('out')
    ap.add_argument('--audio-dir')
    a = ap.parse_args()

    proj = json.load(open(a.project, encoding='utf-8'))
    cfg, shots = proj['config'], proj['shots']
    for need in ('title', 'chapters'):
        if need not in cfg:
            sys.exit(f'config 缺少 {need}')
    for i, s in enumerate(shots, 1):
        for need in ('ch', 'type', 'text'):
            if need not in s:
                sys.exit(f'镜 {i:02d} 缺少字段 {need}')
        if not 0 <= s['ch'] < len(cfg['chapters']):
            sys.exit(f'镜 {i:02d} 的 ch 超出章节范围')

    out_dir = os.path.dirname(os.path.abspath(a.out))
    os.makedirs(out_dir, exist_ok=True)
    if a.audio_dir:
        files = {os.path.splitext(f)[0]: f for f in os.listdir(a.audio_dir) if f.lower().endswith(AUDIO_EXT)}
        missing = []
        for i, s in enumerate(shots, 1):
            key = f'{i:02d}'
            if key not in files:
                missing.append(key)
                continue
            p = os.path.join(a.audio_dir, files[key])
            s['dur'] = round(probe(p), 3)
            s['audio'] = os.path.relpath(os.path.abspath(p), out_dir)
        if missing:
            print('提醒：这些镜没有配音文件，时长按估算：' + '、'.join(missing))

    extra = ''
    if proj.get('extra_js'):
        p = os.path.join(os.path.dirname(os.path.abspath(a.project)), proj['extra_js'])
        extra = open(p, encoding='utf-8').read()

    html = open(ENGINE, encoding='utf-8').read()
    html = (html.replace('/*TITLE*/', cfg['title'])
                .replace('/*CONFIG*/', js_literal(cfg))
                .replace('/*SHOTS*/', js_literal(shots))
                .replace('/*EXTRA_JS*/', extra))
    open(a.out, 'w', encoding='utf-8').write(html)
    print(f'已生成 {a.out}（{len(shots)} 镜）')


if __name__ == '__main__':
    main()
