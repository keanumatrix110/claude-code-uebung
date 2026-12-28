#!/usr/bin/env bash
# Misst ein Referenzvideo. Aufruf: analyse.sh VIDEO AUSGABEORDNER
# Braucht ffmpeg, ffprobe und hyperframes (HF=Pfad zum Befehl, Standard: "npx hyperframes").
set -euo pipefail
V=$(realpath "$1"); mkdir -p "$2"; O=$(realpath "$2"); HF=${HF:-npx hyperframes}
ffprobe -v error -show_entries format=duration,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels -of json "$V" > "$O/technik.json"
$HF measure cuts "$V" > "$O/schnitte.json" & p1=$!
$HF measure look "$V" > "$O/look.json" & p2=$!
# Ein Standbild pro Sekunde (Mitte jeder Sekunde), dazu Übersichtsbögen
( ffmpeg -v error -y -i "$V" -vf "fps=1,scale=540:-2" "$O/sek_%03d.png"
  ffmpeg -v error -y -i "$V" -vf "fps=1,scale=270:-2,tile=6x5:padding=6" "$O/bogen_%02d.png" ) & p3=$!
wait $p1; wait $p2; wait $p3
if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$V" | grep -q .; then
  ffmpeg -hide_banner -nostats -i "$V" -af ebur128=peak=true -vn -f null - 2> "$O/lautheit.txt"
  ffmpeg -hide_banner -nostats -i "$V" -af silencedetect=noise=-35dB:d=0.2 -vn -f null - 2>&1 | grep silence_ > "$O/pausen.txt" || true
  ffmpeg -v error -y -i "$V" -vn -ac 1 -ar 16000 "$O/ton.wav"
  ffmpeg -v error -y -i "$V" -lavfi "showspectrumpic=s=1600x600:legend=1" "$O/spektrum.png"
else echo "Keine Tonspur" > "$O/lautheit.txt"; fi
echo "Fertig: $O"
