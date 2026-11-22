# Social media kit: How double descent breaks the shackles of the interpolation threshold (Part 3)

Replace `[VIDEO]` with this video's YouTube link and `[PART2]` with
Part 2's link.

## When

About a week after Part 2's announcement (see `../../PUBLISHING_PLAN.md`), or whenever Part 3 goes
public. Reply to the Part 2 posts with the link, too.

## Files

| File | Use |
|---|---|
| `square_1080.jpg` | LinkedIn, Facebook, Instagram (1:1) |
| `landscape_1200x675.jpg` | X, Bluesky, Threads, Mastodon (16:9) |
| `clip_shackles.mp4` | 45-second clip: the three cases with noise (springs, shackles, circle), ending on "one exact solution, bound to follow the noise". Not in git: on the GitHub release, or re-cut it (below) |
| `clip_shackles.srt` | Captions for the clip |
| `../blog-images/three_cases_noise.gif` | A 12-second loop of the same idea, for the blog or a reply |

**Alt text (images):** A chart of test error against number of columns: blue dots rise to a spike
at a red dashed line, then fall again. An open red padlock sits on top of the spike. Text: "Why
the spike?"

**Alt text (clip):** Three panels of lines in the plane of two weights, wobbling with noise. Left:
a yellow point held by three springs barely moves. Middle: two nearly parallel lines cross at a
red point with a padlock; it swings far back and forth. Right: a circle from the origin touches
one line at a yellow point that barely moves.

## LinkedIn

> Why does test error spike exactly when a model has as many parameters as training examples?
>
> Part 3 of my animated series answers it with nothing fancier than linear regression and two
> unknowns:
>
> • More equations than unknowns: least squares balances the misses, like springs
> • Exactly as many: one solution, bound to follow the noise (the "shackles")
> • Fewer: pick the smallest weights, the point closest to the origin
>
> On real data (mtcars), the spike moves exactly where the algebra says it should. And ridge
> regression turns the shackles back into springs.
>
> 11 minutes: [VIDEO]
> Blog post: https://medium.com/spotlight-on-machine-learning/how-double-descent-breaks-the-shackles-of-the-interpolation-threshold-5f5990dc02b2
>
> #MachineLearning #Statistics #DataScience

## X (thread)

1. > Why does test error spike at the interpolation threshold? It's algebra-class simple:
   > N equations in N unknowns have exactly one solution, and it's bound to follow the noise. 🧵
   > [clip] [VIDEO]
2. > With more equations, least squares balances the misses. With more unknowns, pick the
   > smallest weights. Only "exactly enough" has no freedom at all.
3. > On real data the spike moves exactly where predicted, and ridge regression removes it.
   > Part 3 of the series. Blog: https://medium.com/spotlight-on-machine-learning/how-double-descent-breaks-the-shackles-of-the-interpolation-threshold-5f5990dc02b2

## Bluesky / Threads / Mastodon (short)

> Why does test error spike when parameters = training examples? One exact solution, bound to
> follow the noise. Part 3 of my animated series, with springs, shackles and linear regression.
> [VIDEO]

## Re-cutting the clip

From this folder, after a 1080p render: from "Now add noise" (318.81 s in the 2026-11-21 render) to
the end of `ThreeCases` (363.50 s). Captions are sliced from `../youtube/captions_en.srt` with the
same offsets.

```sh
ffmpeg -ss 318.81 -to 363.50 -i media/double_descent_draft_1080p60.mp4 -map 0:v -map 0:a \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -af "afade=t=out:st=44.29:d=0.4" \
  -movflags +faststart social/clip_shackles.mp4
```
