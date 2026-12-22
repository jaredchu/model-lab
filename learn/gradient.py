"""Fit y = w*x by hand. Only the standard library; no data downloads."""

TRAIN = ((-2, -6), (-1, -3), (1, 3), (2, 6))
TEST = ((-4, -12), (5, 15))


def mse(weight, samples):
    return sum((weight * x - y) ** 2 for x, y in samples) / len(samples)


def gradient(weight):
    return sum(2 * x * (weight * x - y) for x, y in TRAIN) / len(TRAIN)


def fit(rate=0.1, steps=12):
    weight = 0.0
    for _ in range(steps):
        weight -= rate * gradient(weight)
    return weight


if __name__ == '__main__':
    for step in (0, 1, 2, 4, 8, 12):
        w = fit(steps=step)
        print(f'step {step:2}   weight {w:.6f}   train MSE {mse(w, TRAIN):.8f}')
    print(f'Held-out MSE: {mse(w, TEST):.8f}')
