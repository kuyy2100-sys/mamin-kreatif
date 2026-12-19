// Mesin template video Mamin — dipakai ak.html, bs.html, hpp.html
// Page 1080x1920. Renderer memanggil: await setup(timeline) lalu await seek(t) per frame.
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = {
  out: t => 1 - Math.pow(1 - t, 3),
  inout: t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  back: t => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
};
const SCENES = {};           // diisi file produk: SCENES.nama = (sc, root) => ({update(lt), events})
let TL = null, BUILT = [], CAP = null;

function h(tag, cls, html, style) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html != null) e.innerHTML = html;
  if (style) e.style.cssText = style;
  return e;
}
function add(parent, tag, cls, html, style) { const e = h(tag, cls, html, style); parent.appendChild(e); return e; }
// teks *kata* -> sorot
const mark = s => String(s).replace(/\*([^*]+)\*/g, '<b class="hl">$1</b>').replace(/\n/g, '<br>');

// waktu kata di dalam adegan (detik relatif). awalan cocok, tanpa beda besar-kecil
function wt(sc, key, fb) {
  const k = key.toLowerCase();
  const w = sc.words.find(w => w.w.startsWith(k));
  return w ? Math.max(0, w.t) : (fb != null ? fb : 0);
}

// animasi masuk
function pop(el, lt, at, d = .38, base = '') {
  const p = cl((lt - at) / d);
  el.style.opacity = cl(p * 3);
  el.style.transform = `${base} scale(${0.55 + 0.45 * ease.back(p)})`;
}
function slide(el, lt, at, dy = 70, d = .4, base = '') {
  const p = ease.out(cl((lt - at) / d));
  el.style.opacity = p;
  el.style.transform = `${base} translateY(${(1 - p) * dy}px)`;
}
function slidex(el, lt, at, dx = 300, d = .45, base = '') {
  const p = ease.out(cl((lt - at) / d));
  el.style.opacity = cl(p * 2);
  el.style.transform = `${base} translateX(${(1 - p) * dx}px)`;
}
function fade(el, lt, at, d = .3) { el.style.opacity = cl((lt - at) / d); }
function hide(el, lt, at, d = .2) { if (lt >= at) el.style.opacity = 1 - cl((lt - at) / d); }
function zoom(el, lt, dur, from = 1, to = 1.06, base = '') {
  el.style.transform = `${base} scale(${from + (to - from) * cl(lt / dur)})`;
}

// urutan frame video (diekstrak renderer ke folder sementara)
function seqImg(parent, name, cls, style) {
  const img = add(parent, 'img', 'seq ' + (cls || ''), null, style);
  img.dataset.seq = name;
  return img;
}
const pending = [];
function seqSet(img, lt, loop = true, offset = 0) {
  const s = TL.seq[img.dataset.seq];
  if (!s) return;
  let i = Math.floor((lt + offset) * 30);
  i = loop ? ((i % s.n) + s.n) % s.n : cl(i, 0, s.n - 1);
  const src = `${s.dir}/${i + 1}.jpg`;
  if (img.dataset.cur !== src) { img.dataset.cur = src; img.src = src; pending.push(img.decode().catch(() => {})); }
}

// teks tebal outline (gaya BeresStock): [["STOK","y"],["AKHIR","w"]] per baris dipisah "|"
function outline(words) {
  return words.map(l => l.map(([t, c]) => `<span class="ol ${c === 'y' ? 'y' : 'w'}">${t}</span>`).join(' ')).join('<br>');
}

async function setup(tl) {
  TL = tl;
  document.documentElement.style.setProperty('--W', '1080px');
  const stage = document.getElementById('stage');
  for (const sc of tl.scenes) {
    const root = add(stage, 'div', 'scene ' + (sc.tipe || ''));
    root.style.display = 'none';
    const fn = SCENES[sc.tipe];
    if (!fn) throw new Error('adegan tidak dikenal: ' + sc.tipe);
    const b = fn(sc, root) || {};
    BUILT.push({ sc, root, update: b.update || (() => {}), events: b.events || [] });
  }
  CAP = document.getElementById('cap');
  await document.fonts.ready;
  // kumpulkan event SFX (absolut)
  const ev = [];
  BUILT.forEach((b, i) => {
    if (i > 0 && !b.sc.tanpaWhoosh) ev.push([b.sc.start, 'whoosh']);
    b.events.forEach(([t, k]) => ev.push([b.sc.start + t, k]));
  });
  return ev;
}

let lastCap = null, capAt = 0, lastT = -1;
async function seek(t) {
  pending.length = 0;
  for (const b of BUILT) {
    const on = t >= b.sc.start && t < b.sc.end;
    b.root.style.display = on ? 'block' : 'none';
    if (on) b.update(t - b.sc.start, b.sc);
  }
  // takarir
  let c = null;
  for (const x of TL.captions) if (t >= x.start && t < x.end) c = x;
  const key = c ? c.text : null;
  if (key !== lastCap) { lastCap = key; capAt = (t - lastT > 0.1 || t < lastT) ? t - 1 : t; CAP.innerHTML = c ? `<span class="cb">${mark(c.text)}</span>` : ''; }
  if (c) { const p = cl((t - capAt) / .16); CAP.style.opacity = p; CAP.style.transform = `translateY(${(1 - ease.out(p)) * 14}px)`; }
  lastT = t;
  if (pending.length) await Promise.all(pending);
}
window.setup = setup; window.seek = seek;

// ikon garis sederhana (gaya lucide)
const IC = {
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  cal: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/>',
  finger: '<path d="M12 11v3a8 8 0 0 1-1 4"/><path d="M8.5 9.5A4 4 0 0 1 16 11v1.5a12 12 0 0 1-.6 4"/><path d="M5.5 8a7.5 7.5 0 0 1 13.4 2.5c.2 1.5.1 3-.2 4.5"/><path d="M8 14a12 12 0 0 1-.8 3.5"/><path d="M4 12.5c0 1-.2 2-.5 3"/>',
  cam: '<path d="M4 8h3l2-2.5h6L17 8h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
  logout: '<path d="M10 4H5v16h5"/><path d="M15 8l4 4-4 4M19 12H9"/>',
  home: '<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/>',
  shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
  wallet: '<rect x="3" y="6" width="18" height="14" rx="2"/><path d="M16 13h2M3 10h18"/>',
  dl: '<path d="M17 7L7 17M7 9v8h8"/>',
  ur: '<path d="M7 17L17 7M9 7h8v8"/>',
  img: '<rect x="4" y="4" width="16" height="16" rx="2"/><circle cx="9" cy="9" r="1.5"/><path d="M20 15l-5-5-9 9"/>',
  file: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
  pin: '<path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
  save: '<path d="M5 4h11l3 3v13H5z"/><path d="M8 4v5h7V4M8 20v-6h8v6"/>',
  target: '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>',
  check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
  cube: '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M12 12l8-4.5M12 12v9M12 12L4 7.5"/>',
  x: '<path d="M6 6l12 12M18 6L6 18"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-8 8-8s8 3.6 8 8"/>',
};
const ico = (n, s = 24, c = 'currentColor', w = 2) =>
  `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${IC[n]}</svg>`;
