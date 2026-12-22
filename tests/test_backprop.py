import unittest
from unittest.mock import patch

from learn import backprop as bp


class Backprop(unittest.TestCase):
    def test_both_paths(self):
        self.assertEqual(bp.backward(*bp.CASES['add']),
                         dict(direct=12, indirect=8, dw=20, db=4))

    def test_cancelling_paths_with_nonzero_loss(self):
        case = bp.CASES['cancel']
        self.assertEqual(bp.loss(*case), 9)
        self.assertEqual(bp.backward(*case),
                         dict(direct=12, indirect=-12, dw=0, db=-6))

    def test_central_difference(self):
        self.assertEqual(len(bp.compare()), 4)
        self.assertEqual(bp.loss(*bp.CASES['exact']), 0)

    def test_dropped_path_rejected(self):
        with patch.object(bp, 'autograd', return_value=(12, 4)):
            with self.assertRaisesRegex(ValueError, 'add: autograd'):
                bp.compare(True)
