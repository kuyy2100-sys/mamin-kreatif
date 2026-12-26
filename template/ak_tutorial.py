#!/usr/bin/env python3
"""ABSENKLIK gaya video E "Cara Pakai AbsenKlik" (tutorial 6 langkah, 4:5, rekaman layar asli).
Tiru iklan E 100%: badan video = rekaman tutorial asli (template/aset/ak_tutorial_e.mp4) yang
diselaraskan per frasa ke VO Bagas (template/aset/ak_tutorial_vo.mp3). HANYA hook yang diganti:
latar beranda gelap + kartu putih + judul 2 baris (putih / hijau) + takarir kotak gelap,
lalu kartu berganti ke logo AbsenKlik saat kata "cuma butuh beberapa klik".

Pakai: python3 template/ak_tutorial.py video/<folder> <NamaFile.mp4>
config.json: {"hook":"hook.mp3","judul":["Masih Pakai","Buku Absen?"],
  "kartu":{"emoji":"📒","label":"buku *absen*"}, "logo":3.44,
  "teks":[["Masih pakai buku absen?",0],["Pindah ke HP aja...",1.84],["Cuma butuh beberapa klik.",3.44]]}
Waktu di config = detik di file hook.mp3.  Hasil juga menulis vo.mp3 (hook + badan) di folder."""
import json, sys, os, subprocess, base64, shutil
T = os.path.dirname(os.path.abspath(__file__)); A = T + '/aset'
D, OUT = sys.argv[1], sys.argv[2]
c = json.load(open(D + '/config.json'))
meta = json.load(open(A + '/ak_tutorial_e.json'))
FPS = 30; W, H = 720, 900; GAP = 0.2

def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))

hook = D + '/' + c['hook']
hd = dur(hook); T0 = round((hd + GAP) * FPS) / FPS     # badan mulai di T0

# 1) VO gabungan: hook + jeda + VO badan
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', hook, '-i', A + '/' + meta['vo'], '-filter_complex',
    f'[0:a]aresample=44100,apad=whole_dur={T0}[a];[1:a]aresample=44100[b];[a][b]concat=n=2:v=0:a=1', '-b:a', '192k', D + '/vo.mp3'], check=True)

# 2) frame hook (Playwright)
def b64(p): return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
def font(n): return 'data:font/woff2;base64,' + base64.b64encode(open(f'{T}/fonts/plus-jakarta-sans-latin-{n}-normal.woff2', 'rb').read()).decode()
def mark(s):
    import re, html
    s = html.escape(s)
    return re.sub(r'\*(.+?)\*', r'<span class=g>\1</span>', s)
