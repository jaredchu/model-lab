# 03 — Can a hidden layer bend a line?

Try to fit `y = x²` at −1, 0 and 1. A line through both endpoints predicts
1 at zero. What would a stack of two linear layers predict if it also hit
both endpoints?

## Collapse the stack

One hidden unit outputs `h = a*x + b`. A second layer gives
`c*h + d = (c*a)*x + (c*b + d)`. With sixteen units the output is a sum
of sixteen lines plus a bias, so it is still a line. We call these layers
linear following PyTorch; with a bias, they are technically affine.

## Add a bend

An activation changes what each hidden unit passes on. ReLU is zero for
negative inputs and the identity otherwise. Predict the output before running:

```python
def relu(x):
    return max(0, x)

for x in (-1, -0.5, 0, 0.5, 1):
    print(x, relu(x) + relu(-x), x*x)
```

The sum draws a V: it matches the three original points, but at 0.5 it
predicts 0.5 rather than 0.25. Learned biases can move the bends. Tanh
instead gives smooth transitions. Neither activation contains a squaring rule.

## Train and check

From the repository root, with [uv](https://docs.astral.sh/uv/), run:

```sh
uv run --no-project --python 3.12 --with torch==2.16.0 --with numpy==2.5.5 python learn/activations.py
```

This may download dependencies. No GPU or account needed. Open the
[training loop](activations.py). Find where predictions become a loss,
`backward()` collects gradients and `step()` changes parameters. Training
uses only the 17 even-indexed points; the other 16 are midpoints, never used
for updates. Compare the [recorded results](../experiments/003-activations.json)
with your run. Expect small numerical differences on other systems.

**Check yourself:** why does the best line have zero slope? For every input
`x`, the input `-x` has the same target. At a fixed intercept, a nonzero
slope `m` adds `2*m²*x²` to the sum of squared errors for each pair.
Symmetric inputs alone aren’t enough: recall Lesson 01, where `y = 3*x`.
The least-squares intercept is the mean training target, 3/8. Compare the
five-seed median held-out MSE for each model at update 1,000, not the best
run. The chart uses seed 0 at every checkpoint; it is not a median curve.

**Next exercise:** replace `nn.ReLU` with `nn.Identity` in a working copy.
Predict which model's results will match before running. Why is adding more
hidden units without an activation unable to fix the mismatch?
