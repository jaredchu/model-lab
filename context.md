# Model Lab context

Start with the [README](README.md) and [learning path](learn/README.md).
This is a collection of small training experiments, not a provisioning system.
The [interactive notebook](https://lab.jaredchu.com/) is a separate static
Cloudflare Pages deployment. A Git push does not deploy it.

## First public source edition — 2026-12-22

- [MIT license](LICENSE). Keep private configuration, checkpoints and operator
  balances outside the repository. Only publish the [site build](site/README.md).
- [Lesson 01](learn/README.md) explores six learning rates. The first seven-page
  site shipped independently. The revised chart shows the entire 0.41 trajectory.
- [Lesson 02](learn/02-backpropagation.md) covers gradients through a shared
  weight. [Experiment 002](experiments/002-backprop.json) records four CPU cases:
  all eight hand derivatives matched PyTorch. This is a check, not a training run.
- The optional planner reads the FPT GPU catalog. A separate provider calculator
  returned HTTP 405 during exploration. Estimates exclude storage and extras;
  balances are manual. No resource-changing API calls are implemented.

## Notebook design — 2026-12-22

[First release](https://github.com/jaredchu/model-lab/commit/5ca1c4b1916897f8e16d674e1dcab0cf1f4f6ab0)
shipped two lessons and two experiments. The nine-page site was verified
separately. The owner requested a monochrome technical design and a new mark.
Keep the [home illustration](site/src/components/Surface.astro) schematic;
the [interactive chart](site/src/components/Plot.astro) uses the checked model.

## Discovery and maintenance

The [README](README.md) covers the first run, synthetic data, limitations and
support. The [GitHub project](https://github.com/jaredchu/model-lab) and the
[site sitemap](https://lab.jaredchu.com/sitemap.xml) are separate discovery
surfaces. Following the [NavSEO checklist](https://navseo.com/learn/off-page-seo/github-repositories-as-authority-assets/),
test the documented commands from a clean clone and verify topic and README
search separately. Neither proves Google indexing or citations.

The [publication checks](site/README.md#publishing-a-notebook-entry) connect
visible research summaries and source revisions to article metadata and
social previews. Keep the linked author, dates and limitations accurate per
[NavSEO’s citation guidance](https://navseo.com/learn/ai-citation-seo/original-research-as-citation-assets/).

## Lesson 03 and Experiment 003 — 2026-12-22

[Activation exercise](learn/03-neural-networks.md) and [CPU results](experiments/003-activations.json):
two affine layers without activation matched the single line; ReLU and Tanh
reduced midpoint MSE in all five seeds. Synthetic interpolation only. The
interactive chart replays seed 0, not a median curve. [Source revision 73bba13](https://github.com/jaredchu/model-lab/tree/73bba1388456c25dc7c73c032ee0f73273a4df16).

## Lesson 04 and Experiment 004 — 2026-12-22

[Character bigrams](learn/04-bigrams.md) and [measured table](experiments/004-bigrams.json):
on six withheld synthetic sentences, one character of context lowered perplexity
from 18.36 to 11.69. The neural layer approximated the same smoothed distribution
(maximum absolute gap 6.59 × 10⁻⁶ or less). No claim about other corpora.
[Try the predictor](https://lab.jaredchu.com/learn/bigrams/) and compare the
[held-out results](https://lab.jaredchu.com/experiments/004-bigrams/).
[Source revision b6d6bff](https://github.com/jaredchu/model-lab/tree/b6d6bff215e0713ff95f31198f946f801f93adf1).

## Lesson 05 and Experiment 005 — 2026-12-22

[Embeddings](learn/05-embeddings.md) and [CPU results](experiments/005-embeddings.json):
with one character of context, width 4 used 224 parameters vs. 784 and added
0.132 median bits per target on eight new synthetic sentences. It met the
0.25-bit teaching margin but the full table predicted better. This is not
the test set from Lesson 04. [Try the dot products](https://lab.jaredchu.com/learn/embeddings/)
and [compare the three widths](https://lab.jaredchu.com/experiments/005-embeddings/).
[Source revision caab13d](https://github.com/jaredchu/model-lab/tree/caab13d79097d9f6533b95b17c30931b8451f66d).

## Guided course — 2026-12-23

The owner chose a linear path before attention. [Start the course](https://lab.jaredchu.com/learn/what-is-a-model/)
or [browse the syllabus](https://lab.jaredchu.com/learn/). The [course source 41c959c](https://github.com/jaredchu/model-lab/tree/41c959ce8310035e5abe2f4ff069364e6f942e8b)
organizes the [outline](site/src/course.mjs) into three parts. The site offers
14 short lessons and three labs on learning, networks and language.
The five lesson URLs keep their existing examples and evidence links. Course
numbers no longer match the original exercise filenames or experiment numbers.
The research reports are optional, with navigation back into the course.
Completion is explicit and local to the browser. Parts IV–VI are plans only.

[Release 97776fc](https://github.com/jaredchu/model-lab/commit/97776fcd2dfd339a407e6b62cba995746c76d475)
shipped the 27-page course site on Pages `e80823db`. All 65 responses on each
hostname matched the clean build after accounting for Cloudflare Insights.

## Next

**Development paused for study at the owner’s request — 2026-12-23.**

1. When the owner resumes, review feedback from Parts I–III and address any
   missing explanations before starting Part IV on attention. Keep the
   [reading path checks](site/README.md#guided-course) alongside the experiments.
2. Before any paid pilot, separately verify operator approval, restricted network
   access, enforceable expiry, billing, durable storage and independent cleanup.
