#!/usr/bin/env python3
"""Perkirakan detik mulai tiap frasa di VO dari jeda (silencedetect) + panjang teks.

Pakai: python3 waktu.py vo.mp3 naskah.txt "frasa1" "frasa2" ...
Cetak JSON {frasa: detik}. Tiap frasa ditempel ke awal potongan bicara terdekat (<=0.7 dtk).
"""
import json, re, subprocess, sys

vo, naskah, frasa = sys.argv[1], open(sys.argv[2]).read().strip(), sys.argv[3:]
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vo]))
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", vo, "-af", "silencedetect=noise=-32dB:d=0.25", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
seg, cur = [], 0.0
for a, b in zip(st, en):
    if a > cur:
        seg.append((cur, a))
    cur = b
if cur < dur:
    seg.append((cur, dur))
seg = [s for s in seg if s[1] - s[0] > 0.12]
tot = sum(b - a for a, b in seg)


def waktu_char(i):
    target = tot * i / len(naskah)
    acc = 0.0
    for a, b in seg:
        if acc + (b - a) >= target:
            return a + (target - acc)
        acc += b - a
    return seg[-1][1]


out = {}
low = naskah.lower()
pos = 0
for f in frasa:
    i = low.find(f.lower(), pos)
    if i < 0:
        i = low.find(f.lower())
    pos = max(pos, i)
    t = waktu_char(i)
    starts = [a for a, b in seg]
    near = min(starts, key=lambda s: abs(s - t))
    out[f] = round(near if abs(near - t) <= 0.7 else t, 2)
print(json.dumps(out, ensure_ascii=False, indent=1))
