# Publishing plan (advice from 2026-11-15)

## Feedback first, while unlisted

YouTube can't replace a published video's file (fixing means delete and re-upload, losing views and
comments), so get feedback on unlisted links.

- Two or three reviewers: one expert (e.g. Dan Goldstein: "anything wrong or misleading?"), one smart
  non-specialist ("where did I get lost?"), one person from the target audience, e.g. an ML engineer
  ("is the hook right?").
- Ask specific questions: where did you lose interest? anything confusing? did the spotlight picture
  make the equation click? would you share it?
- Give a deadline (about a week).

## Publish videos 1 and 2 together

Part 1 ends with "that's the next video" and an end card pointing to Part 2, so Part 2 should exist
when Part 1 goes public. Publish both the same day; space the *announcements* about a week apart.

## Order of events

1. Finish video 2; upload both as Unlisted; check on a phone.
2. Send unlisted links to reviewers; fix things.
3. Channel setup: banner, profile picture, playlist, Home tab (`bias-variance-spotlight/youtube/CHANNEL_SETUP.md`).
4. Publish both; add end screens (Part 1 → Part 2 → video 3 later); pin a comment on each.
5. Embed each video at the top of its Medium post (and fix the blog errata while there).
6. Day 1: social posts for Part 1 (LinkedIn, X, Bluesky, Facebook) using `bias-variance-spotlight/social/SOCIAL.md`.
7. Day 3-4: the YouTube Short, plus a short social post.
8. About day 7: announce Part 2.
9. Later: point the 2022 videos' descriptions to the new Part 2; reply to early comments.

## Making the GitHub repo public

Pros: viewers can see and re-render the animations; backs up "code in the description"; portfolio;
others can learn from or contribute to it.

Cons / risks: `blog-errata.md` files list unfixed mistakes in the posts (including the train/test
bug in the R code); internal notes (`CLAUDE.md`, revision plans) become public; video 3 and drafts
are unfinished; no license yet (others can't legally reuse without one). No secrets or API keys were
found in the repo.

Recommendation: keep this repo private. When publishing, create a separate public repo with only
the finished videos' code (`common/` and the two video folders, minus errata and plans), a README,
and a license (e.g. MIT for code, CC BY for images and videos).
