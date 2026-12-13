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


def pop_text(ctx, s, x, y, size, t, start, color=NAVY, bold=True):
    p = prog(t, start, 0.4)
    if p <= 0:
        return
    sc = back(p)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(sc, sc)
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
    ctx.set_source_rgba(*NAVY, a)
    ctx.fill()
    text(ctx, "HPPtomatis", 540, 147, 44, WHITE, alpha=a)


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
    p2 = prog(lt, 1.6, 0.5)
    if p2 > 0:
        sc = back(p2)
        ctx.save(); ctx.translate(540, 1330); ctx.scale(sc, sc)
        rrect(ctx, -330, -95, 660, 150, 40); ctx.set_source_rgb(*ORANGE); ctx.fill()
        text(ctx, c["hook3"], 0, 8, 86, WHITE)
        ctx.restore()


def s_problem(ctx, t, c, t0, t1, tm):
    lt = t - t0
    # mangkuk produk sederhana (gambar generik)
    p = back(prog(lt, 0, 0.5))
    ctx.save(); ctx.translate(540, 600); ctx.scale(p, p)
    ctx.new_path(); ctx.arc(0, 0, 230, 0, math.pi); ctx.close_path(); ctx.set_source_rgb(*NAVY); ctx.fill()
    ctx.new_path(); ctx.save(); ctx.scale(1, 0.35); ctx.arc(0, 0, 230, 0, 2 * math.pi); ctx.restore()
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
            ctx.save(); ctx.translate(540, 1470); ctx.scale(p4, p4)
            text(ctx, c["prob4"], 0, 0, 84, RED)
            ctx.restore()


def s_solusi(ctx, t, c, t0, t1, tm):
    lt = t - t0
    pop_text(ctx, c["sol1"], 540, 700, 70, lt, 0.0)
    pop_text(ctx, c["sol2"], 540, 810, 96, lt, 0.4, GREEN)
    if t >= tm[0]:
        p = back(prog(t, tm[0], 0.5))
        ctx.save(); ctx.translate(540, 1080); ctx.scale(p, p)
        rrect(ctx, -320, -90, 640, 170, 50); ctx.set_source_rgb(*NAVY); ctx.fill()
        text(ctx, "HPPtomatis", 0, 22, 88, WHITE)
        ctx.restore()
    if t >= tm[1]:
        p = back(prog(t, tm[1], 0.5))
        ctx.save(); ctx.translate(540, 1340); ctx.scale(p, p)
        rrect(ctx, -320, -75, 640, 140, 70); ctx.set_source_rgb(*ORANGE); ctx.fill()
        text(ctx, c["sol3"], 0, 20, 62, WHITE)
        ctx.restore()


def phone(ctx, a):
    card(ctx, 150, 330, 780, 1340, WHITE, 70)
    rrect(ctx, 150, 330, 780, 150, 70); ctx.set_source_rgb(*NAVY); ctx.fill()
    ctx.rectangle(150, 420, 780, 60); ctx.fill()
    text(ctx, "HPPtomatis", 540, 430, 50, WHITE)


def step_chip(ctx, n, label, y, on):
    col = ORANGE if on else (0.85, 0.87, 0.90)
    ctx.arc(250, y, 42, 0, 2 * math.pi); ctx.set_source_rgb(*col); ctx.fill()
    text(ctx, str(n), 250, y + 18, 50, WHITE)
    text(ctx, label, 320, y + 16, 44, NAVY if on else GREY, align="left")


def s_langkah(ctx, t, c, t0, t1, tm):
    phone(ctx, 1)
    s2, s3 = tm[1], tm[2]
    step_chip(ctx, 1, "Masukin bahan", 560, True)
    step_chip(ctx, 2, "Jumlah porsi", 1240, t >= s2)
    step_chip(ctx, 3, "Pilih margin", 1440, t >= s3)
    # baris bahan
    for i, (nm, hg) in enumerate(c["bahan"]):
        p = ease(prog(t, tm[0] + i * 0.75, 0.35))
        if p <= 0:
            continue
        y = 650 + i * 120
        ctx.save(); ctx.translate((1 - p) * 120, 0)
        rrect(ctx, 210, y, 660, 96, 24); ctx.set_source_rgba(*CREAM, p); ctx.fill()
        text(ctx, nm, 240, y + 64, 42, NAVY, False, "left", p)
        text(ctx, rupiah(hg), 840, y + 64, 42, NAVY, True, "right", p)
        ctx.restore()
    if t >= s2:
        p = back(prog(t, s2 + 0.3, 0.4))
        ctx.save(); ctx.translate(540, 1335); ctx.scale(p, p)
        rrect(ctx, -330, -50, 660, 100, 24); ctx.set_source_rgb(*CREAM); ctx.fill()
        text(ctx, f"{c['porsi']} porsi", 0, 18, 50, NAVY)
        ctx.restore()
    if t >= s3:
        p = ease(prog(t, s3 + 0.4, 1.0))
        rrect(ctx, 220, 1510, 640, 24, 12); ctx.set_source_rgb(0.88, 0.90, 0.93); ctx.fill()
        rrect(ctx, 220, 1510, 640 * c["margin"] * 1.6 * p + 1, 24, 12); ctx.set_source_rgb(*ORANGE); ctx.fill()
        kx = 220 + 640 * c["margin"] * 1.6 * p
        ctx.arc(kx, 1522, 34, 0, 2 * math.pi); ctx.set_source_rgb(*ORANGE); ctx.fill()
        text(ctx, f"Margin {int(round(c['margin'] * 100 * p))}%", 540, 1610, 46, NAVY)


