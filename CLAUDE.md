# blog-videos

3Blue1Brown-style Manim videos made from my Medium blog posts, with generated voiceover. Finished videos go on my YouTube account. Code lives in the **private** GitHub repo `jeanimal/blog-videos` (not created yet).

## Layout
- One folder per video, named specifically (I have several double-descent posts).
- First video: `double-descent-interpolation-threshold/`, from the post "How double descent breaks the shackles of the interpolation threshold". Source PDF: `~/Downloads/Blog 14_ How double descent breaks the shackles of the interpolation threshold - Google Docs.pdf`

## Environment
- macOS 27.2, Homebrew 7.0.11, Command Line Tools 27.0, ffmpeg 9.0.2, sox (manim-voiceover warns without it).
- `.venv/`: Python 3.13, manim 0.22.1, manim-voiceover[gtts] 0.4.0. A gTTS voiceover test render worked after the upgrade.
- Voiceover: gTTS for drafts, maybe OpenAI/ElevenLabs for the final version.
- BasicTeX (TeX Live 2026) is installed but lacks packages Manim needs. Needs a sudo step: `sudo tlmgr update --self && sudo tlmgr install standalone preview doublestroke relsize fundus-calligra wasysym physics dvisvgm rsfs wasy cm-super`
- Leave the old venv at `~/PycharmProjects/manimSphere/.venv` alone (it was painful to set up).

## Status (2026-10-28)
macOS upgrade done; tools upgraded; venv verified. Next steps: run the tlmgr command above and test a MathTex render, then create the repo scaffold (README, requirements.txt, .gitignore) and the private GitHub repo. Confirm the scaffold with me before creating it.

## Errata in the double descent post (do NOT repeat these in the narration)
- The minimum-L2 solution of 10 = 2x + 4y is (1, 2), not "(x=2, y=4)" as the text says.
- Fig 8: (0.95, 1.9) predicts 9.5, so RSS = 0.25 (not 0.3025) and ridge = 4.7625. The exact ridge optimum is (10/21)(2, 4) ≈ (0.952, 1.905).
- The spike is at num_columns = num_rows − 1, because sklearn fits an intercept. The plots show this, but the text says "3 rows peaked at 3 columns" and "spike at 7 columns".
