# Plan: get video 3 ready for YouTube (written 2026-11-20; DONE: draft 6 approved for upload 2026-11-20)

Video 3, "How double descent breaks the shackles of the interpolation threshold", is at draft 4
(GitHub release `double-descent-draft-4`, 2026-11-09). It predates the shared `common/` code and the
conventions built for videos 1 and 2. This plan brings it up to the same standard. **Execute only
when the user says they're back;** stop at each "Decision" for the user.

## What video 2 now promises

Video 2 ends with: *"In the next video: deeper intuition on why the spike happens exactly at the
interpolation threshold."* Its "Why it works" slide points at the spike with "Why exactly here?
(next video)", and says "The next video shows why, with linear algebra." Video 3's opening must pick
up exactly that question.

## Phase 0: decisions to ask for first (one short message)

1. **Font: decided 2026-11-20.** Same as videos 1 and 2 (Computer Modern via `common/`), for
   consistency. (A 5-font comparison is in `font_compare.py` if ever needed.)
2. **Overlap with video 2: decided 2026-11-20.** No recap (each video must stand alone). Each video
   keeps its own experiment but leans into its own question: video 2 = does the kind of data matter
   (well- vs. mis-specified); video 3 = where exactly is the spike (it moves with the number of
   training rows). In video 3, trim the `UCurve` walkthrough (~1.5 min) to a quick setup and make
   `MovingSpike` the main event.
