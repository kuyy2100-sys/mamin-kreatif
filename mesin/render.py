#!/usr/bin/env python3
"""Mesin video grafis HPPtomatis (v1).

Pakai: python3 render.py config.json out_video_tanpa_suara.mp4
Config berisi teks, angka, dan waktu tiap adegan (detik, ikut jeda VO).
Frame digambar dengan cairo dan langsung dikirim ke ffmpeg (tanpa PNG).
"""
import json, math, subprocess, sys
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
NAVY = (0.06, 0.16, 0.29)
ORANGE = (1.0, 0.48, 0.10)
CREAM = (1.0, 0.965, 0.925)
WHITE = (1, 1, 1)
GREEN = (0.12, 0.67, 0.35)
RED = (0.90, 0.28, 0.30)
GREY = (0.45, 0.50, 0.58)
FONT = "Poppins"
BRAND = "HPPtomatis"
BRAND_COL = (0.06, 0.16, 0.29)
THEMES = {"HPPTOMATIS": ("HPPtomatis", (0.06, 0.16, 0.29)), "ABSENKLIK": ("AbsenKlik", (0.26, 0.58, 0.42)), "BERES STOCK": ("BeresStock", (0.05, 0.09, 0.15))}


def sscale(ctx, sx, sy):
    ctx.scale(sx if abs(sx) > 1e-4 else 1e-4, sy if abs(sy) > 1e-4 else 1e-4)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def back(x):
    x = clamp(x)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def prog(t, start, dur=0.35):
    return clamp((t - start) / dur)


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def text(ctx, s, x, y, size, color=NAVY, bold=True, align="center", alpha=1.0):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    xb, _, ew, _, _, _ = ctx.text_extents(s)
    if align == "center":
        tx = x - ew / 2 - xb
    elif align == "right":
        tx = x - ew - xb
    else:
        tx = x
    ctx.set_source_rgba(*color, alpha)
    ctx.move_to(tx, y)
    ctx.show_text(s)
    return ew


def fit(ctx, s, size, maxw=960, bold=True):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    w = ctx.text_extents(s)[2]
    return size if w <= maxw else size * maxw / w


def pop_text(ctx, s, x, y, size, t, start, color=NAVY, bold=True):
    size = fit(ctx, s, size, 960, bold)
    p = prog(t, start, 0.4)
    if p <= 0:
        return
    sc = back(p)
    ctx.save()
    ctx.translate(x, y)
    sscale(ctx, sc, sc)
    text(ctx, s, 0, 0, size, color, bold, alpha=clamp(p * 2))
    ctx.restore()


def card(ctx, x, y, w, h, fill=WHITE, r=36, shadow=True):
    if shadow:
        rrect(ctx, x + 6, y + 14, w, h, r)
        ctx.set_source_rgba(0.06, 0.16, 0.29, 0.10)
        ctx.fill()
    rrect(ctx, x, y, w, h, r)
    ctx.set_source_rgb(*fill)
    ctx.fill()


def bg(ctx, t):
    ctx.set_source_rgb(*CREAM)
    ctx.paint()
    # lingkaran dekor pelan bergerak
    for i, (cx, cy, rad, col) in enumerate([(160, 260, 220, ORANGE), (950, 1650, 280, NAVY), (980, 380, 120, GREEN)]):
        dy = math.sin(t * 0.6 + i) * 18
        ctx.new_path(); ctx.arc(cx, cy + dy, rad, 0, 2 * math.pi)
        ctx.set_source_rgba(*col, 0.07)
        ctx.fill()


def rupiah(n):
    return "Rp" + f"{int(round(n)):,}".replace(",", ".")


def badge_brand(ctx, a=1.0):
    rrect(ctx, 340, 90, 400, 84, 42)
    ctx.set_source_rgba(*BRAND_COL, a)
    ctx.fill()
    text(ctx, BRAND, 540, 147, 44, WHITE, alpha=a)


# ---------------- adegan ----------------

def s_hook(ctx, t, c, t0, t1):
    lt = t - t0
    pop_text(ctx, c["hook1"], 540, 760, 74, lt, 0.0)
    pop_text(ctx, c["hook2"], 540, 860, 74, lt, 0.5)
    # coretan ruwet
    p = prog(lt, 1.0, 1.2)
    if p > 0:
        ctx.set_line_width(10)
        ctx.set_source_rgba(*RED, 0.85)
        n = int(40 * p)
        ctx.move_to(220, 1120)
        for i in range(n):
            ctx.line_to(220 + (i * 16) % 640, 1080 + 90 * math.sin(i * 1.7))
        ctx.stroke()
    p2 = prog(lt, c.get("hook3_t", 1.6), 0.5)
    if p2 > 0:
        sc = back(p2)
        ctx.save(); ctx.translate(540, 1330); sscale(ctx, sc, sc)
        fs = fit(ctx, c["hook3"], 86, 900)
        ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(fs)
        hw = ctx.text_extents(c["hook3"])[2] / 2 + 50
        rrect(ctx, -hw, -95, 2 * hw, 150, 40); ctx.set_source_rgb(*ORANGE); ctx.fill()
        text(ctx, c["hook3"], 0, 8, fs, WHITE)
        ctx.restore()


