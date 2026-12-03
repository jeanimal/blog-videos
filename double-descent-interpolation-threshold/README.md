# How double descent breaks the shackles of the interpolation threshold (Part 3)

Video from the Medium post of the same name. Part 3 of the series (Part 1:
`../bias-variance-spotlight/`, Part 2: `../millions-of-parameters-misspecified-features/`).

| File | What |
|---|---|
| `scenes.py` | All scenes (`SCENE_ORDER`), plus `ThreeCasesStill`, `Thumbnail`, `SocialSquare` stills |
| `render.sh` | `./render.sh qh` renders every scene and joins `media/double_descent_draft_1080p60.mp4` + `.srt` (shared `common/` voice and join) |
| `simulate.py` | numpy re-run of the post's notebook (`double_descent_dar`), RMSE → `data/*.csv` |
| `STORYBOARD_V2.md` | Draft plan (2026-11-25): mechanism-first intro ("an irony"), case 3 left open until Escape 1 |
| `springs-derivation.md` | Why least squares is a set of springs in weight space (derivation, check) |
| `related-work.md` | Search for similar visualizations; what to cite or borrow (Nakkiran 2019, Schaeffer et al. 2023, …) |
| `blog-images/` | Still and GIF of the three cases for the post (README inside) |
| `blog-errata.md` | Problems found in the post, plus suggested additions |
| `blog-update-suggestions.md` | Suggested (not errata) updates to the post: RMSE switch, motivation first, weights naming, conclusion, images |

Working notes (plans, upload and social kits) are kept out of the public repo.
