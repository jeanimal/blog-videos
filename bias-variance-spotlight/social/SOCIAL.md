# Social media kit: Spotlight on the bias-variance trade-off

Replace `[VIDEO]` with the YouTube link.

## Files

| File | Use |
|---|---|
| `square_1080.jpg` | LinkedIn, Facebook and Instagram feeds (1:1) |
| `landscape_1200x675.jpg` | X, Bluesky, Threads, Mastodon (16:9) |
| `clip_spotlight.mp4` | 46-second clip of the spotlight analogy, for posting as native video (not in git: download it from the GitHub release, or re-cut it; see below) |
| `clip_spotlight.srt` | Captions for the clip (LinkedIn and Facebook let you upload them) |
| `short_spotlight_vertical.mp4` | 88-second vertical (1080×1920) YouTube Short, also fine for Instagram Reels and TikTok (not in git: on the GitHub release; source is `../shorts.py`) |
| `short_spotlight_vertical.srt` | Captions for the Short |
| `../youtube/thumbnail.jpg` | The YouTube thumbnail, if you prefer it |

**Alt text** (paste into each platform's image description field):
> A 3D animation: a blue sphere floats above a grid floor. Yellow spotlights on the ceiling each
> cast an orange shadow of the sphere onto the floor. A red line shows the sphere's height above
> the white shadow directly beneath it. Title: "Bias vs. Variance: a spotlight analogy."

**Native video vs. a link:** feeds tend to show native video (uploaded to the platform) more
than outside links, and clips autoplay muted, so captions matter. A common pattern: post the
clip with captions, and put the YouTube link in the post text or the first comment.

## LinkedIn

> Why isn't more data always better?
>
> I made a short animated video explaining the bias-variance trade-off, based on my Medium post.
> The heart of it is a spotlight analogy: the truth is a sphere floating in the air, your model
> can only report a shadow on the floor, and every sample of data is a spotlight that casts its
> own shadow.
>
> • Bias: how far even the best shadow is from the sphere
> • Sampling variance: how much the shadows scatter from sample to sample
> • Too few parameters → bias. Too many → variance.
>
> It also uses real data (the classic mtcars set) to show the U-shaped test-error curve, and ends
> on a puzzle: deep neural nets have millions of parameters and still predict well. That's
> Part 2 of the series.
>
> 6 minutes: [VIDEO]
> Blog post: https://medium.com/spotlight-on-machine-learning/the-bias-variance-trade-off-6e23ba19c92c
>
> #MachineLearning #Statistics #DataScience

## X (thread)

1. > Why isn't more data always better? A 6-minute animated explainer of the bias-variance
   > trade-off, with a 3D spotlight analogy 🔦 [VIDEO]
2. > The truth is a sphere floating in the air. Your model can only report a shadow on the floor.
   > Each sample of data is a spotlight casting its own shadow.
   > Bias = how high the sphere floats above the best shadow.
   > Variance = how much the shadows scatter.
3. > Too few parameters: more bias. Too many: more variance. The best model sits in between…
   > which is why deep nets with millions of parameters are such a puzzle. That's Part 2.
   > Blog post: https://medium.com/spotlight-on-machine-learning/the-bias-variance-trade-off-6e23ba19c92c

## Facebook

> I've started turning my machine learning blog posts into animated videos. First up: the
> bias-variance trade-off, explained with spotlights, a floating sphere, and its shadows. If
> you've ever wondered why "just add more variables" can make a model worse, this is for you.
> 6 minutes: [VIDEO]

## Bluesky / Threads / Mastodon (short)

> Why isn't more data always better? A short animated explainer of the bias-variance trade-off:
> the truth is a floating sphere, models are its shadows, and every data sample is a spotlight. 🔦
> [VIDEO]

## YouTube Short

Upload `short_spotlight_vertical.mp4` from the YouTube app or Studio; anything vertical and under
3 minutes becomes a Short automatically. Add the captions file under Subtitles, and in the Short's
settings, link the full video as the "related video" so viewers can tap through to it.

- **Title:** Spotlight on the bias-variance trade-off #shorts
- **Description:** Error² = bias² + variance is well known among ML engineers, but rarely
  intuitive. Here's a picture of it, with spotlights and a floating sphere. Full video: [VIDEO]

### How to post it

**From your computer (YouTube Studio):** studio.youtube.com → Create → Upload videos → drag in the
file. YouTube treats any vertical or square video under 3 minutes as a Short automatically. On
Details: title and description (above), playlist "Spotlight on Machine Learning", "not made for
kids", and "Related video" → the full video if the field is offered (otherwise set it later in the
phone app). On the Subtitles step, add English and upload `short_spotlight_vertical.srt` "with
timing". Then Public or Schedule.

**From your phone (YouTube app):** AirDrop the file to the phone → tap + → Short → Upload → pick
the video → Next → title, visibility, Related video → you choose the cover by picking a frame
(custom thumbnail uploads are limited for Shorts).

**When:** after the full video is public, since the Short ends with "Full video on the channel"
and the related-video link needs a published video. Publish it Public (unlisted Shorts don't
appear in the Shorts feed).

Re-render: `PYTHONPATH=.. ../.venv/bin/manim --config_file shorts.cfg shorts.py SpotlightShort`
(from `bias-variance-spotlight/`; `shorts.cfg` sets the 9:16 frame).

## Your accounts

- Bluesky: **@jeanimal.bsky.social**
- X: **@TheJeanimal** (https://x.com/TheJeanimal)

Both have been quiet a while, which is fine: a new series is a natural restart. Before the first
post, refresh the profile picture (your logo works well) and the bio, e.g. "Visual explainers of
machine learning and statistics. Videos: youtube.com/@jeanimality · Blog: Spotlight on Machine
Learning (Medium)". Pin the first series post on each account.

## Timing

- Post when the video goes public, not while it's unlisted.
- Reuse the clip and images when Part 2 comes out ("Part 1 recap"), and link back from Part 2's
  posts.
- Add the video to the top of the Medium post too (Medium turns a YouTube link on its own line
  into an embedded player).

## Re-cutting the clip

From `bias-variance-spotlight/`, after a 1080p render (3:03.5 to 3:47.6, "Suppose we're trying to
locate a sphere…" through "…is the sampling variance."):

```sh
ffmpeg -ss 183.5 -to 227.6 -i media/bias_variance_draft_1080p60.mp4 -map 0:v -map 0:a \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart social/clip_spotlight.mp4
```
