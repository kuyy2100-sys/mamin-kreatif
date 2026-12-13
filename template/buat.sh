#!/bin/sh
# Pakai: sh template/buat.sh video/<folder> <NamaFile.mp4>
# Folder berisi config.json + vo.mp3 (VO ElevenLabs eleven_v4). Hasil: <folder>/<NamaFile.mp4>
set -e
T=$(cd "$(dirname "$0")" && pwd); D="$1"; OUT="$2"
[ -d "$T/node_modules" ] || ln -s /opt/npm-tools/node_modules "$T/node_modules" 2>/dev/null || (cd "$T" && npm i playwright >/dev/null)
python3 -c "import faster_whisper" 2>/dev/null || pip install -q --break-system-packages faster-whisper
[ -f "$D/vo_words.json" ] || (cd "$D" && python3 "$T/kata.py" vo.mp3)
node "$T/render.mjs" "$D/config.json" "$D/visual.mp4"
python3 "$T/mix.py" "$D/visual.mp4" "$D/vo.mp3" "$D/$OUT"
rm -f "$D/visual.mp4"
echo "SELESAI: $D/$OUT"
