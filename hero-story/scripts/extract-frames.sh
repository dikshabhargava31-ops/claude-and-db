#!/usr/bin/env bash
# Joins hero-story/raw/clip1.mp4, clip2.mp4, clip3.mp4 into one sequence and writes
# WebP frames for the hero: 1600 px (desktop) and 800 px (mobile).
# Usage, from the repository root:  bash hero-story/scripts/extract-frames.sh [fps]
set -euo pipefail

HERE="$(cd "$(dirname "$0")/.." && pwd)"
RAW="$HERE/raw"
OUT="$HERE/hero-frames"
FPS="${1:-10}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

clips=()
for c in clip1 clip2 clip3; do
  f="$RAW/$c.mp4"
  [ -f "$f" ] || { echo "Missing $f"; exit 1; }
  clips+=("$f")
done

# Each clip starts on the previous clip's last frame, so drop the first frame
# of clips 2 and 3 to avoid a stutter at the joins.
i=0
for f in "${clips[@]}"; do
  i=$((i + 1))
  trim="select='gte(n\,1)',setpts=N/FRAME_RATE/TB"
  [ "$i" -eq 1 ] && trim="null"
  ffmpeg -loglevel error -y -i "$f" -an -vf "$trim,fps=$FPS,scale=1600:-2" -c:v libx264 -crf 14 -pix_fmt yuv420p "$TMP/part$i.mp4"
  echo "file '$TMP/part$i.mp4'" >> "$TMP/list.txt"
done
ffmpeg -loglevel error -y -f concat -safe 0 -i "$TMP/list.txt" -c copy "$TMP/joined.mp4"

rm -f "$OUT"/desktop/*.webp "$OUT"/mobile/*.webp
mkdir -p "$OUT/desktop" "$OUT/mobile"
ffmpeg -loglevel error -y -i "$TMP/joined.mp4" -vf "scale=1600:-2" -c:v libwebp -quality 78 "$OUT/desktop/f_%04d.webp"
ffmpeg -loglevel error -y -i "$TMP/joined.mp4" -vf "scale=800:-2" -c:v libwebp -quality 72 "$OUT/mobile/f_%04d.webp"

count=$(ls "$OUT/desktop" | wc -l)
echo "Wrote $count frames to $OUT. Set frames.count to $count in hero-config.js."
