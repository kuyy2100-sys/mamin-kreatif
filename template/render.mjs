// Render video dari config.json + template produk.
// Pakai: node render.mjs config.json visual.mp4 [--frames 1.0,5.2]   (--frames = cuma simpan still JPG untuk dicek)
// config: { produk:"ak|bs|hpp", vo:"vo.mp3", words:"vo_words.json", adegan:[{tipe, mulai:"kata", teks:"takarir", ...}] }
import { chromium } from 'playwright';
import { spawn, execFileSync } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const [cfgPath, outPath, ...rest] = process.argv.slice(2);
const cfgDir = path.dirname(path.resolve(cfgPath));
const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
const FPS = 30, DELAY = 0.15, TAIL = 1.4;
const norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
const words = JSON.parse(fs.readFileSync(path.resolve(cfgDir, cfg.words), 'utf8')).map(([w, s, e]) => ({ w: norm(w), s: s + DELAY, e: e + DELAY }));

// cari awal tiap adegan (berurutan)
let idx = 0; const starts = [];
cfg.adegan.forEach((a, i) => {
  if (i === 0) { starts.push({ i: 0, t: 0 }); return; }
  const keys = (Array.isArray(a.mulai) ? a.mulai : [a.mulai]).map(k => k.split(/\s+/).map(norm));
  const hit = (w, k) => w.startsWith(k) || (k.startsWith(w) && w.length >= 3);
  let f = -1;
  for (let j = idx + 1; j < words.length && f < 0; j++) if (keys.some(ks => ks.every((k, q) => words[j + q] && hit(words[j + q].w, k)))) f = j;
  if (f < 0) throw new Error(`kata "${a.mulai}" untuk adegan ${i + 1} tidak ketemu di VO`);
  idx = f; starts.push({ i: f, t: Math.max(0, words[f].s - 0.12) });
});
const voEnd = words[words.length - 1].e;
const total = Math.ceil((voEnd + TAIL) * FPS) / FPS;
const scenes = cfg.adegan.map((a, k) => {
  const start = starts[k].t, end = k + 1 < starts.length ? starts[k + 1].t : total;
  const wi0 = starts[k].i, wi1 = k + 1 < starts.length ? starts[k + 1].i : words.length;
  const sw = words.slice(wi0, wi1);
  return { ...a, start, end, dur: end - start, words: sw.map(w => ({ w: w.w, t: w.s - start })), _w: sw };
});
// takarir: pecah per potongan, waktu dari kata
const captions = [];
for (const sc of scenes) {
  if (!sc.teks) continue;
  if (cfg.takarir === 'kata') {   // gaya per kata (template hpp2): kata ditulis benar dari naskah, waktu dari transkrip
    const tw = (Array.isArray(sc.teks) ? sc.teks.join(' ') : sc.teks).replace(/\*/g, '').split(/\s+/).filter(Boolean);
    const nw = sc._w.length;
    tw.forEach((w, i) => {
      const wi = Math.min(nw - 1, Math.floor(i * nw / tw.length));
      const st = i === 0 ? Math.max(sc.start, sc._w[0].s - 0.05) : sc._w[wi].s - 0.05;
      captions.push({ text: w, start: st, end: sc.end });
      if (i > 0) captions[captions.length - 2].end = st;
    });
    const last = captions[captions.length - 1]; last.end = Math.min(sc.end, sc._w[nw - 1].e + 0.35);
    continue;
  }
  const parts = Array.isArray(sc.teks) ? sc.teks : [sc.teks];
  const lens = parts.map(p => p.replace(/\*/g, '').split(/\s+/).filter(Boolean).length);
  const tot = lens.reduce((a, b) => a + b, 0);
  let acc = 0;
  parts.forEach((p, j) => {
    const wi = Math.min(sc._w.length - 1, Math.round(acc / tot * sc._w.length));
    const st = j === 0 ? sc.start : sc._w[wi].s - 0.05;
    acc += lens[j];
    captions.push({ text: p, start: st, end: sc.end });
    if (j > 0) captions[captions.length - 2].end = st;
  });
}
// urutan frame video
const seq = {};
for (const name of fs.readdirSync(path.join(HERE, 'aset')).filter(f => f.endsWith('.mp4'))) {
  const n = name.replace('.mp4', ''), dir = `/tmp/mk_seq_${n}`;
  if (!fs.existsSync(path.join(dir, 'done'))) {
    fs.mkdirSync(dir, { recursive: true });
    execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', path.join(HERE, 'aset', name), '-q:v', '3', `${dir}/%d.jpg`]);
    fs.writeFileSync(path.join(dir, 'done'), '1');
  }
  seq[n] = { dir: 'file://' + dir, n: fs.readdirSync(dir).filter(f => f.endsWith('.jpg')).length };
}
const tl = { scenes: scenes.map(({ _w, ...s }) => s), captions, seq, total };

const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('pageerror', e => { console.error('PAGE ERROR', e.message); process.exit(1); });
await page.goto('file://' + path.join(HERE, `${cfg.produk}.html`));
const events = await page.evaluate(t => window.setup(t), tl);
fs.writeFileSync(outPath.replace(/\.mp4$/, '') + '_timeline.json', JSON.stringify({ total, delay: DELAY, events, scenes: tl.scenes.map(s => ({ tipe: s.tipe, start: s.start, end: s.end })), captions }, null, 1));

const fi = rest.indexOf('--frames');
if (fi >= 0) {
  for (const t of rest[fi + 1].split(',').map(Number)) {
    await page.evaluate(t => window.seek(t), t);
    await page.screenshot({ path: outPath.replace(/\.mp4$/, '') + `_f${t.toFixed(2)}.jpg`, type: 'jpeg', quality: 90 });
  }
  await browser.close(); process.exit(0);
}
const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
  '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', String(FPS), outPath + '.tmp.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
const N = Math.round(total * FPS);
const t0 = Date.now();
for (let f = 0; f < N; f++) {
  await page.evaluate(t => window.seek(t), f / FPS);
  const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  if (f % 150 === 0) console.log(`frame ${f}/${N} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
}
ff.stdin.end();
await new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg ' + c)))));
if (cfg.glitch) {   // efek glitch di awal video & tiap pergantian adegan (seperti iklan sumber)
  const win = [[0, 0.3], ...tl.scenes.slice(1).map(s => [Math.max(0, s.start - 0.12), s.start + 0.2])];
  const en = win.map(([a, b]) => `between(t,${a.toFixed(3)},${b.toFixed(3)})`).join('+');
  const vf = `rgbashift=rh=-26:bh=26:enable='${en}',avgblur=sizeX=34:sizeY=1:enable='${en}',noise=alls=28:allf=t:enable='${en}'`;
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', outPath + '.tmp.mp4', '-vf', vf, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', outPath + '.g.mp4']);
  fs.renameSync(outPath + '.g.mp4', outPath + '.tmp.mp4');
}
fs.renameSync(outPath + '.tmp.mp4', outPath);
await browser.close();
console.log('selesai', outPath, total.toFixed(2) + 's');
