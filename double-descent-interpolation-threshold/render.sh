#!/bin/sh
# Render every scene in order and join them into one video.
# Usage: ./render.sh [ql|qm|qh]   (default ql = 480p draft)
set -e
cd "$(dirname "$0")"
Q="${1:-ql}"
export PATH="/Library/TeX/texbin:$PATH"
SCENES=$(../.venv/bin/python -c "import scenes; print(' '.join(c.__name__ for c in scenes.SCENE_ORDER))")
../.venv/bin/manim "-$Q" scenes.py $SCENES
case "$Q" in ql) DIR=480p15;; qm) DIR=720p30;; qh) DIR=1080p60;; qk) DIR=2160p60;; esac
OUT=media/videos/scenes/$DIR
: > "$OUT/list.txt"
for s in $SCENES; do echo "file '$s.mp4'" >> "$OUT/list.txt"; done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$OUT/list.txt" -c copy "media/double_descent_draft_$DIR.mp4"
echo "Wrote media/double_descent_draft_$DIR.mp4"
