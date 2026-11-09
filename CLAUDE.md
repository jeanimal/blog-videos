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

## Status (2026-11-09)
Environment fully working (macOS 27, brew, ffmpeg, sox, BasicTeX + packages, venv). Repo created 2026-10-28.
Series of three videos (see README):
1. `bias-variance-spotlight/`: draft 2 rendered 2026-11-09 after the user's review: caption-safe layout, labels drawn directly on the 3D picture (no corner legends), "best model with this many parameters", variance explained as (std. dev. of sampling error)², jsfiddle credit replaced with "Animations made with Manim". Not yet re-watched by the user; not pushed or released.
2. `millions-of-parameters-misspecified-features/`: draft 1 rendered 2026-11-08, not yet reviewed. Still needs the same caption-safe pass (bottom text in Puzzle, TwoDatasets, PhoneLocation, GrabBag, Results, Why, WhatToDo, Credits) and direct labels where it uses legends. Its plots already use the new shared axes.
3. `double-descent-interpolation-threshold/`: draft 4 released on GitHub 2026-11-08. Open feedback in its VIDEO_PLAN.md (font, visible shackles, ridge motivation, w1/w2 naming). Predates `common/`.
Shared code in `common/`: voice (edge-tts, with a fix so cached audio uses the current text's bookmarks), style (titles, plots, caption-safe zone, pyramid), join (aligned audio plus merged exact-text .srt, embedded as a subtitle track; upload the .srt to YouTube).
Upload drafts as new GitHub releases (no force-push; the permission system blocks moving tags). Push and upload only after the user has watched. Pending user decisions: font choice (show a comparison frame first), making the repo public so viewers can get the animation code, blog stills (recommended: dedicated Manim still scenes plus short GIFs).

## Errata in the double descent post (do NOT repeat these in the narration; full list in `double-descent-interpolation-threshold/blog-errata.md`)
- The minimum-L2 solution of 10 = 2x + 4y is (1, 2), not "(x=2, y=4)" as the text says.
- Fig 8: (0.95, 1.9) predicts 9.5, so RSS = 0.25 (not 0.3025) and ridge = 4.7625. The exact ridge optimum is (10/21)(2, 4) ≈ (0.952, 1.905).
- The spike is at num_columns = num_rows − 1, because sklearn fits an intercept. The plots show this, but the text says "3 rows peaked at 3 columns" and "spike at 7 columns".
