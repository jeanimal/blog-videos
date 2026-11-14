# YouTube upload kit: Spotlight on the bias-variance trade-off

Everything to paste into YouTube Studio (studio.youtube.com → Create → Upload videos).

## Files

| What | File |
|---|---|
| Video | `../media/bias_variance_draft_1080p60.mp4` (7:39, 1080p60, ends with a 10-second series card) |
| Captions (exact narration text) | `captions_en.srt` |
| Thumbnail (1280×720) | `thumbnail.jpg` |

## Title

Spotlight on the bias-variance trade-off (Part 1: why big models shouldn't work)

(Shorter alternative: "Bias vs. variance: a spotlight analogy")

## Description

```
At the heart of the bias-variance trade-off is the equation Error² = bias² + variance. Most of us have seen it; few of us can picture why it's true. This short video builds one 3D picture to explain it: the truth is a sphere floating in the air, and a model that can only see two dimensions is its shadow on the floor. Every sample of data is a spotlight, casting a slightly different shadow.

In that picture, the equation falls straight out of the Pythagorean theorem. Then I change the number of parameters, from too few dimensions to too many, and show what happens to bias and variance, both in the spotlights and in real test error on the classic mtcars data set.

The result is an intuition for the bias-variance trade-off, and for why the success of hugely overparameterized models like deep neural nets was so surprising at first.

Part 1 of a series on why huge models (like deep neural nets) can avoid overfitting.
Next: How millions of parameters can avoid overfitting (double descent).

Chapters
0:00 The equation at the heart of the bias-variance trade-off
0:18 Is more data always better?
0:47 The plan
1:12 Fitting: more parameters always help
1:57 Predicting: the U-shaped curve
2:51 Two kinds of error: bias and variance
3:15 The spotlight analogy
4:02 Error² = bias² + variance
4:38 From shadows to estimates
4:48 Too few dimensions
5:22 Too many dimensions
5:53 The trade-off: bias² + variance, back in the spotlight
6:44 The mystery: more dimensions, zero bias
7:03 Beyond bias-variance

Blog post: https://medium.com/spotlight-on-machine-learning/the-bias-variance-trade-off-6e23ba19c92c
Data experiments (R): https://github.com/jeanimal/farewell_bias_variance

References
- T. Hastie, R. Tibshirani & J. Friedman, The Elements of Statistical Learning (Springer).
- M. Belkin, D. Hsu, S. Ma & S. Mandal (2019), Reconciling modern machine learning practice and the bias-variance trade-off. https://arxiv.org/abs/1812.11118

Animations made with Manim (manim.community). Narration uses a synthetic voice (Microsoft neural text-to-speech).

Follow: Bluesky @jeanimal.bsky.social · X @TheJeanimal

#machinelearning #statistics #biasvariance
```

## Tags

bias variance tradeoff, bias-variance, overfitting, underfitting, machine learning, statistics,
linear regression, sampling variance, model complexity, double descent, mtcars, manim

## Settings

- **Thumbnail:** upload `thumbnail.jpg`.
- **Playlist:** "Spotlight on Machine Learning" (matches the Medium publication and its logo).
  Add this video first.
- **Audience:** "No, it's not made for kids."
- **Altered or synthetic content:** answer **No**. The visuals are animations, the narrator is a
  generic synthetic voice (not a clone of anyone), and the narration never speaks as the author
  ("the author's GitHub", not "my GitHub"), so it can't be mistaken for a real person speaking.
  The description also says the voice is synthetic. Check the question's current wording when
  you upload.
- **Subtitles:** Subtitles → Add language → English → Upload file → "With timing" →
  `captions_en.srt`. This replaces the auto-captions that mishear "variance" as "variants".
- **Chapters:** turn on automatic chapters, or just keep the timestamps in the description
  (YouTube builds chapters from them).
- **Visibility:** consider Unlisted first to check it plays correctly with captions, then Public.
  You may also want to wait to make it public until Part 2 is ready, so the "Next" line works.
- **End screen:** the video ends with a 10-second series card (logo and "Next: How millions of
  parameters can avoid overfitting" on the left, the right half empty for this). In Studio →
  the video → Editor → End screen, add elements in the last 10 seconds on the right half:
  **Subscribe** and **Video** ("Best for viewer" for now; switch it to Part 2 once Part 2 is up).
