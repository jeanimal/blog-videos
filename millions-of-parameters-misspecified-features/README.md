# How millions of parameters can avoid overfitting (Part 2)

Video from the Medium post "Farewell to Bias-Variance: How millions of parameters can avoid
overfitting". Part 2 of the series (Part 1: `../bias-variance-spotlight/`).

| File | What |
|---|---|
| `scenes.py` | All scenes (`SCENE_ORDER`), plus `Thumbnail` and `SocialSquare` stills |
| `render.sh` | `./render.sh qh` renders every scene and joins `media/millions_of_parameters_draft_1080p60.mp4` + `.srt` |
| `simulate.py` | Corrected re-run of the blog's mtcars experiment → `data/well_vs_mis.csv` |
| `STORYBOARD.md` | Original plan and verified facts |
| `REVISION_PLAN.md` | Review feedback, decisions and changes, newest at the bottom |
| `blog-errata.md` | Problems found in the post and its R code |
| `youtube/UPLOAD.md` | Title, description with chapters, tags, settings; `thumbnail.jpg`, `captions_en.srt` |
| `social/SOCIAL.md` | Posts per platform, timing, alt text, clip; `square_1080.jpg`, `landscape_1200x675.jpg`, `clip_alexnet.srt` (the `.mp4` clip is not in git) |

Intro-only preview: `JOIN_SCENES=Title,ClassicalPicture,DeepNets,WhyHeadlines,SecondDescent,Twist,Roadmap
.venv/bin/python -m common.join millions-of-parameters-misspecified-features 1080p60 intro_preview`
(from the repo root).
