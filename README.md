# blog-videos

3Blue1Brown-style videos made with [Manim](https://www.manim.community/) from my Medium blog posts, with generated voiceover.

## Videos

A series, meant to be watched in this order:

| # | Folder | Blog post |
|---|---|---|
| 1 | `bias-variance-spotlight/` | Spotlight on the bias-variance trade-off |
| 2 | `millions-of-parameters-misspecified-features/` | How millions of parameters can avoid overfitting |
| 3 | `double-descent-interpolation-threshold/` | How double descent breaks the shackles of the interpolation threshold |

`common/` holds shared code for videos 1 and 2 (voice, slide style, scene joining); video 3
predates it and has its own copies. Videos 1 and 2 render with `./render.sh [ql|qh]` in their
folders.

## Setup (macOS)

System tools:

```sh
brew install ffmpeg sox
brew install --cask basictex
sudo tlmgr update --self
sudo tlmgr install standalone preview doublestroke relsize fundus-calligra wasysym physics dvisvgm rsfs wasy cm-super
```

Python environment (Python 3.13):

```sh
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Rendering

Each video folder has `scenes.py` (one Manim scene per section) and `render.sh`, which renders
every scene and joins them into `media/double_descent_draft_<quality>.mp4`:

```sh
cd double-descent-interpolation-threshold
./render.sh ql                              # fast 480p draft
./render.sh qh                              # 1080p60
../.venv/bin/manim -ql scenes.py UCurve     # one scene
```

Output goes to `media/` (not checked in). Draft voiceovers use gTTS, which needs an internet connection.
