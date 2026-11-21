# Setting up the channel for the series

One-time setup on youtube.com/@jeanimality before posting the first video, then a routine for
each video. (Upload details for this video are in `UPLOAD.md`; social posts in `../social/SOCIAL.md`.)

## The channel today (checked 2026-11-09)

Channel name "Jean Czerlinski Whitmore Ortega", 10 subscribers, no playlists, five videos:
"How Millions of Parameters Avoid Overfitting" short (2022, 290 views) and long (2022), "Arms
race of models" (2022, plus a 2021 version), and "Hindsight Accountability" (2025).

## One-time setup

1. **Keep the channel name; use "Spotlight on Machine Learning" as the series name.** The channel
   also has non-ML talks, so a playlist (and a Home-tab section) for the series fits better than
   renaming the whole channel. Renaming is possible later in YouTube Studio → Customization →
   Basic info.
2. **Create the playlist** (do this before the first upload, so you can pick it while
   uploading): YouTube Studio → Content → Playlists → New playlist.
   - Title: **Spotlight on Machine Learning**
   - Description: "Visual explainers of machine learning and statistics, from the Medium
     publication of the same name. Start with the bias-variance trade-off."
   - Visibility: Public (the playlist can be public while videos in it are unlisted; unlisted
     videos don't show to others).
3. **Use your logo.**
   - Profile picture: Studio → Customization → Branding → Picture; upload
     `common/brand/logo_icon_black.png` (spotlight and brain, no words, since it shows as a small circle).
   - Banner: the same page; upload `common/brand/youtube_banner_2560x1440.png` (on black, to
     match the videos).
   - Video watermark (optional, same page): a small logo in the corner of every video.
   - Send me the logo file to add it to thumbnails and end cards.
4. **Channel description:** Studio → Customization → Basic info. For example: "Visual,
   intuition-first explainers of machine learning and statistics, made from my Medium
   publication Spotlight on Machine Learning. Bluesky @jeanimal.bsky.social · X @TheJeanimal"
5. **Home tab layout:** Studio → Customization → Layout → Featured sections → Add section →
   Single playlist → "Spotlight on Machine Learning". Put it at the top.

## For each video

1. Upload as **Unlisted** with everything in `UPLOAD.md` (title, description with chapters,
   tags, thumbnail, playlist, captions file).
2. Watch it on your phone: thumbnail readable when small, captions on, chapters in the
   progress bar.
3. Make it **Public**, or schedule it (Studio → Visibility → Schedule).
4. Pin a comment with the blog and code links.
5. Post on social media (`../social/SOCIAL.md`). Post the Short after the full video is public.
6. When the next part is up, add an end screen to the previous one pointing to it (Studio →
   Content → the video → Editor → End screen).

## Release plan for this series

| # | Video | When |
|---|---|---|
| 1 | Spotlight on the bias-variance trade-off (+ its Short) | Ready now |
| 2 | How millions of parameters can avoid overfitting | After your review |
| 3 | How double descent breaks the shackles of the interpolation threshold | After its open items |

Part 1 ends with "That's the next video". Either publish it now with "Part 2 coming soon" in the
description, or hold it until Part 2 is close and release them about a week apart.

**The 2022 videos:** they cover the same post as Part 2. When Part 2 is public, put "Updated
version: [link]" at the top of their descriptions and add a card linking to it; keep them up
(the short one is your most-viewed video), and add the long one to the playlist as an optional
deep dive.

## How-to: point an end screen at a specific video

Do this on Part 1 once Part 2 is public (end-screen video elements need a public video).

1. studio.youtube.com → **Content** → click Part 1's title (not the thumbnail preview).
2. Left sidebar → **Editor** → the **End screen** row (or "Add an end screen" on the video's
   Details page, under the thumbnail area).
3. Click the existing **Video** element (or **+ Element → Video** if there isn't one).
4. Choose **Choose specific video**, then search for Part 2 and pick it.
5. Drag the element over the right half of the series card, where there's room, and keep it in
   the last 10 seconds on the timeline.
6. **Save** (top right). It can take a few minutes to show on the watch page.

## How-to: pin a comment

1. Open the video's page on youtube.com (or the YouTube app), signed in **as the channel**
   (avatar → Switch account, if you have more than one).
2. Post the comment (e.g. the blog, code and Part 1 links).
3. Click the **⋮** menu beside your comment → **Pin** → confirm. Only one pinned comment per
   video; pinning another replaces it.
4. Links in comments may not be clickable on every device; the description is the reliable place.

## How-to: link one video to the next (cards, end screen, description)

Do these once the next video is **public** (YouTube's video links are meant for public videos).
Example: Part 2 → Part 3.

**1. A card at the moment the video mentions the next one.** Cards are the small "i" teaser that
pops up in the top-right corner.
1. studio.youtube.com → **Content** → click Part 2's title.
2. On the Details page, find **Cards** (right-hand column; in some versions it's under **Editor**).
3. **+ Card → Video** → search for Part 3 → select it.
4. Set the **start time** to when the video mentions it: Part 2's "Why exactly here? (next video)"
   arrow is at about **6:28** (check the chapter times in `UPLOAD.md`). Optional: a teaser such as
   "Why the spike? Part 3".
5. **Save.** Up to 5 cards per video; one well-timed card is plenty.

**2. The end screen.** Studio → the video → **Editor → End screen** → Video element → **Choose
specific video** → Part 3; place it over the right half of the series card (steps above).

**3. The description.** Replace "Next (coming soon): …" with "Next: [Part 3 link]", and add the link
to the pinned comment. Links in the first lines of the description show above the fold.

Also: put all three in the "Spotlight on Machine Learning" playlist in order, so autoplay goes to
the next part.
