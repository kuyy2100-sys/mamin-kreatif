# mamin-kreatif

Bank kreatif + mesin video grafis untuk iklan Meta (ABSENKLIK, HPPTOMATIS, BERES STOCK).
Video di folder `video/` diambil Meta lewat link raw GitHub, jadi repo ini publik.
Jangan simpan data rahasia di sini.

## Alur 1 video
1. Tulis naskah VO (±45 detik, hook di kalimat pertama).
2. VO di ElevenLabs, model `eleven_multilingual_v2`, 1 take:
   - ABSENKLIK: Bagas `aJiaMo73BheNakP6EPev`
   - HPPTOMATIS: Maya `U3dExJoUNcmTY5H6GMuG`
   - BERES STOCK: Pratama `q8qwd1jY2jS3AWOBeq25`
   Unduh mp3 dari `full_res_url` / `preview_url` (domain elevenlabsusercontent.com).
3. Cari jeda VO: `ffmpeg -i vo.mp3 -af silencedetect=noise=-32dB:d=0.25 -f null -`
   lalu isi `video/<tanggal>_<produk>_<angle>/config.json` (lihat contoh HPP Ayam Geprek).
4. `pip install --break-system-packages cairocffi`
   `python3 mesin/render.py config.json visual.mp4` (cek frame: tambah argumen `3.5,12,25`)
5. Tanpa musik (permintaan Mamin). Efek suara: `python3 mesin/sfx.py config.json fx.wav`
6. `sh mesin/mix_sfx.sh visual.mp4 vo.mp3 fx.wav <folder>/<NAMA>.mp4`
7. Commit + push ke `main`, lalu upload ke Meta:
   `ads_creative_upload_media` upload_source=URL, media_url=
   `https://raw.githubusercontent.com/kuyy2100-sys/mamin-kreatif/main/video/...mp4`

Aturan kreatif: tanpa wajah asli, full grafis, VO lebih keras dari musik,
tanpa musik (cukup efek suara), tanpa logo pihak ketiga. 1 kampanye TES = 2-3 iklan dengan hook beda.
Catatan: `mesin/render.py` v1 baru punya adegan untuk HPPtomatis.
