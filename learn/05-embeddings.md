# 05 — Can four numbers stand in for 28?

[Lesson 04](04-bigrams.md) gave `l` its own row of 28 scores. To predict
what comes after `hell`, we looked up that row and applied softmax.
What if we store just four numbers for `l`? Where do the 28 scores come from?

## Try it by hand first

An **embedding** is a vector learned for a token. Use two coordinates for
this pencil exercise. Suppose the input vector for `l` is `[2, −1]`.
Each possible next character also has a vector, shared across inputs.

| Next | Output vector | Dot product with `[2, −1]` |
| --- | --- | --- |
| `o` | `[1, 1]` | `2 × 1 + (−1) × 1 = 1` |
| `e` | `[0, 1]` | `2 × 0 + (−1) × 1 = −1` |

Which is more likely? Softmax preserves the order. The odds of `o` relative
to `e` are `exp(1 − (−1)) ≈ 7.39` to one. You cannot get either probability
without accounting for the other 26 scores. These are made-up vectors,
not the fitted model. Try changing the input to `[−2, 1]`.

## Two tables, one prediction

Look up `inputs[i]`. Multiply it by each row of `outputs` and sum the
coordinate products. In [the code](embeddings.py) we compute all rows at once:

```python
logits = inputs @ outputs.T
probabilities = logits.softmax(dim=1)
```

At width `d`, each table has `28 × d` numbers. Both are trainable; there is
no bias. At `d = 4` the **total** is `28 × 4 + 28 × 4 = 224`, not 112.
What width breaks even with 784? Count storage in parameters, not bytes or
training time: this program still computes a full matrix of scores.

The price is sharing. Every row of scores is a mixture of the same `d`
patterns (columns of `outputs`). Changing the output vector for `o` can
change its score after many different letters. The matrix of **logits** has
rank at most `d`; that bound need not hold after softmax. This is the linear
composition from [Lesson 03](03-neural-networks.md), now used on purpose.

Both models start with uniform predictions. We start the input
vectors at random and the output vectors at zero. If **both** tables started
at zero, each gradient would be multiplied by zeros from the other table.
Neither would move. No coordinate has a prescribed meaning: flipping the
same coordinate's sign in both tables leaves every score unchanged.

## Measure the trade-off

From the repository root, using [uv](https://docs.astral.sh/uv/) (may download dependencies):

```sh
uv run --no-project --python 3.12 --with torch==2.16.0 --with numpy==2.5.5 python -m learn.embeddings
```

Append `--json` to reproduce [Experiment 005](../experiments/005-embeddings.json).
Apple M4 CPU, float64, one thread, no cloud spend. We kept the training
sentences, smoothing, Adam settings and 400 updates from Lesson 04. We scored
all models on eight new synthetic sentences, one true predecessor at a time.
Do not compare these numbers directly to Lesson 04's different test set.

| Model | Parameters | Test bits per character | Perplexity |
| --- | ---: | ---: | ---: |
| Full table | 784 | 3.5270 | 11.53 |
| Width 2 | 112 | 3.8672 | 14.59 |
| Width 4 | 224 | 3.6585 | 12.63 |
| Width 8 | 448 | 3.5815 | 11.97 |

The full table starts at zero and is deterministic. Each embedding row in
this comparison is the median across seeds 0–4. Our question before fitting:
can width 4 use less than half the parameters while adding at most 0.25 bits
per target? Here it added 0.132 bits across 234 targets on average (median
run), meeting that teaching target but losing to the full table. This is one
small split. Seeds vary initialization, not the texts. Fixed updates do not
isolate the effect of width from optimization. Use fresh data for a new test.

**Try explaining this:** After training, will `hell` and `bell` finally get
different predictions? Trace the index `i`. A richer representation of `l`
is still just a representation of `l`.
