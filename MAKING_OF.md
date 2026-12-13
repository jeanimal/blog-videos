# How I made these videos

Friends have asked how I made these videos. The short answer:

- **Claude Code wrote about 99% of the code,** in [Manim](https://www.manim.community/), the Python
  animation library first written by Grant Sanderson of 3Blue1Brown.
- **I supplied the content** (my blog posts), watched every draft, and gave feedback.
- **The first draft took one evening.** Making the videos good took about five weeks of evenings.

This page describes my process and what it cost, with the numbers taken from my Claude Code
session logs. Most people won't iterate as much as I did, so the most useful part may be how fast
and cheap a first draft was.

## Tools

- **Claude Code, with Claude Opus 5.5.** Opus made about 99% of the model calls; a handful of small
  side tasks ran on Claude Haiku 5.5.
- **Manim Community** (version 0.22) for the animation, with
  [manim-voiceover](https://www.manim.community/plugin/manim-voiceover/) to keep the narration and
  the animation in sync.
- **Microsoft's neural text-to-speech** through the free `edge-tts` package, for the voice ("Ava").
- **LaTeX** (BasicTeX on a Mac) for the equations. The setup steps are in the [README](README.md).

Claude also did most of the setup: it checked what was installed, told me what to install, and
ran a test render. The one fiddly part was the LaTeX packages that Manim needs, which require your
password to install.

## The first draft: one evening, unattended

I started with one planning conversation: I asked for 3Blue1Brown-style videos of my "mathy" blog
posts, with generated narration. That evening, before stepping away for the night, I asked Claude
to go ahead without waiting for me to review the outline, and to have a plan and a rendered video
ready by morning.

In the morning there was a complete first draft of the double descent video, with narration, plus
a list of errors it had found in my blog post. Setup plus that first draft took about 10 prompts
from me and about 70 model calls. In tokens:

- about 7 million input tokens, almost all of them re-reads of the conversation from the cache
  (cached tokens are billed at a small fraction of the normal rate);
- about 64 thousand output tokens (the code and the narration it wrote).

That's the equivalent of under a million tokens at the normal input rate. I'm giving tokens rather
than dollars because prices vary a lot by model and plan.

## The first reviews

My next prompts were simple:

> Please review the video. What do you think of it? What could be improved?

Asking Claude to critique its own draft worked well. It came back with seven suggestions,
including a less robotic voice, and I asked for all seven. Then I gave my own reactions, both what
worked and what didn't:

> Wow, the way you animate the effect of noise in each of the 3 cases … was jaw-dropping. Very
> intuition building. But... I don't see shackles. Maybe you could zoom in and show the shackles
> somehow? Or is there better terminology than shackles? Just discuss do not change the video yet.

"Just discuss, do not change the video yet" became one of my most useful phrases. It let me think
through options before paying for a re-render.

## Then many iterations

The first draft was quick; making the videos good took about five weeks of evenings (late
October to early December 2026). Over that time:

| Video | Drafts | My prompts (approx.) | Input tokens | Output tokens |
|---|---|---|---|---|
| 1. Bias-variance | 2 (many renders) | ~85 | ~350 million | ~0.5 million |
| 2. Millions of parameters | 7 | ~60 | ~150 million | ~0.3 million |
| 3. Double descent and the interpolation threshold | 17 | ~145 | ~440 million | ~0.9 million |

In total, about 325 prompts and about 1,800 model calls. The per-video split is approximate,
because I often worked on two videos in the same session.

The input numbers look huge, but almost all of them (about 85%) are cache re-reads: every prompt
sends the whole conversation back to the model, and my one long session kept growing. Weighted by
price, the total is roughly 250 million tokens at the normal input rate. I only learned later how
much a long session adds up (at my day job I don't pay for tokens), and by then this one was huge.

> [!TIP]
> Start a fresh session for each video or each day, and keep your notes in a markdown file (mine is `CLAUDE.md`).

What the iterations were for, with a rough count of the prompts that touched each (many prompts
did several things at once, so these add up to more than the total):

- **Teaching (about 110 prompts):** finding the main point of each section, cutting it down, and
  making each idea visual (for example, least squares as springs).
- **Accuracy (about 45):** checking facts and numbers against papers, and fixing errors in my own
  blog post.
- **Readability (about 40):** text overlapping, text too small, text hidden behind captions. Claude
  can look at still frames from a render, so "check the frames at 4:20" works.
- **Voice (about 25):** pronunciation (for example, "M T cars") and pacing.
- **Publishing (about 90):** YouTube descriptions and chapters, thumbnails, GitHub releases, and
  social media posts.

About 130 more were short replies like "Yes to A" or "Render it." I counted these by keywords, so
treat them as ballpark figures.

## Which model do you need?

I used the most capable model available to me, and I'd recommend that for anything technical. Its
mistakes were mostly about taste, not code that failed to run. My guess, which I haven't tested: a
mid-tier model (a Sonnet-class model) could produce a decent first draft, but it would need more
rounds to get the math, the layout and the teaching right. Small, fast models are fine for side
questions like wording, not for writing the animations.

## Tips, if you try it

- **Start with one short section,** not a whole video, and watch it before asking for more.
- **Give it source material.** My blog posts were the foundation for every script.
- **Watch every draft,** and ask Claude to review it too.
- **Say "just discuss"** when you want options, not changes.
- **Start a new session per video or per day,** to keep token use down.

For general advice on Manim and 3Blue1Brown-style videos, these community-made Claude Code skills
are widely used (I haven't used them myself, and neither has evaluations of video quality):

- [manim_skill](https://github.com/adithya-s-k/manim_skill) (about 1,400 GitHub stars): best
  practices and code examples for Manim Community and ManimGL. Its tests check that every example
  actually renders.
- [manim-skill](https://github.com/Yusuke710/manim-skill) (about 240 stars, actively maintained): a
  write-narration, render and review workflow, with a local voice and subtitles.

The rest of this repository is the complete code for all three videos, if you'd like to see what
the result looks like.
