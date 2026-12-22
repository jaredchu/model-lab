# 01 — What does a training step actually do?

Predict the first update **before** running `python3 learn/gradient.py`.
[The model](gradient.py) has one parameter, `w`, and predicts `w*x`. Training
pairs are `(-2,-6), (-1,-3), (1,3), (2,6)`. We start at `w = 0`.

1. Loss is mean squared error: average `(w*x - y)²` over the four pairs.
2. The derivative of each squared error is `2*x*(w*x - y)`. Average these to
   get the gradient. What does a negative gradient mean for the next weight?
3. Update `w = w - learning_rate * gradient`. Try it on paper with rate 0.1.
4. Run the script. Explain why the first weight is 1.5 and why train MSE
   drops fourfold per step while the distance from `w = 3` halves. Later rows
   skip steps. The held-out inputs are not used to fit.

**Try breaking it:** From the repo root run
`python3 -c 'from learn.gradient import fit; print([fit(0.4, i) for i in range(6)])'`.
Why does more training not help? Try 0.41, then derive the interval of rates
that converge. Check the derivative against a central difference as in
[the tests](../tests/test_lab.py). This exact linear rule is for learning the
mechanics, not evidence of language-model generalization.

## [02 — Backpropagation](02-backpropagation.md)

Compute the two paths through a shared weight, then check them against PyTorch.

## [03 — Neural networks](03-neural-networks.md)

Fit a parabola with four models. Explain why 49 parameters can still draw only a line.

## [04 — Character bigrams](04-bigrams.md)

Count pairs of characters and train a softmax layer. Can it tell “hell” from “bell”?

## [05 — Token embeddings](05-embeddings.md)

Replace the full bigram table with two smaller tables. How much accuracy does that cost?

## Roadmap (proposed, not implemented)

- Implement causal attention and train a tiny transformer locally.
- Compare a fixed prompt, examples, deterministic validation and LoRA on unseen
  agent tasks. Keep related scenarios in one split and report regressions, not just wins.
