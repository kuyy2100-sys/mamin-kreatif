#!/usr/bin/env python3
"""Efek suara (tanpa musik) dari waktu adegan di config.json.

Pakai: python3 sfx.py config.json out.wav
whoosh = pindah adegan, pop = elemen muncul, ding = hasil keluar, drop = bahan naik.
Semua dibuat sintetis (bebas lisensi).
"""
import json, sys, wave
import numpy as np

SR = 44100
cfg = json.load(open(sys.argv[1]))
n = int(SR * (cfg["durasi"] + 0.5))
mix = np.zeros(n)
rng = np.random.default_rng(7)
DELAY = 0.15  # sama dengan adelay VO di mix


def put(sig, t, gain=1.0):
    i = int((t + DELAY) * SR)
    if i >= n or i < 0:
        return
    j = min(n, i + len(sig))
    mix[i:j] += sig[: j - i] * gain


def whoosh(d=0.35):
    t = np.arange(int(SR * d)) / SR
    noise = rng.standard_normal(len(t))
    # band-pass sederhana yang naik: diferensiasi + smoothing bergerak
    out = np.zeros_like(noise)
    a = 0.0
    for k in range(len(noise)):
        c = 0.02 + 0.25 * (k / len(noise))
        a += c * (noise[k] - a)
        out[k] = a
    out = out - np.convolve(out, np.ones(30) / 30, mode="same")
    env = np.sin(np.pi * t / d) ** 2
    return out * env * 2.2


def pop(f=900):
    t = np.arange(int(SR * 0.09)) / SR
    fr = f * (1 + 0.6 * np.exp(-t * 60))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 45) * 0.55


def ding():
    t = np.arange(int(SR * 0.9)) / SR
    s = (np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 1976 * t) + 0.25 * np.sin(2 * np.pi * 2637 * t))
    return s * np.exp(-t * 5) * 0.32


def drop():
    t = np.arange(int(SR * 0.35)) / SR
    fr = 520 * np.exp(-t * 4)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6) * 0.45


for i, s in enumerate(cfg["adegan"]):
    j, a, tm = s["jenis"], s["mulai"], s.get("titik", [])
    if i > 0:
        put(whoosh(), a - 0.12, 0.6)
    if j == "hook":
        put(pop(700), a + 0.02); put(pop(820), a + 0.52); put(pop(1000), a + cfg["teks"].get("hook3_t", 1.6) + 0.02, 1.1)
    elif j == "problem":
        put(pop(760), a + 0.1)
        for k, x in enumerate(tm):
            put(pop([880, 600, 520][k % 3]), x, 0.9)
    elif j == "solusi":
        put(pop(800), a + 0.02); put(pop(950), a + 0.42)
        for x in tm:
            put(pop(1100), x)
    elif j == "langkah":
        s1, s2, s3 = tm
        for k in range(4):
            put(pop(900 + 60 * k), s1 + k * 0.65, 0.7)
        put(pop(1000), s2 + 0.3); put(pop(1000), s3 + 0.6)
        put(ding(), s3 + 1.5, 0.6)
    elif j == "hasil":
        put(ding(), tm[0] + 0.3)
        put(pop(1050), tm[1]); put(ding(), tm[1] + 0.35, 0.7)
        put(pop(900), tm[2])
        put(pop(1050), tm[3]); put(ding(), tm[3] + 0.35, 0.7)
    elif j == "update":
        put(drop(), tm[0]); put(pop(900), tm[0] + 0.5)
        put(ding(), tm[1] + 0.8, 0.7)
    elif j == "ak_absen":
        put(pop(950), tm[0]); put(pop(700), tm[0] + 0.3); put(ding(), tm[1], 0.7); put(pop(1050), tm[2])
    elif j == "ak_rekap":
        for k in range(5):
            put(pop(900 + 40 * k), tm[0] + k * 0.35, 0.6)
        put(drop(), tm[1], 0.8)
    elif j == "ak_pdf":
        put(pop(950), tm[0]); put(whoosh(), tm[1] - 0.1, 0.5); put(ding(), tm[1] + 0.5, 0.7)
    elif j == "bs_catat":
        put(pop(900), tm[0]); put(pop(1000), tm[1] + 0.3); put(pop(950), tm[2]); put(ding(), tm[2] + 0.3, 0.7)
    elif j == "bs_stok":
        put(pop(1000), tm[0]); put(ding(), tm[1] + 0.8, 0.8)
    elif j == "bs_alert":
        put(pop(800), tm[0]); put(drop(), tm[1], 0.8)
    elif j == "cta":
        put(pop(800), a + 0.02)
        put(ding(), tm[0] + 0.1)

mix /= max(1e-9, np.max(np.abs(mix)))
mix *= 0.85
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
