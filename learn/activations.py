"""Experiment 003: what can a hidden layer add to a straight line?

Run with Python 3.12 and CPU PyTorch 2.16.0. No network or input files.
"""
import json
from statistics import median

MODELS = ('Linear', 'Stacked', 'ReLU', 'Tanh')
SEEDS = range(5)
WIDTH = 16
RATE = 0.01
CHECKPOINTS = (0, 1, 5, 10, 25, 50, 100, 200, 500, 1000)
GRID = [i / 16 for i in range(-16, 17)]


def network(name, seed):
    import torch
    from torch import nn

    torch.manual_seed(seed)
    if name == 'Linear':
        return nn.Linear(1, 1, dtype=torch.float64)
    # These three models start with identical parameters within each seed.
    activation = {'Stacked': nn.Identity, 'ReLU': nn.ReLU, 'Tanh': nn.Tanh}[name]
    return nn.Sequential(nn.Linear(1, WIDTH, dtype=torch.float64),
                         activation(), nn.Linear(WIDTH, 1, dtype=torch.float64))


def fit(model, train_x):
    """Full-batch updates. Only training inputs enter this function."""
    from torch.optim import Adam

    target = train_x.square()
    optimizer = Adam(model.parameters(), lr=RATE)
    yield 0
    for epoch in range(1, CHECKPOINTS[-1] + 1):
        optimizer.zero_grad()
        prediction = model(train_x)
        loss = (prediction - target).square().mean()
        loss.backward()
        optimizer.step()
        if epoch in CHECKPOINTS:
            yield epoch


def run(name, seed):
    import torch

    model = network(name, seed)
    grid = torch.tensor(GRID, dtype=torch.float64).reshape(-1, 1)
    frames = []
    for epoch in fit(model, grid[::2]):
        if seed == 0:
            with torch.no_grad():
                frames.append({'epoch': epoch, 'prediction': model(grid).flatten().tolist()})
    with torch.no_grad():
        errors = (model(grid) - grid.square()).square()
    scores = {'seed': seed, 'train': errors[::2].mean().item(),
              'held_out': errors[1::2].mean().item()}
    return scores, frames, sum(p.numel() for p in model.parameters())


def experiment():
    import torch

    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    results = []
    for name in MODELS:
        runs = [run(name, seed) for seed in SEEDS]
        scores = [item[0] for item in runs]
        results.append({'name': name, 'parameters': runs[0][2], 'scores': scores,
                        'median_train': median(s['train'] for s in scores),
                        'median_held_out': median(s['held_out'] for s in scores),
                        'frames': runs[0][1]})
    return {'target': 'x^2', 'grid': GRID, 'split': 'train even indices; hold out odd indices',
            'epochs': CHECKPOINTS[-1], 'learning_rate': RATE, 'optimizer': 'Adam',
            'hidden_width': WIDTH, 'frame_seed': 0, 'torch': str(torch.__version__),
            'models': results}


if __name__ == '__main__':
    print(json.dumps(experiment(), indent=2, allow_nan=False))
