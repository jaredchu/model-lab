"""Offline checks on the published measurements; PyTorch is optional."""
from importlib.util import find_spec
import json
import math
from pathlib import Path
from statistics import mean, median
import unittest

from learn import activations as lab


DATA = json.loads((Path(__file__).resolve().parents[1] / 'experiments/003-activations.json').read_text())


class Activations(unittest.TestCase):
    def test_interleaved_grid(self):
        xs = DATA['grid']
        self.assertEqual(xs, lab.GRID)
        train, test = xs[::2], xs[1::2]
        self.assertEqual(train, [i / 8 for i in range(-8, 9)])
        self.assertEqual(test, [(a + b) / 2 for a, b in zip(train, train[1:])])
        self.assertTrue(set(train).isdisjoint(test))

    def test_scores_and_checkpoints(self):
        self.assertEqual(DATA['frame_seed'], 0)
        self.assertEqual([m['name'] for m in DATA['models']], list(lab.MODELS))
        self.assertEqual([m['parameters'] for m in DATA['models']], [2, 49, 49, 49])
        for model in DATA['models']:
            scores = model['scores']
            self.assertEqual([s['seed'] for s in scores], list(lab.SEEDS))
            frames = model['frames']
            self.assertEqual(tuple(f['epoch'] for f in frames), lab.CHECKPOINTS)
            for f in frames:
                self.assertEqual(len(f['prediction']), len(lab.GRID))
                self.assertTrue(all(map(math.isfinite, f['prediction'])))
            errors = [(p - x*x)**2 for x, p in zip(lab.GRID, frames[-1]['prediction'])]
            for offset, key in enumerate(('train', 'held_out')):
                self.assertAlmostEqual(mean(errors[offset::2]), scores[0][key], places=14)
                self.assertEqual(median(s[key] for s in scores), model['median_' + key])

    def test_straight_lines_match_least_squares(self):
        # Symmetry makes the fitted slope zero. Fit the intercept on train only.
        intercept = mean(x*x for x in lab.GRID[::2])
        self.assertEqual(intercept, 3/8)
        baseline = mean((x*x - intercept)**2 for x in lab.GRID[1::2])
        for model in DATA['models'][:2]:
            for score in model['scores']:
                self.assertAlmostEqual(score['held_out'], baseline, places=12)
            for f in model['frames']:
                p = f['prediction']
                self.assertTrue(all(abs(a - 2*b + c) < 1e-12 for a,b,c in zip(p,p[1:],p[2:])))
        for model in DATA['models'][2:]:
            self.assertLess(max(s['held_out'] for s in model['scores']), baseline)

    @unittest.skipUnless(find_spec('torch'), 'Optional PyTorch check')
    def test_shared_initial_parameters_and_fit_split(self):
        import torch
        for seed in lab.SEEDS:
            models = [lab.network(name, seed) for name in lab.MODELS[1:]]
            for group in zip(*(m.parameters() for m in models), strict=True):
                self.assertTrue(all(torch.equal(group[0], v) for v in group))
        grid = torch.tensor(lab.GRID, dtype=torch.float64).reshape(-1, 1)
        model = models[0]
        def check_input(module, inputs):
            self.assertTrue(torch.equal(inputs[0], grid[::2]))
        model.register_forward_pre_hook(check_input)
        self.assertEqual(tuple(lab.fit(model, grid[::2])), lab.CHECKPOINTS)