def s_problem(ctx, t, c, t0, t1, tm):
    lt = t - t0
    # mangkuk produk sederhana (gambar generik)
    p = back(prog(lt, 0, 0.5))
    if c.get("ikon") == "jam":
        q = max(p, 1e-4)
        ctx.save(); ctx.translate(540, 600); sscale(ctx, q, q)
        rrect(ctx, -250, -40, 230, 290, 18); ctx.set_source_rgb(0.98, 0.92, 0.80); ctx.fill_preserve()
        ctx.set_source_rgb(*NAVY); ctx.set_line_width(8); ctx.stroke()
        for k in range(6):
            ctx.rectangle(-220, 10 + k * 40, 170, 8); ctx.set_source_rgba(*NAVY, 0.35); ctx.fill()
        ctx.new_path(); ctx.arc(110, -40, 190, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
        ctx.set_source_rgb(*NAVY); ctx.set_line_width(14); ctx.stroke()
        ang = t * 2.2
        ctx.set_line_width(14); ctx.set_source_rgb(*RED)
        ctx.move_to(110, -40); ctx.line_to(110 + 120 * math.sin(ang), -40 - 120 * math.cos(ang)); ctx.stroke()
        ctx.set_source_rgb(*NAVY); ctx.move_to(110, -40); ctx.line_to(110 + 80 * math.sin(0.4), -40 - 80 * math.cos(0.4)); ctx.stroke()
        ctx.restore()
        p = -1
    elif c.get("ikon") == "kardus":
        q = max(p, 1e-4)
        ctx.save(); ctx.translate(540, 640); sscale(ctx, q, q)
        for (bx, by, bw, bh) in [(-260, 0, 240, 200), (20, 0, 240, 200), (-120, -200, 240, 200)]:
            rrect(ctx, bx, by, bw, bh, 12); ctx.set_source_rgb(0.85, 0.65, 0.42); ctx.fill_preserve()
            ctx.set_source_rgb(*NAVY); ctx.set_line_width(7); ctx.stroke()
            ctx.rectangle(bx + bw / 2 - 25, by, 50, bh * 0.45); ctx.set_source_rgb(0.95, 0.88, 0.70); ctx.fill()
        ctx.restore()
        p = -1
    elif c.get("ikon") == "gelas":
        ctx.save(); ctx.translate(540, 600); sscale(ctx, max(p, 1e-4), max(p, 1e-4))
        ctx.new_path(); ctx.move_to(-130, -230); ctx.line_to(130, -230); ctx.line_to(100, 230); ctx.line_to(-100, 230); ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill_preserve(); ctx.set_source_rgb(*NAVY); ctx.set_line_width(10); ctx.stroke()
        ctx.new_path(); ctx.move_to(-118, -120); ctx.line_to(118, -120); ctx.line_to(100, 222); ctx.line_to(-100, 222); ctx.close_path()
        ctx.set_source_rgb(0.72, 0.50, 0.32); ctx.fill()
        ctx.new_path(); ctx.move_to(-112, -60); ctx.line_to(112, -60); ctx.line_to(104, 60); ctx.line_to(-106, 60); ctx.close_path()
        ctx.set_source_rgb(0.90, 0.80, 0.66); ctx.fill()
        rrect(ctx, -150, -270, 300, 50, 20); ctx.set_source_rgb(*NAVY); ctx.fill()
        ctx.set_line_width(14); ctx.set_source_rgb(*ORANGE); ctx.move_to(40, -270); ctx.line_to(90, -380); ctx.stroke()
        ctx.restore()
        p = -1
    ctx.save(); ctx.translate(540, 600); sscale(ctx, max(p, 1e-4), max(p, 1e-4))
    ctx.new_path(); ctx.arc(0, 0, 230, 0, math.pi); ctx.close_path(); ctx.set_source_rgb(*NAVY); ctx.fill()
    ctx.new_path(); ctx.save(); sscale(ctx, 1, 0.35); ctx.arc(0, 0, 230, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgb(0.98, 0.78, 0.45); ctx.fill()
    for dx, dy, r in [(-80, -30, 70), (40, -45, 80), (120, -10, 50)]:
        ctx.new_path(); ctx.arc(dx, dy, r, 0, 2 * math.pi); ctx.set_source_rgb(0.85, 0.52, 0.18); ctx.fill()
    for dx in (-140, -40, 70, 150):
        ctx.new_path(); ctx.arc(dx, -20, 14, 0, 2 * math.pi); ctx.set_source_rgb(*RED); ctx.fill()
    ctx.restore()
    pop_text(ctx, c["prob1"], 540, 960, 72, lt, 0.1)
    if t >= tm[0]:
        pop_text(ctx, c["prob2"], 540, 1080, 62, t, tm[0], RED)
        for i, (qx, qy) in enumerate([(200, 500), (880, 560), (820, 360)]):
            q = prog(t, tm[0] + 0.15 * i, 0.4)
            if q > 0:
                text(ctx, "?", qx, qy + math.sin(t * 4 + i) * 12, 130, ORANGE, alpha=q)
    if t >= tm[1]:
        p3 = ease(prog(t, tm[1], 0.4))
        card(ctx, 140, 1220, 800, 360)
        text(ctx, c["prob3"], 540, 1310, 50, GREY, False, alpha=p3)
        if t >= tm[2]:
            p4 = back(prog(t, tm[2], 0.4))
            ctx.save(); ctx.translate(540, 1470); sscale(ctx, p4, p4)
            text(ctx, c["prob4"], 0, 0, fit(ctx, c["prob4"], 84, 700), RED)
            ctx.restore()


def s_solusi(ctx, t, c, t0, t1, tm):
    lt = t - t0
    pop_text(ctx, c["sol1"], 540, 700, 70, lt, 0.0)
    pop_text(ctx, c["sol2"], 540, 810, 96, lt, 0.4, GREEN)
    if t >= tm[0]:
        p = back(prog(t, tm[0], 0.5))
        ctx.save(); ctx.translate(540, 1080); sscale(ctx, p, p)
        rrect(ctx, -320, -90, 640, 170, 50); ctx.set_source_rgb(*BRAND_COL); ctx.fill()
        text(ctx, BRAND, 0, 22, 88, WHITE)
        ctx.restore()
    if t >= tm[1]:
        p = back(prog(t, tm[1], 0.5))
        ctx.save(); ctx.translate(540, 1340); sscale(ctx, p, p)
        rrect(ctx, -320, -75, 640, 140, 70); ctx.set_source_rgb(*ORANGE); ctx.fill()
        text(ctx, c["sol3"], 0, 20, fit(ctx, c["sol3"], 62, 580), WHITE)
        ctx.restore()



# ---------- tampilan aplikasi HPPtomatis (mengikuti rekaman layar asli) ----------
APP_BG = (0.965, 0.969, 0.976)
APP_OR1 = (0.97, 0.66, 0.16)
APP_OR2 = (0.94, 0.50, 0.12)
APP_NAVY = (0.08, 0.16, 0.30)
LINE = (0.90, 0.91, 0.93)
TXT2 = (0.42, 0.46, 0.53)
PX, PW, PY = 40, 1000, 300


def pill(ctx, x, y, w, h, fill, label, size, color, bold=True):
    rrect(ctx, x, y, w, h, h / 2); ctx.set_source_rgb(*fill); ctx.fill()
    text(ctx, label, x + w / 2, y + h / 2 + size * 0.36, size, color, bold)


def app_shell(ctx, tab):
    card(ctx, PX, PY, PW, 1560, APP_BG, 40)
    g = cairo.LinearGradient(PX, 0, PX + PW, 0)
    g.add_color_stop_rgb(0, *APP_OR2); g.add_color_stop_rgb(1, *APP_OR1)
    rrect(ctx, PX + 20, PY + 20, PW - 40, 130, 34); ctx.set_source(g); ctx.fill()
    rrect(ctx, PX + 45, PY + 42, 86, 86, 22); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    ctx.new_path(); ctx.arc(PX + 88, PY + 85, 26, 0, 2 * math.pi); ctx.set_source_rgb(*APP_OR2); ctx.set_line_width(7); ctx.stroke()
    text(ctx, "HPPtomatis", PX + 150, PY + 88, 40, WHITE, True, "left")
    text(ctx, "Kalkulator HPP & Monitoring Margin Presisi Kuliner", PX + 151, PY + 122, 16, WHITE, False, "left")
    rrect(ctx, PX + 600, PY + 64, 360, 46, 23); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    ctx.new_path(); ctx.arc(PX + 624, PY + 87, 7, 0, 2 * math.pi); ctx.set_source_rgb(*GREEN); ctx.fill()
    text(ctx, "Data Tersimpan Otomatis (Aman)", PX + 790, PY + 93, 18, NAVY, True)
    rrect(ctx, PX + 20, PY + 170, PW - 40, 76, 24); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    tabs = [("Daftar Menu", 190), ("Hitung HPP Baru", 250), ("Bahan Baku", 210), ("SOP Dapur", 190)]
    x = PX + 40
    for nm, w in tabs:
        if nm == tab:
            pill(ctx, x, PY + 184, w, 48, APP_OR2, nm, 23, WHITE)
        else:
            text(ctx, nm, x + w / 2, PY + 216, 23, TXT2, False)
        x += w + 18


def body_clip(ctx):
    ctx.save()
    ctx.rectangle(PX, PY + 262, PW, 1290); ctx.clip()


def field(ctx, x, y, w, label, val, focus=False):
    text(ctx, label, x, y, 22, NAVY, True, "left")
    rrect(ctx, x, y + 14, w, 64, 14)
    ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
    ctx.set_source_rgb(*(APP_OR2 if focus else LINE)); ctx.set_line_width(4 if focus else 2); ctx.stroke()
    text(ctx, val, x + 18, y + 57, 26, NAVY if val else TXT2, False, "left")


def caption(ctx, s, t, start):
    p = back(prog(t, start, 0.4))
    if p <= 0:
        return
    ctx.save(); ctx.translate(540, 200); sscale(ctx, p, p)
    rrect(ctx, -440, -70, 880, 120, 60); ctx.set_source_rgb(*NAVY); ctx.fill()
    text(ctx, s, 0, 14, 50, WHITE)
    ctx.restore()


def s_langkah(ctx, t, c, t0, t1, tm):
    s1, s2, s3 = tm
    app_shell(ctx, "Hitung HPP Baru")
    sc = 520 * ease(prog(t, s3, 0.7))
    body_clip(ctx); ctx.translate(0, -sc)
    y = PY + 290
    card(ctx, PX + 20, y, PW - 40, 1500, WHITE, 28, False)
    text(ctx, "Kalkulator HPP & Perakitan Resep", PX + 50, y + 60, 32, NAVY, True, "left")
    text(ctx, "1. Nama Menu & Tipe Jualan", PX + 50, y + 125, 26, NAVY, True, "left")
    rrect(ctx, PX + 50, y + 145, 520, 56, 28); ctx.set_source_rgb(0.95, 0.96, 0.97); ctx.fill()
    text(ctx, "Per Porsi / Satuan", PX + 180, y + 182, 22, TXT2, False)
    pill(ctx, PX + 310, y + 149, 256, 48, APP_NAVY, "Sistem Masal / Batch", 21, WHITE)
    field(ctx, PX + 50, y + 255, 430, "Nama Resep / Menu *", c["menu"])
    field(ctx, PX + 510, y + 255, 420, "Hasil Porsi per Batch *", str(c["porsi"]) if t >= s2 + 0.3 else "", t >= s2)
    text(ctx, "2. Bahan Baku yang Dipakai", PX + 50, y + 405, 26, NAVY, True, "left")
    pill(ctx, PX + 50, y + 425, 230, 52, APP_OR2, "+ Tambah Bahan", 22, WHITE)
    hy = y + 520
    rrect(ctx, PX + 50, hy, PW - 100, 52, 10); ctx.set_source_rgb(0.95, 0.96, 0.97); ctx.fill()
    for lbl, xx, al in [("BAHAN BAKU", PX + 70, "left"), ("TAKARAN", PX + 600, "right"), ("SUBTOTAL", PX + 930, "right")]:
        text(ctx, lbl, xx, hy + 35, 19, TXT2, True, al)
    tot = 0
    for i, (nm, tk, hg) in enumerate(c["bahan_app"]):
        p = ease(prog(t, s1 + i * 0.65, 0.35))
        if p <= 0:
            continue
        tot += hg
        ry = hy + 62 + i * 78
        ctx.save(); ctx.translate((1 - p) * 80, 0)
        text(ctx, nm, PX + 70, ry + 46, 24, NAVY, False, "left", p)
        text(ctx, tk, PX + 600, ry + 46, 24, NAVY, False, "right", p)
        text(ctx, rupiah(hg), PX + 930, ry + 46, 24, NAVY, True, "right", p)
        ctx.restore()
        ctx.rectangle(PX + 50, ry + 72, PW - 100, 2); ctx.set_source_rgb(*LINE); ctx.fill()
    sy = hy + 62 + 4 * 78 + 20
    text(ctx, "Subtotal Biaya Bahan Baku:", PX + 930, sy + 20, 20, TXT2, False, "right")
    text(ctx, rupiah(tot), PX + 930, sy + 64, 34, NAVY, True, "right")
    # bagian 4: margin
    my = sy + 140
    text(ctx, "4. Cek Harga Jual & Untung Bersih", PX + 50, my, 26, NAVY, True, "left")
    pill(ctx, PX + 50, my + 22, 240, 52, APP_OR2, "Target Margin (%)", 21, WHITE)
    pm = ease(prog(t, s3 + 0.6, 0.9))
    m = int(round(c["margin"] * 100 * pm))
    field(ctx, PX + 50, my + 130, 400, "Target Margin Keuntungan (%)", str(m) if pm > 0 else "", t >= s3)
    if pm >= 1:
        pill(ctx, PX + 500, my + 150, 300, 56, (0.88, 0.97, 0.91), f"Untung Safe ({m}%)", 24, GREEN)
    ctx.restore()
    for k, (lbl, st) in enumerate([("1. Masukin bahan", s1 - 0.8), ("2. Isi jumlah porsi", s2), ("3. Pilih margin", s3)]):
        nxt = [s2, s3, 99][k]
        if st <= t < nxt:
            caption(ctx, lbl, t, st)


def chan_card(ctx, x, y, w, title, badge, val, foot, p, hl=False):
    if p <= 0:
        return
    sc = back(p)
    ctx.save(); ctx.translate(x + w / 2, y + 130); sscale(ctx, sc, sc); ctx.translate(-(x + w / 2), -(y + 130))
    rrect(ctx, x, y, w, 260, 24); ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve()
    ctx.set_source_rgb(*(APP_OR2 if hl else LINE)); ctx.set_line_width(4 if hl else 2); ctx.stroke()
    text(ctx, title, x + 30, y + 60, 26, NAVY, True, "left")
    bw = 22 * len(badge) * 0.62 + 30
    rrect(ctx, x + w - bw - 24, y + 32, bw, 40, 20); ctx.set_source_rgb(1.0, 0.94, 0.86); ctx.fill()
    text(ctx, badge, x + w - 24 - bw / 2, y + 59, 18, APP_OR2, True)
    text(ctx, val, x + 30, y + 160, 62, NAVY, True, "left")
    text(ctx, foot, x + 30, y + 220, 20, TXT2, False, "left")
    ctx.restore()


def s_hasil(ctx, t, c, t0, t1, tm):
    app_shell(ctx, "Hitung HPP Baru")
    body_clip(ctx)
    y = PY + 290
    p = ease(prog(t, tm[0], 0.5))
    rrect(ctx, PX + 20, y, PW - 40, 330, 30); ctx.set_source_rgb(*APP_NAVY); ctx.fill()
    text(ctx, "TOTAL MODAL PRODUKSI (HPP)", PX + 60, y + 70, 24, (1.0, 0.72, 0.35), True, "left")
    text(ctx, rupiah(c["hpp"] * p), PX + 60, y + 175, 96, WHITE, True, "left")
    text(ctx, "Modal produksi bersih per porsi", PX + 60, y + 225, 24, (0.80, 0.85, 0.92), False, "left")
    rrect(ctx, PX + 60, y + 255, PW - 120, 20, 10); ctx.set_source_rgb(0.25, 0.33, 0.47); ctx.fill()
    rrect(ctx, PX + 60, y + 255, (PW - 120) * p + 1, 20, 10); ctx.set_source_rgb(*APP_OR1); ctx.fill()
    jual = c["hpp"] / (1 - c["margin"])
    cy = y + 380
    chan_card(ctx, PX + 20, cy, PW - 40, "Offline / Dine-in", "0% KOMISI", rupiah(jual),
              f"Margin: {int(c['margin']*100)}%  ·  Untung {rupiah(jual - c['hpp'])}/porsi", prog(t, tm[1], 0.45), tm[1] <= t < tm[3])
    chan_card(ctx, PX + 20, cy + 300, PW - 40, "Online Food (Ojol)", f"KOMISI {int(c['ojol']*100)}%", rupiah(jual / (1 - c['ojol'])),
              "Penerimaan bersih: sama dengan offline", prog(t, tm[3], 0.45), t >= tm[3])
    ctx.restore()
    if t < tm[2]:
        caption(ctx, c["hasil0"], t, t0)
    else:
        caption(ctx, c["hasil3"], t, tm[2])


def s_update(ctx, t, c, t0, t1, tm):
    app_shell(ctx, "Bahan Baku")
    body_clip(ctx)
    y = PY + 290
    card(ctx, PX + 20, y, PW - 40, 700, WHITE, 28, False)
    text(ctx, "Database Master Bahan Baku", PX + 50, y + 60, 32, NAVY, True, "left")
    pill(ctx, PX + 700, y + 25, 250, 50, APP_OR2, "+ Tambah Bahan Baru", 20, WHITE)
    hy = y + 110
    rrect(ctx, PX + 50, hy, PW - 100, 52, 10); ctx.set_source_rgb(0.95, 0.96, 0.97); ctx.fill()
    for lbl, xx, al in [("NAMA BAHAN", PX + 70, "left"), ("HARGA BELI", PX + 690, "right"), ("STATUS", PX + 930, "right")]:
        text(ctx, lbl, xx, hy + 35, 19, TXT2, True, al)
    p = ease(prog(t, tm[0], 0.6))
    for i, row in enumerate(c["db"]):
        nm, hg, naik = row[:3]
        unit = row[3] if len(row) > 3 else "kg"
        ry = hy + 62 + i * 100
        hl = naik > 0 and t >= tm[0]
        if hl:
            rrect(ctx, PX + 50, ry + 6, PW - 100, 88, 12); ctx.set_source_rgb(1.0, 0.95, 0.95); ctx.fill()
        text(ctx, nm, PX + 70, ry + 60, 25, NAVY, False, "left")
        text(ctx, rupiah(hg + naik * p) + " /" + unit, PX + 690, ry + 60, 25, RED if hl else NAVY, True, "right")
        if hl:
            pill(ctx, PX + 780, ry + 28, 150, 46, (1.0, 0.89, 0.89), "    NAIK", 21, RED)
            ctx.new_path(); ctx.move_to(PX + 798, ry + 60); ctx.line_to(PX + 810, ry + 40); ctx.line_to(PX + 822, ry + 60); ctx.close_path()
            ctx.set_source_rgb(*RED); ctx.fill()
        else:
            pill(ctx, PX + 780, ry + 28, 150, 46, (0.95, 0.96, 0.97), "TETAP", 20, TXT2)
    # kartu menu ikut update
    q = ease(prog(t, tm[1], 0.8))
    hpp0 = c["hpp"]; hpp1 = (c["total"] + c["naik"]) / c["porsi"]
    hpp = hpp0 + (hpp1 - hpp0) * q
    my = y + 520
    if t >= tm[0] + 0.5:
        a = prog(t, tm[0] + 0.5, 0.4)
        rrect(ctx, PX + 20, my + 200, PW - 40, 330, 28); ctx.set_source_rgba(1, 1, 1, a); ctx.fill()
        text(ctx, c["menu"], PX + 60, my + 265, 32, NAVY, True, "left", a)
        text(ctx, "Modal Bersih (HPP):", PX + 60, my + 335, 26, TXT2, False, "left", a)
        text(ctx, rupiah(hpp), PX + 940, my + 335, 30, RED if q > 0 else NAVY, True, "right", a)
        text(ctx, "Harga Offline:", PX + 60, my + 395, 26, TXT2, False, "left", a)
        text(ctx, rupiah(hpp / (1 - c["margin"])), PX + 940, my + 395, 30, NAVY, True, "right", a)
        text(ctx, "Harga di GoFood/GrabFood:", PX + 60, my + 455, 26, APP_OR2, False, "left", a)
        text(ctx, rupiah(hpp / (1 - c["margin"]) / (1 - c["ojol"])), PX + 940, my + 455, 30, APP_OR2, True, "right", a)
        if q > 0:
            pill(ctx, PX + 60, my + 480, 520, 44, (0.88, 0.97, 0.91), "Semua harga ikut update otomatis", 21, GREEN)
    ctx.restore()
    caption(ctx, c["upd1"] if t < tm[0] + 1.0 else c["upd2"], t, t0 if t < tm[0] + 1.0 else tm[0] + 1.0)


def s_cta(ctx, t, c, t0, t1, tm):
    lt = t - t0
    pop_text(ctx, c["cta1"], 540, 640, 74, lt, 0.0, NAVY)
    pop_text(ctx, c["cta2"], 540, 750, 54, lt, 0.4, GREY)
    if t >= tm[0]:
        p = back(prog(t, tm[0], 0.5))
        pulse = 1 + 0.04 * math.sin((t - tm[0]) * 7)
        ctx.save(); ctx.translate(540, 1020); sscale(ctx, p * pulse, p * pulse)
        rrect(ctx, -330, -90, 660, 170, 85); ctx.set_source_rgb(*ORANGE); ctx.fill()
        text(ctx, "Lihat Detail  ›", 0, 22, 74, WHITE)
        ctx.restore()
    if t >= tm[0] + 0.6:
        p = prog(t, tm[0] + 0.6, 0.4)
        card(ctx, 90, 1240, 900, 150, NAVY)
        text(ctx, c["cta3"], 540, 1333, fit(ctx, c["cta3"], 42, 840), WHITE, alpha=p)



# ---------- ABSENKLIK (mengikuti tampilan aplikasi asli: header hijau, menu bawah) ----------
AK_G = (0.26, 0.58, 0.42)
AK_GL = (0.90, 0.96, 0.92)
AKX, AKW, AKY, AKH = 150, 780, 300, 1520


def ak_shell(ctx, nama, tab):
    card(ctx, AKX, AKY, AKW, AKH, (0.97, 0.975, 0.98), 60)
    rrect(ctx, AKX + 18, AKY + 18, AKW - 36, 150, 42); ctx.set_source_rgb(*AK_G); ctx.fill()
    ctx.new_path(); ctx.arc(AKX + 90, AKY + 93, 36, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill()
    ctx.new_path(); ctx.arc(AKX + 90, AKY + 85, 12, 0, 2 * math.pi); ctx.set_source_rgb(*AK_G); ctx.fill()
    ctx.new_path(); ctx.arc(AKX + 90, AKY + 112, 20, math.pi, 2 * math.pi); ctx.fill()
    text(ctx, "Selamat datang kembali,", AKX + 145, AKY + 80, 24, (0.86, 0.95, 0.89), False, "left")
    text(ctx, nama, AKX + 145, AKY + 122, 38, WHITE, True, "left")
    ny = AKY + AKH - 120
    ctx.rectangle(AKX + 2, ny, AKW - 4, 2); ctx.set_source_rgb(*LINE); ctx.fill()
    for k, nm in enumerate(["Home", "Cuti", "Lembur", "Slip", "Admin"]):
        cx = AKX + 80 + k * (AKW - 160) / 4
        on = nm == tab
        if on:
            rrect(ctx, cx - 48, ny + 12, 96, 96, 14); ctx.set_source_rgb(0.2, 0.36, 0.62); ctx.set_line_width(4); ctx.stroke()
        ctx.new_path(); ctx.arc(cx, ny + 45, 16, 0, 2 * math.pi); ctx.set_source_rgb(*(AK_G if on else TXT2)); ctx.set_line_width(4); ctx.stroke()
        text(ctx, nm, cx, ny + 92, 20, AK_G if on else TXT2, on)


def ak_badge(ctx, x, y, label, good):
    w = 22 * len(label) * 0.66 + 30
    rrect(ctx, x - w, y, w, 42, 12); ctx.set_source_rgb(*((0.88, 0.97, 0.91) if good else (1.0, 0.91, 0.91))); ctx.fill()
    text(ctx, label, x - w / 2, y + 29, 19, GREEN if good else RED, True)


def s_ak_absen(ctx, t, c, t0, t1, tm):
    ak_shell(ctx, c.get("nama_karyawan", "Rina"), "Home")
    y = AKY + 200
    for k, (lbl, val) in enumerate([("Waktu Saat Ini", c.get("jam_absen", "07.58")), ("Jadwal Shift", c.get("jam_shift", "08.00"))]):
        x = AKX + 40 + k * 360
        card(ctx, x, y, 340, 170, WHITE, 26, False)
        text(ctx, lbl, x + 170, y + 70, 22, TXT2, False)
        text(ctx, val, x + 170, y + 130, 46, NAVY, True)
    y2 = y + 210
    card(ctx, AKX + 40, y2, AKW - 80, 330, WHITE, 26, False)
    text(ctx, "Absen & Selfie", AKX + 80, y2 + 62, 30, NAVY, True, "left")
    pr = prog(t, tm[0], 0.25)
    sq = 1 - 0.08 * math.sin(math.pi * pr)
    for k, (lbl, col) in enumerate([("Clock In", AK_G), ("Clock Out", RED)]):
        x = AKX + 70 + k * 330
        ctx.save(); ctx.translate(x + 150, y2 + 190)
        if k == 0:
            sscale(ctx, sq, sq)
        rrect(ctx, -150, -80, 300, 160, 20); ctx.set_source_rgb(*col); ctx.fill()
        text(ctx, lbl, 0, 40, 30, WHITE, True)
        ctx.new_path(); rrect(ctx, -22, -45, 44, 34, 8); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(4); ctx.stroke()
        ctx.restore()
    text(ctx, "*Sistem mewajibkan foto kamera langsung dan deteksi GPS aktif", AKX + AKW / 2, y2 + 305, 17, TXT2, False)
    # overlay selfie + GPS (tanpa wajah asli: ikon siluet)
    if tm[0] + 0.3 <= t < tm[2]:
        a = ease(prog(t, tm[0] + 0.3, 0.3))
        ctx.save(); ctx.translate(540, y2 + 120); sscale(ctx, a, a)
        rrect(ctx, -300, -260, 600, 560, 36); ctx.set_source_rgb(0.12, 0.14, 0.18); ctx.fill()
        ctx.new_path(); ctx.arc(0, -40, 150, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(8); ctx.stroke()
        ctx.new_path(); ctx.arc(0, -80, 50, 0, 2 * math.pi); ctx.set_source_rgb(0.55, 0.6, 0.68); ctx.fill()
        ctx.new_path(); ctx.arc(0, 30, 90, math.pi, 2 * math.pi); ctx.fill()
        if t >= tm[1]:
            pill(ctx, -250, 170, 500, 70, AK_G, c.get("gps_label", "Lokasi sesuai: Kantor"), 26, WHITE)
        else:
            text(ctx, "Mendeteksi lokasi...", 0, 215, 26, (0.8, 0.84, 0.9), False)
        ctx.restore()
    y3 = y2 + 370
    card(ctx, AKX + 40, y3, AKW - 80, 420, WHITE, 26, False)
    text(ctx, "Riwayat Absen", AKX + 80, y3 + 62, 30, NAVY, True, "left")
    text(ctx, "Bulan Ini", AKX + AKW - 80, y3 + 62, 22, AK_G, True, "right")
    rows = [("Clock In", c.get("jam_absen", "07.58"), True)] if t >= tm[2] else []
    rows += [("Clock Out", "17.03", True), ("Clock In", "07.55", True)]
    for k, (lbl, jam, ok) in enumerate(rows[:3]):
        ry = y3 + 100 + k * 100
        isnew = (k == 0 and t >= tm[2])
        a = ease(prog(t, tm[2], 0.35)) if isnew else 1
        rrect(ctx, AKX + 70, ry, AKW - 140, 86, 16)
        ctx.set_source_rgba(*(AK_GL if isnew else (0.97, 0.975, 0.98)), a); ctx.fill()
        text(ctx, lbl, AKX + 100, ry + 54, 26, NAVY, True, "left", a)
        text(ctx, jam, AKX + AKW - 100, ry + 54, 28, NAVY, True, "right", a)
    caption(ctx, c["ak_cap1"] if t < tm[1] else c["ak_cap2"], t, t0 if t < tm[1] else tm[1])


def s_ak_rekap(ctx, t, c, t0, t1, tm):
    ak_shell(ctx, "Administrator", "Admin")
    y = AKY + 200
    tabs = ["Lokasi", "Karyawan", "Shift", "Rekap Absen"]
    x = AKX + 40
    for nm in tabs:
        w = 30 + 15 * len(nm)
        rrect(ctx, x, y, w, 52, 14)
        if nm == "Rekap Absen":
            ctx.set_source_rgb(0.2, 0.36, 0.62); ctx.set_line_width(4); ctx.stroke()
        else:
            ctx.set_source_rgb(*LINE); ctx.set_line_width(2); ctx.stroke()
        text(ctx, nm, x + w / 2, y + 35, 21, NAVY, nm == "Rekap Absen")
        x += w + 14
    y2 = y + 90
    card(ctx, AKX + 40, y2, AKW - 80, 980, WHITE, 26, False)
    text(ctx, "Rekap Absen · " + c.get("tanggal_rekap", "Senin, 07.15"), AKX + 80, y2 + 62, 28, NAVY, True, "left")
    hy = y2 + 100
    rrect(ctx, AKX + 70, hy, AKW - 140, 50, 10); ctx.set_source_rgb(0.95, 0.96, 0.97); ctx.fill()
    for lbl, xx, al in [("NAMA", AKX + 90, "left"), ("MASUK", AKX + 470, "right"), ("STATUS", AKX + AKW - 90, "right")]:
        text(ctx, lbl, xx, hy + 34, 19, TXT2, True, al)
    for k, (nm, jam, ok) in enumerate(c["karyawan"]):
        p = ease(prog(t, tm[0] + k * 0.35, 0.3))
        if p <= 0:
            continue
        ry = hy + 64 + k * 96
        hl = (not ok) and t >= tm[1]
        if hl:
            rrect(ctx, AKX + 70, ry, AKW - 140, 84, 14); ctx.set_source_rgb(1.0, 0.95, 0.95); ctx.fill()
        ctx.save(); ctx.translate((1 - p) * 60, 0)
        text(ctx, nm, AKX + 90, ry + 54, 26, NAVY, False, "left", p)
        text(ctx, jam, AKX + 470, ry + 54, 26, RED if not ok else NAVY, True, "right", p)
        ak_badge(ctx, AKX + AKW - 90, ry + 22, "TEPAT" if ok else "TELAT", ok)
        ctx.restore()
    caption(ctx, c["ak_cap3"] if t < tm[1] else c["ak_cap4"], t, t0 if t < tm[1] else tm[1])


def s_ak_pdf(ctx, t, c, t0, t1, tm):
    ak_shell(ctx, "Administrator", "Admin")
    y = AKY + 200
    card(ctx, AKX + 40, y, AKW - 80, 330, WHITE, 26, False)
    text(ctx, "Rekap Absen", AKX + 80, y + 62, 30, NAVY, True, "left")
    field(ctx, AKX + 80, y + 110, 290, "Dari Tanggal", c.get("dari", "01/12/2026"))
    field(ctx, AKX + 410, y + 110, 290, "Sampai Tanggal", c.get("sampai", "31/12/2026"))
    pr = prog(t, tm[0], 0.25)
    sq = 1 - 0.06 * math.sin(math.pi * pr)
    ctx.save(); ctx.translate(540, y + 268); sscale(ctx, sq, sq)
    rrect(ctx, -310, -36, 620, 72, 16); ctx.set_source_rgb(0.08, 0.10, 0.14); ctx.fill()
    text(ctx, "Cetak PDF Rekap", 0, 12, 28, WHITE, True)
    ctx.restore()
    if t >= tm[1]:
        a = ease(prog(t, tm[1], 0.5))
        dy = y + 380 + (1 - a) * 300
        card(ctx, AKX + 70, dy, AKW - 140, 760, WHITE, 18)
        text(ctx, "REKAP ABSENSI KARYAWAN", 540, dy + 70, 30, NAVY, True)
        text(ctx, c.get("periode", "Desember 2026"), 540, dy + 112, 22, TXT2, False)
        for k in range(8):
            ry = dy + 160 + k * 66
            ctx.rectangle(AKX + 110, ry, AKW - 220, 2); ctx.set_source_rgb(*LINE); ctx.fill()
            ctx.rectangle(AKX + 110, ry + 22, 200, 14); ctx.set_source_rgba(*NAVY, 0.25); ctx.fill()
            ctx.rectangle(AKX + 420, ry + 22, 90, 14); ctx.set_source_rgba(*NAVY, 0.25); ctx.fill()
            ctx.rectangle(AKX + 560, ry + 22, 90, 14); ctx.set_source_rgba(*(GREEN if k % 4 else RED), 0.6); ctx.fill()
        pill(ctx, 540 - 220, dy + 690, 440, 52, AK_GL, "PDF siap dicetak / dikirim", 22, GREEN)
    caption(ctx, c["ak_cap5"], t, t0)


# ---------- BERES STOCK (header navy gelap, label huruf besar) ----------
BS_N = (0.05, 0.09, 0.15)
BS_I = (0.31, 0.27, 0.90)
BS_L = (0.53, 0.58, 0.67)


def bs_shell(ctx):
    card(ctx, PX, PY, PW, 1560, (0.965, 0.969, 0.98), 40)
    rrect(ctx, PX, PY, PW, 130, 40); ctx.set_source_rgb(*BS_N); ctx.fill()
    ctx.rectangle(PX, PY + 90, PW, 40); ctx.fill()
    rrect(ctx, PX + 36, PY + 30, 72, 72, 16); ctx.set_source_rgb(0.18, 0.16, 0.45); ctx.fill()
    for k in range(3):
        ctx.new_path(); ctx.move_to(PX + 56, PY + 56 + k * 10); ctx.line_to(PX + 72, PY + 48 + k * 10); ctx.line_to(PX + 88, PY + 56 + k * 10)
        ctx.set_source_rgb(0.75, 0.78, 1.0); ctx.set_line_width(4); ctx.stroke()
    text(ctx, "BERESSTOCK", PX + 130, PY + 68, 34, WHITE, True, "left")
    text(ctx, "15 SHEETS MODULES", PX + 131, PY + 100, 18, (0.65, 0.70, 0.80), False, "left")


def bs_label(ctx, s, x, y):
    text(ctx, s, x, y, 20, BS_L, True, "left")


def bs_field(ctx, x, y, w, label, val, focus=False, mono=False):
    bs_label(ctx, label, x, y)
    rrect(ctx, x, y + 14, w, 66, 16)
    ctx.set_source_rgb(0.97, 0.975, 0.985); ctx.fill_preserve()
    ctx.set_source_rgb(*(BS_I if focus else LINE)); ctx.set_line_width(4 if focus else 2); ctx.stroke()
    text(ctx, val, x + 22, y + 58, 24, NAVY, True, "left")


def s_bs_catat(ctx, t, c, t0, t1, tm):
    bs_shell(ctx)
    y = PY + 170
    card(ctx, PX + 30, y, PW - 60, 1180, WHITE, 30, False)
    rrect(ctx, PX + 70, y + 40, 76, 76, 18); ctx.set_source_rgb(1.0, 0.92, 0.94); ctx.fill()
    ctx.new_path(); ctx.arc(PX + 108, y + 78, 18, 0, 2 * math.pi); ctx.set_source_rgb(*RED); ctx.set_line_width(4); ctx.stroke()
    text(ctx, "Formulir Pengeluaran Barang", PX + 170, y + 80, 32, NAVY, True, "left")
    text(ctx, "Stok berkurang otomatis setiap transaksi keluar", PX + 170, y + 112, 20, TXT2, False, "left")
    pr, stok, qty = c["produk_bs"], c["stok_awal"], c["qty_keluar"]
    f1 = t >= tm[0]
    bs_field(ctx, PX + 70, y + 180, PW - 140, "PRODUK KATALOG", f"{pr} - Stok Saat Ini: {stok} Pcs" if f1 else "-- Pilih produk --", f1 and t < tm[1])
    f2 = t >= tm[1]
    bs_field(ctx, PX + 70, y + 300, PW - 140, "KUANTITAS KELUAR", str(qty) if t >= tm[1] + 0.3 else "", f2 and t < tm[2])
    bs_field(ctx, PX + 70, y + 420, PW - 140, "TANGGAL TRANSAKSI KELUAR", c.get("tgl", "13/12/2026"))
    bs_field(ctx, PX + 70, y + 540, PW - 140, "ALASAN MUTASI KELUAR", c.get("alasan", "Penjualan (Sales)"))
    bs_field(ctx, PX + 70, y + 660, PW - 140, "TUJUAN PELANGGAN / CUSTOMER", c.get("customer", "Toko Sinar Jaya"))
    pp = prog(t, tm[2], 0.25)
    sq = 1 - 0.06 * math.sin(math.pi * pp)
    ctx.save(); ctx.translate(540, y + 840); sscale(ctx, sq, sq)
    rrect(ctx, -(PW - 140) / 2, -40, PW - 140, 80, 18); ctx.set_source_rgb(*BS_N); ctx.fill()
    text(ctx, "POSTING TRANSAKSI BARANG KELUAR", 0, 10, 26, WHITE, True)
    ctx.restore()
    if t >= tm[2] + 0.3:
        a = ease(prog(t, tm[2] + 0.3, 0.4))
        pill(ctx, PX + 170, y + 920, PW - 340, 64, (0.88, 0.97, 0.91), "Transaksi tersimpan", 26, GREEN)
    caption(ctx, c["bs_cap1"] if t < tm[1] else c["bs_cap2"], t, t0 if t < tm[1] else tm[1])


def s_bs_stok(ctx, t, c, t0, t1, tm):
    bs_shell(ctx)
    y = PY + 170
    card(ctx, PX + 30, y, PW - 60, 760, WHITE, 30, False)
    text(ctx, "Katalog Produk & Stock Control", PX + 70, y + 70, 32, NAVY, True, "left")
    hy = y + 110
    rrect(ctx, PX + 70, hy, PW - 140, 52, 10); ctx.set_source_rgb(0.95, 0.96, 0.97); ctx.fill()
    for lbl, xx, al in [("NAMA PRODUK", PX + 90, "left"), ("STOK SAAT INI", PX + PW - 90, "right")]:
        text(ctx, lbl, xx, hy + 35, 19, TXT2, True, al)
    q = ease(prog(t, tm[1], 0.8))
    for k, (nm, st) in enumerate(c["katalog"]):
        ry = hy + 66 + k * 110
        sel = nm == c["produk_bs"]
        val = st
        if sel:
            val = round(c["stok_awal"] - c["qty_keluar"] * q)
            rrect(ctx, PX + 70, ry, PW - 140, 96, 14); ctx.set_source_rgb(0.94, 0.94, 1.0); ctx.fill()
        text(ctx, nm, PX + 90, ry + 60, 27, NAVY, sel, "left")
        bw = 190
        rrect(ctx, PX + PW - 90 - bw, ry + 18, bw, 60, 14); ctx.set_source_rgb(*((0.88, 0.97, 0.91) if val > 10 else (1.0, 0.91, 0.91))); ctx.fill()
        text(ctx, f"{val} Pcs", PX + PW - 90 - bw / 2, ry + 59, 28, GREEN if val > 10 else RED, True)
    if t >= tm[0]:
        a = back(prog(t, tm[0], 0.45))
        ctx.save(); ctx.translate(540, y + 980); sscale(ctx, a, a)
        rrect(ctx, -460, -150, 920, 300, 30); ctx.set_source_rgb(*BS_N); ctx.fill()
        text(ctx, "STOK AKHIR = AWAL + MASUK − KELUAR", 0, -70, 30, (0.75, 0.78, 1.0), True)
        so, sm, sk = c["stok_awal"], c.get("qty_masuk", 0), c["qty_keluar"]
        text(ctx, f"{so} + {sm} − {sk} = {so + sm - sk}", 0, 40, 72, WHITE, True)
        text(ctx, "dihitung otomatis, tanpa rumus Excel", 0, 105, 24, (0.7, 0.75, 0.85), False)
        ctx.restore()
    caption(ctx, c["bs_cap3"] if t < tm[1] else c["bs_cap4"], t, t0 if t < tm[1] else tm[1])


def s_bs_alert(ctx, t, c, t0, t1, tm):
    bs_shell(ctx)
    y = PY + 170
    card(ctx, PX + 30, y, PW - 60, 1240, WHITE, 30, False)
    text(ctx, "Lembar Status Stok & Ambang Jaga", PX + 70, y + 70, 30, NAVY, True, "left")
    tiles = [("ALL PRODUCTS", c["n_total"], NAVY, True), ("STOK AMAN", c["n_aman"], GREEN, False),
             ("STOK WASPADA", c["n_waspada"], ORANGE, False), ("STOK KRITIS", c["n_kritis"], RED, False)]
    for k, (lbl, n, col, dark) in enumerate(tiles):
        x = PX + 70 + (k % 2) * 440
        ty = y + 110 + (k // 2) * 190
        on = (k == 2 and t >= tm[0]) or (k == 3 and t >= tm[1])
        rrect(ctx, x, ty, 420, 170, 22)
        if dark:
            ctx.set_source_rgb(*BS_N)
        elif on:
            ctx.set_source_rgb(*col)
        else:
            ctx.set_source_rgb(0.97, 0.975, 0.985)
        ctx.fill()
        tc = WHITE if (dark or on) else col
        text(ctx, lbl, x + 30, ty + 50, 20, tc if (dark or on) else BS_L, True, "left")
        text(ctx, f"{n} SKU", x + 30, ty + 130, 52, tc, True, "left")
    ly = y + 520
    text(ctx, "Perlu belanja ulang:", PX + 70, ly, 26, NAVY, True, "left")
    for k, (nm, sisa, lvl) in enumerate(c["alert_list"]):
        p = ease(prog(t, tm[0] + 0.4 + k * 0.5, 0.35))
        if p <= 0:
            continue
        ry = ly + 30 + k * 120
        crit = lvl == "KRITIS"
        rrect(ctx, PX + 70, ry, PW - 140, 100, 16); ctx.set_source_rgba(*((1.0, 0.94, 0.94) if crit else (1.0, 0.96, 0.90)), p); ctx.fill()
        text(ctx, nm, PX + 100, ry + 48, 27, NAVY, True, "left", p)
        text(ctx, f"Sisa {sisa} Pcs", PX + 100, ry + 84, 21, TXT2, False, "left", p)
        pill(ctx, PX + PW - 290, ry + 26, 190, 50, RED if crit else ORANGE, lvl, 21, WHITE)
    caption(ctx, c["bs_cap5"] if t < tm[1] else c["bs_cap6"], t, t0 if t < tm[1] else tm[1])


SCENES = {"hook": s_hook, "problem": s_problem, "solusi": s_solusi, "langkah": s_langkah,
          "hasil": s_hasil, "update": s_update, "cta": s_cta,
          "ak_absen": s_ak_absen, "ak_rekap": s_ak_rekap, "ak_pdf": s_ak_pdf,
          "bs_catat": s_bs_catat, "bs_stok": s_bs_stok, "bs_alert": s_bs_alert}


def draw(ctx, t, cfg):
    global BRAND, BRAND_COL
    BRAND, BRAND_COL = THEMES.get(cfg.get("produk", "HPPTOMATIS"), THEMES["HPPTOMATIS"])
    bg(ctx, t)
    sc = None
    for s in cfg["adegan"]:
        if s["mulai"] <= t < s["selesai"]:
            sc = s
    if sc is None:
        sc = cfg["adegan"][-1]
    if sc["jenis"] in ("hook", "problem", "solusi", "cta"):
        badge_brand(ctx)
    fn = SCENES[sc["jenis"]]
    tm = sc.get("titik", [])
    if sc["jenis"] == "hook":
        fn(ctx, t, cfg["teks"], sc["mulai"], sc["selesai"])
    else:
        fn(ctx, t, cfg["teks"], sc["mulai"], sc["selesai"], tm)
    # transisi: fade putih 0.15 detik di awal adegan
    d = t - sc["mulai"]
    if d < 0.15 and sc["mulai"] > 0:
        ctx.set_source_rgba(*CREAM, 1 - d / 0.15)
        ctx.paint()


def main():
    cfg = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    only = None
    if len(sys.argv) > 3:  # mode cek: render frame di detik tertentu jadi JPG
        only = [float(x) for x in sys.argv[3].split(",")]
    dur = cfg["durasi"]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    if only:
        for t in only:
            draw(ctx, t, cfg)
            surf.write_to_png(f"{out}_{t:05.2f}.png")
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "20", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    n = int(math.ceil(dur * FPS))
    for i in range(n):
        draw(ctx, i / FPS, cfg)
        surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait() == 0:
        import os
        os.replace(out + ".tmp.mp4", out)


if __name__ == "__main__":
    main()
