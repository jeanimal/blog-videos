# Plan: get video 3 ready for YouTube (written 2026-11-20, not started)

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

1. **Font.** Thin Computer Modern is hard for the user to read (memory: readable-fonts). Render one
   comparison frame with 3 options (CM Bright, Fira Sans + Fira Math, stroke-thickened CM, all with
   bigger minimum sizes) and let the user pick. Apply it to video 3 only, or to the whole series?
   (Videos 1 and 2 are done in CM; changing them means re-rendering both.)
2. **Overlap with video 2.** Video 3's `UCurve` and `DoubleDescent` scenes re-run an mtcars
   experiment that video 2 already shows, but with different settings (video 3: MAE, 15 and 7
   training rows; video 2: RMSE, 10 training rows). Options:
   - A (recommended): replace `UCurve` + most of `DoubleDescent` with a 20–30 s recap ("Last time:
     test error spikes at the threshold, then can fall again. Why exactly there?"), and keep
     `MovingSpike` as the key evidence that the threshold causes it.
   - B: keep both scenes but say plainly they use a smaller training set and a different error
     measure.
   Must still work for viewers who skip video 2 (the user wants each video standalone).
3. **The open question in `VIDEO_PLAN.md`:** keep the claim that the lines "tend to be nearly
   parallel right at the threshold" (standard ill-conditioning, not in the blog)?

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
