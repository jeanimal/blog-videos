# Revision plan for video 2 (opening implemented 2026-11-14; trims not taken yet)

## Decisions (2026-11-14)

- **No subtitle** on the title card.
- **Zhang et al. (2017)** goes in the video's headlines, and is also suggested as an addition to
  the blog (see `blog-errata.md`).
- **Both overfitting demos:** the wiggly curve through noisy points *and* the spotlight variance
  cloud blowing up. "People need to FEEL the problem."
- **Proposed trims to pay for it** (awaiting the user's OK): cut `PhoneLocation` (~40 s, same point
  as `TwoDatasets`); cut the "When is a huge model harmless?" conditions half of `Why` (~20 s, move
  to the blog/description); shorten `Misspecified`: replace the Dar et al. quote with a paraphrase,
  both on screen and spoken, word for word the same, given prominence as a key takeaway: "When the
  features are poorly chosen, overparameterization helps even more, because the small models are
  so badly mis-specified." (decided 2026-11-14; ~10 s); tighten `Roadmap` (~8 s). Net: about 7:00 total, vs. 7:20 now.

From the user's review on 2026-11-14: the video jumps into regularization without establishing the
problem; it needs a beat on the surprise that deep nets fit training data perfectly (noise
included) yet generalize, with paper headlines; then the twist that even unregularized linear
regression shows double descent; and the title's subtitle is too long and flashes by.

## Problems with the current opening (scenes 1-4)

- The problem is told, not shown: "should be like a student who memorized the answers… and yet
  they work", over a parameters-vs-examples bar chart. The viewer never sees overfitting.
- Regularization gets its own slide ("The old workaround") before double descent, before the
  viewer knows what problem it works around.
- "…and even linear regression" is one line at the bottom of the Puzzle slide, but it's the twist
  that justifies the whole video.
- The subtitle is long, faint, and on screen for about 3 seconds.

## Suggested new opening (replaces Title, Puzzle, and the regularization half of DoubleDescent)

1. **Title** (4-5 s): "How millions of parameters can avoid overfitting", no subtitle.
2. **Cold open from video 1's ending:** the 3D "mystery" picture (bias = 0, variance up, "+ a
   millionth dimension?"). "Last time we ended on a mystery…"
3. **Overfitting = fitting noise, shown:** noisy points; a model with enough parameters threads
   every one (training error 0) but wiggles wildly and misses new points. Tie to the spotlight's
   variance cloud.
4. **The surprise, with headlines:** deep nets have far more parameters than examples and fit
   training data perfectly, noise included, yet have low test error. Paper titles as clippings:
   - Zhang, Bengio, Hardt, Recht & Vinyals (2017), "Understanding deep learning requires
     rethinking generalization" (deep nets memorize even random labels, yet generalize on real
     ones; not in the blog, but the classic statement of the surprise).
   - Sejnowski (2020), "The unreasonable effectiveness of deep learning in artificial
     intelligence": "These empirical results should not be possible." (In the blog; the quote
     could not be verified automatically, so confirm before quoting on screen.)
   - Belkin, Hsu, Ma & Mandal (2019), "Reconciling modern machine learning practice and the
     bias-variance trade-off" (in the blog).
   - Optional: Nakkiran et al. (2019), "Deep Double Descent: Where Bigger Models and More Data
     Hurt".
5. **"Something special about neural nets?"** Many thought so (architecture, how they're
   trained). Regularization as one line here: the classic fix wasn't the explanation; big models
   worked even without it.
6. **The twist:** even plain linear regression, with no regularization, shows double descent.
   Headline: Hastie, Montanari, Rosset & Tibshirani, "Surprises in high-dimensional ridgeless
   least squares interpolation" (in the blog; "ridgeless" = no regularization). "Linear regression
   is simple enough to see exactly how. Let's find out."
7. Then the existing story: Roadmap → double-descent curve → two kinds of data → experiment →
   why → what to do.

Estimated length of the new opening: about 90-100 s (vs. about 70 s now); dropping the standalone
regularization slide pays for most of it.

## Also needed (lessons from video 1)

- Caption-safe layout (nothing in the bottom ~15%) and direct labels instead of legends.
- Third-person credits narration ("the author's GitHub").
- The black-logo end card, pointing to video 3.
- Optional: a cold-open preview like video 1's (the Results chart's second descent under the
  title).

## Second review (2026-11-14, after the first render)

- The opening must **not assume** viewers saw video 1 (it should still work well if they did).
  "Last time: a mystery" fails this.
- The 9-point wiggly-curve demo **diverges from the rest of the story**; overfitting should be shown
  in the video's own world (mtcars, columns as parameters, the interpolation threshold).

Proposed alternatives (not implemented):

