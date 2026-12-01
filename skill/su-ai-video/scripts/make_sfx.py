#!/usr/bin/env python3
"""生成一套占位音效（whoosh、impact、hit、ding、riser、pop、boing、alert），让流程先跑通。
正式发布前建议换成 wyzowl/sfx-kit 或 Kenney 的 CC0 音效，文件名保持一致即可。

用法: python3 make_sfx.py assets/sfx
"""
import os, sys, wave
import numpy as np

SR = 44100


def env(n, att, dec):
    a = int(att * SR); d = n - a
    e = np.ones(n)
    if a > 0:
        e[:a] = np.linspace(0, 1, a)
    e[a:] = np.exp(-np.linspace(0, dec, d))
    return e


def sweep(f0, f1, dur, kind='sine'):
    t = np.linspace(0, dur, int(SR * dur), False)
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sign(np.sin(ph)) if kind == 'square' else np.sin(ph)


def noise(dur, lo, hi):
    n = int(SR * dur)
    x = np.random.randn(n)
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)


def write(path, x):
    x = np.clip(x / (np.abs(x).max() + 1e-9) * 0.9, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def main(out):
    os.makedirs(out, exist_ok=True)
    s = {}
    n = noise(0.45, 300, 3000); s['whoosh'] = n * np.sin(np.linspace(0, np.pi, len(n)))
    b = sweep(140, 38, 0.8) * env(int(SR * 0.8), 0.005, 5); c = noise(0.8, 30, 900) * env(int(SR * 0.8), 0.002, 25)
    s['impact'] = b + 0.4 * c
    s['hit'] = np.concatenate([s['whoosh'][:int(SR * 0.2)], s['impact']])
    d = int(SR * 1.0); s['ding'] = (sweep(1318, 1310, 1.0) + 0.4 * sweep(1975, 1970, 1.0)) * env(d, 0.003, 6)
    r = int(SR * 1.4); s['riser'] = (noise(1.4, 400, 6000) * np.linspace(0, 1, r) ** 2 + 0.3 * sweep(220, 880, 1.4) * np.linspace(0, 1, r))
    s['pop'] = sweep(900, 250, 0.12) * env(int(SR * 0.12), 0.002, 8)
    t = np.linspace(0, 0.5, int(SR * 0.5), False); f = 200 * (420 / 200) ** (t / 0.5) + 60 * np.sin(2 * np.pi * 16 * t)
    s['boing'] = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.01, 5)
    beep = sweep(880, 880, 0.1, 'square') * 0.5; s['alert'] = np.concatenate([beep, np.zeros(int(SR * 0.06)), beep])
    for k, v in s.items():
        write(os.path.join(out, k + '.wav'), v)
    print('已生成：' + '、'.join(s))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'sfx')
