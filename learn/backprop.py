"""One shared weight, two paths to the loss. Python 3.11+, optional PyTorch."""

import argparse
import json
import math

# x, target, w, b. No sampling or optimizer.
CASES = {
    'add': (2, 1, 1, 1),
    'cancel': (2, 1, 1, -4),
    'negative': (-1, 2, -0.5, 1),
    'exact': (1, 6, 2, 1),
}


def loss(x, target, w, b):
    return (w * (w * x + b) - target) ** 2


def backward(x, target, w, b):
    hidden = w * x + b
    prediction = w * hidden
    upstream = 2 * (prediction - target)
    direct = upstream * hidden
    through_hidden = upstream * w
    indirect = through_hidden * x
    return dict(direct=direct, indirect=indirect, dw=direct + indirect, db=through_hidden)


def numerical(x, target, w, b, h=1e-5):
    return ((loss(x, target, w+h, b) - loss(x, target, w-h, b)) / (2*h),
            (loss(x, target, w, b+h) - loss(x, target, w, b-h)) / (2*h))


def autograd(x, target, w, b):
    import torch
    weight, bias = [torch.tensor(value, dtype=torch.float64, device='cpu', requires_grad=True)
                    for value in (w, b)]
    loss(x, target, weight, bias).backward()
    return weight.grad.item(), bias.grad.item()


def compare(use_torch=False):
    rows = []
    for name, inputs in CASES.items():
        grads = backward(*inputs)
        manual = (grads['dw'], grads['db'])
        row = dict(case=name, inputs=inputs, **grads, numerical=numerical(*inputs))
        if use_torch:
            row['autograd'] = autograd(*inputs)
        for method, tolerance in [('numerical', 1e-7), ('autograd', 1e-12)]:
            if method in row and not all(math.isclose(a, b, rel_tol=0, abs_tol=tolerance)
                                         for a, b in zip(manual, row[method], strict=True)):
                raise ValueError(f'{name}: {method} disagrees with manual gradient')
        rows.append(row)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--torch', action='store_true', help='also check CPU PyTorch float64')
    args = parser.parse_args()
    print(json.dumps(compare(args.torch), indent=2, allow_nan=False))