def result_card(ctx, y, label, val, col, p, big=False):
    if p <= 0:
        return
    sc = back(p)
    h = 230 if big else 200
    ctx.save(); ctx.translate(540, y + h / 2); ctx.scale(sc, sc); ctx.translate(-540, -(y + h / 2))
    card(ctx, 140, y, 800, h, col if big else WHITE)
    tc = WHITE if big else GREY
    text(ctx, label, 540, y + 70, 42, tc, False)
    text(ctx, val, 540, y + (175 if big else 155), 92 if big else 80, WHITE if big else NAVY)
    ctx.restore()


def s_hasil(ctx, t, c, t0, t1, tm):
    lt = t - t0
    pop_text(ctx, c["hasil0"], 540, 330, 76, lt, 0.0, GREEN)
    result_card(ctx, 420, "HPP per porsi", rupiah(c["hpp"]), WHITE, prog(t, tm[0], 0.45))
    jual = c["hpp"] / (1 - c["margin"])
    result_card(ctx, 680, f"Harga jual (margin {int(c['margin']*100)}%)", rupiah(jual), GREEN, prog(t, tm[1], 0.45), True)
    if t >= tm[2]:
        pop_text(ctx, c["hasil3"], 540, 1080, 60, t, tm[2], NAVY)
    result_card(ctx, 1150, "Harga jual di ojol", rupiah(jual / (1 - c["ojol"])), WHITE, prog(t, tm[3], 0.45))
    if t >= tm[3]:
        p = prog(t, tm[3] + 0.3, 0.4)
        text(ctx, f"(sudah termasuk potongan ojol {int(c['ojol']*100)}%)", 540, 1420, 36, GREY, False, alpha=p)


def s_update(ctx, t, c, t0, t1, tm):
    lt = t - t0
    pop_text(ctx, c["upd1"], 540, 470, 90, lt, 0.0, RED)
    card(ctx, 140, 600, 800, 200)
    nm, lama = c["bahan"][0]
    baru = lama + c["naik"]
    p = ease(prog(t, tm[0], 0.6))
    text(ctx, nm, 200, 720, 46, NAVY, False, "left")
    text(ctx, rupiah(lama + c["naik"] * p), 880, 720, 54, RED if p > 0 else NAVY, True, "right")
    if t >= tm[0]:
        pop_text(ctx, c["upd2"], 540, 960, 58, t, tm[0] + 0.3, NAVY)
    hpp0 = c["hpp"]
    hpp1 = (c["total"] + c["naik"]) / c["porsi"]
    q = ease(prog(t, tm[1], 0.8))
    hpp = hpp0 + (hpp1 - hpp0) * q
    result_card(ctx, 1050, "HPP per porsi", rupiah(hpp), WHITE, prog(t, tm[0] + 0.4, 0.4))
    result_card(ctx, 1300, f"Harga jual (margin {int(c['margin']*100)}%)", rupiah(hpp / (1 - c['margin'])), GREEN, prog(t, tm[0] + 0.6, 0.4), True)
    if q > 0:
        text(ctx, "Semua harga ikut update otomatis", 540, 1620, 48, GREEN, alpha=q)


def s_cta(ctx, t, c, t0, t1, tm):
    lt = t - t0
    pop_text(ctx, c["cta1"], 540, 640, 74, lt, 0.0, NAVY)
    pop_text(ctx, c["cta2"], 540, 750, 54, lt, 0.4, GREY)
    if t >= tm[0]:
        p = back(prog(t, tm[0], 0.5))
        pulse = 1 + 0.04 * math.sin((t - tm[0]) * 7)
        ctx.save(); ctx.translate(540, 1020); ctx.scale(p * pulse, p * pulse)
        rrect(ctx, -330, -90, 660, 170, 85); ctx.set_source_rgb(*ORANGE); ctx.fill()
        text(ctx, "Lihat Detail  ›", 0, 22, 74, WHITE)
        ctx.restore()
    if t >= tm[0] + 0.6:
        p = prog(t, tm[0] + 0.6, 0.4)
        card(ctx, 90, 1240, 900, 150, NAVY)
        text(ctx, c["cta3"], 540, 1333, 42, WHITE, alpha=p)


SCENES = {"hook": s_hook, "problem": s_problem, "solusi": s_solusi, "langkah": s_langkah,
          "hasil": s_hasil, "update": s_update, "cta": s_cta}


def draw(ctx, t, cfg):
    bg(ctx, t)
    sc = None
    for s in cfg["adegan"]:
        if s["mulai"] <= t < s["selesai"]:
            sc = s
    if sc is None:
        sc = cfg["adegan"][-1]
    if sc["jenis"] not in ("langkah",):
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
