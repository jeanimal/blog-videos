# How double descent breaks the shackles of the interpolation threshold (Part 3)

Video from the Medium post of the same name. Part 3 of the series (Part 1:
`../bias-variance-spotlight/`, Part 2: `../millions-of-parameters-misspecified-features/`).

| File | What |
|---|---|
| `scenes.py` | All scenes (`SCENE_ORDER`), plus `ThreeCasesStill`, `Thumbnail`, `SocialSquare` stills |
| `render.sh` | `./render.sh qh` renders every scene and joins `media/double_descent_draft_1080p60.mp4` + `.srt` (shared `common/` voice and join) |
| `simulate.py` | numpy re-run of the post's notebook (`double_descent_dar`), RMSE → `data/*.csv` |
| `UPLOAD_READINESS_PLAN.md` | The plan and progress log for getting this video upload-ready |
| `STORYBOARD_V2.md` | Draft plan (2026-11-25): mechanism-first intro ("an irony"), case 3 left open until Escape 1 |
| `VIDEO_PLAN.md` | Earlier plan, scene list and review history (drafts 1–4) |
| `blog-errata.md` | Problems found in the post, plus suggested additions |
| `springs-derivation.md` | Why least squares is a set of springs in weight space (derivation, check) |
| `related-work.md` | Search for similar visualizations; what to cite or borrow (Nakkiran 2019, Schaeffer et al. 2023, …) |
| `blog-update-suggestions.md` | Suggested (not errata) updates to the post: RMSE switch, motivation first, weights naming, conclusion, images |
| `blog-images/` | Still and GIF of the three cases for the post (README inside) |
| `youtube/UPLOAD.md` | Title, description with chapters, tags, settings; `thumbnail.jpg`, `captions_en.srt` |
| `social/SOCIAL.md` | Posts, alt text, timing, clip; `square_1080.jpg`, `landscape_1200x675.jpg`, `clip_shackles.srt` (the `.mp4` is not in git) |
| `font_compare.py` | One-off font comparison stills (the series kept Computer Modern) |
