# Spotlight on the bias-variance trade-off

Video 1 of the series (see the repo README). Where everything is:

| You want… | Look in |
|---|---|
| **Corrections for the blog post** | `blog-errata.md` |
| **Images for the blog post** | `blog-images/` (five 2400×1350 PNGs); advice in `BLOG_IMAGES.md` |
| **To upload to YouTube** | `youtube/UPLOAD.md` (title, description, chapters, settings), `youtube/thumbnail.jpg`, `youtube/captions_en.srt` |
| **To set up the channel and playlist** | `youtube/CHANNEL_SETUP.md` |
| **To post on social media** | `social/SOCIAL.md` (post text, alt text, how to post the Short), `social/*.jpg` |
| **The finished videos** | GitHub release [bias-variance-draft-2](https://github.com/jeanimal/blog-videos/releases/tag/bias-variance-draft-2): full video, captions, Short, 46-second clip, images |
| **The plan behind the video** | `STORYBOARD.md` |

## Making things

- Full video: `./render.sh qh` → `media/bias_variance_draft_1080p60.mp4` (+ `.srt`)
- YouTube Short: `PYTHONPATH=.. ../.venv/bin/manim --config_file shorts.cfg shorts.py SpotlightShort`
- Blog stills: `./render_stills.sh` → `blog-images/`
- Thumbnail and square social image: the `Thumbnail` and `SocialSquare` scenes in `scenes.py`
- Data: `../.venv/bin/python simulate.py` → `data/`

`media/` holds render output and is not in git.
