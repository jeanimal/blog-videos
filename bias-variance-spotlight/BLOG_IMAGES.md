# Images for the blog post

Advice for replacing the spotlight figure (made with the old jsfiddle/three.js code) in
"Spotlight on the bias-variance trade-off", and for other figures in the series.

## Recommendation: Manim stills made on purpose

Render blog images from the same Manim code as the video, but as dedicated still scenes rather
than frames grabbed from the video.

- **One source of truth.** The video and the blog show the same picture; fix one, fix both.
- **Sharp output.** `manim -s -qk scenes.py BlogSpotlight` renders a single 4K PNG of the
  scene's final frame.
- **Blog-specific compositions.** In the video, labels fade in and out with the narration. A
  still can show every label at once, with no slide title, cropped tightly, and with the camera
  at the best angle.
- **Optional light version.** Medium's page is white. Dark images on a white page look fine and
  match the videos, but a light-background variant is one setting away if you prefer it. Try both.
- **Short GIFs for motion.** For moments that need movement (spotlights appearing one by one,
  shadows snapping onto a line), render a few seconds as a GIF (`manim --format gif`). Keep them
  short and small so they load quickly.

### Suggested stills for this post

1. **The spotlight:** sphere, floor, overhead light, best shadow, red bias line, a dozen
   spotlights with their shadows, and the spread circle, all labeled.
2. **Error² = bias² + variance:** the right triangle (bias, sampling error, total error), with
   the formula beside it.
3. **Too few dimensions:** the one-line model, with longer bias and shadows squeezed onto the line.
4. **Too many dimensions:** the floating cloud of estimates around the sphere.
5. **The U curve** from the mtcars data, with "bias" and "sampling variance" labeled sides
   (replacing the redrawn Belkin et al. schematic, or alongside it).

## Alternatives considered

- **Matplotlib 3D:** easy, but looks dated and can't match the video's style.
- **Three.js / jsfiddle (what the post used):** interactive, which is its real advantage, but
  Medium can't embed it, so readers only see a static screenshot anyway.
- **Plotly:** interactive charts, same embedding problem on Medium.

If you ever want readers to drag the spotlight around themselves, that's the one thing Manim can't
do. It would be a separate interactive page linked from the post.

## Status

Built: `blog_stills.py` makes the stills below; `./render_stills.sh` renders them as
2400×1350 PNGs into `blog-images/` (committed, so they're on GitHub too):

1. `1-BlogSpotlight.png`: the whole analogy, every label shown
2. `2-BlogTriangle.png`: the right triangle, with the formula steps
3. `3-BlogTooFew.png`: the one-line model
4. `4-BlogTooMany.png`: the floating 3D estimates
5. `5-BlogUCurve.png`: the mtcars U curve with "bias" and "sampling variance" sides
6. `6-BlogDecomposition.png`: test error = bias² + variance + noise, on a simulation with a known
   truth (real data can't be split this way, since its truth is unknown)

Not built: a light-background variant and short GIFs. Ask if you want them.
