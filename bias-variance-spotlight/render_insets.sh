#!/bin/sh
# Render the inset pictures (960x540 PNGs) used in the video's Summary and Beyond scenes.
set -e
cd "$(dirname "$0")"
export PATH="/Library/TeX/texbin:$PATH"
export PYTHONPATH="$(cd .. && pwd)"
mkdir -p insets
for s in InsetTooFew InsetTooMany; do
  ../.venv/bin/manim -s -r 960,540 blog_stills.py "$s" > /dev/null
  cp "media/images/blog_stills/${s}_ManimCE_v0.22.1.png" "insets/$s.png"
done
