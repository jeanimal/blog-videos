# blog-videos

3Blue1Brown-style videos made with [Manim](https://www.manim.community/) from my Medium blog posts, with generated voiceover.

## Videos

| Folder | Blog post |
|---|---|
| `double-descent-interpolation-threshold/` | How double descent breaks the shackles of the interpolation threshold |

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

```sh
cd double-descent-interpolation-threshold
../.venv/bin/manim -ql scene.py SceneName   # fast low-quality draft
../.venv/bin/manim -qh scene.py SceneName   # 1080p
```

Output goes to `media/` (not checked in). Draft voiceovers use gTTS, which needs an internet connection.