- **A. Start from the data:** mtcars, 10 training cars, add columns: training error falls to 0 at
  10 parameters (the model memorizes every car, noise included) while test error explodes (~124).
  Then surprise + headlines → special nets? → linear-regression twist → plan.
- **B. Start with the surprise:** headlines cold open, then "here's why it was surprising" with A's
  mtcars overfitting, then special nets? → twist → plan.
- **C. Start with the payoff (recommended):** the title over the real Results chart (spike, then the
  second descent): "This linear regression got better after the point where it should have
  failed." Then A's mtcars overfitting → surprise + headlines → special nets? → twist → plan.

In all three: drop "Last time: a mystery" as an opener (optionally one standalone line later:
"a companion video pictures this with spotlights…"), replace the wiggly curve with the mtcars
version, keep headlines / special nets? / twist. The spotlight variance blow-up is optional (lean:
drop it; the mtcars test-error explosion carries the point).

## Implemented 2026-11-15 (third version of the opening)

Headlines cold open → title (no subtitle) → "The classical picture" (mtcars test error drawn dot by
dot with falls/climbs arrows, sweet spot, threshold; a brief nod to the companion spotlight video in
the empty space; then "assumed: worse and worse" past the threshold) → "Then deep learning happened"
(with a one-line reminder of what neural nets are) → "Sometimes, a second descent" (illustration,
"only under the right conditions") → "Something special about neural nets?" → twist → plan. The old
DoubleDescent, Mystery, Overfit and VarianceBlowup scenes are gone.

**For the YouTube description (not in the video):** the blog's TL;DR, e.g. "The 'impossible'
phenomenon of minimizing test error with 'too many' parameters does not just appear in deep neural
nets; it also appears in linear regression. A recent paper sheds light on why, with a key role
played by misspecified features."

## Changes 2026-11-15 (fourth pass on the opening)

- DeepNets: AlexNet drawn to scale as a strip 50 times wider than tall (1.2 million images by 60
  million parameters), with a red square marking "parameters = examples".
- ClassicalPicture: the narration names the bias-variance trade-off and points to the companion post
  and video, *Spotlight on the bias-variance trade-off* (spoken and on screen).
- WhyHeadlines: the "were the results real? reproduced…" beat was cut to save time (user's call).
- SecondDescent: the drawn curves were replaced with real simulated points (user: "more
  data-driven, less theoretical"). Purple = mtcars plus 20 noise columns (the video's
  mis-specified data, `test_mis`); grey = the same noise columns 10 times louder
  (`test_loud_noise`, added to `simulate.py`), where error stays high past the threshold.
  Off-chart points show as small triangles at the top edge.
- ClassicalPicture (renamed on screen "The classical bias-variance trade-off"): the chart stops at 11
  parameters and sits on the left, so it doesn't hint at what lies beyond; narration says
  explicitly that more parameters than the threshold should overfit as sampling variance grows.
  SecondDescent opens by zooming out (x to 31, y to 36) so every simulated point shows as a dot;
  the grey label became "other times: stays high" (with the taller axis it visibly comes down, but
  only to about 13).

## Proposed (not implemented, 2026-11-15): smoother opening, Minto pyramid order

Feedback: the jump from the classical bias-variance slide to deep nets is abrupt (it needs a
question), and the step from the small network to AlexNet is bumpy.

Pyramid order: **Situation** (the classical trade-off: past the threshold, overfitting) →
**Complication** (deep nets go far past it and work) → **Question** (how can millions of parameters
avoid overfitting? = the title) → **Answer** (second descent, depends on the data, even in linear
regression → the Roadmap box).

Options for the classical → deep nets bridge:
- **A (implemented 2026-11-15). End the classical slide with the question.** After the companion nod, the picture fades and
  the empty space past the threshold gets "What happens far past the threshold?" Narration: "So
  what happens far past the threshold, with many times more parameters than examples? By this
  picture: disaster. Deep learning ran that experiment."
- B (title card after AlexNet) and C (A + B) were dropped: the user does not want a cold open.
  A is enough, because "Researchers asked: why?" already serves as the second question.

Fixes for small net → AlexNet:
- **Morph, don't fade:** the 10-row grid stretches into the AlexNet strip (same encoding: height =
  examples, width = parameters); the dashed "parameters = examples" line becomes the red square.
- **Compare ratios:** "Our toy network: 6 times more parameters than examples. AlexNet: 50 times."
- **Move the history sentence** ("hard to train until the mid-2000s") to bridge into AlexNet, e.g.
  "For decades, networks like this were hard to train. Then, in 2012, came AlexNet…", or cut it.
- Optionally tie back to the classical chart: put a tiny copy of the U on the strip's red square
  ("the classical picture lives here").
