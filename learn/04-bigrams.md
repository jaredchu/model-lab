# 04 — How much can one character tell us?

Predict the next letter after `hell` and after `bell`. A one-character model
has to give the same answer to both. It sees `l`, not the whole word.

Run the [count model](bigrams.py) from the repository root with Python 3.11+:

```sh
python3 learn/bigrams.py
```

## Make the table by hand

Use space, `a` to `z`, and a period, in that order. A character is one token
here, not a whole word or a subword. `bell.` becomes `[2, 5, 12, 12, 27]`.
Count every adjacent pair inside that sentence. The two appearances of `l`
contribute to different cells: `ll` and `l.`. Do not join separate sentences.

Across 24 training sentences, `l` has 53 successors, including 13 more `l`s
and 7 `o`s. Add 0.1 to every possible pair so that a new pair can still get
positive probability. Then `P(l | l) = 13.1 / (53 + 2.8) ≈ 23.48%`.
What is `P(o | l)`? Why does a period as context give a uniform distribution?

## Learn the same table

```sh
uv run --no-project --python 3.12 --with torch==2.16.0 --with numpy==2.5.5 python learn/bigrams.py --torch
```

This optional command uses [uv](https://docs.astral.sh/uv/) and may download
dependencies. The model has 784 trainable scores (logits). A one-hot input
selects one row of a 28 × 28 matrix. Softmax turns those scores into
probabilities. Look inside `neural()`: can you trace each of the four steps
from Lesson 03 (predict, measure loss, backpropagate, update)?

For a fixed row, the training loss is proportional to `-sum((count + 0.1) * log(p))`.
Normalizing the augmented counts gives the minimizing distribution. Training
approximates that answer rather than giving the model more context. We use
natural logs in training and base-2 logs when reporting bits per character.

## Score new text, then sample

For each of six held-out sentences, supply the true first character and
score each following one given its true predecessor. Pool the 187 costs
`-log2(probability)` and average. Perplexity is 2 raised to this average.
Lower is better. A uniform guess over 28 symbols has perplexity 28.

Sampling is different: draw a symbol, append it, and use it as the next
input. The script prints a seeded sample, stopping at a period or 40 new
characters. Run this from the repository root without modifying the experiment:

```sh
python3 - <<'PYTHON'
from learn.bigrams import TRAIN, counts, generate, smooth
model = [smooth(row) for row in counts(TRAIN)]
for prefix in ('hell', 'bell', 'help'):
    print(generate(model, prefix, seed=0))
PYTHON
```

Compare the suffixes after `hell` and `bell`. What changes with `help`?

[Experiment 004](../experiments/004-bigrams.json) records the counts,
probabilities and measured errors. Reproduce the JSON with `--torch --json`.
The texts are original teaching examples included in the source. The split
holds out sentences, not every word or pair. It tests one tiny domain, not
language understanding. For another study, reserve fresh test sentences.
