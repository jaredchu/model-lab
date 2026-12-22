import io
import json
import os
import ssl
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from learn import gradient as g
from model_lab import fpt, planning
from model_lab.__main__ import main


SPEC = dict(flavor='GPU', region='test', minutes=20, max_cost=100)
GPU = fpt.Flavor('GPU', 'test', True, 245)
FUNDS = dict(as_of=date.today(), credit=3200, credit_reserve=500,
             spent=0, monthly_limit=10000, monthly_reserve=1000)


class Training(unittest.TestCase):
    def test_derivative_and_holdout(self):
        h = 1e-5
        for w in (0, 2, 4):
            numeric = (g.mse(w+h, g.TRAIN) - g.mse(w-h, g.TRAIN)) / (2*h)
            self.assertAlmostEqual(numeric, g.gradient(w))
        self.assertEqual(g.fit(steps=1), 1.5)
        self.assertLess(g.mse(g.fit(), g.TEST), 0.0001)
        self.assertEqual(g.fit(0.4, 2), 0)


class Budget(unittest.TestCase):
    def headroom(self, **updates):
        with redirect_stdout(io.StringIO()):
            return planning.budget(FUNDS | updates)

    def test_reserves_and_ceiling(self):
        self.assertEqual(self.headroom(), 2700)
        self.assertEqual(self.headroom(spent=8950), 50)
        self.assertEqual(self.headroom(spent=11000), 0)
        self.assertEqual(self.headroom(credit=1), 0)
        for change in (dict(spent=-1), dict(credit=True), dict(monthly_limit=10001)):
            with self.assertRaises(ValueError):
                self.headroom(**change)

    def test_stale_or_future_snapshot(self):
        for days in (-1, 1):
            self.assertIsNone(self.headroom(as_of=date.today() + timedelta(days=days)))

    def test_round_up_to_block_and_cent(self):
        for duration, expected in [(1, (5, 21)), (5, (5, 21)), (6, (10, 41)),
                                   (20, (20, 82)), (60, (60, 245))]:
            result = planning.estimate(SPEC | dict(minutes=duration), [GPU])
            self.assertEqual(result, expected)

    def test_invalid_requests(self):
        for update in (dict(minutes=0), dict(minutes=61), dict(minutes=True),
                       dict(max_cost=301), dict(max_cost=1.1), dict(run=True)):
            with self.assertRaises(ValueError):
                planning.validate(SPEC | update)
        for catalog in ([], [GPU, GPU], [fpt.Flavor('GPU','test',False,None)],
                        [fpt.Flavor('GPU','other',True,10)]):
            with self.assertRaises(ValueError):
                planning.estimate(SPEC, catalog)

    @patch('model_lab.fpt.catalog', return_value=[GPU])
    @patch('model_lab.__main__.load')
    def test_cli_gates(self, load, catalog):
        with redirect_stdout(io.StringIO()):
            load.return_value = SPEC
            self.assertEqual(main(['check', 'spec']), 0)
            load.return_value = {'budget': FUNDS}
            self.assertEqual(main(['budget']), 0)
            catalog.assert_not_called()
            unknown = FUNDS.copy()
            del unknown['spent']
            for budget, cap, code in [(unknown, 100, 2), (FUNDS, 81, 2), (FUNDS, 82, 0),
                                      (FUNDS | dict(spent=8999), 300, 2)]:
                load.side_effect = [SPEC | dict(max_cost=cap), {'budget': budget}]
                self.assertEqual(main(['plan', 'spec']), code)


@patch.dict(os.environ, {'FPTAI_PAT': 'synthetic-only'})
class Provider(unittest.TestCase):
    config = dict(org_id='1'*32, workspace_id='2'*32)
    row = dict(name='GPU', region_code='test', is_available=True)

    def test_pricing(self):
        price = dict(unit='hour', currency='USD', value=Decimal('2.44999998'))
        self.assertEqual(fpt.parse_flavor(self.row | dict(price_info=price)), GPU)
        for update in (dict(unit='day'), dict(currency='EUR'), dict(value=-1), dict(value='NaN')):
            with self.assertRaises(ValueError):
                fpt.parse_flavor(self.row | dict(price_info=price | update))

    @patch('model_lab.fpt.http.client.HTTPSConnection')
    def test_only_catalog_and_no_redirect(self, https):
        response = https.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps({'data':[self.row | dict(is_available=False)]})
        self.assertFalse(fpt.catalog(self.config)[0].available)
        https.assert_called_once_with('api-neo.fpt.ai', timeout=12)
        method, path, body, headers = https.return_value.request.call_args.args
        self.assertEqual((method, body), ('POST', b'{}'))
        self.assertTrue(path.endswith('/gpu-vm.flavor.list'))
        self.assertEqual(headers['X-Region'], 'all')
        self.assertEqual(headers['Authorization'], 'Bearer synthetic-only')
        https.return_value.request.reset_mock()
        response.status = 302
        with self.assertRaises(RuntimeError):
            fpt.catalog(self.config)
        self.assertEqual(https.return_value.request.call_count, 1)

    @patch('model_lab.fpt.http.client.HTTPSConnection')
    def test_errors_do_not_show_response(self, https):
        response = https.return_value.getresponse.return_value
        response.read.return_value = b'{"message":"synthetic-only"}'
        for status in (401, 200):
            response.status = status
            buf = io.StringIO()
            with patch('model_lab.__main__.load', return_value={'fpt':self.config}), \
                    redirect_stdout(buf), redirect_stderr(buf):
                self.assertEqual(main(['gpu', 'list']), 1)
            self.assertNotIn('synthetic-only', buf.getvalue())

    @patch('model_lab.fpt.http.client.HTTPSConnection')
    def test_tls_failure_is_not_a_price_error(self, https):
        https.return_value.request.side_effect = ssl.SSLCertVerificationError()
        with self.assertRaisesRegex(RuntimeError, 'catalog unavailable'):
            fpt.catalog(self.config)

    def test_private_literal_file(self):
        os.environ.pop('FPTAI_PAT')
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / '.env'
            path.write_text('FPTAI_PAT="$(literal)"\n')
            path.chmod(0o644)
            with self.assertRaises(ValueError):
                fpt.token(dict(env_file=path))
            path.chmod(0o600)
            self.assertEqual(fpt.token(dict(env_file=path)), '$(literal)')
            path.write_text('FPTAI_PAT=a\nFPTAI_PAT=b\n')
            with self.assertRaises(ValueError):
                fpt.token(dict(env_file=path))
