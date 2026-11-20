#!/bin/sh
# Render every scene in order and join them into one video (plus merged exact-text captions).
# Usage: ./render.sh [ql|qm|qh]   (default ql = 480p draft)
set -e
cd "$(dirname "$0")"
Q="${1:-ql}"
export PATH="/Library/TeX/texbin:$PATH"
export PYTHONPATH="$(cd .. && pwd)"
SCENES=$(../.venv/bin/python -c "import scenes; print(' '.join(c.__name__ for c in scenes.SCENE_ORDER))")
../.venv/bin/manim "-$Q" scenes.py $SCENES
case "$Q" in ql) DIR=480p15;; qm) DIR=720p30;; qh) DIR=1080p60;; qk) DIR=2160p60;; esac
cd .. && .venv/bin/python -m common.join double-descent-interpolation-threshold "$DIR" double_descent_draft
