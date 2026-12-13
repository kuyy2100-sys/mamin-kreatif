#!/usr/bin/env python3
"""Musik latar sederhana tanpa sampel (bebas lisensi), gaya beda per seed.

Pakai: python3 musik.py out.wav durasi_detik seed
"""
import sys, wave
import numpy as np

SR = 44100
out, dur, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(seed)
gaya = seed % 3  # 0 marimba, 1 piano-pluck, 2 synth lembut
bpm = [104, 92, 112][gaya]
beat = 60 / bpm
n = int(SR * dur)
mix = np.zeros(n)

kunci = rng.choice([0, 2, 5, 7])
progresi = [[0, 4, 7], [9, 12, 16], [5, 9, 12], [7, 11, 14]]  # I vi IV V


def nada(semi, panjang, amp):
    f = 261.63 * 2 ** ((semi + kunci) / 12)
    t = np.arange(int(SR * panjang)) / SR
    if gaya == 0:
        s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)
        env = np.exp(-t * 7)
    elif gaya == 1:
        s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2 * t) + 0.2 * np.sin(2 * np.pi * f * 3 * t)
        env = np.exp(-t * 4)
    else:
        s = np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t)
        env = np.minimum(t * 40, 1) * np.exp(-t * 3)
    return s * env * amp


def taruh(sig, start):
    i = int(start * SR)
    if i >= n:
        return
    j = min(n, i + len(sig))
    mix[i:j] += sig[: j - i]


t = 0.0
step = beat / 2
k = 0
while t < dur:
    bar = int(t / (beat * 4)) % 4
    ch = progresi[bar]
    pola = [0, 1, 2, 1, 0, 2, 1, 2]
    taruh(nada(ch[pola[k % 8]] + 12, 0.6, 0.18), t)
    if k % 8 == 0:
        taruh(nada(ch[0] - 12, beat * 3.5, 0.22), t)
    if k % 2 == 0:  # kick lembut
        kt = np.arange(int(SR * 0.18)) / SR
        taruh(np.sin(2 * np.pi * (90 * np.exp(-kt * 25) + 45) * kt) * np.exp(-kt * 18) * 0.35, t)
    if k % 2 == 1:  # hihat
        ht = np.arange(int(SR * 0.04)) / SR
        taruh(rng.standard_normal(len(ht)) * np.exp(-ht * 90) * 0.05, t)
    t += step
    k += 1

fade = int(SR * 1.2)
mix[-fade:] *= np.linspace(1, 0, fade)
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.8
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
