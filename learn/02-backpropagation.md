# 02 — When a weight appears twice

**Question:** How much would the loss change if we nudged one shared weight?
Predict the answer before opening [backprop.py](backprop.py).

    h = w*x + b
    prediction = w*h
    L = (prediction - target)²

Use x = 2, target = 1, w = 1 and b = 1. The hidden value and prediction are
both 3. The loss is 4. Its derivative with respect to the prediction is
`g = 2*(prediction - target) = 4`.

1. Hold h fixed. The outer w contributes `g*h = 12`.
2. Now follow the path through h. The gradient at h is `g*w = 4`.
   The derivative of h with respect to w is x, giving `g*w*x = 8`.
3. Add both paths: `dL/dw = 20`. The bias enters only through h, so `dL/db = 4`.

**Try this:** change only b to −4. Can the weight gradient vanish even if the
loss is positive? What happens to the bias gradient? Work it out, then run:

```sh
python3 learn/backprop.py
uv run --no-project --python 3.12 --with torch==2.16.0 --with numpy==2.5.5 python learn/backprop.py --torch
```

The first command uses central differences with a step of 0.00001. The optional
second command downloads dependencies and checks PyTorch on CPU in float64.
We compare absolute errors against 1e-7 and 1e-12 respectively. Look at the
`cancel` case: a weight derivative of zero does not imply zero loss or even a
stationary point for both parameters. The `exact` case also shows why an
example with zero loss alone would miss the omitted path.

See [the recorded comparison](../experiments/002-backprop.json). These four
hand-picked inputs check derivatives, not how a trained network generalizes.
