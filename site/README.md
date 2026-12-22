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
