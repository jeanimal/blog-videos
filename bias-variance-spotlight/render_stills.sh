#!/bin/sh
# Render the blog stills (2400x1350 PNGs) and copy them into blog-images/.
set -e
cd "$(dirname "$0")"
export PATH="/Library/TeX/texbin:$PATH"
export PYTHONPATH="$(cd .. && pwd)"
mkdir -p blog-images
i=1
for s in BlogSpotlight BlogTriangle BlogTooFew BlogTooMany BlogUCurve BlogDecomposition; do
  ../.venv/bin/manim -s -r 2400,1350 blog_stills.py "$s" > /dev/null
  cp "media/images/blog_stills/${s}_ManimCE_v0.22.1.png" "blog-images/$i-$s.png"
  echo "blog-images/$i-$s.png"
  i=$((i + 1))
done
