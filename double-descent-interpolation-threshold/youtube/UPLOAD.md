# YouTube upload kit: How double descent breaks the shackles of the interpolation threshold (Part 3)

Paste into YouTube Studio (studio.youtube.com → Create → Upload videos). Channel setup and how-tos
(end screens, pinned comments): `../../bias-variance-spotlight/youtube/CHANNEL_SETUP.md`. Overall
timing: `../../PUBLISHING_PLAN.md`.

Placeholders: `[PART1]`, `[PART2]` = the earlier videos' YouTube links.

## Files

| What | File |
|---|---|
| Video | `../media/double_descent_draft_1080p60.mp4` (10:43, 1080p60, ends with the series card) |
| Captions (exact narration text) | `captions_en.srt` |
| Thumbnail (1280×720) | `thumbnail.jpg` |

## Title

How double descent breaks the shackles of the interpolation threshold (Part 3)

Alternatives: "Why does test error spike at the interpolation threshold?" · "Double descent in
linear regression: why the spike, and how to escape it"

## Description

```
Many have heard of double descent in deep neural networks. The same phenomenon shows up in plain linear regression, and there we can see exactly why it happens.

Test error spikes right where the number of parameters equals the number of training rows: the interpolation threshold. This video reproduces that on the classic mtcars data set, moves the spike at will by changing the number of training rows, and then shows why. With exactly as many equations as unknowns, there is one exact solution, bound to follow the noise. With more equations, least squares balances the misses; with fewer, the point closest to the origin has the smallest weights. Finally: ridge regression, the cheap escape that tames the spike on any data set, while double descent is the expensive escape that only pays off on the right data.

Part 3 of a series on why huge models can avoid overfitting.
Part 1, Spotlight on the bias-variance trade-off: [PART1]
Part 2, How millions of parameters can avoid overfitting: [PART2]

Chapters
0:00 A puzzle: double descent in linear regression
0:34 The plan
1:04 The experiment: from the classic U to the conditions for double descent
2:26 Why six columns? The interpolation threshold
3:38 Moving the spike
4:21 Three cases: too many, exactly enough, too few equations
6:03 At the threshold, the weights blow up
6:50 The escape: charge for big weights
7:53 Ridge turns the shackles into springs
8:37 Ridge on the car data
9:15 What we learned

Data: the classic mtcars data set (32 cars) plus 20 columns of random noise. Each model is a plain linear regression trained on a few random cars with a random subset of the columns, and tested on the rest, averaged over 1,000 random splits. Error is root mean squared error (RMSE), like the earlier videos.

Blog post: https://medium.com/spotlight-on-machine-learning/how-double-descent-breaks-the-shackles-of-the-interpolation-threshold-5f5990dc02b2
Code: https://github.com/jeanimal/double_descent_dar

References
- Y. Dar, V. Muthukumar & R. G. Baraniuk (2021), A Farewell to the Bias-Variance Tradeoff? An Overview of the Theory of Overparameterized Machine Learning. https://arxiv.org/abs/2109.02355
- M. Belkin, D. Hsu, S. Ma & S. Mandal (2019), Reconciling modern machine learning practice and the bias-variance trade-off. https://arxiv.org/abs/1812.11118

Animations made with Manim (manim.community). Narration uses a synthetic voice (Microsoft neural text-to-speech).

Follow: Bluesky @jeanimal.bsky.social · X @TheJeanimal

#machinelearning #statistics #doubledescent
```

Before pasting, check:
- **Chapter times** match the 10:43 render of 2026-11-22. Recompute after any change (below).
- **Error measure:** the user will switch the post's figures and notebook to RMSE before this video
  is published (decided 2026-11-21), so no MAE note is needed in the description. If that slips,
  add: "The post's figures use mean absolute error; the curves have the same shape."

## Tags

double descent, interpolation threshold, linear regression, least squares, minimum norm,
pseudoinverse, ridge regression, regularization, overparameterization, overfitting,
bias variance tradeoff, machine learning, statistics, linear algebra, mtcars, manim

## Settings

- **Thumbnail:** `thumbnail.jpg` ("Why the spike?" with the open padlock).
- **Playlist:** "Spotlight on Machine Learning", after Part 2.
- **Audience:** not made for kids. **Altered or synthetic content:** No (as for Parts 1–2).
- **Subtitles:** English → Upload file → "With timing" → `captions_en.srt`.
- **End screen:** the last 10 s is the series card with the right half free: add Subscribe and a
  Video element pointing to Part 1 or the playlist.
- **Part 2's end screen:** point it here once this is public (Part 2's credits promise this video).
- **Pinned comment:** "Blog post: https://medium.com/spotlight-on-machine-learning/how-double-descent-breaks-the-shackles-of-the-interpolation-threshold-5f5990dc02b2 · Code: github.com/jeanimal/double_descent_dar"

## Recomputing chapters

From the repo root, after a 1080p render:

```sh
t=0; for n in Title ColdOpen Roadmap Setup DoubleDescent MovingSpike ThreeCases \
  Weights Ridge1D RidgeShackles RidgeData Conclusion; do
  d=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of csv=p=0 \
    double-descent-interpolation-threshold/media/videos/scenes/1080p60/$n.mp4)
  printf "%s %d:%02d\n" $n $((${t%.*}/60)) $((${t%.*}%60)); t=$(echo "$t+$d" | bc); done
```

Images: `../.venv/bin/manim -s -qh scenes.py Thumbnail` (scale to 1280×720), `-s -r 1200,675
scenes.py Thumbnail`, `-s -r 1080,1080 scenes.py SocialSquare`, from this folder with
`PYTHONPATH=..`.
