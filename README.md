# mamin-kreatif

Bank kreatif + mesin video grafis untuk iklan Meta (ABSENKLIK, HPPTOMATIS, BERES STOCK).
Video di folder `video/` diambil Meta lewat link raw GitHub, jadi repo ini publik.
Jangan simpan data rahasia di sini.

> **Pakai folder `template/` (v2, HTML + Playwright).** Folder `mesin/` adalah versi lama (cairo) — JANGAN dipakai lagi.

## ATURAN UTAMA: TIRU IKLAN WINNING, JANGAN NGARANG
Video baru selalu turunan iklan sumber (yang winning / capek):
1. Download video iklan sumber dari Meta (ads_get_ad_videos → source URL fbcdn), ekstrak frame tiap ±1 detik dan lihat semuanya, transkrip VO-nya (template/kata.py).
2. Tiru 100%: konsep, urutan adegan, desain/warna/font, teks layar, panjang & gaya VO, penutup. HANYA hook (kalimat + visual pembuka) yang diganti.
3. Kalau iklan sumber punya adegan yang belum ada di template, TAMBAHKAN adegan itu ke template produknya (meniru iklan sumber) — jangan diganti adegan karangan.
4. Cek STOK_VIDEO.md dulu: kalau ada stok dengan angle sama, pakai sebagai salah satu dari 3 iklan.

## Aturan kreatif (wajib)
- Tanpa wajah asli, full grafis. Tanpa logo pihak ketiga. UI aplikasi harus sesuai aplikasi asli.
- **TANPA MUSIK**, cuma efek suara (sudah otomatis di `mix.py`). VO jauh lebih keras dari SFX.
- Tiap produk punya template sendiri — **jangan** pakai template produk lain.
- 1 kampanye TES = 2–3 iklan, angle sama, hook beda.

## VO (ElevenLabs) — WAJIB model `eleven_v4`, 1 take (generations_count 1)
Pakai tag ekspresi di naskah supaya nada tidak datar, mis. `[curious]`, `[confident]`, `[excited]`, `[warm]`, `[serious]`, `[playful]`, `[sighs]`, dan jeda `...`.
- ABSENKLIK: Bagas – Deep & Relaxed `aJiaMo73BheNakP6EPev`
- HPPTOMATIS: Maya – Warm Calm and Soft `U3dExJoUNcmTY5H6GMuG`
- BERES STOCK: Pratama – Clear, Confident and Warm `q8qwd1jY2jS3AWOBeq25`
Unduh mp3 dari `preview_url` (elevenlabsusercontent.com) → simpan sebagai `video/<tgl>_<PRODUK>_<angle>/vo.mp3`.
Panjang VO ideal 22–35 detik. Kalimat terakhir selalu "Klik Lihat Detail sekarang."

## Alur 1 video
1. Buat folder `video/<tgl>_<AK|BS|HPP>_<Angle>/`, taruh `vo.mp3`.
2. Tulis `config.json` (contoh lengkap per produk di bawah). Tiap adegan punya `mulai` = kata pertama kalimatnya di VO
   (boleh frasa "barang yang", atau daftar ["absen","ubsan"] kalau transkrip salah eja). Waktu diambil otomatis dari transkrip kata (faster-whisper).
3. `sh template/buat.sh video/<folder> <Produk>_<Angle>_v1.mp4`
   (cek still dulu kalau perlu: `node template/render.mjs video/<folder>/config.json /tmp/x.mp4 --frames 2,8,15`)
4. Cek hasil (lihat beberapa frame), commit + push ke `main`, upload ke Meta:
   `ads_creative_upload_media` upload_source=URL, media_url=`https://raw.githubusercontent.com/kuyy2100-sys/mamin-kreatif/main/video/<folder>/<file>.mp4`

`buat.sh` otomatis: transkrip kata → render frame (Playwright/Chrome) → mix VO + SFX (gain statis, VO tidak pernah kepotong, ada jeda ±1 detik di akhir).

