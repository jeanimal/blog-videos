# blog-videos

3Blue1Brown-style Manim videos made from my Medium blog posts, with generated voiceover. Finished videos go on my YouTube account. Code lives in the **private** GitHub repo `jeanimal/blog-videos` (https://github.com/jeanimal/blog-videos).

## Layout
- One folder per video, named specifically (I have several double-descent posts).
- First video: `double-descent-interpolation-threshold/`, from the post "How double descent breaks the shackles of the interpolation threshold". Source PDF: `~/Downloads/Blog 14_ How double descent breaks the shackles of the interpolation threshold - Google Docs.pdf`

## Environment
- macOS 27.2, Homebrew 7.0.11, Command Line Tools 27.0, ffmpeg 9.0.2, sox (manim-voiceover warns without it).
- `.venv/`: Python 3.13, manim 0.22.1, manim-voiceover[gtts] 0.4.0. A gTTS voiceover test render worked after the upgrade.
- Voiceover: gTTS sounded robotic. Now using edge-tts (Microsoft neural voices, no key; custom service in `edge_tts_service.py`, supports bookmarks). OpenAI/ElevenLabs would need an API key (none set up).
- BasicTeX (TeX Live 2026) plus the extra tlmgr packages Manim needs (list in README). MathTex + gTTS test render worked 2026-10-28.
- Leave the old venv at `~/PycharmProjects/manimSphere/.venv` alone (it was painful to set up).

## Status (2026-11-13)
Environment fully working (macOS 27, brew, ffmpeg, sox, BasicTeX + packages, venv). Repo created 2026-10-28.
Series of three videos (see README):
1. `bias-variance-spotlight/`: draft 2, approved for YouTube but not uploaded yet (as of 2026-11-13). Latest render (7:35, 2026-11-14) has a cold open (spotlight preview + the equation at the heart of the trade-off), a Summary that links the U back to inset spotlight pictures (one-line model = high bias; 3D model = zero bias, high variance), a "mystery" beat (zero bias, so more dimensions should only add variance; neural nets deliberately not mentioned, save for video 2), plus cone lamps, true computed shadows on a smaller ball, center dots only when measuring (spread circle, triangle), a "From shadows to estimates" handoff, slower too-few/too-many beats with readouts, the series end card (black logo), and third-person narration. Also: an 88 s vertical Short (`shorts.py`), a 46 s social clip, thumbnail, social images, blog stills, upload kit (`youtube/`), channel setup and social kit. The user is reviewing the slower dimension beats. Everything is on GitHub release `bias-variance-draft-2`. Folder guide: `bias-variance-spotlight/README.md`.
2. `millions-of-parameters-misspecified-features/`: draft 7 (9:31) on GitHub release `millions-of-parameters-draft-7` (2026-11-26: mtcars introduced with a table; "built for explaining" note with the U's sweet spot; Dar quote on screen; "companion video" wording, never "next"; the diluted-mtcars note at the end). **Draft 7 approved for YouTube upload (2026-11-26); the user will re-upload.**, after several review rounds plus a friend's review (AlexNet facts checked against the paper). Upload kit in `youtube/UPLOAD.md` (chapters current), social kit in `social/SOCIAL.md`, decisions in `REVISION_PLAN.md`. Not yet on YouTube; `[POST]`/`[PART1]` links still to fill in. Possible later: a vertical Short of the AlexNet strip.
3. `double-descent-interpolation-threshold/`: draft 17 (13:14) on GitHub release `double-descent-draft-17` (2026-11-27; bridge "algebra vs statistics", why-there questions before the plan, "to build intuition", threshold line on "as predicted"; storyboard in `STORYBOARD_V2.md`: the irony intro with a glyph grid (algebra vs statistics names), weight space, three cases where test error = gaps to new data, Escape 1 with the explain-or-predict slide and an image-model p/N table, Escape 2 ridge, real data with two confirmed predictions; mtcars history and well-specified material moved to video 2). **Draft 17 approved for YouTube upload (2026-11-27); not uploaded yet. The user will switch the blog post's figures and notebook to RMSE before publishing it.**: now on `common/` (voice, join, end card), RMSE, springs/shackles/circle three-cases scene, ridge motivated and shown as springs, upload and social kits. Progress log: `UPLOAD_READINESS_PLAN.md`. Folder guide: `README.md`.
Shared code in `common/`: voice (edge-tts, with a fix so cached audio uses the current text's bookmarks), style (titles, plots, caption-safe zone, pyramid), join (aligned audio plus merged exact-text .srt, embedded as a subtitle track; upload the .srt to YouTube).
Upload drafts as new GitHub releases (no force-push; the permission system blocks moving tags). Push and upload only after the user has watched. Font: Computer Modern for the whole series (decided 2026-11-20, for consistency). Pending user decisions: making the repo public so viewers can get the animation code, blog stills (recommended: dedicated Manim still scenes plus short GIFs).

## Errata in the double descent post (do NOT repeat these in the narration; full list in `double-descent-interpolation-threshold/blog-errata.md`)
- The minimum-L2 solution of 10 = 2x + 4y is (1, 2), not "(x=2, y=4)" as the text says.
- Fig 8: (0.95, 1.9) predicts 9.5, so RSS = 0.25 (not 0.3025) and ridge = 4.7625. The exact ridge optimum is (10/21)(2, 4) ≈ (0.952, 1.905).
- The spike is at num_columns = num_rows − 1, because sklearn fits an intercept. The plots show this, but the text says "3 rows peaked at 3 columns" and "spike at 7 columns".
