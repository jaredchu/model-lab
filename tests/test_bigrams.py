import json
import math
import unittest
from collections import Counter
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from learn import bigrams as lab

DATA = json.loads((Path(__file__).resolve().parents[1] / 'experiments/004-bigrams.json').read_text())


class Bigrams(unittest.TestCase):
    def test_fixed_split_and_boundaries(self):
        self.assertEqual(len(lab.ALPHABET), 28)
        self.assertEqual(len(set(lab.TRAIN)), 24)
        self.assertEqual(len(set(lab.HELD_OUT)), 6)
        self.assertTrue(set(lab.TRAIN).isdisjoint(lab.HELD_OUT))
        self.assertEqual(list(lab.pairs(['ab', 'cd'])), [(1, 2), (3, 4)])
        with self.assertRaises(ValueError):
            lab.encode('É')
        self.assertEqual(sum(map(sum, DATA['counts'])), 747)
        self.assertEqual(len(list(lab.pairs(lab.HELD_OUT))), 187)
        self.assertEqual(sum(DATA['counts'][-1]), 0)

    def test_no_test_data_in_fit(self):
        with patch.object(lab, 'HELD_OUT', ('zzzz.',)):
            alternate = lab.experiment()
        self.assertEqual(alternate['counts'], DATA['counts'])
        self.assertEqual(alternate['scores']['Counts']['train'], DATA['scores']['Counts']['train'])
        self.assertNotEqual(alternate['scores']['Counts']['test'], DATA['scores']['Counts']['test'])

    def test_recorded_rows_and_python_replay(self):
        report = lab.experiment()
        for key in ('counts', 'sample', 'alpha', 'alphabet', 'unseen_events'):
            self.assertEqual(report[key], DATA[key])
        for model in report['scores']:
            for split in ('train', 'test'):
                for metric, value in report['scores'][model][split].items():
                    self.assertAlmostEqual(value, DATA['scores'][model][split][metric], places=12)
        self.assertEqual(DATA['unseen_events'], 15)
        l = lab.ALPHABET.index('l')
        self.assertEqual(DATA['counts'][l][l], 13)
        self.assertAlmostEqual(lab.smooth(DATA['counts'][l])[l], 13.1/55.8)
        self.assertAlmostEqual(lab.smooth(DATA['counts'][-1])[0], 1/28)

    def test_cross_entropy_from_independent_pair_counts(self):
        observed = Counter(a+b for line in lab.TRAIN for a,b in zip(line, line[1:]))
        events = [a+b for line in lab.HELD_OUT for a,b in zip(line, line[1:])]
        bits = 0
        for pair in events:
            total = sum(n for token,n in observed.items() if token.startswith(pair[0]))
            bits -= math.log2((observed[pair] + .1)/(total + 2.8))
        self.assertAlmostEqual(bits/len(events), DATA['scores']['Counts']['test']['bits'])
        uniform = [[1/28]*28]*28
        self.assertAlmostEqual(lab.score(uniform, lab.HELD_OUT)['perplexity'], 28)
        self.assertEqual(lab.generate(uniform, 'hell')[4:], lab.generate(uniform, 'bell')[4:])

    def test_neural_agreement_and_normalization(self):
        gap = 0
        for counts, fitted in zip(DATA['counts'], DATA['fit']['probabilities'], strict=True):
            row = lab.smooth(counts)
            for probabilities in (row, fitted):
                self.assertTrue(all(p > 0 for p in probabilities))
                self.assertAlmostEqual(sum(probabilities), 1)
            gap = max(gap, max(abs(x-y) for x,y in zip(row, fitted, strict=True)))
        self.assertAlmostEqual(gap, DATA['fit']['max_gap'])
        self.assertLess(gap, 1e-5)
        measured = lab.score(DATA['fit']['probabilities'], lab.HELD_OUT)
        self.assertAlmostEqual(measured['bits'], DATA['scores']['Neural']['test']['bits'])

    @unittest.skipUnless(find_spec('torch'), 'Optional PyTorch replay')
    def test_fit_again(self):
        fresh = lab.neural(lab.counts(lab.TRAIN))
        for a,b in zip(fresh, DATA['fit']['probabilities'], strict=True):
            self.assertLess(max(abs(x-y) for x,y in zip(a,b,strict=True)), 1e-8)