## Template per produk (urutan adegan = urutan naskah)
### ABSENKLIK — `"produk":"ak"` (gaya video K/S: hijau gelap grid, pill putih, takarir bawah)
`ak_jam` (layar hitam, jam besar `jam`) → `ak_tangan` (judul + tangan pegang HP: `judul`, `sub`) → `ak_hp` (pill + HP beranda) →
`ak_hp` dengan `"layar":"admin"` (tap tab Rekap Absen saat kata "rekap") → `ak_rekap` (PDF rekap, sorot kolom Clock In) →
`ak_telat` (Riwayat Absen + cap TELAT saat kata "telat") → `ak_selfie` (kartu Absen & Selfie → Geofencing saat kata "lokasi") →
`ak_mesin` (NGGAK PERLU MESIN ABSEN) → `ak_harga` (Rp95rb coret → Rp85rb sekali bayar) → `ak_end` (KLIK LIHAT DETAIL).
Semua adegan opsional / bisa diulang; `pill` bisa diganti. Contoh: `video/2026-12-13_AK_CekTelat_v2/config.json`.
Tambahan (tiru video K persis, 14 Des): `ak_jam` + `badge`/`kunciBadge` (badge hijau "KARYAWAN UDAH DATENG?"), `ak_cetak` (layar Rekap Absen, tap Cetak PDF Rekap), `ak_selfie` + `stempel`/`kunciStempel` (cap NGGAK BISA TITIP ABSEN). Contoh urutan K lengkap: `video/2026-12-14_AK_JamBuka/config.json`.
Tambahan (tiru video E "Cara Pakai AbsenKlik" 4:5, 27 Des): `python3 template/ak_tutorial.py video/<folder> <File.mp4>` (bukan buat.sh).
Badan = rekaman tutorial asli iklan E (`template/aset/ak_tutorial_e.mp4`, audio sumber ada musik jadi dibuang) diselaraskan per frasa ke VO Bagas `template/aset/ak_tutorial_vo.mp3` (jangkar di `ak_tutorial_e.json`).
Hanya hook yang diganti: `hook.mp3` (Bagas, akhiri "cuma butuh beberapa klik"), `judul` 2 baris, `kartu` {emoji,label}, `logo` (detik kartu ganti ke logo), `teks` [[takarir, detik]]. Penutup ikut sumber ("Klik tombol di bawah dan coba AbsenKlik sekarang"). Contoh: `video/2026-12-27_AK_BukuAbsen/config.json`.
### BERES STOCK — `"produk":"bs"` (gaya video E1/E2: abu terang, Laporan_Stok_Barang.xlsx, judul kuning-putih outline; lalu footage gudang blur + tangan HP)
`bs_hook` (judul1→judul2 saat `kunci2`, tag DI RAK) → `bs_ketimpa` (formula bar ketimpa) → `bs_rumus` (STOK AKHIR = AWAL + MASUK − KELUAR, kolom terisi) →
`bs_ratusan` (daftar ratusan barang bergulir) → `bs_selisih` (40 / -20 merah + ✕) → `bs_hp` (rekaman form asli di HP, "LANGSUNG UPDATE" saat kata "akhirnya") →
`bs_dash` (dashboard LOW STOCK SKU, OTOMATIS DITANDAI) → `bs_harga` (kartu Rp79.000) → `bs_end` (kartu + tombol LIHAT DETAIL).
Judul pakai `judul1`/`judul2`, `*kata*` = kuning, `|` = baris baru. Contoh: `video/2026-12-13_BS_SelisihStok_v2/config.json`.
Tambahan (tiru video E2 persis, 14 Des): `bs_judul` (hook: judul + sheet kosong) → `bs_kolom` (6 KOLOM SAJA, kolom muncul satu-satu) → `bs_formula` (STOK AKHIR = / AWAL + MASUK / − KELUAR) → `bs_contoh` (buku tulis 20+10−8=22) → `bs_status` (DI BAWAH BATAS? → STATUS: RESTOCK) → `bs_ratusan` (+`judul2` GAMPANG KETIMPA) → `bs_selisih` (+`judul3` NGGAK KETAHUAN) → `bs_jalan` (footage + pill BeresStock, JALAN SENDIRI) → `bs_hp` → `bs_dash` → `bs_takut` (NGGAK PERLU RUMUS / NGGAK TAKUT KETIMPA) → `bs_harga` → `bs_end` dengan `"kartu":false` (tombol biru saja). Contoh: `video/2026-12-14_BS_NggakRibet/config.json`.
### HPPTOMATIS — `"produk":"hpp"` (gaya video H1: kertas grid krem, label HPPtomatis, takarir hitam kiri atas)
`hpp_hero` (emoji dalam lingkaran + "Nggak harus" + badge saat `kunciBadge`) → `hpp_vs` (Warung sebelah vs Warungmu, IKUT TETANGGA?) →
`hpp_bahan` (kotak bahan muncul pas katanya disebut: `bahan` [[emoji, label, kata]]) → `hpp_coret` (dicoret, NGGAK DIHITUNG) →
`hpp_app1` (Racikan Bahan Baku, LANGKAH 1) → `hpp_app2` (HPP + harga Offline/Ojol, LANGKAH 3) → `hpp_untung` (untung tiap porsi) → `hpp_end` (Rp89.000 + LIHAT DETAIL).
Angka dihitung dari `racik` [[bahan, takaran, susut, subtotal]], `margin` (38), `komisi` (20). Contoh: `video/2026-12-13_HPP_AyamGeprek_v4/config.json`.

