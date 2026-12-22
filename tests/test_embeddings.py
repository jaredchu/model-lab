import json
import math
import unittest
from importlib.util import find_spec
from pathlib import Path
from statistics import median
from unittest.mock import patch

from learn import bigrams as bg, embeddings as lab

ROOT = Path(__file__).resolve().parents[1] / 'experiments'
DATA = json.loads((ROOT / '005-embeddings.json').read_text())


class Embeddings(unittest.TestCase):
    def test_fresh_split_and_rescored_baseline(self):
        self.assertEqual(len(set(lab.TEST)), 8)
        self.assertTrue(set(lab.TEST).isdisjoint(bg.TRAIN + bg.HELD_OUT))
        self.assertEqual(DATA['test_lines'], list(lab.TEST))
        model = json.loads((ROOT / '004-bigrams.json').read_text())['fit']['probabilities']
        costs = [-math.log2(model[bg.ALPHABET.index(a)][bg.ALPHABET.index(b)])
                 for line in lab.TEST for a, b in zip(line, line[1:])]
        self.assertEqual(len(costs), 234)
        self.assertAlmostEqual(DATA['full']['test']['bits'], sum(costs) / 234, places=10)

    def test_summary_and_primary_comparison(self):
        self.assertEqual((DATA['primary_width'], DATA['margin_bits']), (4, 0.25))
        self.assertEqual(DATA['full']['parameters'], 28 ** 2)
        for width, row in zip((2, 4, 8), DATA['embeddings'], strict=True):
            self.assertEqual((row['width'], row['parameters']), (width, 56 * width))
            self.assertEqual([r['seed'] for r in row['runs']], list(range(5)))
            for run in row['runs']:
                self.assertEqual((run['train']['pairs'], run['test']['pairs']), (747, 234))
                for split in ('train', 'test'):
                    self.assertAlmostEqual(run[split]['perplexity'], 2 ** run[split]['bits'])
            bits = median(r['test']['bits'] for r in row['runs'])
            self.assertAlmostEqual(row['median_bits'], bits)
            self.assertAlmostEqual(row['median_perplexity'], 2 ** bits)
            self.assertAlmostEqual(row['delta_bits'], bits - DATA['full']['test']['bits'])
        primary = DATA['embeddings'][1]
        self.assertLess(primary['parameters'] * 2, DATA['full']['parameters'])
        self.assertTrue(0 < primary['delta_bits'] <= DATA['margin_bits'])

    def test_example_softmax(self):
        examples = DATA['embeddings'][0]['runs'][0]['examples']
        self.assertEqual([(e['context'], e['target']) for e in examples],
                         [(i, j) for i in 'lp' for j in 'loe'])
        for e in examples:
            self.assertEqual(len(e['terms']), 2)
            self.assertAlmostEqual(math.exp(sum(e['terms'])) / e['denominator'], e['probability'])

    @unittest.skipUnless(find_spec('torch'), 'optional PyTorch replay')
    def test_replay_and_normalization(self):
        import torch
        torch.set_num_threads(1)
        for row in DATA['embeddings']:
            for run in row['runs']:
                model, examples = lab.fit(bg.counts(bg.TRAIN), row['width'], run['seed'])
                for probs in model:
                    self.assertAlmostEqual(sum(probs), 1)
                    self.assertTrue(all(p > 0 for p in probs))
                for split, score in lab.measure(model).items():
                    self.assertAlmostEqual(score['bits'], run[split]['bits'], places=6)
                for e, saved in zip(examples, run.get('examples', []), strict=True):
                    i, j = bg.encode(e['context'] + e['target'])
                    self.assertAlmostEqual(model[i][j], saved['probability'], places=6)

    def test_test_lines_only_affect_scoring(self):
        model = [[1/28] * 28] * 28
        with patch.object(lab, 'TEST', ('zz.',)), patch.object(bg, 'neural', return_value=model) as full, \
                patch.object(lab, 'fit', return_value=(model, [])) as fit:
            # Only the framework version and thread settings are needed here.
            with patch.dict('sys.modules', {'torch': unittest.mock.Mock(__version__='test')}):
                report = lab.experiment()
        expected = bg.counts(bg.TRAIN)
        full.assert_called_once_with(expected)
        self.assertEqual(len(fit.call_args_list), 15)
        for call in fit.call_args_list:
            self.assertEqual(call.args[0], expected)
        self.assertEqual(report['full']['test']['pairs'], 2)
