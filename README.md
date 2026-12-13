# Spotlight on Machine Learning: the videos

Animated explainers, in the style of 3Blue1Brown and made with [Manim](https://www.manim.community/),
based on my Medium series *Spotlight on Machine Learning*. A series of three, from the bias-variance
trade-off to double descent:

1. **Bias-variance visualization** (*Spotlight on the bias-variance trade-off*):
   https://youtu.be/fuLYEK87NQs
2. **Millions of parameters:** how data structure sometimes does or does not enable double descent:
   https://youtu.be/s0OxgbobVQI
3. **How double descent breaks the shackles of the interpolation threshold** (the most technical):
   https://youtu.be/SqEL2rTCXzg

Videos 2 and 3 are companions: video 2 is about the *data* (which data sets get a second descent),
video 3 about the *fitting* (why the spike sits exactly at the interpolation threshold, and how to
escape it). They can be watched in either order.

Curious how these were made? See [How I made these videos](MAKING_OF.md): Claude Code wrote
almost all of the code, and the page covers the prompts, the number of iterations, and the cost in
tokens.

## What's here

| Folder | What |
|---|---|
| `bias-variance-spotlight/` | Video 1: scenes, simulations, data, blog stills, the vertical Short |
| `millions-of-parameters-misspecified-features/` | Video 2 |
| `double-descent-interpolation-threshold/` | Video 3, plus `springs-derivation.md` (why least squares is a set of springs in weight space) |
| `common/` | Shared code: the voice (`voice.py`), slide style (`style.py`), joining scenes into one video with captions (`join.py`), and the series logo (`brand/`) |

In each video folder, `scenes.py` has one Manim scene per section, in `SCENE_ORDER`; `simulate.py`
regenerates the data the plots use (`data/*.csv`), and `render.sh` renders and joins the video.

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

From a video folder:

```sh
cd double-descent-interpolation-threshold
./render.sh ql                                   # fast 480p draft of the whole video
./render.sh qh                                   # 1080p60
PYTHONPATH=.. ../.venv/bin/manim -ql scenes.py ThreeCases   # one scene
```

Output goes to `media/` (not checked in): the joined video, plus an `.srt` caption file with the
exact narration text.

The narration uses Microsoft's neural text-to-speech through the `edge-tts` package (no API key, but
it sends the narration text to Microsoft's service, so rendering needs an internet connection). The
audio is cached, so re-renders only fetch new or changed sentences.

## License

Code: MIT. Videos, images and text: CC BY 4.0. The series logo and banner are not covered. See
[LICENSE](LICENSE).