### SIBOLAKU — `"produk":"sb"` (gaya video V3 "Tiga Kesalahan": latar lavender #F6F5FB, ungu #3B1E7A/#1E0F45, kartu judul putih, takarir pill ungu)
`sb_angka` (bulatan ungu + angka besar `angka`, label `label`) → `sb_footage` (footage full-bleed `footage`=nama file di template/aset tanpa .mp4, kartu judul `judul`) →
`sb_file` (kartu judul + jendela Excel; `data` = JSON di template/aset/sb dibuat dengan `python3 template/sb_xlsx.py <xlsx> <sheet> <baris_header> <jumlah_baris> <kol_awal> <kol_akhir> out.json`, `file` = nama file di bar, opsi `kolom`, `baris`, `skalaKolom`, `zoomDari`/`zoomKe`, `judul2`+`kunci2`) →
`sb_cek` (3 kartu centang `item`) → `sb_end` (logo, Rp287.000 coret → Rp87.000, kupon Rp84.000, tombol KLIK BELI SEKARANG, takarir disembunyikan).
Judul: `*kata*` = ungu terang, `|` = baris baru. Contoh lengkap (replika V3): `video/2026-12-23_SB_TemplateUji/config.json`. Penutup VO gaya sumber: "Cek link di bawah ya."
Footage V3 (sb_hp, sb_bola, sb_udara, sb_kaki, sb_tangan) BELUM ada versi bersih — tunggu file asli dari Mamin; jangan pakai potongan video iklan yang masih ada teksnya.

### SIKLUSKES — `"produk":"sk"` (gaya video V2 "34 tabel, diketik ulang lagi": latar biru gradasi, judul Lexend putih + kuning outline hitam, footage duotone biru)
`sk_judul` (judul tengah di latar biru) → `sk_footage` (footage `footage` + judul tengah; opsi `judul2`/`kunci2` ganti judul di tengah adegan, `zoomDari`/`zoomKe`, `fokus`) →
`sk_file` (judul atas + jendela Excel asli dari video sumber: `gambar` = t0203_input, t0203_daftar, t0204_grafik, t0206_kalimat, t0603_matriks, t0706_rpk; `winTop` untuk jendela pendek: t0203_input 650, t0603_matriks 556) →
`sk_end` (kartu harga asli: Rp287rb coret → Rp87rb, kupon SIKLUS Rp84rb, KLIK BELI SEKARANG; takarir disembunyikan).
Footage (template/aset): sk_kerja (pria di komputer), sk_pusing (wanita pusing), sk_ketik (tangan ngetik), sk_frustrasi, sk_laptop, sk_kertas, sk_rapat.
Judul: baris dipisah `|`, `*kata*` = kuning. Contoh lengkap (replika V2): `video/2026-12-23_SK_TemplateUji/config.json`. Penutup VO gaya sumber: "...87 ribu, pakai kupon SIKLUS jadi 84 ribu. Klik beli sekarang."

### SIKOSKOSAN — `"produk":"ks"` (gaya video V7 "3 Kesalahan Pemilik Kos Baru": latar kuning garis miring persis sumber, Nunito Black putih outline hitam, sorot kuning)
`ks_footage` (footage + judul atas, opsi `judul2`/`kunci2`, `mulaiFootage`, `zoomDari`/`zoomKe`) → `ks_angka` ("KESALAHAN" + angka raksasa `angka` + pil hitam `label`, takarir disembunyikan) →
`ks_mockup` (gambar asli dari video sumber di template/aset/ks: hp_kalkulator, hp_balikmodal, hp_kas, hp_anggaran, dok_tumpuk (y 350), dok_lurus (y 372), peta (y 552, judulTop 290); `masuk`:"kanan"|"naik") →
`ks_cek` (judul "Dijawab|*SiKosKosan*" + 3 kartu hitam bernomor centang hijau, `item`) → `ks_end` (kartu harga asli Rp87rb, kupon KOSRAPI, BELI SEKARANG).
Footage V7 (ks_perancah, ks_bata, ks_denah, ks_pekerja, ks_meja, ks_siluet) BELUM ada versi bersih — tunggu file mentah dari Mamin; pria di komputer pakai sk_kerja. Contoh lengkap: `video/2026-12-23_KS_TemplateUji/config.json`.

### SIKONVEK — `"produk":"kv"` (gaya video V6 "Kalau Kamu Sakit Seminggu": footage jahit gelap, Poppins putih kapital, kotak kuning `k` / merah `m`, latar navy)
`kv_footage` (footage + logo kecil + `baris` judul bertahap: `[{"t":"KAMU SAKIT"},{"t":"KONVEKSIMU?","g":"k","s":100,"kunci":"besok","gap":14}]`, `top`; `grade:false` hanya untuk footage yang sudah di-grade) →
`kv_mockup` (navy: logo, "ATURANNYA SUDAH JADI", lapisan peta → form → dasbor muncul di `kunci`; `semua:true` + `judul2`/`kunci2` untuk "TIM JALAN · KAMU PANTAU") →
`kv_end` (navy: 99 FILE · 10 TAHAP, Rp87.000, sekali bayar, KLIK BELI SEKARANG, Excel · Word · PDF; muncul di `kunci` {sub,harga,bayar,tombol}; takarir tetap tampil).
Footage V6 (kv_sepatu, kv_benang, kv_kotak, kv_tangan, kv_potong, kv_gulungan, kv_kainabu, kv_jarum) BELUM ada versi bersih — tunggu file mentah dari Mamin. Contoh lengkap: `video/2026-12-24_KV_TemplateUji/config.json`.

`teks` = takarir (string atau daftar potongan), `*kata*` = sorot warna.
