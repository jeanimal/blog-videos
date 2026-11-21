# Social media kit: How millions of parameters can avoid overfitting (Part 2)

Replace `[VIDEO]` with this video's YouTube link and `[PART1]` with Part 1's. (The blog link is filled in.)
## When (from `../../PUBLISHING_PLAN.md`)

Both videos go public the same day; the announcements are spread out:

| Day | What |
|---|---|
| 1 | Part 1 posts (`../../bias-variance-spotlight/social/SOCIAL.md`) |
| 3–4 | Part 1's YouTube Short |
| ~7 | **Part 2 posts (this file)**, with the AlexNet clip |
| ~10 | Part 2's Short, if made (see the end of this file) |
| Later | Reply to comments; "Updated version" note on the 2022 videos |

## Files

| File | Use |
|---|---|
| `square_1080.jpg` | LinkedIn, Facebook and Instagram feeds (1:1) |
| `landscape_1200x675.jpg` | X, Bluesky, Threads, Mastodon (16:9) |
| `clip_alexnet.mp4` | 42-second clip, "What happens far past the threshold?" through the to-scale AlexNet strip, "won by a wide margin" and the silent dropout footnote. Native video for LinkedIn, X, Bluesky, Facebook (not in git: on the GitHub release, or re-cut it; see below) |
| `clip_alexnet.srt` | Captions for the clip |
| `../youtube/thumbnail.jpg` | The YouTube thumbnail, if you prefer it |

**Alt text** for the images:
> A chart of test error against number of parameters. Blue dots form a U that shoots up at a red
> dashed line, the interpolation threshold. Past the line, purple dots come back down, lower and
> lower: a second descent. Title: "More parameters, less error?"

**Alt text** for the clip (where platforms ask):
> An animation: a small neural network grows layers while a grid of parameters widens. The grid
> then morphs into a thin yellow strip drawn to scale for AlexNet: 1.2 million training images
> tall, 60 million parameters wide, fifty times wider than tall. Text: "believed: doomed to
> overfit. result: won by a wide margin."

**Native video vs. a link:** as for Part 1, post the clip natively with captions and put the
YouTube link in the text or the first comment. The clip ends on a cliffhanger ("won by a wide
margin"), which is the hook to click through for the why.

## LinkedIn

> Classical statistics says a model with more parameters than training examples should overfit.
>
> In 2012, AlexNet had 60 million parameters and 1.2 million training images: fifty times more
> parameters than examples. It won ImageNet by a wide margin.
>
> Part 2 of my animated series explains what's going on, and the twist: you don't need neural
> nets to see it. "Double descent" shows up in plain linear regression too.
>
> • Past the interpolation threshold, test error can come back down
> • It depends on the data: more parameters help most when the features are mis-specified,
>   many weak signals that each carry a different piece of the picture
> • Real data (mtcars), and practical advice without the math
>
> 8 minutes: [VIDEO]
> Part 1 (the bias-variance trade-off, with spotlights): [PART1]
> Blog post: https://medium.com/spotlight-on-machine-learning/technical-even-linear-regression-can-escape-the-bias-variance-tradeoff-263abe6acb1c
>
> #MachineLearning #DeepLearning #Statistics #DataScience

## X (thread)

1. > Theory said: past the interpolation threshold, more parameters = more overfitting.
   > AlexNet (2012): 50× more parameters than training examples. Won by a wide margin.
   > Part 2 of my animated series on why 🧵 [clip] [VIDEO]
2. > The answer starts with "double descent": past the threshold, test error can come back down.
   > And it's not special to neural nets. It shows up in plain linear regression.
3. > It depends on the data. Curated features (a few strong signals): stay small.
   > A grab bag of weak signals (logs, telemetry): go big.
   > Why it works, on real data: [VIDEO]  Blog: https://medium.com/spotlight-on-machine-learning/technical-even-linear-regression-can-escape-the-bias-variance-tradeoff-263abe6acb1c

## Facebook

> Part 2 of my machine learning video series is up. Statistics says huge models should
> memorize their training data and fail on anything new. Deep learning did it anyway and won. This
> one explains "double descent", when piling on parameters helps, even in simple linear
> regression, and when it doesn't. 8 minutes: [VIDEO]

## Bluesky / Threads / Mastodon (short)

> More parameters, less error? Theory says no: past the interpolation threshold, models overfit.
> AlexNet had 50× more parameters than training examples and won anyway. Part 2 of my animated
> series: double descent, even in linear regression. [VIDEO]

## Reusing Part 1

In Part 1's threads, reply with Part 2's link on day 7 ("Part 2 is up: …"), and pin the Part 2
post. On LinkedIn, Part 2's post can start "Last week: the bias-variance trade-off. This week:
why huge models break it."

## Re-cutting the clip

From `millions-of-parameters-misspecified-features/`, after a 1080p render. The clip runs from the
question at the end of "The classical bias-variance trade-off" (68.13 s) to the end of the AlexNet
scene (Title + ClassicalPicture + DeepNets lengths, minus 0.1 s; 110.42 s in the 2026-11-21
render). Captions are sliced from `../youtube/captions_en.srt` with the same offsets.

```sh
ffmpeg -ss 68.13 -to 110.42 -i media/millions_of_parameters_draft_1080p60.mp4 -map 0:v -map 0:a \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -af "afade=t=out:st=41.89:d=0.4" \
  -movflags +faststart social/clip_alexnet.mp4
```

## Possible Short (not made yet)

The AlexNet strip suits a vertical Short: on a phone, the strip can run **up** the screen, 50
times taller than wide, with the tiny red "parameters = examples" square at the bottom. Roughly
45–60 s: the classical U and "what happens far past the threshold?" → the small net grows → the
grid becomes the strip, rising up the screen → "doomed to overfit… won by a wide margin" → "Why?
Full video on the channel." It would need its own vertical scenes (like Part 1's `shorts.py`).
