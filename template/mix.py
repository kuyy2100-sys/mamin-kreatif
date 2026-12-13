#!/usr/bin/env python3
"""Gabung visual + VO + efek suara (TANPA musik). VO tidak pernah terpotong.
Pakai: python3 mix.py visual.mp4 vo.mp3 out.mp4
Baca visual_timeline.json (dari render.mjs) untuk waktu efek suara."""
import json, sys, subprocess, numpy as np, os
vis, vo, out = sys.argv[1:4]
tl = json.load(open(vis[:-4] + '_timeline.json'))
SR = 44100
total = tl['total']; D = tl['delay']
n = int(SR * total)
# 1) VO: gain statis (loudnorm dua tahap, mode linear) -> tidak ada potongan/pemendekan
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', vo, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
js = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
af = (f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
      f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample={SR}")
raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', vo, '-af', af, '-ac', '1', '-f', 'f32le', '-'])
v = np.frombuffer(raw, np.float32).astype(np.float64)
mix = np.zeros(n)
i0 = int(D * SR); j = min(n, i0 + len(v))
assert i0 + len(v) <= n, f'VO ({len(v)/SR:.2f}s) lebih panjang dari video ({total:.2f}s)'
mix[i0:j] += v[:j - i0]
# 2) efek suara sintetis
rng = np.random.default_rng(7)
def whoosh(d=.32):
    t = np.arange(int(SR * d)) / SR; x = rng.standard_normal(len(t))
    y = np.zeros_like(x); a = 0.0
    for k in range(len(x)):
        a += (0.03 + 0.3 * k / len(x)) * (x[k] - a); y[k] = a
    y = y - np.convolve(y, np.ones(25) / 25, 'same')
    return y * np.sin(np.pi * t / d) ** 2 * 2.0
def pop(f=880, d=.09):
    t = np.arange(int(SR * d)) / SR; fr = f * (1 + .6 * np.exp(-t * 60))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 45) * .5
def tap(): return pop(1500, .05) * .8
def stamp():
    t = np.arange(int(SR * .18)) / SR
    return (np.sin(2 * np.pi * 120 * t) * .8 + rng.standard_normal(len(t)) * .25) * np.exp(-t * 28) * .7
def ding():
    t = np.arange(int(SR * .9)) / SR
    return (np.sin(2*np.pi*1318*t) + .5*np.sin(2*np.pi*1976*t) + .25*np.sin(2*np.pi*2637*t)) * np.exp(-t * 5) * .3
FX = {'whoosh': whoosh, 'pop': pop, 'tap': tap, 'stamp': stamp, 'ding': ding}
fx = np.zeros(n); cache = {}
for t, k in tl['events']:
    if k not in FX: continue
    s = cache.setdefault(k, FX[k]()) if k != 'whoosh' else FX[k]()
    i = int(t * SR)
    if 0 <= i < n:
        e = min(n, i + len(s)); fx[i:e] += s[:e - i]
mix += fx * 0.22          # SFX jauh lebih pelan dari VO
pk = np.max(np.abs(mix))
if pk > 0.89: mix *= 0.89 / pk
wav = out + '.wav'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', wav], input=mix.tobytes(), check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', vis, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), out + '.tmp.mp4'], check=True)
os.replace(out + '.tmp.mp4', out); os.remove(wav)
print('ok', out, f'{total:.2f}s, VO selesai di {(i0+len(v))/SR:.2f}s')
