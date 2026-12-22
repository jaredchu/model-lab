# Model Lab website

From this directory use Node 24, npm and Python 3.11+ on PATH. Run
`npm ci --ignore-scripts`, then `npm run build` (includes the Node tests). Astro writes a
static `dist/`. Only `dist/` is for Pages; never upload the enclosing project.
No accounts or cloud variables are needed. Do not check in build output.

`reference.mjs` reads the public `../learn/gradient.py` and adds the six-rate
sweep used for the Python download, JSON and results table. Treat changes to
that lesson as changes to published code. Review those sources and inspect the
output before deploying. Check the slider and preset buttons in a browser and
compare the JSON against `python3 dist/experiment.py`. Do not deploy from tests.

Experiment 002 uses the checked-in CPU comparison. From the repository root,
rerun [the optional PyTorch check](../learn/02-backpropagation.md) and verify
its results against `experiments/002-backprop.json` before publishing changes.

## Publishing a notebook entry

Add the page and its identity in [notebook.mjs](src/notebook.mjs). Use the real
publication date, changing the modification date only for substantive edits.
Keep the code revision pinned to the evidence for that entry. For experiments,
state the result, baseline, procedure, inputs and limits in visible HTML. Use
the shared byline and citation components. Check the generated BibTeX and
source links, not just the chart. The card renderer needs fonts available to
Sharp (generic sans and monospace); check wrapping after changing titles.

`npm run build` also runs [offline publication checks](check_site.py). They
compare the sitemap, canonicals, JSON-LD, dates, links and preview images.
They are consistency checks, not schema certification or proof of indexing.
Before deploying from a Git checkout with the cited commits available, run
`npm run release:check` from `site/`. The release check builds the site and
compares the linked source files to the cited revisions byte for byte. Do not
deploy `dist/` from a preview build: drafts appear in its indexes and sitemap.
After publishing, verify the actual responses separately from Search Console
coverage, field performance data and any observed citations.

For original exercise 03 (course lesson 09), [rerun all 20 CPU fits](../learn/03-neural-networks.md)
and compare the JSON with [Experiment 003](../experiments/003-activations.json).
The chart replays seed 0 from those results. Draft pages are marked `noindex`;
the release check `python3 -I check_site.py --check-sources` rejects them.
For new entries, commit the reviewed evidence first. Then set the revision
and actual publication and modification dates in `src/notebook.mjs` and
rerun the release check.

For original exercise 04 (course lesson 11), [run the count and neural models](../learn/04-bigrams.md)
with `--torch --json` and compare [Experiment 004](../experiments/004-bigrams.json).
The predictor recomputes smoothed counts from that file and reads the fitted
probabilities directly. Browser samples are random; they need not match the
seeded Python sample. Test `hell`, `bell`, `help`, a space and invalid text.

For original exercise 05 (course lesson 14), [replay the CPU fits](../learn/05-embeddings.md) with `--json`
and compare [Experiment 005](../experiments/005-embeddings.json). The six
worked predictions show width 2, seed 0. Use the two dot-product terms and
full 28-way denominator, not a softmax over the three examples per context.

## Guided course

[Course order](src/course.mjs) drives the syllabus, navigation, time estimates
and links between lessons and experiment reports. The original five lesson
URLs still work. Course numbers are independent of published experiment IDs
and filenames. Add a lesson route under `src/pages/learn/` with the shared
`Lesson` layout and an outline entry. The published-source map in
[notebook.mjs](src/notebook.mjs) keeps the existing code revisions; new entries
are drafts until assigned real dates and source pins. Before release update
the modification dates on revised lessons and check the pinned source links.
The twelve additions use `lessonSource` to link their exact Astro source at
the course revision; keep that revision in sync with the cited files. The
five earlier routes retain their original code pins.
Do not publish the preview build.

Start at `/learn/`. Verify the 17 steps in order, including all three labs.
Follow each optional experiment and check both return and next. Check narrow
and wide screens, keyboard navigation, and reading without JavaScript. When
storage is available, `model-lab:course:v1` stores only the last course route
and explicitly completed paths in this browser. Visiting alone does not mark
a step complete. Test resume after reload, undo, completion and blocked storage.