2b. **Error metric (recommended, awaiting the user's OK):** switch video 3 from MAE to RMSE, so the
   whole series uses one measure that matches least squares and Error² = bias² + variance. The
   user's notebook (`double_descent_dar/double_descent_mtcars_reg.ipynb`) sets
   `metric = mean_absolute_error` while its text says "root mean squared metric"; the R code behind
   videos 1–2 uses RMSE. Re-run `simulate.py` with RMSE, cap axes with off-chart arrows. Add a blog
   errata note (uncomment `root_mean_squared_error` and re-run the figures).
3. **The open question in `VIDEO_PLAN.md`:** keep the claim that the lines "tend to be nearly
   parallel right at the threshold" (standard ill-conditioning, not in the blog)?

## Progress

- 2026-11-20 `ThreeCases` reworked: title "Three cases: too many, exactly enough, too few equations";
  unknowns are weights w₁, w₂; least squares shown as springs (new even triangle of lines so the
  springs are visible; left-panel noise reduced so its point "barely moves" as narrated); middle
  caption "exactly one solution / forced to fit the noise"; payoff "Those are the shackles: one
  exact solution, doomed to follow the noise."; "as they often are right at the threshold";
  captions now clear of the caption zone. Blog images in `blog-images/`.
- 2026-11-20 switched to RMSE (user's OK): `simulate.py` re-run; same shapes, values about 25%
  higher, spikes in the same places; axis caps raised (55 to 70; zooms 12 to 14); y-axes say
  "Test error (RMSE, mpg)". The user will update the blog figures and notebook. Mention in the
  description: "The video measures error as RMSE; the post's figures use MAE." (until updated).

- 2026-11-20 draft 5 (11:23): opening trimmed (compact Setup replaces the U-curve walkthrough, two
  experiments, predict beat on the moving spike), title card with the open-padlock spike, cold open
  names linear regression, spike dots blue; weights named w / w₁, w₂ throughout; ridge motivated by
  the blown-up weights; new `RidgeShackles` scene (Ridge2D cut); direct labels; caption-safe
  layouts; series end card; shared voice and join (exact-text captions); thumbnail, social images,
  clip, `youtube/UPLOAD.md`, `social/SOCIAL.md`. Released as `double-descent-draft-5`.

- 2026-11-20 draft 6 (9:39): cut the two drill-down scenes (Underparameterized, Overparameterized);
  their slide-along-the-line + growing-circle animation moved into the three cases' right panel;
  red ring marks the crossing in the ridge-springs scene; padlock in the recap's panel 3;
  "Inspired by" Dar et al. on the last slide. Released as `double-descent-draft-6`.
- 2026-11-23 draft 14 (13:18), **approved for upload**: the opening recaps video 2's lead-in in pictures
  (schematic U, AlexNet to scale, the mtcars curve) and states this video's question (why the spike
  sits there, how to escape it); Escape 1 rewritten as a pyramid (main point: not forced to fit the
  noise; regression's closest-to-origin rule alone gives double descent on the right data; AlexNet
  as the same idea); green "Prediction n confirmed" banners; noise beat trimmed (no case-3 repeat,
  no "no noise, no spike"); "M T cars" spoken; padlock fade fixed. Released as `double-descent-draft-14`.
- 2026-11-24 draft 15 (13:19), **approved for upload**: "companion video" instead of "previous video" (no viewing order
  assumed); its note now reads "which data sets let more parameters bring test error back down"; spring footnote on two even lines. Released as `double-descent-draft-15`.

## Phase 1: open feedback from `VIDEO_PLAN.md` (2026-10-29)

1. **Visible shackles** in `ThreeCases`: springs (least squares), shackles (exact solution), bead
   on a wire (minimum norm); ridge as an extra spring to the origin that turns the shackles into
   springs (memory: intuition-animations).
2. **Motivate ridge before its formula:** start from `Weights` (huge weights at the threshold), so
   "charge for big weights" is the obvious next idea; then ridge in the shackled panel, then on the
   data. Shrink or cut `Ridge2D`.
3. **Unknowns are weights:** rename x, y to w₁, w₂ in ThreeCases, Underparameterized,
   Overparameterized, Ridge1D, Ridge2D; axes "weight 1", "weight 2"; titles "weight space" vs.
   "error vs. columns" (memory: label-what-is-plotted).

## Phase 2: move onto `common/` and series conventions

1. Use `common.style.BlogScene`, `T()`, `slide_title`, `error_axes` (with fine ticks where
   counting matters), `CAPTION_SAFE_BOTTOM`, `end_card`; `common.voice` (the cached-bookmark fix);
   `common.join` (padded audio, merged exact-text `.srt`, embedded subtitle track). Retire the local
   `edge_tts_service.py` and `join.py`; `render.sh` like video 2's.
2. **Captions:** keep all text above y = −2.7 (fix e.g. the `Weights` line at the bottom edge).
3. **Direct labels**, no legends (`UCurve` uses one).
4. **Third-person narration**; no byline on the title card (video 2 dropped it); no "my".
5. **Errata guardrails** (CLAUDE.md, `blog-errata.md`): minimum-L2 solution of 10 = 2w₁ + 4w₂ is
   (1, 2); Fig 8 numbers (RSS 0.25, ridge 4.7625, optimum ≈ (0.952, 1.905)); spike at rows − 1
   columns because of the intercept. Grep the narration for each.
6. **Pacing lessons from video 2:** question first, pause, then answer (never print question and
   answer together); dots/points appear one at a time when they are measurements; no long waits on
   empty axes; silent footnotes for caveats that would interrupt the flow.
7. **End card:** series card; this is the last video so far, so point back to Parts 1 and 2 (or
   "more coming"); right half free for YouTube end-screen elements.

## Phase 3: assets

1. **Thumbnail** (1280×720) in the series style (black, big two-line hook, one picture). Idea: the
   spike with a padlock or shackle at the threshold: "Why the spike?" / "shackled at the threshold".
   Also `SocialSquare` and the 1200×675 landscape.
2. `youtube/UPLOAD.md` (title, description with chapters from scene lengths, references, tags,
   settings) and `social/SOCIAL.md` (posts, alt text, a clip, timing: about a week after Part 2),
   modeled on video 2's.
3. `README.md` folder index; `CLAUDE.md` status.

## Phase 4: review and release

1. Low-res contact sheet of every scene; fix overlaps.
2. 1080p render; check frames; update chapters, captions, clip.
3. Push; new GitHub release `double-descent-draft-5` with video, captions, thumbnail, images, clip.
4. User reviews; iterate; then YouTube (Unlisted first) per `PUBLISHING_PLAN.md`.

## Estimate

Phase 0: one message. Phases 1–2: the bulk (several render-review rounds). Phases 3–4: about the
same effort as video 2's kit. Keep the Mac awake (`caffeinate`) during long renders.

## Decided 2026-11-22: keep the original title (memorable); the recap now says double descent is one escape, expensive and only on the right data

(Earlier deliberation, for the record:)

The current title, "How double descent breaks the shackles of the interpolation threshold", reads
as if double descent (the curve) caused the escape, and it doesn't mention the spike the video is
built around. Shortlist the user likes:
1. "Double descent: why the spike?" (short; matches the thumbnail)
2. "Why double descent spikes at the interpolation threshold" (clear, searchable)
4. "Double descent: the spike, the shackles, and the escape" (the story in three beats)
Recommendation was 1 for the title card and 2 for the YouTube title (one per place is fine).

When decided, change and re-render together with the new experiment scene (committed, not yet
rendered): video 3's `Title` scene (on screen and spoken), video 2's `Credits` end card ("Next: …"),
video 2's `UPLOAD.md` "Next" line, video 3's `UPLOAD.md` title and `SOCIAL.md` posts, the GitHub
release titles. Then full renders of both videos and new releases.
