# How millions of parameters can avoid overfitting (Part 2)

Video from the Medium post "Farewell to Bias-Variance: How millions of parameters can avoid
overfitting". Part 2 of the series (Part 1: `../bias-variance-spotlight/`).

| File | What |
|---|---|
| `scenes.py` | All scenes (`SCENE_ORDER`), plus `Thumbnail` and `SocialSquare` stills |
| `render.sh` | `./render.sh qh` renders every scene and joins `media/millions_of_parameters_draft_1080p60.mp4` + `.srt` |
| `simulate.py` | Corrected re-run of the blog's mtcars experiment → `data/well_vs_mis.csv` |
| `STORYBOARD.md` | Original plan and verified facts |
| `blog-errata.md` | Problems found in the post and its R code |

Intro-only preview: `JOIN_SCENES=Title,ClassicalPicture,DeepNets,WhyHeadlines,SecondDescent,Twist,Roadmap
.venv/bin/python -m common.join millions-of-parameters-misspecified-features 1080p60 intro_preview`
(from the repo root).

Working notes (plans, upload and social kits) are kept out of the public repo.