k = c['kartu']
page = f"""<html><head><meta charset="utf-8"><style>
@font-face{{font-family:J;src:url({font(800)});font-weight:800}}
@font-face{{font-family:J;src:url({font(700)});font-weight:700}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;font-family:J;background:#000}}
#bg{{position:absolute;inset:-12px;background:url({b64(A+'/ak/tutorial_bg.png')}) center/cover;filter:blur(5px)}}
#dim{{position:absolute;inset:0;background:rgba(25,30,40,.6)}}
.card{{position:absolute;left:196px;top:185px;width:328px;height:271px;border-radius:30px;background:#fff;
  display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 10px 30px rgba(0,0,0,.25)}}
#k1 .e{{font-size:118px;line-height:1.05}}
#k1 .l{{text-align:center;white-space:nowrap;font-weight:800;font-size:36px;color:#1f2433;margin-top:6px;letter-spacing:-.5px}}
#k1 .l .g{{color:#e11d48}}
#k2{{background:#fff url({b64(A+'/ak/tutorial_logo.png')}) center/cover}}
.t{{position:absolute;left:0;right:0;text-align:center;font-weight:800;letter-spacing:-.5px}}
#t1{{top:482px;font-size:52px;color:#fff}}
#t2{{top:540px;font-size:66px;color:#78E2AC}}
#cap{{position:absolute;left:0;right:0;top:788px;text-align:center}}
#cap span{{display:inline-block;background:rgba(23,29,43,.95);color:#fff;font-weight:800;font-size:38px;
  padding:9px 20px 11px;border-radius:14px;max-width:640px;line-height:1.25}}
</style></head><body><div id=bg></div><div id=dim></div>
<div class=card id=k1><div class=e>{k['emoji']}</div><div class=l>{mark(k['label'])}</div></div>
<div class=card id=k2></div>
<div class=t id=t1>{mark(c['judul'][0])}</div><div class=t id=t2>{mark(c['judul'][1])}</div>
<div id=cap><span></span></div>
<script>
const TX={json.dumps(c['teks'])}, LOGO={c['logo']};
const ease=x=>1-Math.pow(1-Math.min(1,Math.max(0,x)),3);
function f(t){{
  const a=ease(t/.28), s=.82+.18*ease(t/.28)+.03*Math.sin(Math.min(1,t/.4)*Math.PI);
  const sw=t>=LOGO, b=ease((t-LOGO)/.22);
  k1.style.opacity=sw?0:a; k1.style.transform=`scale(${{s}})`;
  k2.style.opacity=sw?1:0; k2.style.transform=`scale(${{sw?.85+.15*b:1}})`;
  const ta=ease((t-.08)/.25); t1.style.opacity=ta; t1.style.transform=`translateY(${{(1-ta)*18}}px)`;
  const tb=ease((t-.16)/.25); t2.style.opacity=tb; t2.style.transform=`translateY(${{(1-tb)*18}}px)`;
  let cur=TX[0][0]; for(const [x,s0] of TX) if(t>=s0) cur=x; document.querySelector('#cap span').textContent=cur;
}}
</script></body></html>"""
tmp = D + '/_hook.html'; open(tmp, 'w').write(page)
from playwright.sync_api import sync_playwright
nf = int(round(T0 * FPS))
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-i', '-', '-c:v', 'libx264',
    '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', D + '/_hook.mp4'], stdin=subprocess.PIPE)
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': W, 'height': H})
    pg.goto('file://' + os.path.abspath(tmp)); pg.wait_for_timeout(300)
    for i in range(nf):
        pg.evaluate(f'f({i / FPS})'); ff.stdin.write(pg.screenshot(type='png'))
    br.close()
ff.stdin.close(); ff.wait(); os.remove(tmp)

# 3) badan: rekaman tutorial asli, diselaraskan per frasa ke VO badan
S, V = meta['jangkar_sumber'], meta['jangkar_vo']
parts = []; fc = ''
for i in range(len(S) - 1):
    f = (V[i + 1] - V[i]) / (S[i + 1] - S[i])
    fc += f'[0:v]trim=start={S[i]}:end={S[i+1]},setpts=(PTS-STARTPTS)*{f:.5f}[v{i}];'; parts.append(f'[v{i}]')
fc += ''.join(parts) + f'concat=n={len(parts)}:v=1:a=0,fps={FPS},scale={W}:{H},setsar=1[o]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A + '/' + meta['video'], '-filter_complex', fc, '-map', '[o]', '-c:v', 'libx264',
    '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', D + '/_body.mp4'], check=True)

# 4) gabung + timeline efek suara -> mix.py (tanpa musik)
open(D + '/_list.txt', 'w').write("file '_hook.mp4'\nfile '_body.mp4'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', D + '/_list.txt', '-c', 'copy', D + '/visual.mp4'], check=True)
total = dur(D + '/visual.mp4')
ev = [[0.02, 'pop'], [c['logo'], 'pop'], [T0 - 0.12, 'whoosh']]
ev += [[T0 + t, 'tap'] for t in meta.get('ketukan_vo', [])]
json.dump({'total': total, 'delay': 0, 'events': ev}, open(D + '/visual_timeline.json', 'w'))
subprocess.run(['python3', T + '/mix.py', D + '/visual.mp4', D + '/vo.mp3', D + '/' + OUT], check=True)
for x in ['_hook.mp4', '_body.mp4', '_list.txt', 'visual.mp4']: os.remove(D + '/' + x)
print('SELESAI', D + '/' + OUT, f'hook {T0:.2f}s, total {total:.2f}s')