- DeepNets (now "From simple neural nets to AlexNet"): jumps sooner to AlexNet as the challenge to
  convention; one sentence covers one layer → deep; the mid-2000s history line is cut; "Researchers
  believed such deep nets were doomed to overfit." About 29 s (was 36 s).
- DeepNets: no separate AlexNet beat. The toy grid slides left, squashes into a strip (its rows
  become the strip's height, the dashed threshold becomes the red square, the axis labels become
  the strip's labels), then stretches to 50 times its height.
- Charts: a tick at every parameter count and every unit of error (numbers only every few);
  y-axis says "Test error (RMSE, mpg)" (it is root mean squared error). Companion wording: "provide
  a new visualization to build intuition about why". A 1.2 s pause after the AlexNet strip, before
  "Researchers believed…". Roadmap: "We'll see when overparameterization helps using two kinds of
  data, …". Results: legend replaced with direct labels (fixes the overlap with the setup note).
- Layout pass on the later scenes (2026-11-15): feature-curves chart and "Why it works" use direct
  labels (with short arrows in "Why it works") instead of legends; the "bar height" caption no longer
  touches the bars; the "sources: 100" counter is inside the frame.
- Second-half edits (2026-11-15): standalone narration (no "the post"; "Another example: suppose…";
  "here are two data sets built from…"); the cell-phone example stays (user's decision). Results:
  temporary dashed level lines at 4.97, 5.96 and 4.06 to show the height differences. Question →
  pause → answer pass: AlexNet's "believed" then "result"; Twist pauses before "No."; the
  second-descent slide is titled "Far past the threshold" (the old title gave the answer away);
  "Don't know which?" before "Experiment."; "Why did we only discover double descent now, if it
  doesn't even require neural nets to see?", pause, then the data-sets answer, on its own slide.
- Open question: the GrabBag line "Belkin and colleagues studied exactly this kind of
  weak-features model" is not in the blog. It comes from Dar et al.'s literature review, and the
  paper is Belkin, Hsu & Xu (2020), "Two models of double descent for weak features", not the
  Belkin, Hsu, Ma & Mandal paper in the credits.
- Twist: small contrast pictures, deep net (left) vs. a plain regression line (right), above the Hastie headline.
- Hook after the title (2026-11-18): statistics ("pile on too many parameters, and the model
  overfits", with a wiggly degree-5 polynomial) vs. deep learning ("How many parameters do we
  need?" … "Yes." … "They piled on far more parameters than data… and it still generalized!",
  with a deep net); the Zhang headline ("Researchers said the success of deep learning required
  rethinking generalization itself."); then "This video builds intuition for why" and the
  promise. Video now 8:25. Open: drop the repeated Zhang headline in WhyHeadlines?
- 2026-11-18: title-card image (U + '?'), byline removed, transition 'Why did statisticians think piling on parameters was risky? There's a theory with the math, but for intuition, let's simulate it on real data.', Belkin sentence cut (Belkin, Hsu & Xu 2020 in credits and description). Video 8:28.
- 2026-11-18: hook B ('Deep learning ignored the warning. It piled on far more parameters than data, and it still generalized!' in one take; the 'Yes.' joke is gone). Classical chart: data-set sentence moved to an on-screen note; dots start on 'let's simulate it' (first dot ~7.5 s, was ~14 s).
- 2026-11-18: hook says 'far more parameters than training examples'. Classical slide (option C): the question alone on screen first, then the axes, then one dot per model size at a steady beat with a 'parameters: 2…10' counter; arrows follow the dots.
- 2026-11-19, after a friend's review (checked against the AlexNet and Zhang et al. papers): hook
  picture has a dashed "truth" line and new points the wiggle misses ("It generalizes poorly to
  new data."); AlexNet slide says it used dropout, and later networks without such techniques did
  nearly as well, with a footnote citing Zhang et al. (2017) (Inception without regularization:
  80.4% top-5 on ImageNet vs. AlexNet's 83.6%); Roadmap box starts "**One** reason more parameters
  can help" and the narration says "Here's one reason, among several"; the spotlight plug is "The
  previous video visualizes why."
- 2026-11-19: AlexNet caveat is a silent footnote under the result line (2.5 s to read), not spoken (option A).
- 2026-11-20: AlexNet heading without "8 layers"; scope made explicit (Twist: "This video: double
  descent on real data, with plain linear regression"; GrabBag: "Each model is a plain linear
  regression, not a neural net"); "Why exactly here? (next video)" pointer at the spike in Why it
  works; "why now" answered with a then/now picture (ruler and four strong bars vs. a flood of
  weak ones); credits say "the papers listed here" and promise "deeper intuition on why the spike
  happens exactly at the interpolation threshold".
